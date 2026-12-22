#!/usr/bin/env python3
"""PSMS • local FFXI companion console. Python 3.10+, standard library.
Targets LandSandBoat 38d0a402d0 and xiloader 576ca13.
Use --cert PATH for a trusted copy of the server's public login.cert.
Use --enter NAME (optional --seconds 600) for interactive control. Optional --select NAME checks ownership and stops before map handoff.
"""
import argparse
from dataclasses import dataclass
import getpass
import hashlib
import hmac
import json
import math
from pathlib import Path
import re
import shutil
import socket
import secrets
import ssl
import struct
import subprocess
import sys
import time
import warnings
from contextlib import contextmanager, nullcontext

from compainion_control.ffxi import FFXIAdapter, OutboundAction
from compainion_control.ffxi_events import EventInteraction, talk_packet
from compainion_control.journal import AuditHealth, EventJournal, append_event
from compainion_control.protocol import WRITE_OPERATIONS
from compainion_control.server import (EventLoopHeartbeat, RequestBroker,
                                       UnixControlServer, default_socket_path)

HOST = '127.0.0.1'
AUTH, DATA, VIEW = 54231, 54230, 54001
HEADER = struct.Struct('<I4sI16s')


class Failure(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Failure(message)


def certificate(path):
    if path:
        return path.read_text('ascii')
    for runtime in ('podman', 'docker'):
        if not shutil.which(runtime):
            continue
        for location in ('/server/certs/login.cert', '/server/login.cert', 'login.cert'):
            result = subprocess.run(
                [runtime, 'exec', 'psms-ffxi-connect', 'cat', location],
                capture_output=True, timeout=8)
            if result.returncode == 0 and b'BEGIN CERTIFICATE' in result.stdout:
                return result.stdout.decode('ascii')
    raise Failure('Cannot read psms-ffxi-connect login.cert. Use --cert PATH with the public certificate.')


def trust(pem):
    leaf = pem.split('-----END CERTIFICATE-----', 1)[0] + '-----END CERTIFICATE-----'
    pin = ssl.PEM_cert_to_DER_cert(leaf.strip())
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.check_hostname = False  # local identity is the exact container certificate
    ctx.load_verify_locations(cadata=leaf)
    ctx.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN
    return ctx, pin


@contextmanager
def connect(identity, port):
    ctx, pin = identity
    with socket.create_connection((HOST, port), timeout=10) as raw:
        with ctx.wrap_socket(raw) as stream:
            require(stream.getpeercert(binary_form=True) == pin, 'Server certificate changed.')
            yield stream


def read_reply(stream):
    buf = bytearray()
    deadline = time.monotonic() + 12
    while len(buf) < 8192 and time.monotonic() < deadline:
        chunk = stream.recv(8192 - len(buf))
        if not chunk:
            break
        buf.extend(chunk)
        try:
            reply = json.loads(buf)
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        require(isinstance(reply, dict), 'Invalid login response.')
        return reply
    raise Failure('Incomplete or invalid login response.')


def authenticate(stream, username, password, otp):
    for value, limit in ((username, 16), (password, 32)):
        require(0 < len(value.encode()) <= limit and '\0' not in value,
                'Check login length (1–16 bytes) and password length (1–32 bytes).')
    require(not otp or re.fullmatch('[0-9]{6}', otp), 'Expected six OTP digits or blank.')
    request = dict(command=0x10, version=[3, 0, 0], username=username,
                   password=password, otp=otp, new_password='', trust_this_computer=False)
    stream.sendall(json.dumps(request, separators=(',', ':')).encode())
    reply = read_reply(stream)
    if 'error_message' in reply:
        if 'Unsupported xiloader version' in str(reply['error_message']):
            raise Failure('Server requires another xiloader version.')
        raise Failure('Server returned a login error. Check xi_connect locally.')
    code = reply.get('result')
    require(type(code) is int, 'Missing login result.')
    require(code == 1, {2: 'Login rejected. Check credentials, OTP or lockout.',
                        10: 'Account already online.', 11: 'Version mismatch.'}.get(
                            code, 'Login rejected (result %d).' % code))
    account, token = reply.get('account_id'), reply.get('session_hash')
    require(type(account) is int and 0 < account <= 0xffffffff, 'Invalid account ID.')
    require(isinstance(token, list) and len(token) == 16 and
            all(type(b) is int and 0 <= b <= 255 for b in token), 'Invalid session response.')
    return account, bytes(token)


def exact(stream, size):
    result = bytearray()
    while len(result) < size:
        chunk = stream.recv(size - len(result))
        require(chunk, 'Lobby closed the connection early.')
        result.extend(chunk)
    return bytes(result)


def response(view, expected):
    size, magic, command, _ = HEADER.unpack(exact(view, HEADER.size))
    require(magic == b'IXFF' and 28 <= size <= 8192, 'Malformed lobby header.')
    require(command == expected, 'Unexpected lobby response 0x%02x.' % command)
    return exact(view, size - HEADER.size)


def roster(body, listing):
    require(len(body) >= 4, 'Missing roster count.')
    count, = struct.unpack_from('<I', body)
    require(count <= 16 and len(listing) == 328 and listing[:2] == bytes([3, count]),
            'Lobby lists disagree.')
    if not count:
        require(len(body) == 4, 'Unexpected empty roster size.')
        return []
    stride, remainder = divmod(len(body) - 4, count)
    require(not remainder and 44 <= stride <= 256, 'Invalid character record size.')
    names = []
    for i in range(count):
        offset = 4 + i * stride
        cid, = struct.unpack_from('<I', body, offset)
        require(cid == struct.unpack_from('<I', listing, 16 * (i + 1))[0],
                'Lobby character IDs disagree.')
        name = body[offset+12:offset+28].split(b'\0', 1)[0].strip()
        if name:
            require(cid and re.fullmatch(rb'[A-Za-z]{1,15}', name), 'Unexpected character record.')
            names.append((cid, name.decode('ascii')))
    return names


# Interoperability with LandSandBoat 38d0a402d0 common/blowfish.cpp
# (Darkstar Dev Teams 2010–2015, GPL-3.0-or-later) and common/huffman.cpp.
# SPDX-License-Identifier: GPL-3.0-or-later
import hashlib

SOURCE = Path('/run/media/deck/WD5T/data_archive/project_data/psms/games/final_fantasy_xi/source/LandSandBoat')


def digest(data):
    return hashlib.md5(data, usedforsecurity=False).digest()


def resources(root):
    src = (root / 'src/common/blowfish.cpp').read_text()
    match = re.search(r'subkey\[4168\]\s*=\s*\{([^}]+)\}', src)
    require(match, 'Unsupported map codec source.')
    table = bytes(int(v, 16) for v in re.findall(r'0x([0-9A-Fa-f]{2})', match[1]))
    require(len(table) == 4168, 'Invalid map table.')
    raw = (root / 'res/compress.dat').read_bytes()
    require(len(raw) == 2048, 'Invalid compression table.')
    enc = struct.unpack('<512I', raw)
    codes = {}
    for i in range(256):
        n = enc[256+i]
        require(1 <= n <= 32, 'Unsupported compression table.')
        codes[n, enc[i] & ((1 << n)-1)] = i ^ 128
    require(len(codes) == 256, 'Ambiguous compression table.')
    return struct.unpack('<1042I', table), codes


def load_spell_cast_times(root):
    """Read base cast_time seconds from LSB YAML; do not quantize to /wait ticks."""
    result = {}
    try:
        lines = (root / 'data/spells.yaml').read_text('utf-8').splitlines()
    except OSError:
        return result
    in_spells = False
    current_name = None
    current_id = None
    current_duration = None

    def store_current():
        if current_name is None or current_id is None:
            return
        display = current_name.replace('_', ' ').title()
        for roman in ('Ii', 'Iii', 'Iv', 'Vi'):
            display = re.sub(r'\b' + roman + r'\b', roman.upper(), display)
        if current_duration is None:
            result[current_id] = (display, None)
            return
        try:
            duration = float(current_duration)
        except ValueError:
            result[current_id] = (display, None)
            return
        result[current_id] = (display, duration if math.isfinite(duration) and duration >= 0 else None)

    for line in lines:
        if re.match(r'^spells:\s*$', line):
            in_spells = True
            continue
        if not in_spells:
            continue
        entry = re.match(r'^  ([a-z0-9_]+):\s*$', line)
        if entry:
            store_current()
            current_name = entry.group(1)
            current_id = None
            current_duration = None
            continue
        field = re.match(r'^    (id|cast_time):\s*([^#\s]+)', line)
        if field and current_name is not None:
            if field.group(1) == 'id':
                try:
                    current_id = int(field.group(2))
                except ValueError:
                    current_id = None
            else:
                current_duration = field.group(2)
    store_current()
    return result


class MapCodec:
    def __init__(self, table, token, seed):
        # Version reply, roster request/reply, selection request, handoff offset.
        key = digest(digest(token) + struct.pack('<I', (seed + 7) & 0xffffffff))
        key = key.split(bytes(1))[0].ljust(16, bytes(1))
        words = list(table)
        self.words = words
        for i in range(18):
            value = 0
            for b in struct.unpack_from('4b', key, (i % 4)*4):
                value = ((value << 8) | b) & 0xffffffff
            words[i] ^= value
        pair = (0, 0)
        for i in range(0, len(words), 2):
            pair = self.block(*pair, False)
            words[i:i+2] = pair

    def block(self, x, y, incoming):
        t = self.words
        for i in (range(17, 1, -1) if incoming else range(16)):
            x ^= t[i]
            f = (t[18+(x & 255)] + t[530+((x >> 16) & 255)] +
                 ((t[274+((x >> 8) & 255)] & 1) ^ 32) +
                 ((t[786+(x >> 24)] & 1) ^ 32))
            x, y = y ^ (f & 0xffffffff), x
        return y ^ t[0 if incoming else 17], x ^ t[1 if incoming else 16]

    def transform(self, data, incoming):
        buf = bytearray(data)
        for i in range(0, len(buf)-7, 8):
            pair = self.block(*struct.unpack_from('<II', buf, i), incoming)
            struct.pack_into('<II', buf, i, *pair)
        return bytes(buf)


def unpack_map(body, codes):
    require(len(body) >= 21 and digest(body[:-16]) == body[-16:],
            'Map checksum failed. World entry unconfirmed.')
    bits, = struct.unpack_from('<I', body, len(body)-20)
    require(8 <= bits <= (len(body)-20)*8, 'Invalid map bit count.')
    if body[0] == 0:
        return body[1:bits//8]
    require(body[0] == 1, 'Unknown map encoding.')
    result = bytearray()
    n = value = 0
    for pos in range(8, bits):
        value |= ((body[pos//8] >> (pos % 8)) & 1) << n
        n += 1
        if (n, value) in codes:
            result.append(codes[n, value])
            n = value = 0
        require(n < 32, 'Unknown map code.')
    require(n == 0, 'Incomplete map code.')
    return bytes(result)


def messages(raw):
    while raw:
        require(len(raw) >= 4, 'Truncated map packet.')
        size = (raw[1] & 254)*2
        require(4 <= size <= len(raw), 'Invalid map packet size.')
        yield struct.unpack_from('<H', raw)[0] & 511, raw[4:size]
        raw = raw[size:]


def frame(seq, ack, payload, codec=None):
    header = struct.pack('<HH4xI16x', seq, ack, int(time.time()))
    if codec is None:
        return header + payload + digest(payload)
    data = bytes(1) + payload
    data += struct.pack('<I', len(data)*8)
    return header + codec.transform(data + digest(data), False)


def pace_map_frame(payload):
    # Observation refreshes should use the next map transaction immediately.
    if not payload or payload[0] not in (0x16, 0x76):
        time.sleep(0.25)


def zone_login(cid, name):
    req = bytearray(92)
    struct.pack_into('<BBH', req, 0, 10, 46, 1)
    struct.pack_into('<I', req, 12, cid)
    struct.pack_into('15s', req, 34, name.encode('ascii'))
    struct.pack_into('<4sH', req, 84, b'WIN', 2)
    req[4] = sum(req[8:]) & 255
    return frame(1, 0, req)


import select
from collections import deque

EMOTES = dict(bow=1, salute=2, laugh=4, no=6, yes=7, wave=8, goodbye=9,
              joy=11, cheer=12, clap=13, smile=15, dance=31)

# LandSandBoat 38d0a402d0, data/spells.yaml (Cure).
CURE_MP = 8
CURE_RECAST = 5
MAX_CURE_RETRIES = 2
EMERGENCY_HP = 40
POSITION_MAX_AGE = 3.0
POSITION_REFRESH_AGE = 2.0
POSITION_REFRESH_INTERVAL = 1.0
VITALS_MAX_AGE = 10.0
VITALS_REFRESH_AGE = 9.0
FOV_PAGE_OPTIONS = {1: 18, 2: 34, 3: 50, 4: 66, 5: 82}


def say(*words):
    print(*words, flush=True)


class Controls:
    """One command per map tick. Nothing from game chat is executed."""
    def __init__(self, cid, party_ready=False, spell_cast_times=None, shadow=None):
        self._capture = shadow
        self._command_fingerprint_key = secrets.token_bytes(16)
        self.last_command_recognized = None
        self.cid = cid
        self.spell_cast_times = dict(spell_cast_times or {})
        self.pos = None
        self.position_observed_at = None
        self.direction = self.walk = 0
        self.party = {}
        self.party_observed_at = None
        self.names = {}
        self.labels = {}
        self.vitals = {}
        self.indices = {}
        self.despawned = set()
        self.casting = None
        self.cast_timed_out = False
        self.cast_spell_id = None
        self.cast_packet_pending = False
        self.cast_wait_name = None
        self.cast_wait_started = None
        self.cast_wait_duration = None
        self.cast_wait_effective_duration = None
        self.cast_wait_until = None
        self.cast_wait_expired = False
        self.cast_wait_missing = False
        self.cure_ready = 0
        self.autoheal = False
        self.auto_pending = False
        self.range_rejected = -100
        self.mp_rejected = -100
        self.cure_failures = 0
        self.interrupted_target = None
        self.party_refresh_at = self.position_refresh_at = -100
        self.position_gate_reasons = {}
        self.cure_wait_reason = None
        self.last_success = -100
        self.preparing = None
        self.hold_for = None
        self.watch_vitals = False
        self.visible = {}
        self.trail = deque()
        self.trace = False
        self.report_at = 0
        self.sample = None
        self.interval = 0.0
        self.speed = 5.0
        self.pending_point = None
        self.target = None
        self.accept = self.invite = self.follow = self.lock = False
        self.accept = party_ready
        self.reply_due = False
        self.last = self.last_emote = self.last_seen = -100
        self.sent = None
        self.quit = False
        self.state = ''
        self.rest = 'idle'
        self.autorest = self.auto_cycle = self.wake = self.announced = False
        # The obligation outlives an individual automatic rest pose (auto_cycle).
        self.recovering = False
        self.rest_progress_at = -1000
        self.last_oom = self.danger = self.quiet_since = self.rest_at = -1000
        self.pose = None
        self.poses = {}
        self.sound = 'party'
        self.logout_after_rest = False
        self.dead = None
        self.raise_offer = None
        self.raise_sent = False
        self.autoraise = True
        self.event_interaction = None

    def _shadow(self, stage, now, **info):
        # Diagnostics never return a decision or interrupt the gameplay loop.
        if self._capture is not None:
            try:
                self._capture.observe(self, stage, now, **info)
            except Exception:
                self._capture.failed = True
                self._capture = None

    def position_unusable_reason(self, now):
        uid = self.target
        if not self.same_party_target(now):
            return 'party_target_unavailable'
        if uid in self.despawned:
            return 'target_despawned'
        if not self.indices.get(uid):
            return 'target_index_missing'
        if not self.pos:
            return 'own_position_missing'
        if len(self.pos) != 3 or not all(map(math.isfinite, self.pos)):
            return 'own_position_invalid'
        point, stamp = self.visible.get(uid, (None, None))
        if point is None:
            return 'target_position_missing'
        if len(point) != 3 or not all(map(math.isfinite, point)):
            return 'target_position_invalid'
        if stamp is None:
            return 'target_position_unobserved'
        age = now - stamp
        if age < 0:
            return 'position_clock_regression'
        if age > POSITION_MAX_AGE:
            return 'target_position_stale'
        if stamp <= self.range_rejected:
            return 'awaiting_post_rejection_position'
        return None

    def _position_gate(self, context, now):
        reason = self.position_unusable_reason(now) or 'usable'
        if self.position_gate_reasons.get(context) != reason:
            self.position_gate_reasons[context] = reason
            stamp = self.visible.get(self.target, (None, None))[1]
            age = None if stamp is None else now - stamp
            self._shadow('position_gate', now, context=context, reason=reason, age=age)
        return reason

    def party_observation_state(self, now=None):
        age = self.party_observation_age(now)
        if age is None:
            return 'never_observed'
        return 'fresh' if 0 <= age <= 60 else 'stale'

    def party_observation_age(self, now=None):
        if self.party_observed_at is None:
            return None
        return (time.monotonic() if now is None else now) - self.party_observed_at

    # Additive APIs used only by the event-loop adapter. The legacy command()
    # implementation below remains the terminal command path and is unchanged.
    def set_follow(self, enabled):
        if type(enabled) is not bool:
            return False, 'enabled_must_be_boolean'
        if self.follow == enabled:
            return True, None
        if enabled and self.dead is not False:
            return False, 'alive_state_not_confirmed'
        party_state = self.party_observation_state()
        if enabled and party_state == 'never_observed':
            return False, 'follow_target_not_observed'
        if enabled and party_state == 'stale':
            return False, 'party_observation_stale'
        if enabled and not self.target:
            return False, 'follow_target_unavailable'
        self.preparing = self.hold_for = None
        self.follow = enabled
        self.reset_trail()
        return True, None

    def set_party_accept(self, enabled):
        if type(enabled) is not bool:
            return False, 'enabled_must_be_boolean'
        if enabled and self.party_observation_state() == 'stale':
            return False, 'party_observation_stale'
        if enabled and self.party_observation_state() == 'fresh' and self.target is not None:
            return False, 'already_grouped_with_target'
        if self.accept == enabled:
            return True, None
        self.accept = enabled
        # A pending invite is intentionally left for tick() to accept or
        # decline under the existing invite rules on the next controller tick.
        return True, None

    def prepare_party_leave(self, seq, now=None):
        """Validate fresh roster membership and build one client 0x06F request.

        This method does not touch the UDP socket. The owner loop remains the
        only caller that can turn the returned payload into a map frame.
        """
        if type(seq) is not int or not 0 <= seq <= 0xffff:
            return False, 'invalid_map_sequence', None
        party_state = self.party_observation_state(now)
        if party_state == 'never_observed':
            return False, 'party_observation_never_observed', None
        if party_state == 'stale':
            return False, 'party_observation_stale', None
        if self.cid not in self.party:
            return False, 'not_in_party', None
        # LandSandBoat GP_CLI_COMMAND_GROUP_LEAVE uses PartyKind::Party=0.
        return True, None, struct.pack('<BBHB3x', 0x6f, 4, seq, 0)

    def set_autoheal(self, enabled):
        if type(enabled) is not bool:
            return False, 'enabled_must_be_boolean'
        if enabled and self.autoheal:
            return True, None
        if not enabled:
            self.disable_auto()
            return True, None
        if self.dead is not False:
            return False, 'alive_state_not_confirmed'
        party_state = self.party_observation_state()
        if party_state == 'never_observed':
            return False, 'target_not_observed'
        if party_state == 'stale':
            return False, 'party_observation_stale'
        if not self.target:
            return False, 'target_required'
        self.autoheal = self.watch_vitals = True
        self.cure_failures = 0
        self.cure_wait_reason = None
        return True, None

    def set_autorest(self, enabled):
        if type(enabled) is not bool:
            return False, 'enabled_must_be_boolean'
        if self.autorest == enabled:
            return True, None
        if enabled:
            party_state = self.party_observation_state()
            if party_state == 'never_observed':
                return False, 'target_not_observed'
            if party_state == 'stale':
                return False, 'party_observation_stale'
            if not self.target:
                return False, 'target_required'
        if enabled and self.dead is not False:
            return False, 'alive_state_not_confirmed'
        self.autorest = enabled
        if not enabled:
            self.recovering = False
        self.quiet_since = time.monotonic()
        if enabled:
            self.watch_vitals = True
        return True, None

    def set_raise_accept(self, enabled):
        if type(enabled) is not bool:
            return False, 'enabled_must_be_boolean'
        if self.autoraise == enabled:
            return True, None
        self.autoraise = enabled
        return True, None

    def status(self, message):
        if self.state != message:
            say(message)
            self.state = message

    def invalidate_member(self, uid):
        """A new zone, spawn or entity index needs its own observations."""
        self.visible.pop(uid, None)
        self.poses.pop(uid, None)
        self.vitals.pop(uid, None)
        if uid == self.target:
            self.preparing = None
            self.auto_pending = False
            self.reset_trail()

    def membership(self):
        who = next((i for i in self.party if i != self.cid and
                    self.names.get(i) == b'exotaru' and
                    self.party[i] == self.party.get(self.cid)), None)
        if who != self.target:
            self.preparing = self.hold_for = None
            if self.target:
                self.disable_auto()
                # Losing the party target invalidates healing, not our own recovery.
                if not self.recovering:
                    self.autorest = self.announced = False
            self.range_rejected = -100
            self.cure_failures = 0
            self.interrupted_target = None
            self.target = who
            self.reset_trail()
            self.state = ''
            say('PARTY PASS — Exotaru' if who else 'Party changed. Movement paused.')
        if who:
            self.accept = self.invite = False

    def show_vitals(self, uid, now):
        label = self.labels.get(uid, f'Member #{uid}')
        if uid != self.cid and self.party.get(uid) != self.party.get(self.cid):
            say(label, '— outside current zone or unavailable')
        elif uid not in self.vitals:
            say(label, '— waiting for party data')
        else:
            (hp, mp, hpp, mpp), stamp = self.vitals[uid]
            say(f'{label:<16} HP {hp} ({hpp}%)  MP {mp} ({mpp}%)  updated {max(0,now-stamp):.1f}s ago')

    def observe(self, kind, b, now):
        # Offsets exclude the four-byte map message header.
        uid, hp, mp = struct.unpack_from('<III', b)
        if kind == 0xdd:
            label = b[36:52].split(bytes(1))[0]
            if label and all(32 <= ch < 127 for ch in label):
                self.labels[uid] = label.decode('ascii')
            idx, = struct.unpack_from('<H', b, 20)
            hpp, mpp = b[25:27]
        else:
            idx, hpp, mpp = struct.unpack_from('<HBB', b, 16)
        if not uid or (uid != self.cid and uid not in self.party):
            return
        if not idx or hpp > 100 or mpp > 100:
            self.indices.pop(uid, None)
            self.invalidate_member(uid)
            return
        if uid != self.cid and self.indices.get(uid, idx) != idx:
            self.invalidate_member(uid)
        self.indices[uid] = idx
        values = hp, mp, hpp, mpp
        old = self.vitals.get(uid)
        if old and uid == self.cid and hp < old[0][0]:
            self.danger = now
        self.vitals[uid] = values, now
        self._shadow('vitals_update', now, source_kind=kind, own=uid == self.cid,
                     hp=hp, mp=mp, hp_percent=hpp, mp_percent=mpp)
        if uid == self.cid:
            if self.rest == 'resting' and old and (hp > old[0][0] or mp > old[0][1]):
                self.rest_progress_at = now
            self.death_state(hp == 0, now)
        if self.watch_vitals and (old is None or old[0] != values):
            self.show_vitals(uid, now)

    def death_state(self, dead, now):
        if self.dead == dead:
            return
        previous = self.dead
        self.dead = dead
        if dead:
            self._shadow('aborted', now)
            self.follow = False
            self.reset_trail()
            self.preparing = self.hold_for = self.casting = None
            self.cast_packet_pending = False
            self.cast_timed_out = self.cast_wait_missing = False
            self.cast_wait_until = None
            self.interrupted_target = None
            self.cure_failures = 0
            self.recovering = self.announced = False
            if self.target:
                self.invalidate_member(self.target)
            self.auto_pending = False
            self.rest = 'idle'
            self.auto_cycle = self.wake = False
            self.sent = None
            say('KO — movement locked; waiting for Raise.')
        elif previous is True:
            self.raise_offer = None
            self.raise_sent = False
            self.reset_trail()
            self.quiet_since = now
            say('RESURRECTION CONFIRMED — HP restored. Follow remains off.')

    def accept_raise(self, seq):
        if self.dead is not True or not self.raise_offer or self.raise_sent:
            return b''
        idx = self.raise_offer
        self.raise_sent = True
        say('RAISE ACCEPTANCE SENT — waiting for restored HP.')
        return struct.pack('<BBHIHHI3f', 0x1a, 14, seq, self.cid, idx, 0x0d, 0, 0, 0, 0)

    def watch_activity(self, kind, b, now):
        if kind == 10 and len(b) >= 28:
            self.pose = b[27]
        if kind == 0x37 and len(b) >= 45 and struct.unpack_from('<I', b, 32)[0] == self.cid:
            self.pose = b[44]
            if self.pose == 33 and self.rest in ('idle', 'starting', 'unknown') and not self.dead:
                self.rest = 'resting'
                self.rest_at = self.rest_progress_at = now
                say('REST CONFIRMED — recovering MP.')
            elif self.pose != 33 and self.rest in ('resting','standing','unknown'):
                self.rest = 'idle'
                self.auto_cycle = self.wake = False
                self.quiet_since = now
                self.reset_trail()
                say('Rest ended.', 'Recovery pending.' if self.recovering else
                    'Follow enabled.' if self.follow else 'Standing still.')
        if kind == 13 and len(b) >= 8:
            uid, = struct.unpack_from('<I', b)
            if b[6] & 32:
                self.poses.pop(uid, None)
            elif b[6] & 4 and len(b) >= 28:
                self.poses[uid] = b[27]
        if kind == 0x28 and len(b) >= 19:
            bits = int.from_bytes(b[:19], 'little')
            actor = (bits >> 8) & 0xffffffff
            victim = (bits >> 118) & 0xffffffff
            # Only Hawtsforyou's own activity can delay starting or resuming rest.
            if actor == self.cid or victim == self.cid:
                self.danger = now

    def camp(self, seq, now, start, automatic=False):
        if start:
            if (self.dead is not False or self.rest != 'idle' or self.lock or self.preparing
                    or self.follow_suspended_for_cast(now)
                    or self.pose not in (None,0)):
                say('Cannot start resting in current state.')
                return b''
            self.auto_cycle = automatic
            self.watch_vitals = True
            self.rest = 'starting'
            say('Requesting rest. Waiting for server confirmation.')
        else:
            self.rest = 'standing'
            self.wake = False
            say('Requesting stand.')
        self.rest_at = now
        self.reset_trail()
        return struct.pack('<BBHI', 0xe8, 4, seq, 1 if start else 2)

    def alert(self, seq):
        msg = b'OOM <scall1>' if self.sound == 'party' else b'OOM'
        if self.sound == 'local':
            wav = Path('/usr/share/sounds/freedesktop/stereo/message.oga')
            player = shutil.which('pw-play') or shutil.which('paplay')
            try:
                if not (player and wav.is_file()):
                    raise OSError
                subprocess.Popen([player, str(wav)], stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                print(chr(7), end='', flush=True)
        say('Sending party chat —', msg.decode())
        size = (6 + len(msg) + 1 + 3) & ~3
        return struct.pack('<BBHBB', 0xb5, size//2, seq, 4, 0) + msg.ljust(size-6, bytes(1))

    def rest_tick(self, seq, now):
        # None permits normal actions. Empty bytes hold the current position.
        own = self.fresh_vitals(self.cid, now)
        # Weakness can report 100% MP while the cap is below one Cure.
        full = bool(own and own[0] and own[2] == own[3] == 100 and own[1] >= CURE_MP)
        if not self.autorest:
            self.recovering = False
        if self.rest != 'idle':
            if self.rest in ('starting', 'standing') and now - self.rest_at > 6:
                self.rest = 'unknown'
                if not self.recovering:
                    self.auto_cycle = self.autorest = False
                say('Rest state unconfirmed. Check in game and use /stand if needed.')
            if self.rest != 'standing' and self.wake:
                return self.camp(seq, now, False)
            if self.rest != 'resting':
                return b''
            observed = own and self.vitals[self.cid][1] >= self.rest_at
            if observed and full:
                # Recheck after the server confirms standing before releasing follow.
                say('HP and MP full; sufficient MP for Cure.')
                return self.camp(seq, now, False)
            if self.auto_cycle:
                if not self.autorest:
                    return self.camp(seq, now, False)
                if observed and self.needs_cure(now, waking=True):
                    say('Emergency Cure — standing for Exotaru.')
                    return self.camp(seq, now, False)
                if now - self.rest_progress_at > 120 and own:
                    self.status('Waiting for full HP and MP. Recovery remains active.')
            return self.refresh_observations(seq, now) or b''

        if not self.autorest or self.lock:
            return None
        if not self.recovering:
            if not (own and own[0] and own[1] < CURE_MP and self.same_party_target(now)):
                return None
            self.recovering = True
            self.reset_trail()
            stamp = self.vitals.get(self.cid, (None, None))[1]
            self._shadow('mp_threshold', now, mp=own[1], hp=own[0],
                         vitals_age=None if stamp is None else now-stamp)
            if now - self.last_oom >= 60:
                self.last_oom = now
                self.announced = True
                return self.alert(seq)
            return b''

        if self.preparing or self.follow_suspended_for_cast(now):
            return None
        if full:
            self.recovering = self.announced = False
            self.advance_cast_wait(now)
            say('Recovery complete.')
            return None

        # No distance, pose or combat condition on Exotaru may release recovery.
        # The ordinary Cure checks revalidate the emergency before transmission.
        if self.needs_cure(now):
            return None
        if own and self.pose == 0 and now - max(self.danger, self.quiet_since) >= 10:
            return self.camp(seq, now, True, True)
        return self.refresh_observations(seq, now) or b''

    def receive(self, kind, b, now):
        self.watch_activity(kind,b,now)
        if self.event_interaction is not None:
            interaction = self.event_interaction
            if interaction.observe(kind, b):
                if interaction.cancelled:
                    say('FOV event closed without registering; requested page was unavailable.')
                else:
                    say('FOV interaction closed. The protocol has no explicit registration-success reply.')
                self.event_interaction = None
            elif interaction.phase == 'send_cancel':
                say('That page is not available from this Field Manual. Closing the event without registration.')
        if kind == 0xf9 and len(b) >= 7:
            uid, idx, category = struct.unpack_from('<IHB', b)
            if uid == self.cid and idx and category == 1:
                if self.dead is not False:
                    self.death_state(True, now)
                if self.dead is True and not self.raise_sent:
                    self.raise_offer = idx
                    say('RAISE OFFER RECEIVED.')
        if self.casting or (kind == 0x29 and self.interrupted_target is not None):
            self.cast_result(kind, b, now)
        if (kind == 0xdd and len(b) >= 37) or (kind == 0xdf and len(b) >= 36):
            self.observe(kind, b, now)
        if kind == 10 and len(b) >= 20:
            self.pos = struct.unpack_from('<fff', b, 8)
            self.direction = b[7]
            self.position_observed_at = now
        elif kind == 0x5a and len(b) >= 14:
            source, number = struct.unpack_from('<I8xH', b)
            if source == self.cid and self.sent and number == EMOTES[self.sent]:
                say('SERVER CONFIRMED /' + self.sent)
                self.sent = None
        elif kind == 0xdc and len(b) >= 24:
            self.invite = (self.accept and not self.target and b[7] == 0 and
                           b[8:24].split(bytes(1))[0].lower() == b'exotaru')
            self.reply_due = True
            say('Party invitation from Exotaru.' if self.invite else 'Invitation outside current settings.')
        elif kind == 0xc8:
            previous_indices, self.indices = self.indices, {}
            previous = self.party
            self.party = {}
            self.party_observed_at = now
            if len(b) >= 16 and b[0] == 0:
                for off in range(4, len(b)-11, 12):
                    uid, idx, zone = struct.unpack_from('<IH2xH', b, off)
                    if uid:
                        self.party[uid] = zone
                        if idx:
                            self.indices[uid] = idx
            for member in previous.keys() - {self.cid}:
                if (member not in self.party or previous[member] != self.party[member]
                        or previous.get(self.cid) != self.party.get(self.cid)
                        or previous_indices.get(member) != self.indices.get(member)):
                    self.invalidate_member(member)
                if member not in self.party:
                    self.names.pop(member, None)
                    self.labels.pop(member, None)
                    self.despawned.discard(member)
            self.membership()
        elif kind == 0xdd and len(b) >= 37:
            uid, = struct.unpack_from('<I', b)
            self.names[uid] = b[36:52].split(bytes(1))[0].lower()
            self.membership()
        elif kind == 0x5b and len(b) >= 20 and struct.unpack_from('<I', b, 12)[0] == self.cid:
            self.pos = struct.unpack_from('<fff', b)
            self.direction = b[19]
            self.position_observed_at = now
            self.lock = b[18] in (1, 8)
            self.disable_auto()
            self.reset_trail()
            self.visible.clear()
            self.poses.clear()
            if self.target:
                self.invalidate_member(self.target)
            self.follow = False
            self.preparing = self.hold_for = None
            say('Position updated. Follow paused.')
        elif kind == 13 and len(b) >= 8:
            position_started = time.perf_counter() if self._capture is not None else None
            uid, = struct.unpack_from('<I', b)
            if b[6] & 32:
                if uid in self.party:
                    self.despawned.add(uid)
                self.invalidate_member(uid)
            elif b[6] & 1 and len(b) >= 20:
                idx, = struct.unpack_from('<H', b, 4)
                point = struct.unpack_from('<fff', b, 8)
                if not idx or not all(map(math.isfinite, point)):
                    self.invalidate_member(uid)
                    if position_started is not None:
                        self._shadow('position_update', now,
                                     processing_ms=(time.perf_counter()-position_started)*1000,
                                     accepted=False)
                    return
                self.despawned.discard(uid)
                if uid in self.party:
                    if self.indices.get(uid, idx) != idx:
                        self.invalidate_member(uid)
                    self.indices[uid] = idx
                self.visible[uid] = (point, now)
            if position_started is not None:
                self._shadow('position_update', now,
                             processing_ms=(time.perf_counter()-position_started)*1000,
                             accepted=(uid in self.visible and self.visible[uid][1] == now))

    def same_party_target(self, now):
        uid = self.target
        return (uid is not None and self.names.get(uid) == b'exotaru'
                and self.cid in self.party and self.party.get(uid) == self.party[self.cid]
                and self.party_observation_state(now) == 'fresh')

    def target_distance(self, now, context='distance'):
        uid = self.target
        point, stamp = self.visible.get(uid, (None, None))
        if self._position_gate(context, now) != 'usable':
            return None
        return math.dist(self.pos, point)

    def fresh_vitals(self, uid, now):
        values, stamp = self.vitals.get(uid, (None, None))
        if (stamp is None or not 0 <= now - stamp <= VITALS_MAX_AGE or stamp <= self.last_success
                or (uid == self.cid and stamp <= self.mp_rejected)):
            return None
        return values

    def refresh_observations(self, seq, now, *, manual=False):
        # Stationary PCs and unchanged vitals need not generate periodic updates.
        # Request snapshots, never advance observation times on request alone.
        uid = self.target
        if ((not uid and not self.recovering) or self.lock or self.dead is not False or self.casting
                or self.rest in ('starting', 'standing', 'unknown')
                or not (manual or self.autoheal or self.autorest or self.follow or self.rest == 'resting')):
            return None
        need_vitals = manual or self.autoheal or self.autorest or self.rest == 'resting'
        own_vitals_stamp = self.vitals.get(self.cid, (None, None))[1]
        target_vitals_stamp = self.vitals.get(uid, (None, None))[1]
        vitals_refresh_due = need_vitals and (
            not self.fresh_vitals(self.cid, now) or not self.fresh_vitals(uid, now)
            or (own_vitals_stamp is not None
                and now-own_vitals_stamp >= VITALS_REFRESH_AGE)
            or (target_vitals_stamp is not None
                and now-target_vitals_stamp >= VITALS_REFRESH_AGE))
        if not self.same_party_target(now) or not self.indices.get(uid) or vitals_refresh_due:
            if now - self.party_refresh_at >= 5:
                self.party_refresh_at = now
                self._shadow('vitals_request', now, reason='party_or_vitals_refresh_due',
                             own_age=None if own_vitals_stamp is None else now-own_vitals_stamp,
                             target_age=None if target_vitals_stamp is None else now-target_vitals_stamp,
                             roster_age=self.party_observation_age(now))
                return struct.pack('<BBHB3x', 0x76, 4, seq, 0)  # GROUP_LIST_REQ
        position_distance = self.target_distance(now) if (
            self.same_party_target(now) and self.indices.get(uid) and self.pos) else None
        position_stamp = self.visible.get(uid, (None, None))[1]
        position_age = None if position_stamp is None else now-position_stamp
        position_refresh_due = (position_distance is None or
                                (position_age is not None
                                 and position_age >= POSITION_REFRESH_AGE))
        if (self.same_party_target(now) and self.indices.get(uid) and self.pos
                and position_refresh_due
                and now - self.position_refresh_at >= POSITION_REFRESH_INTERVAL):
            self.position_refresh_at = now
            self.reset_trail()
            self._shadow('position_request', now,
                         age=position_age)
            return struct.pack('<BBHH2x', 0x16, 4, seq, self.indices[uid])  # CHARREQ
        return None

    def disable_auto(self):
        if self.auto_pending:
            self.preparing = None
            self.auto_pending = False
        if self.autoheal:
            say('AUTOHEAL OFF')
        self.autoheal = False

    def cure_blocker(self, now, *, waking=False):
        if (self.dead is not False or self.lock or self.quit
                or (self.rest != 'idle' and not waking)):
            return 'Wait until alive, standing and unlocked.'
        if self.follow_suspended_for_cast(now) or now < self.cure_ready:
            return 'Wait for the current cast or recast timer.'
        if not self.same_party_target(now):
            return 'Waiting for Exotaru in a current same-zone party roster.'
        distance = self.target_distance(now, context='healing')
        if distance is None:
            return 'Waiting for a fresh Exotaru position and target index.'
        if distance > 19:
            return 'Waiting to enter casting range.'
        own = self.fresh_vitals(self.cid, now)
        leader = self.fresh_vitals(self.target, now)
        if not own or not leader:
            return 'Waiting for current HP and MP.'
        if not own[0] or not leader[0]:
            return 'Zero HP.'
        if own[1] < CURE_MP:
            return f'Waiting for MP — {own[1]} available, {CURE_MP} needed.'
        return None

    def needs_cure(self, now, *, waking=False):
        if not self.autoheal:
            return False
        leader = self.fresh_vitals(self.target, now)
        if leader and leader[2] >= 75:
            self.cure_failures = 0
            self.cure_wait_reason = None
            return False
        if self.recovering and (not leader or leader[2] > EMERGENCY_HP):
            return False
        reason = self.cure_blocker(now, waking=waking)
        if reason != self.cure_wait_reason:
            self.cure_wait_reason = reason
            if reason:
                if not waking and not self.preparing and not self.casting:
                    self._shadow('decision', now, selected=False, reason='automatic')
                say('AUTOHEAL —', reason)
        return reason is None

    def request_cure(self, seq, now, settled=False, *, automatic=False):
        uid = self.target
        reason = 'Already preparing Cure.' if self.preparing else self.cure_blocker(now)
        if settled:
            self._shadow('prepared', now, gate=reason is None, selected=reason is None)
        else:
            self._shadow('decision', now, selected=reason is None,
                         reason='automatic' if automatic else 'manual')
        if reason:
            if settled:
                self._shadow('cancelled', now)
            say('Cure not sent —', reason)
            return b''
        if not settled:
            self.preparing = uid
            self.reset_trail()
            if self.follow:
                self._shadow('movement_suspended', now)
            self._shadow('preparing', now)
            say('Holding position before Cure.')
            return self.position_packet(seq)
        self.hold_for = uid if self.follow else None
        self.start_spell_cast(uid, 1)
        self.reset_trail()
        say('CURE REQUEST — Exotaru. Waiting for server result and cast-duration hold.')
        # GP_CLI_COMMAND_ACTION: CastMagic, spell 1, no placement offset.
        return struct.pack('<BBHIHHI3f', 0x1a, 14, seq, uid, self.indices[uid], 3, 1, 0, 0, 0)

    def start_spell_cast(self, uid, spell_id):
        """Track the action state before its map packet is transmitted."""
        self.interrupted_target = None
        self.cast_spell_id = spell_id
        self.cast_timed_out = False
        self.cast_packet_pending = True
        self.casting = (uid, None)
        if self.follow and self.hold_for is None:
            self.hold_for = uid

    def mark_cast_packet_sent(self, now):
        """Start a monotonic wait only after the cast request was transmitted."""
        if not self.cast_packet_pending or self.casting is None:
            return False
        uid, _ = self.casting
        self.casting = (uid, now)
        self.cast_packet_pending = False
        timing = self.spell_cast_times.get(self.cast_spell_id)
        if (not isinstance(timing, tuple) or len(timing) != 2
                or not isinstance(timing[0], str)
                or type(timing[1]) not in (int, float)
                or not math.isfinite(timing[1]) or timing[1] < 0):
            self.cast_wait_missing = True
            self.cast_wait_name = (timing[0] if isinstance(timing, tuple)
                                   and timing and isinstance(timing[0], str)
                                   else f'spell {self.cast_spell_id}')
            self.cast_wait_started = now
            self.cast_wait_duration = None
            self.cast_wait_effective_duration = None
            self.cast_wait_until = None
            self.cast_wait_expired = False
            say('CAST INITIATED —', self.cast_wait_name,
                '• timing data unavailable. Follow remains suspended.')
            return False

        name, duration = timing
        deadline = now + float(duration)
        if (not self.cast_wait_expired and self.cast_wait_until is not None
                and self.cast_wait_until > deadline):
            deadline = self.cast_wait_until
        self.cast_wait_name = name
        self.cast_wait_started = now
        self.cast_wait_duration = float(duration)
        self.cast_wait_effective_duration = deadline - now
        self.cast_wait_until = deadline
        self.cast_wait_expired = False
        say('CAST INITIATED —', name,
            f'• configured casting duration {float(duration):.3f} seconds; '
            f'follow hold {self.cast_wait_effective_duration:.3f} seconds.')
        return True

    def advance_cast_wait(self, now):
        if (self.cast_wait_until is not None and not self.cast_wait_expired
                and now >= self.cast_wait_until):
            self.cast_wait_expired = True
            self._shadow('hold_expired', now)
            say('CAST WAIT EXPIRED —', self.cast_wait_name,
                f'• monotonic hold {self.cast_wait_effective_duration:.3f} seconds elapsed.')
        if (self.cast_wait_expired and not self.cast_wait_missing
                and self.casting is None and self.hold_for is not None and self.follow
                and not self.recovering):
            held = self.hold_for
            self.hold_for = None
            self.reset_trail()
            self._shadow('follow_released', now)
            say('FOLLOW RESUMED —', self.labels.get(held, 'party target'),
                '• cast hold released. Movement depends on fresh position and distance.')

    def follow_suspended_for_cast(self, now):
        return bool(self.cast_packet_pending or self.casting is not None
                    or self.cast_wait_missing
                    or (self.cast_wait_until is not None and now < self.cast_wait_until))

    def finish_cast(self, now=None):
        self.casting = None
        self.cast_timed_out = False
        self.cast_packet_pending = False
        if now is not None:
            self._shadow('casting_complete', now)
            self.advance_cast_wait(now)

    def cast_failure(self, uid, msg, now):
        # MagicInterrupt, message 16 and a more specific failure may all
        # describe the same action. Count it once, retain the stronger gate.
        if self.casting:
            self.finish_cast(now)
            self.cure_ready = now + CURE_RECAST
            self.cure_failures += 1
            self.interrupted_target = uid if msg == 16 else None
        if msg in (5, 71, 78, 217, 219, 313):
            self.range_rejected = now
            self.reset_trail()
            say('Cure rejected — waiting for a newer target position.', msg)
        elif msg == 34:
            self.mp_rejected = now
            say('Cure rejected — waiting for updated MP.')
        elif msg in (16, 17, 18, 94):
            say('Cure interrupted or temporarily unavailable.', msg)
        else:
            say('Cure rejected. Check spell and target.', msg)
            self.disable_auto()
            return
        if self.autoheal and self.cure_failures > MAX_CURE_RETRIES:
            say('Cure retry limit reached. Check /vitals before enabling autoheal.')
            self.disable_auto()

    def cast_result(self, kind, b, now):
        if self.casting:
            uid, started = self.casting
            if started is None or now < started:
                return
        elif self.interrupted_target is not None and now < self.cure_ready:
            uid = self.interrupted_target
        else:
            return
        if kind == 0x29 and len(b) >= 22:
            actor, target, param = struct.unpack_from('<III', b)
            msg = struct.unpack_from('<H', b, 20)[0] & 0x7fff
            # LSB sends some errors to the caster, others to the spell
            # target. Generic errors have Data=0, spell-specific ones its ID.
            if actor != self.cid or target not in (self.cid, uid) or param not in (0, self.cast_spell_id):
                return
            if msg in (5, 71, 78, 217, 219, 313) and target != uid:
                return
            if not self.casting and msg in (16, 17, 18, 94):
                return
            if msg in (5, 16, 17, 18, 34, 40, 47, 48, 49, 71, 78, 94, 155, 217, 219, 313):
                self._shadow('server', now, kind=kind, body=b, uid=uid)
                self.cast_failure(uid, msg, now)
            return
        if not self.casting or kind != 0x28 or len(b) < 26:
            return
        # GP_SERV_COMMAND_BATTLE2, first target and result of a single-target Cure.
        bits = int.from_bytes(b[:26], 'little')
        def field(start, width):
            return (bits >> start) & ((1 << width)-1)
        if field(8,32) != self.cid or not field(40,6) or not field(150,4):
            return
        category, action, target = field(50,4), field(54,32), field(118,32)
        # LSB ActionInterrupts::MagicInterrupt uses "spwh", not MagicFinish.
        if (category == 8 and action == 0x68777073 and target == self.cid
                and field(181,17) == self.cast_spell_id):
            self._shadow('server', now, kind=kind, body=b, uid=uid)
            self.cast_failure(uid, 16, now)
            return
        if category != 4 or action != self.cast_spell_id or target != uid:
            return
        self._shadow('server', now, kind=kind, body=b, uid=uid)
        msg = field(198,10)
        if msg == 7:
            self.cure_failures = 0
            self.last_success = now
            say('CURE CONFIRMED — Exotaru recovered', field(181,17), 'HP.')
        else:
            self.disable_auto()
            say('Cure result message', msg, '— healing unconfirmed. Check /vitals.')
        self.finish_cast(now)
        self.cure_ready = now + CURE_RECAST

    def command(self, line, seq, now):
        cmd = line.strip().lower().lstrip('/')
        self.last_command_recognized = True
        if self.event_interaction is not None:
            if cmd == 'fov status':
                interaction = self.event_interaction
                repeat_status = 'repeat' if interaction.repeat_regime else 'non-repeat'
                say(f'FOV page {interaction.page_number} ({repeat_status}) —', interaction.phase)
            else:
                say('FOV interaction is in progress; wait for the server response.')
            return b''
        if cmd == 'fov status':
            say('No Fields of Valor interaction is pending.')
            return b''
        if cmd == 'fov' or cmd.startswith('fov '):
            parts = cmd.split()
            if len(parts) != 4:
                say('Use /fov PAGE NPC_INDEX repeat|nonrepeat; choose repeat explicitly for a repeating regime.')
                return b''
            try:
                page, target_index = int(parts[1], 10), int(parts[2], 0)
            except ValueError:
                say('Use /fov PAGE NPC_INDEX repeat|nonrepeat with decimal page and decimal or 0x-prefixed index.')
                return b''
            repeat_choice = parts[3]
            if repeat_choice not in ('repeat', 'nonrepeat'):
                say('FoV repeat choice must be repeat or nonrepeat.')
                return b''
            if page not in FOV_PAGE_OPTIONS or not 1 <= target_index <= 1023:
                say('Fields of Valor page must be 1–5 and NPC index must be 1–1023.')
                return b''
            if self.dead is not False or self.lock or self.casting or self.rest != 'idle':
                say('Stand, alive and unlocked before starting a Field Manual interaction.')
                return b''
            self.event_interaction = EventInteraction(
                target_index=target_index, option=FOV_PAGE_OPTIONS[page],
                repeat_regime=repeat_choice == 'repeat', page_number=page)
            repeat_status = 'repeat' if repeat_choice == 'repeat' else 'non-repeat'
            say(f'FOV page {page} ({repeat_status}) requested from Field Manual index {target_index}; waiting for its event.')
            return talk_packet(seq, target_index)
        if cmd == 'raiseaccept':
            if self.dead is True and self.raise_offer:
                self.raise_sent = False
                return self.accept_raise(seq)
            say('No pending Raise offer.')
            return b''
        if self.dead is not False and (cmd in EMOTES or cmd in ('follow','heal','heal on','rest','stand','heal off') or cmd.startswith('cure ')):
            say('Movement and actions locked until living HP is confirmed.')
            return b''
        if cmd in ('sound party','sound local','sound off'):
            self.sound = cmd.split()[1]
            say('OOM sound mode', self.sound)
            return b''
        if cmd in ('autorest on','autorest off','autorest'):
            if cmd == 'autorest on' and not self.target:
                say('Join Exotaru’s party first.')
                return b''
            if cmd != 'autorest':
                self.autorest = cmd == 'autorest on'
                if not self.autorest:
                    self.recovering = False
                self.quiet_since = now
                if self.autorest:
                    self.watch_vitals = True
            say('AUTOREST ON — below 8 MP, party OOM enabled.' if self.autorest else 'AUTOREST OFF')
            return b''
        if cmd in ('heal','heal on','rest'):
            return self.camp(seq, now, True)
        if cmd in ('stand','heal off'):
            self.quiet_since = now
            self.recovering = False
            if self.rest != 'idle':
                return self.camp(seq, now, False)
            say('Already standing.')
            return b''
        if cmd in ('stop','quit','logout'):
            self.autorest = False
            self.wake = self.rest != 'idle'
        if self.rest != 'idle' and (cmd.startswith('cure ') or cmd in EMOTES):
            say('Resting. Use /stand first.')
            return b''
        if cmd in ('autoheal on', 'autoheal off', 'autoheal'):
            if cmd == 'autoheal off':
                self.disable_auto()
            elif cmd == 'autoheal on' and self.target:
                self.autoheal = self.watch_vitals = True
                self.cure_failures = 0
                self.cure_wait_reason = None
                say('AUTOHEAL ON — Exotaru below 75% HP. /autoheal off to disable.')
            elif cmd == 'autoheal on':
                say('Join Exotaru’s party first, then /autoheal on.')
            else:
                say('Autoheal', 'on' if self.autoheal else 'off')
            return b''
        if cmd in ('stop', 'logout', 'quit'):
            self.disable_auto()
        if cmd.split() == ['cure', 'exotaru']:
            refresh = self.refresh_observations(seq, now, manual=True)
            if refresh:
                say('Refreshing party or position data. Cure not sent. Repeat /cure Exotaru after the update.')
                return refresh
            return self.request_cure(seq, now)
        if cmd in EMOTES:
            if now - self.last_emote < 2:
                say('Wait two seconds between emotes.')
            else:
                self.last_emote, self.sent = now, cmd
                say('Sending /' + cmd)
                return struct.pack('<BBHIHBBHH', 0x5d, 8, seq, 0, 0, EMOTES[cmd], 0, 0, 0)
        elif cmd in ('party', 'follow'):
            self.accept = not self.target
            self.preparing = self.hold_for = None
            self.follow = cmd == 'follow'
            self.reset_trail()
            self.state = ''
            say('Only Exotaru party invites enabled.' if self.accept else 'Already grouped with Exotaru.')
            say('Follow armed.' if self.follow else 'Standing still.')
        elif cmd in ('vitals', 'vitals on', 'vitals off'):
            self.watch_vitals = cmd != 'vitals off'
            if self.watch_vitals:
                say('=== PARTY VITALS — watching HP and MP changes. /vitals off to stop ===')
                for uid in dict.fromkeys([self.cid, *self.party]):
                    self.show_vitals(uid, now)
            else:
                say('Vitals display off.')
        elif cmd == 'track':
            self.trace = not self.trace
            self.report_at = 0
            say('Position diagnostics', 'on' if self.trace else 'off')
        elif cmd == 'stop':
            self.preparing = self.hold_for = None
            self.follow = self.accept = self.invite = False
            self.reset_trail()
            say('Stopped. Auto-accept off.')
        elif cmd in ('logout', 'quit'):
            self.preparing = self.hold_for = None
            if self.rest != 'idle' and not self.logout_after_rest:
                self.logout_after_rest = True
                self.wake = True
                say('Standing before logout. Repeat /logout to proceed if standing is unconfirmed.')
            else:
                self.quit = True
        else:
            self.last_command_recognized = False
            fingerprint = hmac.new(
                self._command_fingerprint_key,
                line.encode('utf-8', 'replace')[:4096], hashlib.sha256).hexdigest()[:12]
            say(f'Unknown command rejected (session fingerprint {fingerprint}; input text suppressed). Use /help.')
            say('/raiseaccept retries a pending Raise. Automatic acceptance is enabled.')
            say('/sound party uses <scall1>. /sound local uses desktop audio or terminal bell. /sound off sends plain OOM.')
            say('/heal rests. /stand gets up. /autorest on announces OOM below 8 MP and rests when safe. /autorest off disables it.')
            say(f'During recovery, /autoheal on allows emergency Cure at {EMERGENCY_HP}% HP or less.')
            say('/cure Exotaru casts once. /autoheal on or /autoheal off controls healing below 75%.')
            say('/fov PAGE NPC_INDEX repeat|nonrepeat registers a Fields of Valor page through a nearby Field Manual; /fov status shows progress.')
            say('Examples: /fov 3 0x123 nonrepeat or /fov 3 0x123 repeat.')
            say('Emotes:', ', '.join(EMOTES))
            say('/party accepts Exotaru’s next invite. /follow also enables movement. /stop disables both. /vitals shows and watches HP and MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.')
        return b''

    def tick(self, seq, now, line=None):
        dt = max(0, min(now-self.last, 0.40))
        self.last = now

        def record_command():
            if line is not None:
                self._shadow('command', now, recognized=self.last_command_recognized)

        self._shadow('check', now)
        self.advance_cast_wait(now)
        if (self.casting and self.casting[1] is not None
                and now-self.casting[1] >= 7 and not self.cast_timed_out):
            self.cast_timed_out = True
            self._shadow('timeout', now)
            self.disable_auto()
            say('Cure unconfirmed. Check /vitals and the game log. No retry sent; '
                'follow stays suspended until the action result is observed.')
        if self.sent and now-self.last_emote > 6:
            say('No server confirmation for /' + self.sent)
            self.sent = None
        if line is not None:
            payload = self.command(line, seq, now)
            if payload or self.quit:
                record_command()
                return payload
        if self.event_interaction is not None:
            payload = self.event_interaction.next_packet(seq)
            record_command()
            return payload or b''
        if self.logout_after_rest and self.rest == 'idle':
            self.quit = True
            record_command()
            return b''
        if self.dead is not False:
            if self.dead and self.autoraise:
                record_command()
                return self.accept_raise(seq)
            record_command()
            return b''
        if self.auto_pending:
            self.auto_pending = False
            if not self.needs_cure(now):
                self.preparing = None
                self._shadow('cancelled', now)
                say('Auto Cure cancelled before casting — conditions changed.')
        if self.preparing is not None:
            uid, self.preparing = self.preparing, None
            if uid == self.target:
                action = self.request_cure(seq, now, settled=True)
                if action:
                    record_command()
                    return action
        if self.reply_due:
            self.reply_due = False
            if not (self.invite and self.accept and not self.target):
                self.invite = False
                say('Sending invitation decline.')
                record_command()
                return struct.pack('<BBHB3x', 0x74, 4, seq, 0)
            self.invite = self.accept = False
            say('Sending party acceptance. Waiting for roster.')
            record_command()
            return struct.pack('<BBHB3x', 0x74, 4, seq, 1)
        recovery = self.rest_tick(seq, now)
        record_command()
        if recovery is not None:
            return recovery
        if not self.pos or self.lock or not all(map(math.isfinite, self.pos)):
            return b''
        if line is None and self.needs_cure(now):
            action = self.request_cure(seq, now, automatic=True)
            if action:
                self.auto_pending = True
                say('AUTO CURE — Exotaru at', str(self.vitals[self.target][0][2])+'%')
                return action
        # A refresh uses this tick's map payload. Request it before step()
        # so we never advance the local position without sending the move.
        if line is None and (self.autoheal or self.autorest):
            refresh = self.refresh_observations(seq, now)
            if refresh:
                return refresh
        if self.follow:
            if self.follow_suspended_for_cast(now):
                if self.hold_for is not None:
                    self.status('Holding follow until cast timing and action state both clear.')
            else:
                self.step(now, dt)
        if line is None and self.follow and not (self.autoheal or self.autorest):
            refresh = self.refresh_observations(seq, now)
            if refresh:
                return refresh
        if not (self.follow or self.accept or self.target):
            return b''
        return self.position_packet(seq)

    def position_packet(self, seq):
        return struct.pack('<BBHfffHHBBHII', 0x15, 16, seq, *self.pos, 0,
                           self.walk, self.direction, 0, 0, int(time.time()), 0)

    def reset_trail(self):
        self.trail.clear()
        self.pending_point = None
        self.sample = None
        self.interval = 0.0
        self.speed = 5.0

    def step(self, now, dt):
        if self.recovering:
            return self.status('Holding follow until recovery completes.')
        if not self.target:
            return self.status('Waiting for party confirmation.')
        point, stamp = self.visible.get(self.target, (None, -100))
        if not self.same_party_target(now):
            self.reset_trail()
            return self.status('Paused — waiting for current same-zone party data.')
        gap = self.target_distance(now, context='follow')
        if gap is None:
            self.reset_trail()
            return self.status('Paused — waiting for a fresh leader position.')
        height = abs(self.pos[1]-point[1])
        if self.trace and now >= self.report_at:
            say(f'TRACK gap={gap:.1f} height={height:.1f} age={now-stamp:.2f}s '
                f'last_interval={self.interval:.2f}s pace={self.speed:.1f} trail={len(self.trail)}')
            self.report_at = now + 1
        if gap > 35:
            self.reset_trail()
            return self.status('Paused — beyond 35 units. Return within range.')

        # Check the time between observations, not the number of console ticks.
        if not self.sample or stamp > self.sample[1]:
            if self.sample:
                previous, before = self.sample
                elapsed = stamp-before
                jump = math.dist(previous, point)
                self.interval = elapsed
                if jump > min(18, max(4, 7*elapsed + 1)):
                    self.pending_point = point
                    self.trail.clear()
                    self.sample = point, stamp
                    return self.status('Paused — unusual jump. Waiting for another update.')
                if self.pending_point is not None:
                    self.pending_point = None
                    self.trail.clear()
                elif elapsed <= 2 and jump > 0.15:
                    observed = min(6.0, max(5.0, jump/elapsed))
                    self.speed = 0.65*self.speed + 0.35*observed
            self.sample = point, stamp
            anchor = self.trail[-1] if self.trail else self.pos
            # Allow a continuous incline, but don't cross a sharp vertical drop.
            horizontal = math.hypot(point[0]-anchor[0], point[2]-anchor[2])
            if abs(point[1]-anchor[1]) > min(6, 1.5 + 0.55*horizontal):
                self.reset_trail()
                return self.status('Paused — steep height change. Return to the same level.')
            if not self.trail or math.dist(anchor,point) > 0.15:
                self.trail.append(point)
        if self.pending_point is not None:
            return
        if len(self.trail) > 160:
            self.follow = False
            self.reset_trail()
            return self.status('Trail too long. Regroup and type /follow.')
        # Follow the recorded path around turns. Keep the final 2.2 units free.
        path = 0.0
        anchor = self.pos
        for dest in self.trail:
            path += math.dist(anchor,dest)
            anchor = dest
        budget = min(self.speed*dt, path-2.2)
        moved = 0.0
        while budget > 0.01 and self.trail:
            dest = self.trail[0]
            dist = math.dist(self.pos, dest)
            if dist < 0.01:
                self.trail.popleft()
                continue
            amount = min(budget, dist)
            delta = [a-b for a,b in zip(dest, self.pos)]
            self.direction = round(-math.atan2(delta[2],delta[0])*128/math.pi) % 256
            self.pos = tuple(x+d*amount/dist for x,d in zip(self.pos,delta))
            moved += amount
            budget -= amount
            if amount >= dist:
                self.trail.popleft()
        if moved:
            self.quiet_since = now
            self.walk = (self.walk+round(moved*10)) % 8192
            self._shadow('step', now)
            self.status('Sending follow movement.')
        else:
            self.status('Holding position.')


@dataclass
class PendingPartyLeave:
    """Claimed leave request waiting for send and a fresh server roster."""

    record: object
    payload: bytes
    packet_id: int = 0x06F
    packet_sent: bool = False
    confirmation_deadline: float | None = None


PARTY_LEAVE_CONFIRM_TIMEOUT = 8.0


def send_map_frame(send, request, broker, journal, pending_action=None):
    """Send the existing framed map request and account for a leave payload."""
    action_for_send = (pending_action if pending_action is not None
                       and not pending_action.packet_sent else None)
    try:
        sent_bytes = send(request)
    except OSError:
        if action_for_send is not None:
            fail_party_leave_transmission(
                broker, journal, action_for_send, 'map_socket_send_failed')
        raise
    if action_for_send is not None:
        if sent_bytes != len(request):
            fail_party_leave_transmission(
                broker, journal, action_for_send, 'map_socket_short_send')
            raise Failure('Party-leave datagram was not fully sent.')
        mark_party_leave_packet_sent(
            broker, journal, action_for_send, time.monotonic())
    return sent_bytes


def process_control_request(broker, adapter, journal, *, ready, leaving,
                            controls_quit, terminal_line, seq=None, now=None,
                            outgoing_payload_busy=False, pending_action=None):
    """Process one request on the owner loop; action requests stay claimed."""
    def lifecycle_reason(request):
        if not ready:
            return 'companion_not_ready'
        if leaving or controls_quit:
            return 'companion_shutting_down'
        if terminal_line is not None and request.operation in WRITE_OPERATIONS:
            return 'terminal_command_priority'
        if request.operation == 'party_leave' and pending_action is not None:
            return 'party_leave_already_pending'
        if request.operation == 'party_leave' and outgoing_payload_busy:
            return 'outgoing_payload_busy'
        return None

    record = broker.claim_next(lifecycle_reason)
    if record is None:
        return False
    request = record.request
    if record.state != 'claimed':
        return True
    try:
        append_event(journal, broker.audit_health, 'request_claimed',
                     request.request_id, request.operation, {'ingress_id': record.ingress_id})
        if request.operation == 'party_leave':
            outcome = adapter.execute(
                request, on_commit=lambda captured: broker.capture_commit(record, captured),
                seq=seq, now=now)
        else:
            outcome = adapter.execute(
                request, on_commit=lambda captured: broker.capture_commit(record, captured))
        if isinstance(outcome, OutboundAction):
            append_event(journal, broker.audit_health, 'controller_action_accepted',
                         request.request_id, request.operation,
                         {'packet_id': outcome.packet_id})
            append_event(journal, broker.audit_health, 'packet_generated',
                         request.request_id, request.operation,
                         {'packet_id': outcome.packet_id, 'packet_bytes': len(outcome.payload)})
            return PendingPartyLeave(record=record, payload=outcome.payload,
                                     packet_id=outcome.packet_id)
        broker.complete(record, record.committed_outcome or outcome)
    except BaseException as exc:
        if record.state == 'claimed':
            captured_outcome = record.committed_outcome
            if captured_outcome is not None:
                # A successful setter return is the commit point. Finalize from
                # its captured result even if later adapter reporting failed.
                broker.complete(record, captured_outcome)
            else:
                captured_outcome = {'outcome': 'confirmation_unknown',
                                    'reason': 'owner_loop_execution_interrupted',
                                    'result': None,
                                    'server_confirmation': 'unknown'}
                broker.mark_indeterminate(record, captured_outcome)
        if isinstance(exc, Exception):
            return True
        raise
    return True


def _finish_party_leave(broker, journal, pending, outcome, event_type, details):
    if pending.record.state != 'claimed':
        return False
    if outcome.get('outcome') == 'confirmation_unknown':
        broker.mark_indeterminate(pending.record, outcome)
    else:
        broker.complete(pending.record, outcome)
    if event_type != 'execution_indeterminate':
        append_event(journal, broker.audit_health, event_type,
                     pending.record.request.request_id, 'party_leave', details)
    return True


def mark_party_leave_packet_sent(broker, journal, pending, now):
    if pending.record.state != 'claimed' or pending.packet_sent:
        return False
    pending.packet_sent = True
    pending.confirmation_deadline = now + PARTY_LEAVE_CONFIRM_TIMEOUT
    append_event(journal, broker.audit_health, 'packet_sent',
                 pending.record.request.request_id, 'party_leave',
                 {'packet_id': pending.packet_id})
    return True


def fail_party_leave_transmission(broker, journal, pending, reason):
    outcome = {'outcome': 'transmission_failed', 'reason': reason,
               'result': {'packet_sent': False}, 'server_confirmation': 'unknown'}
    return _finish_party_leave(broker, journal, pending, outcome,
                               'packet_send_failed', {'reason': reason})


def observe_party_leave_roster(broker, journal, pending, controls, body):
    """Complete only from a structurally plausible post-send 0x0C8 table."""
    if (pending is None or not pending.packet_sent or pending.record.state != 'claimed'
            or len(body) < 16 or body[0] != 0):
        return False
    if controls.cid in controls.party:
        # The server protocol has no request-correlated rejection for 0x06F.
        # A still-present roster is not proof that this specific request failed;
        # keep waiting for a leave observation and otherwise become unknown.
        return False
    outcome = {'outcome': 'server_confirmed', 'reason': None,
               'result': {'party_left': True, 'packet_sent': True},
               'server_confirmation': 'confirmed'}
    return _finish_party_leave(broker, journal, pending, outcome,
                               'server_confirmed', {'party_left': True})


def expire_party_leave_confirmation(broker, journal, pending, now):
    if (pending is None or not pending.packet_sent or pending.record.state != 'claimed'
            or pending.confirmation_deadline is None or now < pending.confirmation_deadline):
        return False
    outcome = {'outcome': 'confirmation_unknown', 'reason': 'party_departure_unconfirmed',
               'result': {'packet_sent': True}, 'server_confirmation': 'unknown'}
    return _finish_party_leave(broker, journal, pending, outcome,
                               'execution_indeterminate',
                               {'reason': 'party_departure_unconfirmed'})


def abandon_party_leave(broker, journal, pending):
    if pending is None or pending.record.state != 'claimed':
        return False
    if not pending.packet_sent:
        return fail_party_leave_transmission(
            broker, journal, pending, 'owner_loop_stopped_before_packet_send')
    outcome = {'outcome': 'confirmation_unknown', 'reason': 'owner_loop_stopped_after_send',
               'result': {'packet_sent': True}, 'server_confirmation': 'unknown'}
    return _finish_party_leave(broker, journal, pending, outcome,
                               'execution_indeterminate',
                               {'reason': 'owner_loop_stopped_after_send'})


def visit(port, cid, name, codec, codes, seconds, party_ready=False,
          spell_cast_times=None, shadow=None):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.connect((HOST, port))
        udp.settimeout(6)
        seq, ack = 1, 0
        request = zone_login(cid, name)
        controls = Controls(cid, party_ready, spell_cast_times, shadow)
        payload = b''
        controls.labels[cid] = name
        # The socket worker is the sole producer. This visit loop is the sole
        # consumer and the only thread permitted to access Controls via adapter.
        event_journal = EventJournal(capacity=512)
        audit_health = AuditHealth()
        heartbeat = EventLoopHeartbeat()
        control_broker = RequestBroker(event_journal, audit_health, queue_capacity=32,
                                       dedup_capacity=4096)
        control_broker.bind_consumer_thread()
        control_adapter = FFXIAdapter(controls, event_journal, audit_health=audit_health,
                                      heartbeat=heartbeat)
        control_server = UnixControlServer(default_socket_path(), control_broker,
                                           heartbeat=heartbeat).start()
        logged = ready = leaving = False
        pending_action = None
        deadline = time.monotonic() + 12
        print('Waiting for a verified map login…', flush=True)
        try:
            while True:
                try:
                    sent = send_map_frame(udp.send, request, control_broker,
                                          event_journal, pending_action)
                    sent_at = time.monotonic()
                    controls.mark_cast_packet_sent(sent_at)
                    if shadow is not None:
                        controls._shadow('frame', sent_at, packet=payload[0] if payload else None,
                                         full=sent == len(request))
                        controls._shadow('map_send', sent_at,
                                         payload_kind=payload[0] if payload else None,
                                         full=sent == len(request))
                except OSError:
                    if shadow is not None:
                        controls._shadow('frame', time.monotonic(), packet=None, full=False)
                    if pending_action is not None and pending_action.record.state != 'claimed':
                        pending_action = None
                    raise
                try:
                    packet = udp.recv(8192)
                except TimeoutError:
                    raise Failure('No map reply. Check the published UDP port. Session may need to time out.')
                received_at = time.monotonic()
                if shadow is not None:
                    controls._shadow('map_reply', received_at,
                                     wait_ms=max(0, received_at-sent_at)*1000)
                require(len(packet) >= 49, 'Short map response.')
                server, seen = struct.unpack_from('<HH', packet)
                require(seen == seq and server == ((ack+1) & 65535), 'Map sequences out of sync.')
                raw = unpack_map(codec.transform(packet[28:], True), codes)
                ack = server
                seq = (seq + 1) & 65535
                payload = b''
                for kind, body in messages(raw):
                    event_now = time.monotonic()
                    if not leaving:
                        controls.receive(kind, body, event_now)
                    if kind == 0xc8 and pending_action is not None:
                        if observe_party_leave_roster(control_broker, event_journal,
                                                      pending_action, controls, body):
                            pending_action = None
                    if kind == 10 and not logged:
                        require(body[:4] == struct.pack('<I', cid), 'Wrong map character.')
                        print('MAP LOGIN PASS —', name, flush=True)
                        logged = True
                        payload = struct.pack('<BBH8x', 12, 6, seq)
                    elif kind == 8 and logged and not ready and not leaving:
                        ready = True
                        deadline = time.monotonic() + seconds if seconds else math.inf
                        say('ZONE PASS —', name, f'• {seconds}s limit' if seconds else '• no session timer')
                        if controls.accept:
                            say('PARTY READY — Exotaru only. Standing still.')
                        say('Automatic Raise acceptance enabled. KO locks movement.')
                        say('Autoheal and autorest off. /heal rests. After PARTY PASS use /autorest on for OOM party chat and recovery. /vitals watches HP and MP. /help lists commands. /logout ends the session.')
                    elif kind == 11:
                        require(body and body[0] == 1, 'Map requested another transition. Stopping.')
                        udp.send(frame(seq, ack, struct.pack('<BBHHH', 13, 4, seq, 1, 0), codec))
                        print('LOGOUT reply received and acknowledged.')
                        require(ready, 'Zone entry unconfirmed.')
                        return
                if pending_action is not None and expire_party_leave_confirmation(
                        control_broker, event_journal, pending_action, time.monotonic()):
                    pending_action = None
                line = None
                if ready and not leaving and not payload and time.monotonic() < deadline:
                    # Deterministic tick order: receive() for every server event;
                    # poll one terminal line; atomically claim/process at most one
                    # external request; then tick() handles terminal input before
                    # the existing autonomous controller policies.
                    if sys.stdin.isatty() and select.select([sys.stdin], [], [], 0)[0]:
                        line = sys.stdin.readline() or '/logout'
                    payload = controls.tick(seq, time.monotonic(), line)
                    if controls.quit:
                        deadline = 0
                if time.monotonic() >= deadline:
                    controls.disable_auto()
                    if leaving or not logged:
                        raise Failure('No confirmed departure. Allow server timeout before reconnecting.')
                    leaving = True
                    deadline = time.monotonic() + 45
                    print('Requesting normal logout…', flush=True)
                    payload = struct.pack('<BBHHH', 0xe7, 4, seq, 1, 1)
                # One request is drained every map-loop iteration, including
                # iterations carrying output or performing normal logout.
                control_result = process_control_request(
                    control_broker, control_adapter, event_journal,
                    ready=ready, leaving=leaving, controls_quit=controls.quit,
                    terminal_line=line, seq=seq, now=time.monotonic(),
                    outgoing_payload_busy=bool(payload), pending_action=pending_action)
                if isinstance(control_result, PendingPartyLeave):
                    pending_action = control_result
                    payload = control_result.payload
                heartbeat.beat()
                request = frame(seq, ack, payload, codec)
                pace_map_frame(payload)
        finally:
            if pending_action is not None:
                try:
                    abandon_party_leave(control_broker, event_journal, pending_action)
                except BaseException:
                    # Keep owner-loop cleanup bounded if the journal has failed.
                    pass
            control_server.stop()


def handoff(data, view, cid, name, token, seed, trial):
    table, codes, spell_cast_times, seconds, party_ready, *diagnostics = trial
    codec = MapCodec(table, token, seed)
    data.sendall(struct.pack('<B16xI7x', 0xa2, 0xad5de058))
    reply = response(view, 11)
    require(len(reply) == 44, 'Unexpected handoff length.')
    char, _, label, _, addr, port, _, _ = struct.unpack('<II16sI4sIII', reply)
    require(char == cid and label.split(bytes(1))[0] == name.encode(), 'Mismatched handoff.')
    require(1024 <= port <= 65535, 'Invalid map port.')
    print('HANDOFF PASS — local UDP port', port, flush=True)
    # Never send session traffic to an address supplied over the network.
    time.sleep(0.5)
    visit(port, cid, name, codec, codes, seconds, party_ready, spell_cast_times, *diagnostics)


def select_character(view, data, token, records, target):
    matches = [(cid, name) for cid, name in records if name.casefold() == target.casefold()]
    require(len(matches) == 1, 'Expected exactly one matching character on this account.')
    cid, name = matches[0]
    # view_session::read_func 0x07 checks ID, name and ownership before
    # requesting the next step on the data channel.
    payload = struct.pack('<I4x16s', cid, name.encode('ascii'))
    view.sendall(HEADER.pack(HEADER.size + len(payload), b'IXFF', 7, token) + payload)
    require(exact(data, 5) == bytes([2, 0, 0, 0, 0]), 'Unexpected selection response.')
    print('SELECT PASS —', name)
    return cid, name


def lobby(identity, account, token, version, target=None, trial=None):
    with connect(identity, DATA) as data:
        data.sendall(struct.pack('<B11x16s', 0xfe, token))
        with connect(identity, VIEW) as view:
            view.sendall(HEADER.pack(128, b'IXFF', 0x26, token) +
                         bytes(88) + version.encode('ascii').ljust(12, b'\0'))
            info = response(view, 5)
            require(len(info) == 12, 'Invalid version response.')
            view.sendall(HEADER.pack(32, b'IXFF', 0x1f, token) + bytes(4))
            require(exact(data, 5)[0] == 1, 'Expected lobby account request.')
            data.sendall(struct.pack('<BI4s3x16s', 0xa1, account, socket.inet_aton(HOST), token))
            listing = exact(data, 328)
            records = roster(response(view, 0x20), listing)
            names = [name for _, name in records]
            print('LOBBY PASS —', ', '.join(names) if names else 'no characters')
            if target is not None:
                cid, name = select_character(view, data, token, records, target)
                if trial:
                    handoff(data, view, cid, name, token, struct.unpack_from('<I', info)[0], trial)
            return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cert', type=Path)
    parser.add_argument('--client-version', default='30261204_0', help='FFXI build, defaults to the paired server revision')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--auth-only', action='store_true')
    mode.add_argument('--select', metavar='NAME', help='Check character selection then disconnect')
    mode.add_argument('--enter', metavar='NAME', help='Attempt a live zone visit and request logout')
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--seconds', type=int, default=0)
    parser.add_argument('--party', action='store_true', help="Start ready for Exotaru's next party invitation")
    parser.add_argument('--shadow-capture', type=Path, metavar='NEW_JSONL',
                        help='Record optional read-only Hawtsforyou Cure diagnostics')
    parser.add_argument('--shadow-profile', type=Path, metavar='PROFILE_JSON',
                        help='Optional saved Hawtsforyou WHM progression for offline replay')
    args = parser.parse_args()
    if args.shadow_profile and not args.shadow_capture:
        parser.error('--shadow-profile requires --shadow-capture')
    capture = None
    if args.shadow_capture:
        if (args.enter or '').casefold() != 'hawtsforyou':
            parser.error('--shadow-capture requires --enter Hawtsforyou')
        from compainion_capabilities.ffxi.live import CureCapture
        try:
            capture = CureCapture(args.shadow_capture, args.shadow_profile)
        except (OSError, TypeError, AttributeError, KeyError, ValueError) as exc:
            raise Failure('Check generated/whm.json and the optional WHM profile.') from exc
    try:
        with capture if capture is not None else nullcontext():
            if capture is not None:
                say('SHADOW CAPTURE — local Cure observations enabled.')
            _run(args, capture)
    except FileExistsError as exc:
        if capture is None or hasattr(capture, 'worker'):
            raise
        raise Failure('Shadow capture requires a new file. Choose another filename.') from exc
    finally:
        if capture is not None and hasattr(capture, 'worker'):
            say('SHADOW CAPTURE —', capture.count, 'events written.',
                'Capture incomplete.' if capture.failed else 'Writer closed.')


def _run(args, capture):
    trial = None
    if args.enter is not None:
        require(0 <= args.seconds <= 3600, 'Use 0 for unlimited or 1 to 3600 seconds.')
        print('Checking local LandSandBoat resources at', args.source)
        trial = (*resources(args.source), load_spell_cast_times(args.source),
                 args.seconds, args.party)
        if capture is not None:
            trial += (capture,)
        print('Live visit. Keep this account offline and in a safe zone. Interruptions may require server timeout.')
    require(re.fullmatch('[0-9]{8}_[0-9]', args.client_version), 'Expected a build like 30261204_0.')
    identity = trust(certificate(args.cert))
    require(sys.stdin.isatty(), 'Run interactively in Konsole.')
    warnings.simplefilter('error', getpass.GetPassWarning)
    print('Use an offline second account. Login refreshes its server session.')
    user = input('Second account login (not character name): ').strip()
    password = getpass.getpass('Password: ')
    otp = getpass.getpass('OTP (Enter if disabled): ')
    print('Connecting to local xi_connect…')
    with connect(identity, AUTH) as stream:
        account, token = authenticate(stream, user, password, otp)
        del user, password, otp
        print('AUTH PASS')
        if not args.auth_only:
            print('Checking lobby…')
            lobby(identity, account, token, args.client_version, args.enter if trial else args.select, trial)
    print('Local connections closed.' if trial else 'Disconnected. No character entered the world.')


if __name__ == '__main__':
    try:
        main()
    except Failure as exc:
        sys.exit('STOP — ' + str(exc))
    except (KeyboardInterrupt, EOFError, getpass.GetPassWarning):
        sys.exit('Cancelled or no private terminal available.')
    except ssl.SSLError:
        sys.exit('STOP — TLS verification or handshake failed. Check the local certificate and clock.')
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError) as exc:
        sys.exit('STOP — ' + type(exc).__name__ + '. Check the local containers and ports.')
