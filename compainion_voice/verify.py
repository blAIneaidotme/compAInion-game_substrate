"""Synthetic speech replay through both peers. No microphone, speaker, or game."""
import asyncio
from contextlib import closing
import json
from pathlib import Path
import resource
import sys
import time

from .guard import CHECK, REPEAT, Services, listen, respond
from .probe import pair
from .speech import frames


async def exchange(source, destination, pcm):
    turns = listen(destination, source.identity)
    try:
        async with asyncio.timeout(12):
            _, delivered = await asyncio.gather(source.send(frames(pcm)), anext(turns))
            return delivered
    finally:
        await turns.aclose()


async def main(models, binary):
    start = time.monotonic()
    with closing(Services(models, binary)) as services:
        print('startup', round(time.monotonic()-start, 3), flush=True)
        voice = services.speech
        async with pair() as (operator, guard):
            checks = []
            for text in ('Guard, radio check.', 'Guard, keep our healer in the rear.',
                         'Guard, give the party more room.', 'Guard, do not spread out.'):
                pcm = await asyncio.to_thread(voice.speak, text)
                audio = await exchange(operator, guard, pcm)
                t = time.monotonic()
                heard = await asyncio.to_thread(voice.recognize, audio)
                asr = time.monotonic()-t
                reply = await asyncio.to_thread(respond, heard, services.classify)
                if not reply:
                    raise RuntimeError('no reply')
                t = time.monotonic()
                answer = await asyncio.to_thread(voice.speak, reply.line)
                tts = time.monotonic()-t
                received = await exchange(guard, operator, answer)
                readback = await asyncio.to_thread(voice.recognize, received)
                print(json.dumps(dict(fixture=text, heard=heard.text, confidence=heard.confidence,
                                      asr=asr, reply=reply.line, tts=tts,
                                      readback=readback.text if readback else None,
                                      peak_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)),
                      flush=True)
                if not readback or (reply.line == CHECK and 'clearly' not in readback.text.lower()):
                    raise RuntimeError('empty or incorrect radio readback')
                checks.append(reply)
            if (checks[0].line != CHECK or checks[-1].line != REPEAT
                    or [r.choice for r in checks] != ['', 'roles', 'spread', '']):
                raise RuntimeError('speech fixture failed')


if __name__ == '__main__':
    asyncio.run(main(*map(Path, sys.argv[1:])))
