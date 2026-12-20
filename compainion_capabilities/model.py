"""Game-neutral evidence contracts. Nothing here executes an action."""
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

SCHEMA = 1
Truth = bool | None
Fields = dict[str, Any]


@dataclass(frozen=True)
class ActionDefinition:
    method: str
    native: Fields
    controller: str | None = None


@dataclass(frozen=True)
class Capability:
    key: str
    kind: str
    native_id: int | None
    mechanics: Fields
    acquisition: Fields
    sources: list[str]
    action: ActionDefinition | None = None
    uncertainties: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class GameCatalog:
    game: str
    revision: str
    provenance: Fields
    entries: dict[str, Capability]
    reference: Fields


@dataclass(frozen=True)
class Requirement:
    level: int | None
    primary_only: bool = False
    gates: Fields = field(default_factory=dict)


@dataclass(frozen=True)
class JobTemplate:
    job: str
    requirements: dict[str, Requirement]
    progression: Fields


@dataclass(frozen=True)
class Bundle:
    catalog: GameCatalog
    template: JobTemplate
    schema: int = SCHEMA

    def export(self) -> Fields:
        return asdict(self)

    @classmethod
    def restore(cls, document: Fields, game: str, revision: str, job: str):
        raw, template = document['catalog'], document['template']
        if (type(document['schema']) is not int or document['schema'] != SCHEMA
                or raw['game'] != game or raw['revision'] != revision or template['job'] != job):
            raise ValueError('Incompatible schema, game, revision or job')
        entries = {}
        for key, row in raw['entries'].items():
            if row['key'] != key:
                raise ValueError('Capability key mismatch')
            action = ActionDefinition(**row['action']) if row['action'] else None
            entries[key] = Capability(**{**row, 'action': action})
        requirements = {key: Requirement(**row) for key, row in template['requirements'].items()}
        if not requirements.keys() <= entries.keys():
            raise ValueError('Missing catalog reference')
        return cls(GameCatalog(**{**raw, 'entries': entries}),
                   JobTemplate(**{**template, 'requirements': requirements}))


@dataclass(frozen=True)
class Character:
    name: str
    primary: str | None = None
    level: int | None = None
    secondary: str | None = None
    secondary_level: int | None = None
    learned: dict[str, Truth] = field(default_factory=dict)
    unlocked: dict[str, Truth] = field(default_factory=dict)
    progression: Fields = field(default_factory=dict)
    source: str | None = None


@dataclass(frozen=True)
class Runtime:
    facts: Fields = field(default_factory=dict)
    target: Fields = field(default_factory=dict)
    equipment: Fields = field(default_factory=dict)
    cooldowns: dict[str, float | None] = field(default_factory=dict)
    permissions: dict[str, Truth] = field(default_factory=dict)
    source: str | None = None


@dataclass(frozen=True)
class Tactics:
    role: str
    preferences: dict[str, int]
    tags: dict[str, str]
    rationale: str


@dataclass(frozen=True)
class Observation:
    capability: str
    attempt_id: str
    stage: Literal['requested', 'accepted', 'sent', 'confirmed', 'failed', 'unknown']
    evidence: str
    observed_at: str


@dataclass(frozen=True)
class Resolution:
    key: str
    potential: Truth
    eligible: Truth
    unlocked: Truth
    learned: Truth
    equipped: Truth
    available: Truth
    implemented: bool
    executable: Truth
    blockers: list[str]
    unknowns: list[str]
    execution_reasons: list[str]
    notes: list[str]


class Checks:
    """Collect every failed or unresolved prerequisite without short-circuiting."""
    def __init__(self):
        self.blockers = []
        self.unknowns = []

    def require(self, value: Truth, failure: str, missing: str):
        if value is None:
            self.unknowns.append(missing)
        elif value is False:
            self.blockers.append(failure)
        elif value is not True:
            raise ValueError('Expected a boolean or null')

    @property
    def result(self) -> Truth:
        if self.blockers:
            return False
        return None if self.unknowns else True
