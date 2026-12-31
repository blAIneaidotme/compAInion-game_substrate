"""Single-owner, event-driven CGS cognition. Only host code can supply bindings/policy."""
from collections import Counter
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sqlite3
import time
from uuid import uuid4

from compainion_config.model import CompanionIdentity
from .semantic import cosine, index, rank


@dataclass(frozen=True)
class Context:
    identity: CompanionIdentity
    version: int
    voice: str
    memories: tuple[str, ...] = ()


@dataclass(frozen=True)
class Observation:
    session: str
    revision: int
    observed: float                 # monotonic, derived from source time
    roster: tuple[tuple[str, str], ...]
    choices: tuple[str, ...]        # discovered and available now
    ready: bool


@dataclass(frozen=True)
class Request:
    owner: str
    observation: Observation
    text: str
    autonomous: bool = False


@dataclass(frozen=True)
class Proposal:
    operation: str
    request: Request
    choice: str
    spacing: int
    expires: float


@dataclass(frozen=True)
class Budget:
    calls: int = 24
    per_owner: int = 16
    min_available: int = 4096
    max_rss: int = 768
    max_pending: int = 8


class Declined(Exception):
    """No grant. Callers must never synthesize a fallback action."""


class Audit:
    """Separate private trial ledger. No raw prompts, memory, game IDs or responses."""
    def __init__(self, path):
        path = Path(path)
        if path.parent.stat().st_mode & 0o077 or path.is_symlink():
            raise ValueError('use a private audit directory')
        self.db = sqlite3.connect(path)
        self.db.execute('''CREATE TABLE IF NOT EXISTS event(
            id INTEGER PRIMARY KEY, operation TEXT, at REAL, owner TEXT, state TEXT,
            detail TEXT, UNIQUE(operation, state))''')

    def record(self, op, owner, state, **details):
        with self.db:
            self.db.execute('INSERT INTO event VALUES(NULL,?,?,?,?,?)',
                            (op, time.time(), owner, state, json.dumps(details, allow_nan=False)))

    def close(self):
        self.db.close()


def current(obs, now):
    return (obs.ready is True and bool(obs.session) and type(obs.revision) is int
            and obs.revision > 0 and 0 <= now - obs.observed <= 2
            and len(obs.roster) >= 2 and len({i for i, _ in obs.roster}) == len(obs.roster)
            and all(i and role for i, role in obs.roster))


def same_state(old, new, now):
    return (current(new, now) and old.session == new.session and old.revision <= new.revision
            and old.observed <= new.observed and old.roster == new.roster
            and old.choices == new.choices)


