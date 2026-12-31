"""One explicit request boundary. A host binds a trusted input source and an adapter."""
from dataclasses import dataclass
import subprocess
import json
import time
from uuid import uuid4

from compainion_cognition.formation import FormationPolicy
from compainion_cognition.runtime import Context, Declined, Engine, Request
from compainion_config.model import CompanionIdentity
from .catalog import PHRASES, Status, parse


@dataclass(frozen=True)
class Selection:
    command: str
    scope: str
    session: str
    sequence: int
    created: float


@dataclass(frozen=True)
class Result:
    status: str
    command: str
    message: str


class Literal:
    """Use the existing selector contract without loading a language model."""
    model = 'explicit-formation-v1'
    capabilities = {'select'}

    def generate(self, prompt, choices, **_):
        for name, text in PHRASES.items():
            if prompt == text and name in choices:
                return json.dumps({'choice': name}), {}
        raise Declined('Unknown selection')


class Policy(FormationPolicy):
    def __init__(self, adapter, permitted):
        super().__init__(adapter.session, ('operator',))
        self.adapter, self.permitted = adapter, permitted

    def allowed(self, req):
        if not self.permitted() or not self.adapter.ready():
            return {}
        return super().allowed(req)


class Gateway:
    """One per trusted local session. No conversation, generated text or network ingress."""
    def __init__(self, catalog, adapter, audit, permitted, clock=time.monotonic):
        self.catalog, self.adapter, self.audit = catalog, adapter, audit
        self.clock, self.permitted = clock, permitted
        self.last = {}
        self.current_input = None
        self.engine = Engine([Context(CompanionIdentity('Operator', 'operator'), 1, '')],
                             {'intent': Literal()}, Policy(adapter, self.allowed), audit,
                             adapter.resources, clock=clock)

    def allowed(self):
        return (self.current_input is not None and self.permitted()
                and self.current_input())

    def bind(self, source, authenticated, *, prefix='Party'):
        # Only the owning host creates a binding. No caller-supplied identity on a command.
        if source not in ('controller', 'text', 'voice') or source not in self.adapter.inputs:
            raise Declined('Untrusted input channel')

        def submit(event, *, confidence=None):
            if self.current_input is not None:
                raise Declined('Request in progress')
            op = uuid4().hex
            command = ''
            proposal = None
            # Keep host credentials, session and input age live through grant consumption.
            def still_current():
                return (authenticated() is True and event.session == self.adapter.session
                        and type(event.created) in (int, float)
                        and 0 <= self.clock()-event.created <= 2)
            self.current_input = still_current
            try:
                if (not still_current() or not self.permitted() or not self.adapter.ready()
                        or type(event.sequence) is not int or event.sequence <= self.last.get(source, 0)
                        or not isinstance(event.command, str)):
                    raise Declined('Stale or unavailable input')
                self.last[source] = event.sequence
                if source == 'voice' and (type(confidence) not in (float, int)
                                         or not .65 <= confidence <= 1):
                    raise Declined('Uncertain speech')
                key = event.command if source == 'controller' else parse(
                    event.command, self.catalog, prefix=prefix)
                entry = self.catalog.get(key)
                if not entry:
                    raise Declined('Unknown order')
                command = entry.id
                name = command.removeprefix('formation.')
                if (command != 'formation.' + name or name not in PHRASES
                        or entry.status != Status.VERIFIED or event.scope != 'Party'
                        or event.scope not in entry.scopes or entry.permission != 'party.formation'
                        or command not in self.adapter.enabled):
                    raise Declined('No executable binding')
                self.audit.record(op, 'operator', 'selected', command=command, source=source)
                obs, before = self.adapter.fresh()
                if (not still_current()
                        or obs.session != event.session or obs.session != self.engine.policy.session):
                    raise Declined('Session changed')
                if self.engine.queue or self.engine.grants or self.engine.inflight:
                    raise Declined('Busy')
                run = self.engine.submit(Request('operator', obs, PHRASES[name]))
                proposal = self.engine.next()
                if (proposal.operation != run or proposal.choice != name or
                        proposal.spacing != entry.gap or not still_current()):
                    raise Declined('Selection changed')
                self.audit.record(op, 'operator', 'linked', operation_id=run)
                self.adapter.send(self.engine, proposal, before)
                states = [row[0] for row in self.audit.db.execute(
                    'SELECT state FROM event WHERE operation=? AND owner=? ORDER BY id',
                    (run, 'operator'))]
                if states != ['received', 'validated', 'authorized', 'sent', 'confirmed']:
                    raise Declined('Missing outcome')
                return Result('confirmed', command, self.adapter.label + ' · ' + entry.title)
            except (Declined, OSError, ValueError, subprocess.SubprocessError):
                status = 'declined'
                if proposal:
                    self.engine.grants.pop(proposal.operation, None)
                    if self.audit.db.execute(
                            "SELECT 1 FROM event WHERE operation=? AND state='authorized'",
                            (proposal.operation,)).fetchone():
                        status = 'unconfirmed'
                        session = proposal.request.observation.session
                        if self.engine.inflight.get(session) is proposal:
                            self.engine.feedback(proposal, status, proposal.request.observation.revision)
                self.audit.record(op, 'operator', status, command=command, source=source)
                return Result(status, command, status.title() + ' · Check session and permissions')
            finally:
                self.current_input = None
        return submit
