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


def select_character(view, data, token, records, target):
    matches = [(cid, name) for cid, name in records if name.casefold() == target.casefold()]
    require(len(matches) == 1, 'Expected exactly one matching character on this account.')
    cid, name = matches[0]
    # view_session::read_func 0x07 checks ID, name and ownership before
    # requesting the next step on the data channel. Stop at that request.
    payload = struct.pack('<I4x16s', cid, name.encode('ascii'))
    view.sendall(HEADER.pack(HEADER.size + len(payload), b'IXFF', 7, token) + payload)
    require(exact(data, 5) == bytes([2, 0, 0, 0, 0]), 'Unexpected selection response.')
    print('SELECT PASS —', name)


def lobby(identity, account, token, version, target=None):
    with connect(identity, DATA) as data:
        data.sendall(struct.pack('<B11x16s', 0xfe, token))
        with connect(identity, VIEW) as view:
            view.sendall(HEADER.pack(128, b'IXFF', 0x26, token) +
                         bytes(88) + version.encode('ascii').ljust(12, b'\0'))
            require(len(response(view, 5)) == 12, 'Invalid version response.')
            view.sendall(HEADER.pack(32, b'IXFF', 0x1f, token) + bytes(4))
            require(exact(data, 5)[0] == 1, 'Expected lobby account request.')
            data.sendall(struct.pack('<BI4s3x16s', 0xa1, account, socket.inet_aton(HOST), token))
            listing = exact(data, 328)
            records = roster(response(view, 0x20), listing)
            names = [name for _, name in records]
            print('LOBBY PASS —', ', '.join(names) if names else 'no characters')
            if target is not None:
                select_character(view, data, token, records, target)
            return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cert', type=Path)
    parser.add_argument('--client-version', default='30261204_0', help='FFXI build, defaults to the paired server revision')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--auth-only', action='store_true')
    mode.add_argument('--select', metavar='NAME', help='Check character selection then disconnect')
    args = parser.parse_args()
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
            lobby(identity, account, token, args.client_version, args.select)
    print('Disconnected. No character entered the world.')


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
