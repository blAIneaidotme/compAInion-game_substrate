"""Game-neutral in-memory companion identity and behavioral configuration."""

from dataclasses import dataclass, field, replace
from enum import Enum
from uuid import uuid4


class BehavioralDisposition(str, Enum):
    PASSIVE = "passive"
    NEUTRAL = "neutral"
    AGGRESSIVE = "aggressive"


def _validate_level(name, value):
    if type(value) is not int or not 0 <= value <= 100:
        raise ValueError(f"{name} must be an integer from 0 through 100")


@dataclass(frozen=True)
class CompanionIdentity:
    """Game-independent identity; it deliberately contains no model assignment."""

    name: str = "CompAInion"
    companion_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("name must be a non-empty string")
        if not isinstance(self.companion_id, str) or not self.companion_id.strip():
            raise ValueError("companion_id must be a non-empty string")
        object.__setattr__(self, "name", self.name.strip())
        object.__setattr__(self, "companion_id", self.companion_id.strip())

    def renamed(self, name):
        return replace(self, name=name)


@dataclass(frozen=True)
class CompanionConfiguration:
    """Editable behavioral profile, independent of UI, game, and AI model."""

    disposition: BehavioralDisposition = BehavioralDisposition.NEUTRAL
    assertiveness: int = 50
    sociability: int = 50
    curiosity: int = 50
    independence: int = 50
    initiative: int = 50
    risk_tolerance: int = 50

    def __post_init__(self):
        try:
            normalized = (self.disposition if isinstance(self.disposition, BehavioralDisposition)
                          else BehavioralDisposition(self.disposition))
        except (TypeError, ValueError):
            raise ValueError("disposition must be passive, neutral, or aggressive") from None
        object.__setattr__(self, "disposition", normalized)
        for field_name in (
            "assertiveness", "sociability", "curiosity", "independence",
            "initiative", "risk_tolerance",
        ):
            _validate_level(field_name, getattr(self, field_name))

    def updated(self, **changes):
        """Return a validated replacement without partially changing this profile."""
        allowed = {
            "disposition", "assertiveness", "sociability", "curiosity",
            "independence", "initiative", "risk_tolerance",
        }
        unexpected = set(changes) - allowed
        if unexpected:
            raise ValueError(f"unsupported configuration field: {sorted(unexpected)[0]}")
        return replace(self, **changes)
