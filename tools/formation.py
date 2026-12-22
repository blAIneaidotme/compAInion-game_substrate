"""Offline formation proposals. No controller, transport, persistence or game access."""
import math
from dataclasses import dataclass


XYZ = tuple[float, float, float]


def finite(*values):
    return all(type(x) in (int, float) and math.isfinite(x) for x in values)


def point(value):
    return isinstance(value, tuple) and len(value) == 3 and finite(*value)


@dataclass(frozen=True)
class Actor:
    companion_id: str
    kind: str
    session: str  # PC session or Trust spawn binding
    zone: int


@dataclass(frozen=True)
class Player:
    identity: str
    zone: int
    xyz: XYZ
    heading: float  # radians from +X toward +Z
    observed_at: float


@dataclass(frozen=True)
class Layout:
    """Fixture values only. Offsets are (right, up, back) in the player frame."""
    shape: str
    gap: float = 3
    minimum: float = 1
    maximum: float = 300  # pairwise companion limit
    radius: float = 300
    distance: float | None = None  # first row or arc centerline
    offset: XYZ = (0, 0, 0)
    rotation: float = 0
    arc_degrees: float = 60
    slots: tuple[XYZ, ...] = ()  # custom offsets in gap units
    role_slots: tuple[tuple[str, int], ...] = ()
    role_weight: float = 1
    start: float = 0.5
    stop: float = 0.1
    cooldown: float = 0.5
    obstruction: str = 'hold'
    version: int = 1


PRESETS = {
    'Single File': Layout('file'),
    'Two Columns': Layout('columns'),
    'Arc': Layout('arc'),
    'Close': Layout('columns', gap=2),
    'Spread': Layout('arc', gap=5),
    'Native': Layout('native'),
}


@dataclass(frozen=True)
class Preference:
    # Player constraints are applied before optional personal and role scores.
    required_slot: int | None = None
    offset: XYZ = (0, 0, 0)
    priority: int = 0
    role: str = ''
    preferred_slot: int | None = None
    player_distance: float | None = None
    peer: str | None = None
    peer_distance: float = 0
    personal_space: float = 0
    weight: float = 1


@dataclass(frozen=True)
class Request:
    actor: Actor
    player: Player
    revision: int
    slot: int
    goal: XYZ
    issued: float
    expires: float
    layout: Layout


def _validate(c, actors, player, prefs):
    if (c.shape not in {'file', 'columns', 'arc', 'custom', 'native'}
            or c.obstruction not in ('hold', 'replan')
            or not finite(c.minimum, c.maximum, c.gap, c.radius, c.rotation,
                          c.arc_degrees, c.role_weight, c.start, c.stop, c.cooldown)
            or not 0 < c.minimum <= c.gap <= c.maximum or c.radius < c.minimum
            or not 0 < c.arc_degrees <= 180 or not point(c.offset)
            or not 0 <= c.stop < c.start or min(c.cooldown, c.role_weight) < 0
            or (c.distance is not None and (not finite(c.distance) or c.distance < 0))):
        raise ValueError('invalid formation configuration')
    if c.shape == 'custom':
        if len(c.slots) < len(actors) or not all(map(point, c.slots)):
            raise ValueError('insufficient or invalid custom slots')
    elif c.slots:
        raise ValueError('custom offsets require custom shape')
    if (len(dict(c.role_slots)) != len(c.role_slots)
            or any(not role or type(i) is not int or i < 0 for role, i in c.role_slots)):
        raise ValueError('invalid role policy')
    ids = {a.companion_id for a in actors}
    bindings = {(a.kind, a.session) for a in actors}
    if (len(ids) != len(actors) or len(bindings) != len(actors)
            or player.identity in ids or not player.identity or type(player.zone) is not int
            or any(not a.companion_id or not a.session or a.zone != player.zone
                   or a.kind not in ('trust', 'pc') for a in actors)):
        raise ValueError('ambiguous or invalid roster')
    for p in prefs.values():
        if (not isinstance(p, Preference) or not point(p.offset) or type(p.priority) is not int
                or any(i is not None and (type(i) is not int or i < 0)
                       for i in (p.required_slot, p.preferred_slot))
                or not finite(p.weight, p.peer_distance, p.personal_space)
                or min(p.weight, p.peer_distance, p.personal_space) < 0
                or (p.player_distance is not None
                    and (not finite(p.player_distance) or p.player_distance < 0))):
            raise ValueError('invalid preference')


