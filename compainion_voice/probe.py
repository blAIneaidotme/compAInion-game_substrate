"""Synthetic bidirectional audio probe. Never opens a microphone or speaker."""
import asyncio
from contextlib import asynccontextmanager
import json
import math
from pathlib import Path
import resource
import statistics
import time

import numpy as np

from . import FRAME, SAMPLES, RATE
from .mumble import Mumble


@asynccontextmanager
async def pair():
    a, b = Mumble('Operator'), Mumble('Guard')
    try:
        await b.connect()
        await a.connect()
        async with asyncio.timeout(3):
            while not (a.connected and b.connected):
                a.check()
                b.check()
                await asyncio.sleep(.01)
        yield a, b
    finally:
        await asyncio.gather(a.close(), b.close())


async def measure(sender, receiver, hz):
    sent, received, blocks = [], [], []

    async def tone():
        for i in range(100):
            x = np.arange(i*SAMPLES, (i+1)*SAMPLES)
            yield (9000*np.sin(2*np.pi*x*hz/RATE)).astype('<i2').tobytes()

    original = sender._frame
    async def tracked(data, end):
        sent.append(time.monotonic())
        await original(data, end)
    sender._frame = tracked
    async def collect():
        while True:
            packet = await receiver.receive()
            received.append(time.monotonic())
            if packet.source != sender.identity or packet.sequence != 2*len(blocks):
                raise RuntimeError('wrong identity or sequence')
            if packet.end:
                return
            blocks.append(packet.pcm)

    async with asyncio.timeout(6):
        await asyncio.gather(sender.send(tone()), collect())
    if len(blocks) != 100 or any(len(x) != FRAME for x in blocks):
        raise RuntimeError('lost audio')
    audio = np.frombuffer(b''.join(blocks), dtype='<i2')
    peak = np.argmax(abs(np.fft.rfft(audio))) * RATE / len(audio)
    if abs(hz-peak) > 1:
        raise RuntimeError('incorrect decoded frequency')
    delays = sorted((b-a)*1000 for a,b in zip(sent, received, strict=True))
    return dict(sender=sender.identity, frames=len(blocks), decoded_hz=float(peak),
                median_ms=statistics.median(delays), p95_ms=delays[math.ceil(.95*len(delays))-1],
                max_ms=max(delays))


async def main():
    async with pair() as (operator, guard):
        start, cpu = time.monotonic(), time.process_time()
        runs = await asyncio.gather(measure(operator, guard, 466), measure(guard, operator, 793))
        print(json.dumps(dict(runs=runs, seconds=time.monotonic()-start,
                             cpu_seconds=time.process_time()-cpu,
                             client_peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)))


if __name__ == '__main__':
    asyncio.run(main())
