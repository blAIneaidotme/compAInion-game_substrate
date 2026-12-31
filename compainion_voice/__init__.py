"""Transport-independent, explicit push-to-talk voice turns. No gameplay permissions."""
from dataclasses import dataclass
from typing import AsyncIterator, Protocol

RATE = 48000
SAMPLES = 960
FRAME = SAMPLES * 2
MAX_FRAMES = 400


@dataclass(frozen=True)
class Packet:
    source: str
    sequence: int
    pcm: bytes
    end: bool


class Transport(Protocol):
    """Authenticated one-room session. PCM is mono signed 16-bit little endian."""
    @property
    def connected(self) -> bool: ...
    async def receive(self) -> Packet: ...
    async def send(self, frames: AsyncIterator[bytes]) -> None: ...
    async def close(self) -> None: ...


class Turns:
    """One active speaker. Discard entire broken, overlong and overlapping turns."""
    def __init__(self, source):
        self.source = source
        self.last = -1
        self.deadline = 0.
        self.parts = []
        self.blocked = False

    def feed(self, packet, now, muted=False):
        if packet.source != self.source or packet.sequence <= self.last:
            return None
        if (muted or len(packet.pcm) != FRAME or len(self.parts) >= MAX_FRAMES
                or (self.parts and (now > self.deadline or packet.sequence != self.last + 2))):
            self.blocked = True
            self.parts.clear()
        self.last = packet.sequence
        self.deadline = now + .65
        if not self.blocked:
            self.parts.append(packet.pcm)
        if packet.end:
            result = b''.join(self.parts) if len(self.parts) >= 10 else None
            self.parts.clear()
            self.blocked = False
            return result

    def expire(self, now):
        if self.parts and now > self.deadline:
            self.parts.clear()
            self.blocked = True
