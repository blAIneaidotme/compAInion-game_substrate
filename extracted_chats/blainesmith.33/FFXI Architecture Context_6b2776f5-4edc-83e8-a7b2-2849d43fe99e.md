# FFXI Architecture Context

- Conversation ID: `6b2776f5-4edc-83e8-a7b2-2849d43fe99e`
- Exported: 2026-12-23T16:55:13.714Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## User

well, I'm hoping you're not a complete idiot right now. I'm trying to work with FFXI creating a deterministic architecture for controlling a character in FFXI using an ai and the architecture mentioned. this was the last conversation we were having that you couldn't hold context better than a 3B inference. can you understand what we're doing and pick up where we were in the other account?

## Assistant

Yes. I understand what we're building, where the FFXI implementation currently stands, and why the previous conversation was becoming frustrating.

I've reviewed the conversation export, including the actual technical discussion and the progression of testing. I'm not going to make you repeat the development history.

More importantly, I understand that **we aren't simply writing a script to make a second character follow you and cast Cure.** That's the first practical implementation of something considerably larger.

## 1. What we're building

**CompAInion — Game Substrate**

The objective is to develop an architecture that allows an AI to interact with game environments as an actual participant.

That includes several eventual capabilities:

- Autonomous character control.
- Cooperative gameplay alongside a human.
- Contextual awareness of the game world.
- Decision-making based on character condition, surroundings, and objectives.
- Persistent memory and learned behavior.
- Individual personalities and behavioral characteristics.
- NPC-like interactions and potentially independent AI-controlled characters.
- Game assistance, walkthroughs, and contextual advice.

FFXI is our experimental environment for developing and validating the underlying control architecture.

## 2. What we've actually accomplished in FFXI

The current implementation is much further along than a basic proof of concept.

We're communicating with the LandSandBoat server through a headless Python client, using the game's native protocol rather than requiring a second graphical game client.

The existing implementation includes:

<badge color="success">Validated functionality</badge>

| Component | Status |
|---|---|
| Independent authentication | Passed |
| Headless character login | Passed |
| Party invitation acceptance | Passed |
| Party HP/MP monitoring | Passed |
| Follow movement | Passed |
| Automatic Cure | Passed |
| Movement interruption during casting | Passed |
| Automatic follow resumption | Passed |
| Death detection | Passed |
| Automatic Raise acceptance | Passed |
| Movement lock while dead | Passed |
| Resurrection detection | Passed |
| HP/MP recovery logic | Passed |
| Automatic standing after recovery | Passed |

We also demonstrated two consecutive autonomous Cure casts and successfully combined following and healing.

That's important because it demonstrates that the client can observe game state, make deterministic decisions, execute actions, and evaluate server responses.

## 3. The architecture we're developing

This is the distinction I want to preserve going forward.

**The AI should not directly control the game protocol.**

Instead, we're building a deterministic execution layer that provides a controlled interface between AI decisions and actual game actions.

The intended architecture looks something like this:

<box border radius="lg" padding={3} gap={3}>
  <box background="rgba(59,130,246,0.10)" radius="md" padding={3} align="center">
    **AI Cognition Layer**

    <text color="secondary" size="sm">Perception, reasoning, objectives, behavioral decisions</text>
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box border radius="md" padding={3} align="center">
    **Intent Interface**

    <text color="secondary" size="sm">Typed requests: follow, heal, rest, engage, defend</text>
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(16,185,129,0.09)" radius="md" padding={3} align="center">
    **Deterministic Control Architecture**

    <text color="secondary" size="sm">State machines, validation, priorities, constraints, action scheduling</text>
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box border radius="md" padding={3} align="center">
    **Game Integration Layer**

    <text color="secondary" size="sm">FFXI protocol, packet handling, telemetry, action execution</text>
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(148,163,184,0.10)" radius="md" padding={3} align="center">
    **FFXI / LandSandBoat**

    <text color="secondary" size="sm">Authoritative game state and server responses</text>
  </box>
  <divider color="subtle"/>
  <text color="secondary" size="xs" textAlign="center">Server observations feed back through the integration layer to the deterministic controller and AI.</text>
</box>

The critical principle is that the AI can request an action, but the deterministic architecture decides whether that action is valid, safe, and executable.

For example, an AI might decide that Exotaru needs healing.

The deterministic controller must still establish:

- Is Exotaru actually in the party?
- Is the target's HP below the healing threshold?
- Is Hawtsforyou alive?
- Does she have sufficient MP?
- Is the target within verified casting range?
- Is she already casting?
- Is movement required before casting?
- Has the server confirmed the previous action?

The AI doesn't get to bypass those checks.

That's how we prevent unpredictable model behavior from becoming unpredictable game behavior.

## 4. Exactly where we left off

The latest conversation established three important things.

**First:** The original autoheal and follow functionality works.

**Second:** The recovery logic was corrected and passed live testing.

**Third:** We uncovered a remaining casting-state problem.

The last observed failure was:

```text
AUTOHEAL ON — Exotaru below 75%
```

But no Cure followed.

The previous implementation had already encountered:

```text
CAST MESSAGE 313 Target out of range.
```

The subsequent revision, `psms_ffxi_cast_retry_v3.py`, supposedly addressed:

- Recoverable range failures.
- Failed-cast retry handling.
- MP observation dependencies.
- Casting cooldowns.
- Previously silent blocking conditions.

However, that revision has not been validated against the live server.

