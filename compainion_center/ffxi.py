"""FFXI catalog projection and an isolated, in-memory controller training ground."""
from uuid import uuid4
import time

from compainion_control.ffxi import CAPABILITY_DEFINITIONS
from compainion_cognition.runtime import Declined, Observation
from tools.cognitive_benchmark import resources
from tools.formation import Actor, Player, Preference, propose
from tools.native_trust.cognitive_f1 import CODES, command
from tools.native_trust.layouts import layout
from tools.native_trust.check_governed import measure
from .catalog import Entry, Status, registry


def catalog():
    sections = dict(status='Companions', vitals='Companions', party='Companions',
                    party_leave='Companions', target='Combat', controller_modes='Governance',
                    capabilities='Diagnostics', recent_events='Diagnostics', set_follow='Movement',
                    set_party_accept='Companions', set_autoheal='Recovery',
                    set_autorest='Recovery', set_raise_accept='Recovery')
    return registry(Entry(key, op.replace('_', ' ').title(), sections[op], Status.PARTIAL,
                          'PC protocol v2 only. ' + desc, ('Individual',), 'ffxi.pc')
                    for key, op, desc, _ in CAPABILITY_DEFINITIONS)


class Rehearsal:
    inputs = ('controller', 'voice', 'text')
    label = 'Simulation verified'
    unit = 'yalms'
    enabled = frozenset('formation.' + name for name in CODES)
    members = ('Kupipi', 'Naji')

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.session = 'simulation-' + uuid4().hex
        self.revision = 1
        self.mode = ''
        self.positions = [(-2, 0, 0), (-5, 0, 0)]
        self.actors = [Actor(str(i), 'trust', str(i), 1) for i in (1, 2)]
        self.player = Player('leader', 1, (0, 0, 0), 0, 0)
        self.roster = (('1', 'healer'), ('2', 'fighter'))
        self.active = True

    def ready(self):
        return self.active

    def resources(self):
        return resources({})  # No resident model for literal selection.

    def fresh(self):
        return Observation(self.session, self.revision, self.clock(), self.roster,
                           tuple(CODES), self.active), self.mode

    def preview(self, name):
        mode, gap = divmod(CODES[name], 10)
        preferences = {self.actors[0].companion_id: Preference(priority=-1),
                       self.actors[1].companion_id: Preference(priority=1)} if name == 'roles' else {}
        batch = propose(layout(mode, gap), self.actors, self.player, revision=self.revision,
                        now=0, ttl=1, max_age=0, preferences=preferences)
        return [batch[actor] for actor in self.actors]

    def observe(self, code, slots):
        self.revision += 1
        rows = [dict(order=[1, 2], master=0, zone=1, master_xyz=[0, 0, 0],
                     rotation=0, code=code, name=name.lower(), schema='cgs.roam.1',
                     trust=i+1, slot=slots[i].slot, goal=list(slots[i].goal),
                     before=list(pos), after=list(pos), action='hold', seq=self.revision)
                for i, (name, pos) in enumerate(zip(self.members, self.positions, strict=True))]
        return measure(rows)[0] == 'settled'

    def send(self, engine, proposal, before):
        command(proposal)  # Validate the same fixed F1 command, never type it.
        live, current = self.fresh()
        if before != current or proposal.choice == current:
            raise Declined('No transition')
        slots = self.preview(proposal.choice)
        engine.authorize(proposal, live)
        self.mode = proposal.choice
        self.positions = [s.goal for s in slots]
        engine.audit.record(proposal.operation, 'operator', 'sent', revision=live.revision)
        settled = all(self.observe(CODES[self.mode], slots) for _ in range(2))
        engine.feedback(proposal, 'confirmed' if settled else 'unconfirmed', self.revision)


class IsolatedTrial:
    """Adapter for a host that owns an isolated controller stream and verified F1 Trial.

    No physical host currently supplies this binding. The rehearsal never connects to it.
    """
    inputs = ('controller',)
    label = 'F1 confirmed'
    enabled = Rehearsal.enabled

    def __init__(self, trial, owns_input, allow):
        self.trial, self.session = trial, trial.session
        self.owns_input, self.allow = owns_input, allow

    def ready(self):
        return (self.owns_input() is True and self.allow(self.session) is True
                and self.trial.session == self.session)

    def resources(self):
        return resources({})

    def fresh(self):
        if not self.ready():
            raise Declined('No isolated controller session')
        return self.trial.fresh()

    def send(self, engine, proposal, before):
        if not self.ready() or not engine.policy.allowed(proposal.request):
            raise Declined('Session revoked')
        self.trial.send(engine, proposal, before)
