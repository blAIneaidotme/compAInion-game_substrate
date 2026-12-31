"""Opt-in F1 host. Only an independent button confirmation can request a grant."""
import asyncio
from contextlib import closing
import os
from pathlib import Path
import subprocess
import sys
import time
import tkinter as tk

from compainion_cognition.formation import FormationPolicy
from compainion_cognition.runtime import Audit, Declined, Engine
from compainion_voice.desktop import Console
from compainion_voice.guard import Reply
from compainion_voice.mumble import Mumble
from compainion_voice.review import VoiceReview, confirmed_reply
from tools.cognitive_benchmark import resources
from tools.native_trust.cognitive_f1 import F1, PROFILES, Trial, verified_window


class SessionPolicy(FormationPolicy):
    def __init__(self, session, permitted):
        super().__init__(session, ['guard'])
        self.permitted = permitted

    def allowed(self, req):
        return super().allowed(req) if self.permitted() else {}


def submit(trace, review, ticket, services):
    trial = Trial(trace)
    previous = subprocess.check_output(['xdotool', 'getactivewindow'], text=True, timeout=2).strip()
    if not previous.isdecimal() or not review.permitted():
        raise Declined('unavailable')
    with closing(Audit(trace.parent.parent/'governed-06/evidence/voice.sqlite')) as audit:
        engine = Engine(PROFILES, {'intent': services.encoder},
                        SessionPolicy(trial.session, review.permitted), audit,
                        lambda: resources({'nomic': services.encoder}))
        engine.bank = services.bank
        try:
            subprocess.run(['xdotool', 'windowactivate', '--sync', trial.window[0]],
                           check=True, timeout=2)
            obs, before = trial.fresh()
            proposal = review.approve(ticket, engine, obs)
            trial.send(engine, proposal, before)
            return confirmed_reply(audit, proposal)
        finally:
            active = subprocess.check_output(['xdotool', 'getactivewindow'],
                                             timeout=2, text=True).strip()
            if active == trial.window[0] and verified_window() == trial.window:
                subprocess.run(['xdotool', 'windowactivate', previous], timeout=2)


class Acceptance(Console):
    def __init__(self, operator, trace):
        if trace.parent != F1/'traces' or not trace.name.startswith('cgs-f1-governed-06-'):
            raise Declined('not the isolated voice acceptance map')
        super().__init__(operator)
        self.mode.config(text='Isolated F1   •   Confirm each formation by click', fg='#ffdf9e')
        self.confirm = tk.Button(self.window, text='No pending request', state='disabled',
                                 bg='#f4ca85', fg='#16212a', font=('DejaVu Sans', 11, 'bold'))
        self.confirm.pack(before=self.mute, fill='x', pady=8)
        self.trace = trace
        self.room = None
        self.reviewer = VoiceReview(trace.name, self.permitted)

    def heard(self, heard, reply):
        if reply.choice:
            self.transcript.config(text=f'Heard  “{heard.text[:100]}”\n'
                                   f'Proposal  {reply.choice.title()} — awaiting your approval')
        else:
            super().heard(heard, reply)

    def permitted(self):
        return (self.current(self.ticket) and not self.held and self.operator.connected
                and self.room is not None and self.room.connected)

    async def review(self, reply, start, services, room):
        self.room = room
        self.expires = time.monotonic()+40
        result = 'No change confirmed, Captain.'
        try:
            ticket = self.reviewer.offer(self.ticket, self.room.peer, start, reply)
            approved = asyncio.Event()
            self.status.config(text='Check the request • Click within 10 seconds')
            self.confirm.config(text=f'Apply {ticket.choice.title()} · {ticket.spacing} yalms in F1',
                                state='normal', command=approved.set)
            try:
                await asyncio.wait_for(approved.wait(), 10)
            finally:
                self.confirm.config(state='disabled', text='No pending request', command='')
            self.status.config(text='Checking server positions • Mic off')
            result = await asyncio.to_thread(submit, self.trace, self.reviewer, ticket, services)
        except TimeoutError:
            result = 'Confirmation expired. No action taken.'
        except (Declined, OSError, ValueError, subprocess.SubprocessError):
            pass
        finally:
            self.reviewer.cancel()
        self.transcript.config(text=f'{reply.choice.title()}   •   {result}')
        return Reply(result)


if __name__ == '__main__':
    os.umask(0o077)
    models, binary, trace = map(Path, sys.argv[1:])
    Trial(trace).observe()
    asyncio.run(Acceptance(Mumble('Operator'), trace).run(models, binary))