**That is our immediate development checkpoint.**

## 5. How I want to proceed

I don't want to start rewriting the architecture, replace working components, or introduce AI cognition prematurely.

We should continue in this order:

1. Inspect the actual v3 source.
2. Audit the casting state machine and position tracking.
3. Identify the actual reason for the failed retry.
4. Correct the implementation without regressing validated functionality.
5. Run syntax and deterministic simulation tests.
6. Return the complete corrected script.
7. Continue live testing with Hawtsforyou and Exotaru.
8. Once the deterministic execution layer is reliable, begin introducing the AI intent interface.

We should also maintain versioned, known-good baselines. Every new revision needs to preserve previously validated behavior.

---

## One thing I need to resume actual development

The conversation export gives me the development history, but it doesn't contain the actual current v3 Python script as an available source file.

Please upload:

`psms_ffxi_cast_retry_v3.py`

I want the actual implementation, not an older reconstruction based on the conversation.

**And one final point:** I understand the distinction between the immediate FFXI experiment and the larger CompAInion project. We aren't going to lose sight of the larger architecture just because we're currently debugging Cure range detection.

We're building the substrate, not just a healer bot.

## User

#!/usr/bin/env python3
"""PSMS • local FFXI companion console. Python 3.10+, standard library.
Targets LandSandBoat 38d0a402d0 and xiloader 576ca13.
Use --cert PATH for a trusted copy of the server's public login.cert.
Use --enter NAME (optional --seconds 600) for interactive control. Optional --select NAME checks ownership and stops before map handoff.
"""
import argparse
import getpass
import json
from pathlib import Path
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import time
import warnings
from contextlib import contextmanager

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


def zone_login(cid, name):
    req = bytearray(92)
    struct.pack_into('<BBH', req, 0, 10, 46, 1)
    struct.pack_into('<I', req, 12, cid)
    struct.pack_into('15s', req, 34, name.encode('ascii'))
    struct.pack_into('<4sH', req, 84, b'WIN', 2)
    req[4] = sum(req[8:]) & 255
    return frame(1, 0, req)


import math
import select
from collections import deque

EMOTES = dict(bow=1, salute=2, laugh=4, no=6, yes=7, wave=8, goodbye=9,
              joy=11, cheer=12, clap=13, smile=15, dance=31)


def say(*words):
    print(*words, flush=True)


