"""Single addressed companion. V2 may preview supported intent, never issue a grant."""
import asyncio
from contextlib import ExitStack
from dataclasses import dataclass
import re
import time

from compainion_config.model import CompanionIdentity
from compainion_cognition.local import Local
from compainion_cognition.semantic import index, rank

from . import Transport, Turns
from .speech import Recognition, Speech, frames, reserve

GUARD = CompanionIdentity('Guard', 'guard')
CHECK = 'I hear you clearly, Captain.'
REPEAT = 'Please repeat that, Captain. No action taken.'
REQUESTS = {
    'keep our healer in the rear': ('roles',),
    'give the party more room': ('columns', 'spread'),
    'spread out for extra space': ('spread',),
}
LABEL = dict(roles='healer in the rear', columns='two columns', spread='more space between us')


@dataclass(frozen=True)
class Reply:
    line: str
    request: str = ''
    choice: str = ''
    reason: str = ''


def respond(heard: Recognition | None, classify, direct=False):
    if heard is None:
        return None
    if not 0.4 <= heard.confidence <= 1:
        return Reply(REPEAT, reason='Low speech confidence')
    # Only the dedicated Operator → Guard PTT control can supply a direct address.
    text = ' '.join(heard.text.lower().split())
    match = re.fullmatch(r'guard[,.!:]? ([a-z ]+)[.!?]?', text)
    if not match and direct is True:
        match = re.fullmatch(r'([a-z ]+)[.!?]?', text)
    if not match:
        return Reply(REPEAT, reason='Unclear address or wording')
    text = match[1]
    if text == 'radio check':
        return Reply(CHECK)
    if text in ('hello', 'hello guard', 'are you there'):
        return Reply('Standing by, Captain.')
    if text not in REQUESTS:
        return Reply(REPEAT, reason='Unsupported request')
    if heard.confidence < .65:
        return Reply(REPEAT, reason='Speech confidence below 65%')
    request = text.capitalize() + '.'
    choice, score, margin = classify(request)
    if choice not in REQUESTS[text] or not (.5 <= score <= 1 and margin > 0):
        return Reply(REPEAT, reason='Intent uncertain or inconsistent')
    return Reply(f'Preview only. I suggest {LABEL[choice]}. No action taken.',
                 request, choice)


class Services:
    def __init__(self, models, binary):
        self.stack = ExitStack()
        self.speech = Speech(models)
        reserve()
        try:
            model = models / 'gguf/nomic-embed-text-v1.5.Q4_K_M.gguf'
            self.encoder = self.stack.enter_context(Local(binary, model, embeddings=True, threads=1))
            self.bank = index(self.encoder.embed)
        except BaseException:
            self.close()
            raise

    def classify(self, text):
        reserve()
        vector, = self.encoder.embed(['search_query: ' + text], timeout=2)
        return rank(self.bank, vector)

    def close(self):
        self.stack.close()


async def listen(room: Transport, source):
    turns = Turns(source)
    while True:
        try:
            packet = await asyncio.wait_for(room.receive(), .25)
        except TimeoutError:
            turns.expire(time.monotonic())
            continue
        pcm = turns.feed(packet, time.monotonic())
        if pcm:
            yield pcm
            del pcm
            del packet


async def companion(room: Transport, services, ui):
    """One request at a time. No passive listening or voice-derived gameplay authority."""
    async for pcm in listen(room, 'Operator'):
        if not ui.waiting:
            del pcm
            continue
        ticket = ui.ticket
        start = time.monotonic()
        heard = await asyncio.to_thread(services.speech.recognize, pcm)
        del pcm
        if not ui.current(ticket) or not room.connected:
            continue
        reply = await asyncio.to_thread(respond, heard, services.classify, ui.direct_guard)
        if not ui.current(ticket):
            continue
        if reply is None:
            ui.ready('No speech detected')
            continue
        ui.heard(heard, reply)
        del heard
        if reply.choice:
            reply = await ui.review(reply, start, services, room)
            start = time.monotonic()
            if not ui.current(ticket) or not room.connected:
                continue
        if not ui.audible:
            ui.ready('Voice output muted')
            continue
        audio = await asyncio.to_thread(services.speech.speak, reply.line)
        del reply
        if not ui.current(ticket) or not room.connected or time.monotonic()-start > 12:
            ui.ready('Reply expired')
            continue
        if ui.audible:
            await room.send(frames(audio))
            del audio
        else:
            ui.ready('Voice output muted')