class Engine:
    """Serial scheduler. The host owns observations, policy, measurement and dispatch."""
    def __init__(self, contexts, routes, policy, audit, measure, budget=Budget(), clock=time.monotonic):
        self.contexts = {}
        for ctx in contexts:
            key = ctx.identity.companion_id
            if key in self.contexts or ctx.version < 1 or not isinstance(ctx.memories, tuple):
                raise ValueError('invalid or duplicate context')
            self.contexts[key] = ctx
        self.routes = dict(routes)
        self.policy, self.audit, self.measure = policy, audit, measure
        self.budget, self.clock = budget, clock
        self.calls = Counter()
        self.queue = {}
        self.grants = {}
        self.inflight = {}
        self.bank = None
        self.busy = False

    def capabilities(self):
        return {role: (service.model, frozenset(service.capabilities))
                for role, service in self.routes.items()}

    def resources(self):
        usage = self.measure()
        if not (usage['available'] >= self.budget.min_available and
                0 <= usage['rss'] <= self.budget.max_rss and usage['swapped'] == 0):
            raise Declined('resource limit')
        return usage

    def _infer(self, owner, role, capability, call):
        if owner not in self.contexts or role not in self.routes:
            raise Declined('unassigned')
        service = self.routes[role]
        if self.busy or capability not in service.capabilities:
            raise Declined('unavailable')
        if self.calls.total() >= self.budget.calls or self.calls[owner] >= self.budget.per_owner:
            raise Declined('budget')
        before = self.resources()
        op = uuid4().hex
        self.audit.record(op, owner, 'reserved', role=role, model=service.model,
                          profile=self.contexts[owner].version, **before)
        self.busy = True
        self.calls[owner] += 1
        start = self.clock()
        try:
            value, stats = call(service)
            after = self.resources()
            self.audit.record(op, owner, 'measured', elapsed=self.clock()-start,
                              timings=stats, **after)
            return value
        except Exception as exc:
            self.audit.record(op, owner, 'failed', fault=type(exc).__name__)
            raise Declined('inference failed') from exc
        finally:
            self.busy = False

    def _embed(self, owner, role, texts, timeout=2):
        return self._infer(owner, role, 'embed',
                           lambda s: (s.embed(texts, timeout=timeout), {'items': len(texts)}))

    def prepare(self, owner, *, paced=False):
        if self.bank is None:
            def encode(texts):
                if not paced:
                    return self._embed(owner, 'intent', texts, timeout=8)
                vectors = []
                for i in range(0, len(texts), 6):
                    vectors.extend(self._embed(owner, 'intent', texts[i:i+6]))
                    time.sleep(.5)
                return vectors
            self.bank = index(encode)

    def recall(self, owner, question):
        ctx = self.contexts.get(owner)
        if not ctx or not ctx.memories or len(ctx.memories) > 32:
            raise Declined('no scoped memories')
        query, *items = self._embed(owner, 'memory', ['search_query: ' + question] +
                                    ['search_document: ' + t for t in ctx.memories])
        best = max(range(len(items)), key=lambda i: cosine(query, items[i]))
        return ctx.memories[best]

    def _choose(self, owner, role, capability, prompt, options):
        raw = self._infer(owner, role, capability,
                          lambda s: s.generate(prompt, options, limit=32,
                                               timeout=5 if role == 'dialogue' else 2))
        try:
            pairs = json.loads(raw, object_pairs_hook=lambda items: tuple(items))
        except (TypeError, ValueError) as exc:
            raise Declined('malformed response') from exc
        for value in options:
            if pairs == (('choice', value),):
                return value
        raise Declined('unsupported response')

    def reply(self, owner, options):
        if owner not in self.contexts:
            raise Declined('unknown identity')
        return self._choose(owner, 'dialogue', 'reply', self.contexts[owner].voice +
                            ' Choose a short acknowledgement.', options)

    def submit(self, request):
        owner = request.owner
        op = uuid4().hex
        if owner not in self.contexts:
            raise Declined('unknown identity')
        self.audit.record(op, owner, 'received', revision=request.observation.revision,
                          autonomous=request.autonomous)
        if (not current(request.observation, self.clock()) or not self.policy.allowed(request)
                or len(self.queue) + len(self.grants) >= self.budget.max_pending):
            self.audit.record(op, owner, 'rejected')
            raise Declined('inadmissible event')
        # A newer explicit direction supersedes proposals for the same party.
        for pending in (self.queue, self.grants):
            for key, item in list(pending.items()):
                prev = item.request if isinstance(item, Proposal) else item
                if prev.observation.session != request.observation.session:
                    continue
                if (prev.observation.revision > request.observation.revision or
                        (request.autonomous and not prev.autonomous)):
                    self.audit.record(op, owner, 'rejected')
                    raise Declined('lower priority')
                del pending[key]
                self.audit.record(key, prev.owner, 'superseded')
        self.queue[op] = request
        return op

    def next(self):
        if not self.queue:
            raise Declined('empty')
        op = min(self.queue, key=lambda k: self.queue[k].autonomous)
        req = self.queue.pop(op)
        owner, obs = req.owner, req.observation
        try:
            allowed = self.policy.allowed(req)
            if not current(obs, self.clock()) or not allowed:
                raise Declined('expired or revoked')
            if 'embed' in self.capabilities().get('intent', ('', ()))[1]:
                if not self.bank:
                    raise Declined('index unavailable')
                vector, = self._embed(owner, 'intent', ['search_query: ' + req.text])
                choice, score, margin = rank(self.bank, vector)
                if not (score >= .5 and margin > 0):
                    raise Declined('uncertain')
            else:
                choice = self._choose(owner, 'intent', 'select', req.text, obs.choices)
            if choice not in allowed or not current(obs, self.clock()):
                raise Declined('stale or inconsistent proposal')
            proposal = Proposal(op, req, choice, allowed[choice], obs.observed + 2)
            self.audit.record(op, owner, 'suggested' if req.autonomous else 'validated',
                              choice=choice, spacing=proposal.spacing, model=self.routes['intent'].model)
            if not req.autonomous:
                self.grants[op] = proposal
            return proposal
        except Exception as exc:
            self.audit.record(op, owner, 'declined', fault=type(exc).__name__)
            raise Declined('no valid proposal') from exc

    def authorize(self, proposal, live):
        """Consume once, immediately before a trusted adapter sends its fixed action."""
        if self.grants.pop(proposal.operation, None) is not proposal:
            raise Declined('no matching grant')
        req = proposal.request
        now = self.clock()
        if (req.autonomous or now > proposal.expires or not same_state(req.observation, live, now)
                or self.policy.allowed(req).get(proposal.choice) != proposal.spacing
                or live.session in self.inflight):
            self.audit.record(proposal.operation, req.owner, 'rejected')
            raise Declined('stale, busy or revoked')
        self.resources()
        self.audit.record(proposal.operation, req.owner, 'authorized', revision=live.revision)
        self.inflight[live.session] = proposal

    def feedback(self, proposal, result, revision):
        session = proposal.request.observation.session
        if (self.inflight.get(session) is not proposal or
                result not in ('confirmed', 'unconfirmed', 'send_failed') or
                (result == 'confirmed' and revision <= proposal.request.observation.revision)):
            raise Declined('invalid outcome')
        self.audit.record(proposal.operation, proposal.request.owner, result, revision=revision)
        del self.inflight[session]