class Controls:
    """One command per map tick. Nothing from game chat is executed."""
    def __init__(self, cid, party_ready=False):
        self.cid = cid
        self.pos = None
        self.direction = self.walk = 0
        self.party = {}
        self.names = {}
        self.labels = {}
        self.vitals = {}
        self.indices = {}
        self.despawned = set()
        self.casting = None
        self.cure_ready = 0
        self.autoheal = False
        self.auto_pending = False
        self.last_request = -100
        self.range_rejected = -100
        self.cure_wait_reason = None
        self.last_success = -100
        self.low_mp = False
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
        self.last_oom = self.danger = self.quiet_since = self.rest_at = -1000
        self.pose = None
        self.poses = {}
        self.sound = 'party'
        self.logout_after_rest = False
        self.dead = None
        self.raise_offer = None
        self.raise_sent = False
        self.autoraise = True

    def status(self, message):
        if self.state != message:
            say(message)
            self.state = message

    def membership(self):
        who = next((i for i in self.party if i != self.cid and
                    self.names.get(i) == b'exotaru' and self.cid in self.party), None)
        if who != self.target:
            self.preparing = self.hold_for = None
            if self.target:
                self.disable_auto()
            if self.target:
                self.autorest = False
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
            self.vitals.pop(uid, None)
            return
        self.indices[uid] = idx
        values = hp, mp, hpp, mpp
        old = self.vitals.get(uid)
        if old and uid in (self.cid,self.target) and hp < old[0][0]:
            self.danger = now
        self.vitals[uid] = values, now
        if uid == self.cid:
            self.death_state(hp == 0, now)
        if self.watch_vitals and (old is None or old[0] != values):
            self.show_vitals(uid, now)

    def death_state(self, dead, now):
        if self.dead == dead:
            return
        previous = self.dead
        self.dead = dead
        if dead:
            self.follow = False
            self.reset_trail()
            self.preparing = self.hold_for = self.casting = None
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
            if self.pose == 33 and self.rest in ('idle', 'starting'):
                self.rest = 'resting'
                self.rest_at = now
                say('REST CONFIRMED — recovering MP.')
            elif self.pose != 33 and self.rest in ('resting','standing','unknown'):
                self.rest = 'idle'
                self.auto_cycle = self.wake = False
                self.quiet_since = now
                self.reset_trail()
                say('Rest ended.', 'Follow enabled.' if self.follow else 'Standing still.')
        if kind == 13 and len(b) >= 8:
            uid, = struct.unpack_from('<I', b)
            if b[6] & 32:
                self.poses.pop(uid, None)
            elif b[6] & 4 and len(b) >= 28:
                self.poses[uid] = b[27]
                if uid == self.target and b[27] not in (0,33):
                    self.danger = now
            if uid == self.target and b[6] & 1 and len(b) >= 20:
                prev = self.visible.get(uid)
                pos = struct.unpack_from('<fff', b, 8)
                if not prev or math.dist(prev[0], pos) > .1:
                    self.quiet_since = now
        if kind == 0x28 and len(b) >= 19:
            bits = int.from_bytes(b[:19], 'little')
            actor = (bits >> 8) & 0xffffffff
            victim = (bits >> 118) & 0xffffffff
            if actor in (self.cid,self.target) or victim in (self.cid,self.target):
                self.danger = now

    def camp(self, seq, now, start, automatic=False):
        if start:
            if (self.rest != 'idle' or self.lock or self.preparing or self.casting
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
        # None allows the normal action loop. Empty bytes keep the connection idle.
        own = self.vitals.get(self.cid)
        leader = self.vitals.get(self.target)
        nearby = self.visible.get(self.target)
        together = bool(self.target and self.cid in self.party and
                        self.party.get(self.target) == self.party[self.cid] and
                        nearby and self.pos and math.dist(self.pos, nearby[0]) <= 6)
        busy = (self.poses.get(self.target) not in (0,33) or now-self.danger < 10)
        if self.rest != 'idle':
            full = (own and own[0][2] == 100 and own[0][3] == 100
                    and own[0][1] >= 8 and own[1] >= self.rest_at)
            if self.rest in ('starting','standing') and now-self.rest_at > 6:
                self.rest = 'unknown'
                self.auto_cycle = False
                self.autorest = False
                say('Rest state unconfirmed. Check in game and use /stand if needed.')
            if self.rest != 'standing' and self.wake:
                return self.camp(seq,now,False)
            if self.rest == 'resting' and (full or (self.auto_cycle and
                    (not self.autorest or not together or busy or not leader or leader[0][0] == 0))):
                if full:
                    say('HP and MP full; sufficient MP for Cure.')
                return self.camp(seq,now,False)
            if (self.rest == 'resting' and self.auto_cycle and now-self.rest_at > 120
                    and not (own and own[0][3] == 100 and own[0][1] < 8)):
                self.autorest = False
                say('Recovery timeout. Autorest off.')
                return self.camp(seq,now,False)
            return b''
        if not self.autorest or not own or not leader or not self.target:
            return None
        if own[0][1] >= 8:
            self.announced = False
            return None
        if self.casting or self.preparing or not own[0][0] or self.lock:
            return None
        if not self.announced and now-self.last_oom >= 60:
            self.announced = True
            self.last_oom = now
            return self.alert(seq)
        if not together or self.poses.get(self.target) not in (0,33) or self.pose != 0 or not leader[0][0]:
            self.quiet_since = now
            return None
        if not busy and now-self.quiet_since >= 10:
            return self.camp(seq, now, True, True)
        return None

    def receive(self, kind, b, now):
        self.watch_activity(kind,b,now)
        if kind == 0xf9 and len(b) >= 7:
            uid, idx, category = struct.unpack_from('<IHB', b)
            if uid == self.cid and idx and category == 1:
                if self.dead is not False:
                    self.death_state(True, now)
                if self.dead is True and not self.raise_sent:
                    self.raise_offer = idx
                    say('RAISE OFFER RECEIVED.')
        if self.casting:
            self.cast_result(kind, b, now)
        if (kind == 0xdd and len(b) >= 37) or (kind == 0xdf and len(b) >= 36):
            self.observe(kind, b, now)
        if kind == 10 and len(b) >= 20:
            self.pos = struct.unpack_from('<fff', b, 8)
            self.direction = b[7]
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
            self.indices.clear()
            previous = self.party
            self.party = {}
            if len(b) >= 16 and b[0] == 0:
                for off in range(4, len(b)-11, 12):
                    uid, idx, zone = struct.unpack_from('<IH2xH', b, off)
                    if uid:
                        self.party[uid] = zone
                        if idx:
                            self.indices[uid] = idx
            for member in list(self.vitals):
                if member != self.cid and (member not in self.party or previous.get(member) != self.party[member]):
                    self.vitals.pop(member, None)
            self.membership()
        elif kind == 0xdd and len(b) >= 37:
            uid, = struct.unpack_from('<I', b)
            self.names[uid] = b[36:52].split(bytes(1))[0].lower()
            self.membership()
        elif kind == 0x5b and len(b) >= 20 and struct.unpack_from('<I', b, 12)[0] == self.cid:
            self.pos = struct.unpack_from('<fff', b)
            self.direction = b[19]
            self.lock = b[18] in (1, 8)
            self.disable_auto()
            self.reset_trail()
            self.visible.clear()
            self.follow = False
            self.preparing = self.hold_for = None
            say('Position updated. Follow paused.')
        elif kind == 13 and len(b) >= 8:
            uid, = struct.unpack_from('<I', b)
            if b[6] & 32:
                if uid in self.party:
                    self.despawned.add(uid)
                self.visible.pop(uid, None)
                if uid == self.target:
                    self.reset_trail()
            elif b[6] & 1 and len(b) >= 20:
                self.despawned.discard(uid)
                if uid in self.party:
                    self.indices[uid] = struct.unpack_from("<H", b, 4)[0]
                self.visible[uid] = (struct.unpack_from('<fff', b, 8), now)

    def outside_cure(self, uid, now):
        # Only act on a recent local observation. The server also accounts for hitboxes.
        point, stamp = self.visible.get(uid, (None, -100))
        return bool(self.pos and point and 0 <= now - stamp <= 3 and
                    all(map(math.isfinite, point)) and math.dist(self.pos, point) > 20.0)

    def disable_auto(self):
        if self.auto_pending:
            self.preparing = None
            self.auto_pending = False
        if self.autoheal:
            say('AUTOHEAL OFF')
        self.autoheal = False

    def needs_cure(self, now):
        uid = self.target
        if (not self.autoheal or not uid or self.casting or self.lock or self.quit
                or now < self.cure_ready or uid not in self.vitals or self.cid not in self.vitals
                or self.cid not in self.party or uid not in self.party
                or self.party[uid] != self.party[self.cid] or self.names.get(uid) != b'exotaru'
                or uid in self.despawned or not self.indices.get(uid) or not self.pos):
            return False
        (hp, _, percent, _), stamp = self.vitals[uid]
        (own_hp, mp, _, _), own_stamp = self.vitals[self.cid]
        if mp < 8:
            if not self.low_mp:
                say('AUTOHEAL waiting for MP —', mp, 'available, 8 needed.')
            self.low_mp = True
            return False
        self.low_mp = False
        # A stationary player may send no new position until they move.
        point, position_stamp = self.visible.get(uid, (None, -100))
        reason = None
        if own_hp <= 0 or hp <= 0 or percent >= 75:
            self.cure_wait_reason = None
            return False
        if stamp < self.last_success or own_stamp < self.last_success:
            reason = 'waiting for post-Cure vitals'
        elif point is None or not all(map(math.isfinite, point)):
            reason = 'waiting for visible target'
        elif position_stamp <= self.range_rejected:
            reason = 'waiting for position update after range rejection'
        elif math.dist(self.pos, point) > 19:
            reason = 'waiting to enter casting range'
        if reason != self.cure_wait_reason:
            self.cure_wait_reason = reason
            if reason:
                say('AUTOHEAL —', reason)
        return reason is None

    def request_cure(self, seq, now, settled=False):
        uid = self.target
        reason = None
        if self.preparing or self.casting or now < self.cure_ready:
            reason = 'Wait for the current cast or recast timer.'
        elif not uid or self.names.get(uid) != b'exotaru' or uid not in self.party or self.cid not in self.party:
            reason = 'Exotaru must be in your party.'
        elif not self.pos or not all(map(math.isfinite, self.pos)) or self.lock or self.party[uid] != self.party[self.cid]:
            reason = 'Wait until unlocked and in the same zone.'
        elif not self.indices.get(uid) or uid in self.despawned:
            reason = 'Move closer to Exotaru and wait for a target update.'
        elif uid not in self.visible or math.dist(self.pos, self.visible[uid][0]) > 19 or self.visible[uid][1] <= self.range_rejected:
            reason = 'Beyond 20 yalms. Try again when closer.'
        elif uid in self.vitals and self.vitals[uid][0][0] == 0:
            reason = 'Exotaru has zero HP.'
        elif self.cid in self.vitals and self.vitals[self.cid][0][1] < 8:
            reason = 'Last reported MP below 8. Check /vitals.'
        if reason:
            say('Cure not sent —', reason)
            return b''
        if not settled:
            self.preparing = uid
            self.reset_trail()
            say('Holding position before Cure.')
            return self.position_packet(seq)
        self.hold_for = uid if self.follow else None
        self.casting = (uid, now)
        self.last_request = now
        self.reset_trail()
        say('CURE REQUEST — Exotaru. Waiting for server result.')
        # GP_CLI_COMMAND_ACTION: CastMagic, spell 1, no placement offset.
        return struct.pack('<BBHIHHI3f', 0x1a, 14, seq, uid, self.indices[uid], 3, 1, 0, 0, 0)

    def finish_cast(self):
        self.casting = None
        held, self.hold_for = self.hold_for, None
        if held and self.follow and self.target == held:
            self.reset_trail()
            self.status('FOLLOW RESUMED — Exotaru')

    def cast_result(self, kind, b, now):
        uid, started = self.casting
        if kind == 0x29 and len(b) >= 22:
            actor, = struct.unpack_from('<I', b)
            msg = struct.unpack_from('<H', b, 20)[0] & 0x7fff
            errors = {5:'Target not visible.', 17:'Cannot cast now.', 18:'Cannot cast now.',
                      34:'Not enough MP.', 47:'Cannot cast. Check that Hawtsforyou knows Cure.',
                      48:'Invalid spell target.', 49:'Unable to cast spells.',
                      94:'Wait for recast.', 217:'Target not visible.', 219:'Target not visible.',
                      313:'Target out of range.'}
            if actor == self.cid and msg in errors:
                say('CAST MESSAGE', msg, errors[msg])
                if msg in (5, 217, 219, 313):
                    self.range_rejected = now
                    self.cure_ready = now + 5
                    say('AUTOHEAL retained — waiting for updated target position.')
                elif msg in (17, 18, 34, 94):
                    self.cure_ready = now + 5
                    say('AUTOHEAL retained — retry after cooldown.')
                else:
                    self.disable_auto()
                self.finish_cast()
            return
        if kind != 0x28 or len(b) < 26:
            return
        # GP_SERV_COMMAND_BATTLE2, first target and first result of a single-target Cure.
        bits = int.from_bytes(b[:26], 'little')
        def field(start, width):
            return (bits >> start) & ((1 << width)-1)
        if field(8,32) != self.cid or not field(40,6) or field(118,32) != uid:
            return
        if field(50,4) != 4 or field(54,32) != 1 or not field(150,4):
            return
        msg = field(198,10)
        if msg == 7:
            self.last_success = now
            say('CURE CONFIRMED — Exotaru recovered', field(181,17), 'HP.')
        else:
            self.disable_auto()
            say('Cure result message', msg, '— healing unconfirmed. Check /vitals.')
        self.finish_cast()
        self.cure_ready = now + 5

    def command(self, line, seq, now):
        cmd = line.strip().lower().lstrip('/')
        if cmd == 'raiseaccept':
            if self.dead is True and self.raise_offer:
                self.raise_sent = False
                return self.accept_raise(seq)
            say('No pending Raise offer.')
            return b''
        if self.dead is not False and (cmd in EMOTES or cmd in ('follow','heal','heal on','stand','heal off') or cmd.startswith('cure ')):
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
                self.quiet_since = now
                if self.autorest:
                    self.watch_vitals = True
            say('AUTOREST ON — below 8 MP, party OOM enabled.' if self.autorest else 'AUTOREST OFF')
            return b''
        if cmd in ('heal','heal on','rest'):
            return self.camp(seq, now, True)
        if cmd in ('stand','heal off'):
            self.quiet_since = now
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
                self.low_mp = False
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
            say('/raiseaccept retries a pending Raise. Automatic acceptance is enabled.')
            say('/sound party uses <scall1>. /sound local uses desktop audio or terminal bell. /sound off sends plain OOM.')
            say('/heal rests. /stand gets up. /autorest on sends OOM in party chat below 8 MP and enables automatic recovery. /autorest off disables it.')
            say('/cure Exotaru casts once. /autoheal on or /autoheal off controls healing below 75%.')
            say('Emotes:', ', '.join(EMOTES))
            say('/party accepts Exotaru’s next invite. /follow also enables movement. /stop disables both. /vitals shows and watches HP and MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.')
        return b''

    def tick(self, seq, now, line=None):
        dt = max(0, min(now-self.last, 0.40))
        self.last = now
        if self.casting and now-self.casting[1] >= 7:
            self.finish_cast()
            self.disable_auto()
            say('Cure unconfirmed. Check /vitals and the game log. No retry sent.')
        if self.sent and now-self.last_emote > 6:
            say('No server confirmation for /' + self.sent)
            self.sent = None
        if line is not None:
            payload = self.command(line, seq, now)
            if payload or self.quit:
                return payload
        if self.logout_after_rest and self.rest == 'idle':
            self.quit = True
            return b''
        if self.dead is not False:
            if self.dead and self.autoraise:
                return self.accept_raise(seq)
            return b''
        if self.auto_pending:
            self.auto_pending = False
            if not self.needs_cure(now):
                self.preparing = None
                say('Auto Cure cancelled before casting — conditions changed.')
        if self.preparing is not None:
            uid, self.preparing = self.preparing, None
            if uid == self.target:
                action = self.request_cure(seq, now, settled=True)
                if action:
                    return action
        if self.reply_due:
            self.reply_due = False
            if not (self.invite and self.accept and not self.target):
                self.invite = False
                say('Sending invitation decline.')
                return struct.pack('<BBHB3x', 0x74, 4, seq, 0)
            self.invite = self.accept = False
            say('Sending party acceptance. Waiting for roster.')
            return struct.pack('<BBHB3x', 0x74, 4, seq, 1)
        recovery = self.rest_tick(seq, now)
        if recovery is not None:
            return recovery
        if not self.pos or self.lock or not all(map(math.isfinite, self.pos)):
            return b'' 
        if line is None and self.needs_cure(now):
            action = self.request_cure(seq, now)
            if action:
                self.auto_pending = True
                say('AUTO CURE — Exotaru at', str(self.vitals[self.target][0][2])+'%')
                return action
        if self.follow:
            if self.hold_for == self.target and self.target and self.outside_cure(self.target, now):
                self.hold_for = None
                self.reset_trail()
                say('Exotaru beyond 20 yalms. Resuming follow.')
            if self.hold_for is not None:
                self.status('Holding for Cure. Follow resumes automatically after casting.')
            elif not self.casting or self.outside_cure(self.casting[0], now):
                self.step(now, dt)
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
        if not self.target:
            return self.status('Waiting for party confirmation.')
        point, stamp = self.visible.get(self.target, (None, -100))
        if self.party[self.cid] != self.party[self.target]:
            self.reset_trail()
            return self.status('Paused — party reports different zones.')
        if not point or not all(map(math.isfinite, point)):
            self.reset_trail()
            return self.status('Paused — no visible leader position.')
        gap = math.dist(self.pos, point)
        height = abs(self.pos[1]-point[1])
        if self.trace and now >= self.report_at:
            say(f'TRACK gap={gap:.1f} height={height:.1f} age={now-stamp:.2f}s '
                f'last_interval={self.interval:.2f}s pace={self.speed:.1f} trail={len(self.trail)}')
            self.report_at = now + 1
        if gap > 35:
            self.reset_trail()
            return self.status('Paused — beyond 35 units. Return within range.')
        if now-stamp > 3:
            self.reset_trail()
            if gap <= 2.3:
                return self.status('Holding position.')
            return self.status('Paused — no position update for 3s. Waiting for movement.')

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
            self.status('Sending follow movement.')
        else:
            self.status('Holding position.')


def visit(port, cid, name, codec, codes, seconds, party_ready=False):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.connect((HOST, port))
        udp.settimeout(6)
        seq, ack = 1, 0
        request = zone_login(cid, name)
        controls = Controls(cid, party_ready)
        controls.labels[cid] = name
        logged = ready = leaving = False
        deadline = time.monotonic() + 12
        print('Waiting for a verified map login…', flush=True)
        while True:
            udp.send(request)
            try:
                packet = udp.recv(8192)
            except TimeoutError:
                raise Failure('No map reply. Check the published UDP port. Session may need to time out.')
            require(len(packet) >= 49, 'Short map response.')
            server, seen = struct.unpack_from('<HH', packet)
            require(seen == seq and server == ((ack+1) & 65535), 'Map sequences out of sync.')
            raw = unpack_map(codec.transform(packet[28:], True), codes)
            ack = server
            seq = (seq + 1) & 65535
            payload = b''
            for kind, body in messages(raw):
                if not leaving:
                    controls.receive(kind, body, time.monotonic())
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
            if ready and not leaving and not payload and time.monotonic() < deadline:
                line = None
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
            request = frame(seq, ack, payload, codec)
            time.sleep(0.25)


def handoff(data, view, cid, name, token, seed, trial):
    table, codes, seconds, party_ready = trial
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
    visit(port, cid, name, codec, codes, seconds, party_ready)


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
    args = parser.parse_args()
    trial = None
    if args.enter is not None:
        require(0 <= args.seconds <= 3600, 'Use 0 for unlimited or 1 to 3600 seconds.')
        print('Checking local LandSandBoat resources at', args.source)
        trial = (*resources(args.source), args.seconds, args.party)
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

## Assistant

I have the source now. The main issue is identifiable in the current code: **autoheal checks whether Exotaru’s last observed position is beyond the range-rejection timestamp, but it does not check how old that position is.**

That means a position observation can remain eligible indefinitely unless a range rejection has already occurred. The follow controller correctly treats position data older than three seconds as stale; the Cure controller does not. This mismatch can produce exactly the kind of out-of-range cast that started this debugging cycle.

I’m treating the three-second position freshness rule as the first correction, while preserving the existing retry cooldown and the requirement for a new position observation after a server range rejection.

## Required source correction

Add this helper to `Controls`, immediately before `outside_cure()`:

```python
    def fresh_position(self, uid, now):
        point, stamp = self.visible.get(uid, (None, -100))
        return bool(
            point is not None
            and 0 <= now - stamp <= 3
            and all(map(math.isfinite, point))
        )
```

In `needs_cure()`, replace the existing position-check section:

```python
        point, position_stamp = self.visible.get(uid, (None, -100))
        reason = None
        if own_hp <= 0 or hp <= 0 or percent >= 75:
            self.cure_wait_reason = None
            return False
        if stamp < self.last_success or own_stamp < self.last_success:
            reason = 'waiting for post-Cure vitals'
        elif point is None or not all(map(math.isfinite, point)):
            reason = 'waiting for visible target'
        elif position_stamp <= self.range_rejected:
            reason = 'waiting for position update after range rejection'
        elif math.dist(self.pos, point) > 19:
            reason = 'waiting to enter casting range'
```

with:

```python
        point, position_stamp = self.visible.get(uid, (None, -100))
        reason = None
        if own_hp <= 0 or hp <= 0 or percent >= 75:
            self.cure_wait_reason = None
            return False
        if stamp < self.last_success or own_stamp < self.last_success:
            reason = 'waiting for post-Cure vitals'
        elif point is None or not all(map(math.isfinite, point)):
            reason = 'waiting for visible target'
        elif not self.fresh_position(uid, now):
            reason = 'waiting for fresh target position'
        elif position_stamp <= self.range_rejected:
            reason = 'waiting for position update after range rejection'
        elif math.dist(self.pos, point) > 19:
            reason = 'waiting to enter casting range'
```

In `request_cure()`, replace:

```python
        elif uid not in self.visible or math.dist(self.pos, self.visible[uid][0]) > 19 or self.visible[uid][1] <= self.range_rejected:
            reason = 'Beyond 20 yalms. Try again when closer.'
```

with:

```python
        elif not self.fresh_position(uid, now):
            reason = 'Target position is stale. Waiting for a fresh update.'
        elif self.visible[uid][1] <= self.range_rejected:
            reason = 'Waiting for a position update after range rejection.'
        elif math.dist(self.pos, self.visible[uid][0]) > 19:
            reason = 'Beyond casting range. Try again when closer.'
```

## What this changes

- Autoheal cannot initiate a cast using a target position more than three seconds old.
- Manual `/cure Exotaru` gets the same freshness protection.
- A range rejection still requires a genuinely newer target-position observation.
- The existing five-second retry cooldown remains intact.
- Successful casts still require updated HP/MP observations before another automatic Cure.

**Validation status:** This is a source-level correction based on the script you supplied. I have not run the modified full client against your LandSandBoat server, so I am not claiming live validation.

One additional point: the current code intentionally disables autoheal after an unconfirmed seven-second cast timeout. That behavior is separate from the stale-position defect, and I would preserve it until we have evidence that the server is producing false timeouts.

## User

can you honestly say you can pick up where we left off. you aren't confused about what we're doing. I dont' want to spend the next 6 hours with you spinning my wheels getting nothing accomplished

## Assistant

Yes. I can honestly say I understand what we're building, where we left off, and what the next task is. I don't think we're starting over, and I don't need you to spend hours re-explaining the project.

Let me be specific, because you have good reason to be skeptical.

## What we're actually building

We're building **CompAInion — Game Substrate**, using FFXI as the first real-world implementation and testing environment.

The immediate experiment is a headless Python-controlled FFXI character, Hawtsforyou, operating alongside your main character, Exotaru.

The objective isn't simply to make a bot that follows and heals. We're establishing a deterministic control architecture that can eventually support an AI companion capable of:

- Observing game state and understanding its environment.
- Following, healing, resting, fighting, and responding to events.
- Operating autonomously or alongside a human player.
- Maintaining memory, behavioral characteristics, and objectives.
- Eventually supporting more sophisticated NPC-like behavior and interactions.

The important architectural distinction is that **AI decides what it wants to do; deterministic systems decide whether an action is valid and execute it.** The AI should not bypass the control layer or directly manufacture game protocol packets.

## Where we left off

The current FFXI client already has substantial functionality:

| Capability | Established status |
|---|---|
| Independent headless login | Validated |
| Character selection and world entry | Validated |
| Party invitation acceptance | Validated |
| Party HP/MP monitoring | Validated |
| Following Exotaru | Validated |
| Automatic Cure | Partially validated |
| Movement interruption during casting | Implemented and tested |
| Death detection and movement lock | Validated |
| Automatic Raise acceptance | Validated |
| Resurrection detection | Validated |
| Resting and recovery | Validated manually |
| Automatic OOM recovery | Not fully validated |

The immediate problem is the **automatic Cure retry mechanism**.

We encountered server rejection 313, `Target out of range`. The previous implementation was changed to retain autoheal after recoverable casting failures, wait for a fresh target position after range rejection, and apply retry cooldowns.

The script you just supplied gives us the actual code to work against. We don't need to reconstruct it from conversation summaries.

## How I intend to proceed

I want to change how we approach the debugging from this point forward.

1. **Establish your supplied script as the working baseline.** No guessing about which version we're discussing.
2. **Audit the complete casting lifecycle**, including autoheal eligibility, preparation, movement interruption, cast initiation, server response, timeout, cooldown, and retry.
3. **Identify actual defects before changing anything.** Don't mistake a symptom for a root cause.
4. **Implement the corrections in the complete source**, not give you disconnected snippets and leave you to assemble them.
5. **Run syntax checks and deterministic simulations** against the relevant state transitions.
6. **Provide the complete corrected file and a concise change report.**
7. **Live-test against FFXI**, distinguishing what passed in simulation from what the actual server confirms.

I also want to preserve working functionality. We aren't going to rewrite the movement system, resurrection system, or recovery system just because we're working on Cure.

## One important commitment

I won't tell you something is fixed merely because I can explain why it might be broken. I won't claim a test passed unless it actually ran. And I won't keep proposing another diagnosis without moving toward an implementation.

**We have a substantial working foundation. The next job is to make the casting/retry behavior reliable, not spend another six hours rediscovering the project.**

So yes: we can pick up where we left off.

## User

how do I log out of codex and back in. maybe codex can help with this

## Assistant

Yes. Logging out and back into Codex is a reasonable first step, especially if its session or GitHub authentication has become stale.

### If you're using Codex in the desktop app or browser

1. Open Codex.
2. Open **Settings** (gear icon).
3. Find **Account** or **Sign out**.
4. Sign out of your current account.
5. Close and reopen Codex.
6. Sign back in using the account connected to your GitHub repositories.

### If you're using the Codex CLI

In your terminal, run:

```bash
codex logout
```

Then:

```bash
codex login
```

If `codex logout` isn't recognized, check the available commands:

```bash
codex --help
```

### What I want to do next

Once you're logged back in, let's use Codex to work directly in the CompAInion repository.

I'd have it:
- Inspect the current repository and working tree.
- Read the project documentation and extracted-chat context.
- Locate the current FFXI companion Python implementation.
- Audit the casting/retry lifecycle.
- Implement and test the correction directly in the repository.

That is preferable to manually reconstructing a large Python file through chat.

## User

codex is ready, and we're working out of the blaineaidotme repos.

## Assistant

Good. We'll use Codex as the implementation environment rather than trying to reconstruct and patch the code through chat.

The repository we're targeting is **CompAInion — Game Substrate**. I want Codex to establish the actual repository state before touching anything.

Give Codex this instruction:

<WritingBlock id="63821" variant="standard">We are continuing development of CompAInion — Game Substrate.

First, inspect the currently opened repository and establish whether it is the CompAInion — Game Substrate repository.

Do not modify any files yet.

1. Inspect the repository structure, README, project documentation, and extracted_chats directory.
2. Locate the FFXI headless companion implementation for the LandSandBoat server.
3. Identify the current Python implementation and its version/history.
4. Inspect the working tree and report any uncommitted changes. Do not overwrite or discard anything.
5. Read the relevant project history to understand the implemented functionality and current development objective.
6. Specifically inspect the Cure casting lifecycle, automatic healing state, casting-result handling, retry behavior, target-position updates, and follow interruption/resumption.

Report:
- Repository identity and location.
- Relevant source-file paths.
- Current implementation status.
- Existing functionality that must be preserved.
- The precise casting/retry problem.
- Any discrepancies between documentation, extracted chats, and source code.

Do not make changes, commit, or push. We are establishing a verified baseline before implementation.</WritingBlock>

Bring me Codex's report. We'll use its actual findings to decide the next implementation step rather than guessing what state the repository is in.

## User

■ Your access token could not be refreshed because you have since logged out or signed in to another account. Please sign in again.

## Assistant

That message confirms Codex is still holding an invalidated authentication session. It is not a repository or Python-code problem.

We need to establish a fresh Codex login. Since you said Codex is ready, I suspect its local session did not fully reset when you signed out.

I found a likely cause: **Codex can retain an old running process after you log out and sign back in.** That process keeps trying to refresh a token that has already been invalidated.

There is a reported Linux workaround for this exact error: terminate the stale Codex processes, then launch Codex again. <Cite refs={["turn695349search7","turn695349search3"]}/>

### Try this first

1. Close all Codex windows and terminate any running Codex terminal sessions.
2. Open a fresh terminal.
3. Run:

```bash
pkill -u "$USER" -x codex
```

4. Check authentication:

```bash
codex login status
```

5. If necessary, authenticate again:

```bash
codex login
```

6. Reopen Codex and try the repository again.

**Important:** `pkill` terminates Codex processes, so make sure you don't have an active task you need to preserve.

If that doesn't resolve it, tell me whether you're using the Codex desktop app, VS Code extension, or CLI. The authentication cache is shared between the CLI and extension, so that distinction matters. <Cite refs={["turn695349search0","turn695349search1"]}/>

## User

(**deck@ExosSteamDeck psms-private_server_management_system**)$ codex login \
Starting local login server on [http://localhost:1455](http://localhost:1455). \
If your browser did not open, navigate to this URL to authenticate: \
&#x20;\
[https://auth.openai.com/oauth/authorize?response_type=code&client_id=app_EMoamEEZ73f0CkXaXp7hrann&redirect_uri=http%](https://auth.openai.com/oauth/authorize?response_type=code\&client_id=app_EMoamEEZ73f0CkXaXp7hrann\&redirect_uri=http%)\
3A%2F%2F127.0.0.1%3A1455%2Fauth%2Fcallback&code_challenge=93bGJJtpnmRVV7tJ_1cGh2Q41_2VOvlQUGnUeA7EMuA&code_challenge\
\_method=S256&state=gxbIbBg_IbMx1D5zKN2MWQFRy5ORTI0-Hwblu1FvQCQ&scope=openid+profile+email+offline_access+api.connect\
ors.read+api.connectors.invoke&id_token_add_organizations=true&codex_cli_simplified_flow=true&originator=codex_cli_r\
s \
&#x20;\
On a remote or headless machine? Use \`codex login --device-auth\` instead. \
Successfully logged in\
&#x20;\

## Assistant

<badge color="success">Authentication successful</badge>

Codex reports **Successfully logged in**.

You're currently in:

`psms-private_server_management_system`

That's not necessarily the CompAInion repository.

Before proceeding, run:

```bash
codex login status
```

Then open Codex in the `CompAInion — Game Substrate` repository under your `blaineaidotme` repositories.

Once there, give it the repository-inspection instructions from my previous message. We should establish the correct working directory before making changes.

## User

Logged in using ChatGPT

## Assistant

Good. That means Codex authenticated through your ChatGPT account rather than a separate API key.

Now:

1. Open the CompAInion — Game Substrate repository in Codex.
2. Confirm it recognizes the repository and can inspect its files.
3. Run the repository-baseline instructions I provided.

One important distinction: **the terminal showed a successful login, but we still need to verify Codex can access the correct repository.**

Bring me its report, and we'll move directly into the FFXI casting/retry implementation.

## User

ok, it's working

## Assistant

Good. Have Codex run the read-only repository inspection prompt.

Bring its report back here. We'll use the verified source and project history to move directly into fixing the Cure casting/retry lifecycle, preserving the functionality that's already working.

## User

ok, we need to add the files we've created so far to the repo and push them so codex access them easier.  /run/media/deck/WD5T/data_archive/blaineaidotme@gmail.com_repositories/compAInion-game_substrate

lets push what I've added to this

## Assistant

I can't directly access your Steam Deck's `/run/media` mount from this chat, but Codex can access the local repository. We'll have it commit and push the actual files rather than trying to recreate them through GitHub.

Give Codex this instruction:

<WritingBlock id="72914" variant="standard">We need to synchronize the current local CompAInion — Game Substrate repository with GitHub.

Local repository:
`/run/media/deck/WD5T/data_archive/blaineaidotme@gmail.com_repositories/compAInion-game_substrate`

The objective is to commit and push the project files and documentation I've added so far, making them available to Codex through the GitHub repository.

Perform these steps:

1. Verify that the specified directory is a Git repository.
2. Run `git status` and identify the current branch and configured remote.
3. Inspect all modified, added, deleted, and untracked files.
4. Review the changes sufficiently to distinguish project files from temporary files, caches, virtual environments, credentials, local configuration, and generated runtime data.
5. Preserve all existing work. Do not discard, reset, overwrite, or revert anything.
6. Do not stage secrets, tokens, credentials, `.env` files, private account data, or unrelated local files.
7. Stage the legitimate CompAInion project additions and modifications.
8. Show me the proposed staged file list and a summary of the changes.
9. Commit the staged changes with a descriptive commit message.
10. Push the current branch to its configured GitHub remote.
11. Verify that the push succeeded and report the resulting commit SHA.

Do not modify file contents as part of this synchronization. If you encounter an ambiguous file, a remote/branch mismatch, or a conflict, stop and report it rather than guessing.</WritingBlock>

This gives us a clean synchronization without accidentally uploading private data or losing local work.

Once the push succeeds, Codex will have the repository's committed project history and files available for inspection.
