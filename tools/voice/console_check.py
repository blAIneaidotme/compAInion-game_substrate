"""Hidden desktop smoke check with fake sound devices and a real Mumble round trip."""
import asyncio
from pathlib import Path
import sys
from unittest.mock import patch

from compainion_voice.desktop import Console, Mumble
from compainion_voice.guard import CHECK, Services


async def check(models, binary):
    ui = Console(Mumble('Operator'))
    ui.window.withdraw()
    played = []
    with_services = Services(models, binary)
    try:
        sample = with_services.speech.speak('Guard, radio check.')
        async def fake_device(name, *args, **kwargs):
            if name == 'parec':
                class Source:
                    stdout = asyncio.StreamReader()
                    returncode = 0
                Source.stdout.feed_data(sample + bytes(1920*12))
                async def release():
                    while len(Source.stdout._buffer) > 1920*5:
                        await asyncio.sleep(.01)
                    ui.release()
                asyncio.create_task(release())
                return Source
            if name == 'pacat':
                class Sink:
                    returncode = 0
                    async def communicate(self, pcm):
                        played.append(len(pcm))
                return Sink()
            raise ValueError(name)

        async def exercise():
            while ui.talk['state'] != 'normal':
                await asyncio.sleep(.04)
            ui.press(None)
            while ui.waiting:
                await asyncio.sleep(.04)
            try:
                if (len(played) != 1 or played[0] < 24000
                        or CHECK not in ui.transcript['text'] or ui.held):
                    raise RuntimeError('desktop fixture failed')
                print('Operator → Guard → Operator, mic released, one decoded reply', played[0])
            finally:
                ui.close()

        with patch('compainion_voice.desktop.Services', return_value=with_services), \
                patch('asyncio.create_subprocess_exec', fake_device):
            async with asyncio.timeout(30):
                await asyncio.gather(ui.run(models, binary), exercise())
    finally:
        with_services.close()


if __name__ == '__main__':
    asyncio.run(check(*map(Path, sys.argv[1:])))