def _offset(c, i, count):
    g = c.gap
    first = g if c.distance is None else c.distance
    if c.shape == 'file':
        return 0, 0, first + i * g
    if c.shape == 'columns':
        return (i % 2 - .5) * g, 0, first + i // 2 * g
    if c.shape == 'custom':
        x, y, b = c.slots[i]
        return g * x, g * y, g * b + (c.distance or 0)
    if count == 1:
        return 0, 0, first
    step = math.radians(c.arc_degrees) / (count - 1)
    angle = (i - (count - 1) / 2) * step
    if step / 2 == 0:
        raise ValueError('arc angle too small')
    radius = max(g, g / (2 * math.sin(step / 2)))
    shift = 0 if c.distance is None else first - radius
    return radius * math.sin(angle), 0, radius * math.cos(angle) + shift


def propose(layout, actors, player, *, revision, now, ttl, max_age, preferences=None, previous=None):
    """Validate the whole group before emitting any advisory requests. Slots are zero-based."""
    if type(layout.version) is not int or layout.version != 1:
        raise ValueError('unsupported layout version')
    if layout.shape == 'native':
        return {}
    if (not isinstance(player, Player) or not point(player.xyz)
            or not finite(player.heading, player.observed_at, now, ttl, max_age)
            or not finite(now + ttl) or not 0 <= now - player.observed_at <= max_age
            or now + ttl <= now or type(revision) is not int or revision < 1):
        raise ValueError('missing or stale player, revision or time')
    actors = tuple(actors)
    if any(not isinstance(a, Actor) for a in actors):
        raise ValueError('missing actor')
    prefs = {a: (preferences or {}).get(a.companion_id, Preference()) for a in actors}
    _validate(layout, actors, player, prefs)
    roles = dict(layout.role_slots)
    angle = math.remainder(player.heading, math.tau) + math.remainder(layout.rotation, math.tau)
    cos, sin = math.cos(angle), math.sin(angle)
    offsets = [_offset(layout, i, len(actors)) for i in range(len(actors))]
    free = set(range(len(actors)))
    previous = previous or {}
    # Allow only rounding at the minimum, e.g. adjacent chords on a rotated arc.
    minimum = layout.minimum * (1 - 1e-12)
    placed = {}
    slots = {}

    def order(a):
        p = prefs[a]
        return (p.required_slot is None, -p.priority, p.role not in roles,
                p.preferred_slot is None, p.peer is not None, a not in previous, a.companion_id)

    for actor in sorted(actors, key=order):
        p = prefs[actor]
        old = previous.get(actor)
        options = []
        for i in free:
            if p.required_slot is not None and i != p.required_slot:
                continue
            x, y, b = (sum(v) for v in zip(offsets[i], layout.offset, p.offset))
            px, py, pz = player.xyz
            goal = (px - b*cos - x*sin, py + y, pz - b*sin + x*cos)
            d = math.dist(goal, player.xyz)
            distances = [math.dist(goal, other) for other in placed.values()]
            if (not point(goal) or not minimum <= d <= layout.radius
                    or any(not minimum <= gap <= layout.maximum for gap in distances)):
                continue
            cost = float(p.preferred_slot is not None and i != p.preferred_slot)
            if p.player_distance is not None:
                cost += abs(d - p.player_distance) / layout.gap
            if p.peer in placed:
                cost += abs(math.dist(goal, placed[p.peer]) - p.peer_distance) / layout.gap
            cost += sum(max(0, p.personal_space - gap) for gap in distances) / layout.gap
            role = layout.role_weight if p.role in roles and i != roles[p.role] else 0
            options.append((role + p.weight * cost, old is None or old.slot != i, i, goal))
        if not options:
            raise ValueError('no safe assignment for ' + actor.companion_id)
        _, _, i, goal = min(options)
        slots[actor] = i
        placed[actor.companion_id] = goal
        free.remove(i)

    return {a: Request(a, player, revision, slots[a], placed[a.companion_id], now,
                       now + ttl, layout) for a in actors}
