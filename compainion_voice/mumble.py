"""Private Mumble 1.5 adapter. Use the server's TCP tunnel for Opus audio."""
import asyncio
import hashlib
from pathlib import Path
import ssl
import struct
import time

import Mumble_pb2 as control
import MumbleUDP_pb2 as media
import opuslib_next as opus

from . import FRAME, MAX_FRAMES, Packet, RATE, SAMPLES

ROOM = Path.home() / '.local/share/cgs-voice/room'
PEER = {'Operator': 'Guard', 'Guard': 'Operator'}
HEADER = struct.Struct('!HI')


def fingerprint(name):
    der = ssl.PEM_cert_to_DER_cert((ROOM / (name + '.pem')).read_text())
    # UserState.hash is Mumble's certificate identifier, not a voice biometric.
    return hashlib.sha1(der).hexdigest()


class Mumble:
    def __init__(self, identity):
        self.identity = identity
        self.peer = PEER[identity]
        self.pin = fingerprint(self.peer)
        self.roster = {}
        self.session = None
        self.partner = None
        self.inbox = asyncio.Queue(maxsize=32)
        self.encoder = opus.Encoder(RATE, 1, opus.APPLICATION_VOIP)
        self.encoder.bitrate = 32000
        self.decoder = opus.Decoder(RATE, 1)
        self.number = 0
        self.busy = False
        self.reader_task = None
        self.writer = None

    @property
    def connected(self):
        return (self.session is not None and self.partner is not None
                and self.reader_task is not None and not self.reader_task.done())

    async def _write(self, kind, data):
        self.writer.write(HEADER.pack(kind, len(data)) + data)
        await asyncio.wait_for(self.writer.drain(), 1)

    async def connect(self):
        ctx = ssl.create_default_context(cafile=str(ROOM / 'server.pem'))
        ctx.load_cert_chain(ROOM / (self.identity + '.pem'), ROOM / (self.identity + '.key'))
        self.reader, self.writer = await asyncio.wait_for(
            asyncio.open_connection('127.0.0.1', 64748, ssl=ctx), 4)
        try:
            await self._write(0, control.Version(version_v1=0x10500,
                              version_v2=(1 << 48) | (5 << 32), release='CGS Voice').SerializeToString())
            auth = control.Authenticate(username=self.identity, opus=True,
                                        password=(ROOM / 'password').read_text().strip(),
                                        client_type=int(self.identity == 'Guard'))
            await self._write(2, auth.SerializeToString())
            self.reader_task = asyncio.create_task(self._listen())
            async with asyncio.timeout(5):
                while self.session is None:
                    self.check()
                    await asyncio.sleep(.01)
        except BaseException:
            await self.close()
            raise

    def check(self):
        if self.reader_task.done():
            self.reader_task.result()
            raise ConnectionError('room closed')

    def _presence(self, state):
        if not state.HasField('session'):
            raise ValueError('unattributed roster')
        user = self.roster.setdefault(state.session, control.UserState())
        user.MergeFrom(state)
        if user.channel_id or user.recording or user.name not in PEER:
            raise PermissionError('unexpected participant or room')
        if user.name == self.peer:
            if user.hash != self.pin or self.partner not in (None, user.session):
                raise PermissionError('unexpected peer credential')
            self.partner = user.session

    async def _listen(self):
        ping = time.monotonic()
        while True:
            if time.monotonic() >= ping:
                await self._write(3, control.Ping(timestamp=time.monotonic_ns()).SerializeToString())
                ping = time.monotonic() + 5
            try:
                header = await asyncio.wait_for(self.reader.readexactly(6), 5)
            except TimeoutError:
                continue
            kind, size = HEADER.unpack(header)
            if size > 131072:
                raise ValueError('oversized message')
            data = await asyncio.wait_for(self.reader.readexactly(size), 3)
            if kind == 4:
                raise PermissionError('Mumble rejected login')
            if kind == 5:
                self.session = control.ServerSync.FromString(data).session
            elif kind == 9:
                self._presence(control.UserState.FromString(data))
            elif kind == 8:
                raise ConnectionError('room membership changed')
            elif kind == 1 and self.connected and data[:1] == b'\0':
                msg = media.Audio.FromString(data[1:])
                if (msg.sender_session != self.partner or msg.context or not msg.opus_data
                        or len(msg.opus_data) > 1275):
                    continue
                pcm = self.decoder.decode(msg.opus_data, SAMPLES)
                self.inbox.put_nowait(Packet(self.peer, msg.frame_number, pcm, msg.is_terminator))

    async def receive(self):
        while True:
            self.check()
            try:
                return await asyncio.wait_for(self.inbox.get(), .2)
            except TimeoutError:
                continue

    async def send(self, frames):
        if self.busy or not self.connected:
            raise ConnectionError('room not ready')
        self.busy = True
        try:
            next_at = time.monotonic()
            count = 0
            async for pcm in frames:
                if len(pcm) != FRAME or count >= MAX_FRAMES - 1:
                    raise ValueError('invalid or oversized turn')
                await asyncio.sleep(max(0, next_at - time.monotonic()))
                await self._frame(pcm, False)
                next_at = max(next_at, time.monotonic() - .003) + .020
                count += 1
            if count:
                await self._frame(bytes(FRAME), True)
        finally:
            self.busy = False

    async def _frame(self, pcm, end):
        self.check()
        msg = media.Audio(target=0, frame_number=self.number, is_terminator=end,
                          opus_data=self.encoder.encode(pcm, SAMPLES))
        self.number += 2
        await self._write(1, b'\0' + msg.SerializeToString())

    async def close(self):
        if self.reader_task:
            self.reader_task.cancel()
            await asyncio.gather(self.reader_task, return_exceptions=True)
        if self.writer:
            self.writer.close()
            try:
                await asyncio.wait_for(self.writer.wait_closed(), 2)
            except (TimeoutError, OSError):
                pass
