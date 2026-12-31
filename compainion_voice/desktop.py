"""Local operator console. The default microphone opens only during a held press."""
import asyncio
from pathlib import Path
import sys
import time
import tkinter as tk

from compainion_cognition.formation import GAPS
from . import FRAME, MAX_FRAMES
from .guard import GUARD, Services, companion, listen
from .mumble import Mumble

PCM = ('--raw', '--format=s16le', '--channels=1', '--rate=48000', '--latency-msec=40')


async def stop(process):
    if process.returncode is None:
        try:
            process.terminate()
        except ProcessLookupError:
            pass
        try:
            await asyncio.wait_for(process.wait(), 1)
        except TimeoutError:
            process.kill()
            await process.wait()


class Console:
    def __init__(self, operator):
        self.operator = operator
        self.direct_guard = True
        self.ticket = 0
        self.waiting = self.held = self.closed = False
        self.audible = True
        self.active = None
        self.expires = 0.
        self.window = w = tk.Tk()
        w.title('CGS Voice • Private room')
        w.configure(bg='#14212b', padx=24, pady=20)
        w.protocol('WM_DELETE_WINDOW', self.close)
        w.bind('<Escape>', lambda e: self.close())
        w.bind('<FocusOut>', lambda e: self.release())
        w.bind('<ButtonRelease-1>', lambda e: self.release())

        def label(text, size=11, color='#d4e2ed'):
            item = tk.Label(w, text=text, bg='#14212b', fg=color,
                            font=('DejaVu Sans', size), wraplength=420, justify='left')
            item.pack(anchor='w', pady=4)
            return item
        label('CGS   /   PRIVATE VOICE', 10, '#75d5c9')
        label(f'Operator   +   {GUARD.name}', 20, '#ffffff')
        self.mode = label('Local speech   •   Push to talk   •   Gameplay off', 10)
        self.status = label('Connecting…', 12, '#84e9ce')
        self.talk = tk.Button(w, text='Hold to talk to Guard', state='disabled', pady=12,
                              font=('DejaVu Sans', 14, 'bold'), bg='#65dac5', fg='#10202a')
        self.talk.pack(fill='x', pady=10)
        self.talk.bind('<ButtonPress-1>', self.press)
        label('Try “Radio check” or “Give the party more room.”')
        label('Uses your default microphone and output. Release within 7 seconds. '
              'No recordings saved. Escape disconnects.', 10)
        self.transcript = label('', 11, '#ffdf9e')
        self.transcript.config(height=5, anchor='nw')
        self.mute = tk.Button(w, text='Mute Guard', command=self.toggle)
        self.mute.pack(side='left')
        tk.Button(w, text='Disconnect', command=self.close).pack(side='right')

    def toggle(self):
        self.audible = not self.audible
        self.mute.config(text='Mute Guard' if self.audible else 'Unmute Guard')

    def close(self):
        self.closed = True
        self.held = False
        self.waiting = False
        self.ticket += 1

    def ready(self, text='Ready • Mic off'):
        self.waiting = False
        self.held = False
        self.status.config(text=text)
        self.talk.config(state='normal', text='Hold to talk to Guard')
        self.mute.config(state='normal')
        self.window.after(20000, self.clear, self.ticket)

    def current(self, ticket):
        return self.waiting and self.ticket == ticket and time.monotonic() < self.expires

    def clear(self, ticket):
        if ticket == self.ticket:
            self.transcript.config(text='')

    def heard(self, heard, reply):
        gap = f'  ({reply.choice.title()}, {GAPS[reply.choice]} yalms)' if reply.choice else ''
        reason = f'\n{reply.reason} ({heard.confidence:.0%})' if reply.reason else ''
        self.transcript.config(text='Heard  “' + heard.text[:90] + '”' + reason + '\nGuard  ' + reply.line + gap)
        self.status.config(text='Local response • Mic off')

    async def review(self, reply, start, services, room):
        return reply  # Standalone desktop is preview-only.

    def press(self, event):
        if self.waiting or self.closed or self.talk['state'] == 'disabled' or self.active:
            return
        self.ticket += 1
        self.waiting = self.held = True
        self.expires = time.monotonic()+23
        self.transcript.config(text='')
        self.status.config(text='Microphone on • Release to finish')
        self.mute.config(state='disabled')
        self.talk.config(text='Listening…')
        self.active = asyncio.create_task(self.capture())

    def release(self):
        if self.held:
            self.held = False
            self.status.config(text='Recognizing locally • Mic off')
            self.talk.config(state='disabled', text='Please wait')

    async def capture(self):
        mic = await asyncio.create_subprocess_exec('parec', *PCM, stdout=asyncio.subprocess.PIPE)
        start = time.monotonic()
        count = 0

        async def stream():
            nonlocal count
            while self.held and count < MAX_FRAMES-2 and time.monotonic()-start < 7:
                frame = await asyncio.wait_for(mic.stdout.readexactly(FRAME), .8)
                if not self.held:
                    break
                count += 1
                yield frame
        try:
            await self.operator.send(stream())
        finally:
            self.release()
            await stop(mic)
        if count < 9:
            self.ready('Hold longer • Mic off')

    async def playback(self):
        async for pcm in listen(self.operator, 'Guard'):
            if self.audible and self.current(self.ticket) and not self.held:
                player = await asyncio.create_subprocess_exec('pacat', '--playback', *PCM,
                                                              stdin=asyncio.subprocess.PIPE)
                try:
                    await asyncio.wait_for(player.communicate(pcm), 10)
                    if player.returncode:
                        raise RuntimeError('audio output failed')
                finally:
                    await stop(player)
                await asyncio.sleep(.4)
                self.ready()
            del pcm

    async def run(self, models, binary):
        bot = Mumble('Guard')
        tasks = []
        services = None
        try:
            self.window.update()
            self.status.config(text='Loading local speech • Mic off')
            loading = asyncio.create_task(asyncio.to_thread(Services, models, binary))
            while not loading.done():
                self.window.update()
                await asyncio.sleep(.025)
            services = loading.result()
            if self.closed:
                return
            await bot.connect()
            await self.operator.connect()
            async with asyncio.timeout(4):
                while not (bot.connected and self.operator.connected):
                    bot.check()
                    self.operator.check()
                    await asyncio.sleep(.02)
            tasks = [asyncio.create_task(companion(bot, services, self)),
                     asyncio.create_task(self.playback())]
            self.ready()
            while not self.closed:
                self.window.update()
                for task in tasks:
                    if task.done():
                        task.result()
                        raise ConnectionError('participant left')
                if self.active and self.active.done():
                    self.active.result()
                    self.active = None
                if self.waiting and time.monotonic() > self.expires:
                    raise TimeoutError('expired turn')
                await asyncio.sleep(.016)
        finally:
            self.close()
            if self.active:
                tasks.append(self.active)
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            await asyncio.gather(bot.close(), self.operator.close())
            if services:
                services.close()
            self.window.destroy()


if __name__ == '__main__':
    asyncio.run(Console(Mumble('Operator')).run(*map(Path, sys.argv[1:])))
