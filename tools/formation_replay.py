"""Purely offline ownership checks. A selection is a prediction, never an operation."""
from dataclasses import dataclass, replace
from enum import Enum
from math import dist

from tools.formation import Actor, Player, Request, XYZ, finite, point


class Owner(Enum):
    NATIVE_AI = 'native AI'
    PC_FOLLOW = 'controller follow'
    COMBAT = 'combat'
    CAST = 'casting or healing'
    RECOVERY = 'recovery or rest'
    SCRIPT = 'scripted movement'
    EMERGENCY = 'emergency'
    STOP = 'explicit stop'
    UNKNOWN = 'unavailable'


@dataclass(frozen=True)
class Capability:
    baseline: Owner
    route_source: str
    observations: frozenset[str]


# Neither adapter can issue movement. A PC route can only be supplied by a fixture.
CAPABILITIES = {
    'trust': Capability(Owner.NATIVE_AI, 'native_path', frozenset({'predecessor', 'path_result'})),
    'pc': Capability(Owner.PC_FOLLOW, 'simulated_route', frozenset({'follow', 'selected_payload'})),
}


@dataclass(frozen=True)
class Route:
    request: Request
    source: str
    status: str
    endpoint: XYZ | None
    at: float


@dataclass(frozen=True)
class Snapshot:
    """One coherent fixture sample. Only independent pose observations count."""
    actor: Actor | None
    player: Player | None
    revision: int
    owner: Owner
    xyz: XYZ | None
    observed_at: float
    route: Route | None
    connected: bool = True
    pose_source: str = 'unknown'


class Replay:
    """One actor binding. Call review again at the simulated dispatch boundary."""

    def __init__(self, actor: Actor, max_age: float):
        if actor.kind not in CAPABILITIES or not finite(max_age) or max_age < 0:
            raise ValueError('unknown actor type or invalid freshness window')
        self.actor = actor
        self.capability = CAPABILITIES[actor.kind]
        self.max_age = max_age
        self.selected = None
        self._current = None
        self._last_sample = None
        self._retired = 0
        self._last_time = self._last_selection = float('-inf')

    def cancel(self, revision):
        """Retire this generation and earlier ones, including work awaiting selection."""
        self._retired = max(self._retired, revision)
        if self._current and self._current.revision <= self._retired:
            self._current = self.selected = self._last_sample = None

    def _blocker(self, req, sample, now):
        if not finite(now, req.issued, req.expires) or now < self._last_time or now < req.issued:
            return 'invalid time'
        if now >= req.expires:
            return 'expired'
        if sample is None or sample.connected is not True:
            return 'disconnected'
        if sample.actor != self.actor or sample.revision != req.revision:
            return 'binding changed'
        if sample.owner is not self.capability.baseline:
            return 'protected'
        player = sample.player
        if (not player or not finite(player.observed_at)
                or replace(player, observed_at=req.player.observed_at) != req.player
                or not req.player.observed_at <= player.observed_at <= now
                or now - player.observed_at > self.max_age):
            return 'reference changed or stale'
        if (sample.pose_source != 'observed' or not point(sample.xyz)
                or not finite(sample.observed_at) or not 0 <= now - sample.observed_at <= self.max_age):
            return 'unverified position'
        route = sample.route
        if not route or route.request != req or not finite(route.at) or not (
                req.issued <= route.at <= now and now - route.at <= self.max_age):
            return 'missing or stale route'
        prior = self._last_sample
        if prior and (sample.observed_at < prior.observed_at or route.at < prior.route.at
                      or player.observed_at < prior.player.observed_at):
            return 'reversed evidence'
        if route.source != self.capability.route_source:
            return 'unsupported'
        if route.status != 'complete' or route.endpoint != req.goal or not point(route.endpoint):
            return req.layout.obstruction  # replan is advice only
        return None

    def review(self, req: Request | None, sample: Snapshot | None, now: float):
        if req is None:  # Native or an actor omitted from the new plan
            if self._current:
                self.cancel(self._current.revision)
            return 'baseline'
        if req.actor != self.actor:
            return 'wrong actor'
        if req.revision <= self._retired:
            return 'retired'
        if self._current and self._current.revision == req.revision and self._current != req:
            self.cancel(req.revision)
            return 'conflict'
        self.cancel(req.revision - 1)
        self._current = req
        blocker = self._blocker(req, sample, now)
        if finite(now):
            self._last_time = max(self._last_time, now)
        if blocker:
            self.cancel(req.revision)
            return blocker

        self._last_sample = sample
        error = dist(req.goal, sample.xyz)
        if error <= req.layout.stop:
            if self.selected and sample.observed_at <= self._last_selection:
                return 'awaiting observation'
            self.cancel(req.revision)
            return 'arrived' if sample.observed_at >= req.issued else 'hold'
        if self.selected:
            return 'continue'
        if error <= req.layout.start:
            return 'hold'
        if now - self._last_selection < req.layout.cooldown:
            return 'cooldown'
        self.selected = req
        self._last_selection = now
        return 'selected'
