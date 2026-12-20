#!/usr/bin/env python3
"""PSMS • local FFXI login and lobby test. Python 3.10+, standard library.
Targets LandSandBoat 38d0a402d0 and xiloader 576ca13.
Use --cert PATH for a trusted copy of the server's public login.cert.
One login attempt. Optional --select NAME checks ownership and stops before map handoff.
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


def visit(port, cid, name, codec, codes, seconds):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.connect((HOST, port))
        udp.settimeout(6)
        seq, ack = 1, 0
        request = zone_login(cid, name)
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
            require(seen == seq and server == ack+1, 'Map sequences out of sync.')
            raw = unpack_map(codec.transform(packet[28:], True), codes)
            ack = server
            seq += 1
            payload = b''
            for kind, body in messages(raw):
                if kind == 10 and not logged:
                    require(body[:4] == struct.pack('<I', cid), 'Wrong map character.')
                    print('MAP LOGIN PASS —', name, flush=True)
                    logged = True
                    payload = struct.pack('<BBH8x', 12, 6, seq)
                elif kind == 8 and logged and not ready and not leaving:
                    ready = True
                    deadline = time.monotonic() + seconds
                    print('ZONE PASS —', name, '• idle for', seconds, 'seconds', flush=True)
                elif kind == 11:
                    require(body and body[0] == 1, 'Map requested another transition. Stopping.')
                    udp.send(frame(seq, ack, struct.pack('<BBHHH', 13, 4, seq, 1, 0), codec))
                    print('LOGOUT reply received and acknowledged.')
                    require(ready, 'Zone entry unconfirmed.')
                    return
            if time.monotonic() >= deadline:
                if leaving or not logged:
                    raise Failure('No confirmed departure. Allow server timeout before reconnecting.')
                leaving = True
                deadline = time.monotonic() + 45
                print('Requesting normal logout…', flush=True)
                payload = struct.pack('<BBHHH', 0xe7, 4, seq, 1, 1)
            request = frame(seq, ack, payload, codec)
            time.sleep(0.25)


def handoff(data, view, cid, name, token, seed, trial):
    table, codes, seconds = trial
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
    visit(port, cid, name, codec, codes, seconds)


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
    parser.add_argument('--seconds', type=int, default=60)
    args = parser.parse_args()
    trial = None
    if args.enter is not None:
        require(1 <= args.seconds <= 3600, 'Use 1 to 3600 seconds.')
        print('Checking local LandSandBoat resources at', args.source)
        trial = (*resources(args.source), args.seconds)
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
