"""Synthetic CGS-DATA-001 contract model; deliberately not production storage.

The model makes proposed policy invariants executable without importing or
changing CompanionStore. It uses in-memory dictionaries and synthetic records.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable


class Privacy(str, Enum):
    SHAREABLE = "shareable_experience"
    SHARED_PERSONAL = "shared_personal_history"
    CREATOR_PRIVATE = "creator_private"
    THIRD_PARTY = "third_party_confidential"
    INTERPRETATION = "companion_interpretation"


class Kind(str, Enum):
    EXPERIENCE = "experience"
    CLAIM = "claim"
    INTERPRETATION = "interpretation"
    SUMMARY = "summary"
    RELATIONSHIP = "relationship_implication"
    SEARCH = "search_index"
    EMBEDDING = "embedding"
    CACHE = "cached_retrieval"
    QUEUED = "queued_projection"


@dataclass
class Companion:
    companion_id: str
    creator_id: str
    personality_versions: list[dict] = field(default_factory=list)
    purpose: str = "synthetic purpose"
    preferences: dict = field(default_factory=dict)
    active_context_exclusions: set[str] = field(default_factory=set)
    fresh_context: bool = False
    active: bool = True


@dataclass
class Claim:
    claim_id: str
    text: str
    privacy: Privacy
    source_id: str
    subject_companion: str
    source_creator: str | None = None
    third_party_authorized: bool = False


@dataclass
class Experience:
    experience_id: str
    companion_id: str
    event_id: str
    provenance: str
    claims: dict[str, Claim]
    source_ref: str
    deleted: bool = False
    superseded_by: str | None = None


@dataclass
class Artifact:
    artifact_id: str
    owner: str
    kind: Kind
    dependencies: set[str]
    payload: str
    privacy: set[Privacy] = field(default_factory=set)
    active: bool = True
    stale: bool = False


@dataclass
class DeletionOutcome:
    request_id: str
    deleted: set[str]
    invalidated: set[str]
    reviewed_cross_companion: set[str]


class LifecycleModel:
    """Tiny in-memory contract model with intentionally explicit operations."""

    def __init__(self):
        self.companions: dict[str, Companion] = {}
        self.experiences: dict[str, Experience] = {}
        self.artifacts: dict[str, Artifact] = {}
        self.relationships: dict[tuple[str, str], dict] = {}
        self.deletion_log: list[DeletionOutcome] = []
        self.queued_jobs: dict[str, set[str]] = {}
        self.account_deleted: set[str] = set()
        self.transfer_history: list[tuple[str, str, str]] = []

    def create_companion(self, companion_id, creator_id, personality, purpose):
        if companion_id in self.companions:
            raise ValueError(f"duplicate companion ID: {companion_id}")
        self.companions[companion_id] = Companion(
            companion_id, creator_id, [dict(personality)], purpose)

    def revise_personality(self, companion_id, personality):
        self.companions[companion_id].personality_versions.append(dict(personality))

    def transfer(self, companion_id, new_creator, fresh_context=False):
        c = self.companions[companion_id]
        old = c.creator_id
        c.creator_id = new_creator
        c.fresh_context = fresh_context
        self.transfer_history.append((companion_id, old, new_creator))

    def record_experience(self, experience_id, companion_id, event_id, claims,
                          provenance="direct_participation", source_ref="synthetic:event"):
        if experience_id in self.experiences:
            raise ValueError(f"duplicate experience ID: {experience_id}")
        normalized = {}
        for claim_id, (text, privacy, source_creator, third_party_authorized) in claims.items():
            if claim_id in normalized:
                raise ValueError(f"duplicate claim ID: {claim_id}")
            normalized[claim_id] = Claim(claim_id, text, Privacy(privacy), experience_id,
                                          companion_id, source_creator, third_party_authorized)
        self.experiences[experience_id] = Experience(
            experience_id, companion_id, event_id, provenance, normalized, source_ref)

    def correct_experience(self, old_id, new_id, claims):
        old = self.experiences[old_id]
        if old.deleted:
            raise ValueError("deleted experience cannot be used as correction source")
        self.record_experience(new_id, old.companion_id, old.event_id, claims,
                               provenance=old.provenance, source_ref=old.source_ref)
        old.superseded_by = new_id
        return new_id

    def classify_claim(self, experience_id, claim_id, privacy):
        """Synthetic policy edit: privacy reclassification changes access immediately."""
        self.experiences[experience_id].claims[claim_id].privacy = Privacy(privacy)

    def set_relationship(self, source, target, state):
        if source not in self.companions or target not in self.companions:
            raise ValueError("relationship endpoints must be known companions")
        self.relationships[(source, target)] = dict(state)

    def ordinary_recall(self, companion_id):
        c = self.companions[companion_id]
        if c.fresh_context:
            return []
        return self._visible_claims(companion_id, excluded=c.active_context_exclusions,
                                    historical=False)

    def historical_recall(self, companion_id, claim_ids, authorized=False):
        if not authorized:
            raise PermissionError("historical recall requires explicit authorization")
        return self._visible_claims(companion_id, selected=set(claim_ids), historical=True)

    def _visible_claims(self, companion_id, selected=None, excluded=None, historical=False):
        result = []
        c = self.companions[companion_id]
        for exp in self.experiences.values():
            if exp.companion_id != companion_id or exp.deleted:
                continue
            for claim in exp.claims.values():
                if selected is not None and claim.claim_id not in selected:
                    continue
                if excluded and claim.claim_id in excluded:
                    continue
                if claim.privacy in (Privacy.CREATOR_PRIVATE, Privacy.THIRD_PARTY):
                    continue
                if claim.privacy == Privacy.SHARED_PERSONAL and not historical:
                    continue
                if claim.source_creator and claim.source_creator != c.creator_id:
                    # The privacy class, not transfer alone, governs source detail.
                    if claim.privacy == Privacy.CREATOR_PRIVATE:
                        continue
                if claim.privacy == Privacy.THIRD_PARTY and not claim.third_party_authorized:
                    continue
                result.append(claim)
        return result

    def exclude_context(self, companion_id, claim_ids):
        self.companions[companion_id].active_context_exclusions = set(claim_ids)

    def restore_context(self, companion_id):
        self.companions[companion_id].active_context_exclusions.clear()
        self.companions[companion_id].fresh_context = False

    def add_artifact(self, artifact_id, owner, kind, dependencies, payload, privacy=()):
        if artifact_id in self.artifacts:
            raise ValueError(f"duplicate artifact ID: {artifact_id}")
        deps = set(dependencies)
        unknown = deps - set(self.artifacts) - set(self.experiences)
        if unknown:
            raise ValueError(f"unknown dependencies: {sorted(unknown)}")
        if artifact_id in deps:
            raise ValueError("self/cyclic dependency")
        self.artifacts[artifact_id] = Artifact(
            artifact_id, owner, Kind(kind), deps, payload, set(Privacy(p) for p in privacy))

    def add_dependency(self, artifact_id, dependency_id):
        if artifact_id not in self.artifacts or dependency_id not in (set(self.artifacts) | set(self.experiences)):
            raise ValueError("dependency endpoint does not exist")
        if artifact_id == dependency_id:
            raise ValueError("self/cyclic dependency")
        pending, visited = [dependency_id], set()
        while pending:
            current = pending.pop()
            if current == artifact_id:
                raise ValueError("cyclic dependency")
            if current in visited:
                continue
            visited.add(current)
            if current in self.artifacts:
                pending.extend(self.artifacts[current].dependencies)
        self.artifacts[artifact_id].dependencies.add(dependency_id)

    def queue_projection(self, job_id, dependencies):
        unknown = set(dependencies) - set(self.artifacts) - set(self.experiences)
        if unknown:
            raise ValueError(f"unknown queued dependencies: {sorted(unknown)}")
        self.queued_jobs[job_id] = set(dependencies)

    def run_queued_job(self, job_id):
        deps = self.queued_jobs.pop(job_id)
        if not self._all_active(deps):
            return False
        self.add_artifact(job_id, "queued-owner", Kind.QUEUED, deps,
                          "derived:" + ",".join(sorted(deps)))
        return True

    def delete_experience(self, experience_id, request_id):
        exp = self.experiences[experience_id]
        exp.deleted = True
        invalidated = set()
        cross = set()
        frontier = {experience_id}
        # Propagate transitively through every controlled artifact.
        while frontier:
            parents = frontier
            frontier = set()
            for artifact in self.artifacts.values():
                if artifact.active and artifact.dependencies & parents:
                    artifact.active = False
                    artifact.stale = True
                    invalidated.add(artifact.artifact_id)
                    if artifact.owner != exp.companion_id:
                        cross.add(artifact.owner)
                    frontier.add(artifact.artifact_id)
            for job_id, deps in list(self.queued_jobs.items()):
                if deps & parents:
                    # Keep job for race testing; it will be rejected on execution.
                    pass
        outcome = DeletionOutcome(request_id, {experience_id}, invalidated, cross)
        self.deletion_log.append(outcome)
        return outcome

    def rebuild_artifact(self, artifact_id, dependencies):
        old = self.artifacts[artifact_id]
        deps = set(dependencies)
        if not deps or not self._all_active(deps):
            old.active = False
            old.stale = True
            return False
        if any(self._owner_of(dep) != old.owner for dep in deps):
            raise PermissionError("cross-companion projection requires privacy review")
        texts = []
        for dep in sorted(deps):
            if dep in self.experiences:
                texts.extend(claim.text for claim in self.experiences[dep].claims.values())
            else:
                texts.append(self.artifacts[dep].payload)
        old.dependencies = deps
        old.payload = " | ".join(texts)
        old.active = True
        old.stale = False
        return True

    def retrieve_artifact(self, artifact_id):
        artifact = self.artifacts[artifact_id]
        if (not artifact.active or artifact.stale
                or artifact.privacy & {Privacy.CREATOR_PRIVATE, Privacy.THIRD_PARTY}):
            return None
        return artifact.payload

    def _owner_of(self, record_id):
        if record_id in self.experiences:
            return self.experiences[record_id].companion_id
        return self.artifacts[record_id].owner

    def _all_active(self, dependencies: Iterable[str]):
        for dep in dependencies:
            if dep in self.experiences and self.experiences[dep].deleted:
                return False
            if dep in self.artifacts and not self.artifacts[dep].active:
                return False
        return True


class Recovery:
    """Synthetic staged restore gate; no files or databases are read/written."""

    ORDER = ("integrity", "schema", "migration", "deletion_state", "dependencies",
             "absence", "report", "activation_authorization")

    def __init__(self, backup_records, manifest, backup_sequence=10, references=()):
        self.staged = set(backup_records)
        self.manifest = manifest
        self.backup_sequence = backup_sequence
        self.references = {key: set(value) for key, value in dict(references).items()}
        self.completed: list[str] = []
        self.operational = False
        self.report_generated = False

    def step(self, name, result=True):
        if self.operational:
            raise RuntimeError("recovery already activated")
        expected = self.ORDER[len(self.completed)] if len(self.completed) < len(self.ORDER) else None
        if name != expected:
            raise RuntimeError(f"recovery order violation: expected {expected}, got {name}")
        if not result:
            raise RuntimeError(f"recovery step failed closed: {name}")
        if name == "deletion_state":
            if not isinstance(self.manifest, dict) or self.manifest.get("valid") is not True:
                raise RuntimeError("authoritative deletion state unavailable or invalid")
            if self.manifest.get("corrupt") or not isinstance(self.manifest.get("sequence"), int):
                raise RuntimeError("authoritative deletion state corrupt or inconsistent")
            if self.manifest.get("sequence", -1) < self.backup_sequence:
                raise RuntimeError("deletion state predates selected backup")
            self.staged.difference_update(self.manifest.get("deleted", set()))
        if name == "dependencies":
            unresolved = {ref for record in self.staged for ref in self.references.get(record, set())
                          if ref not in self.staged}
            if unresolved:
                raise RuntimeError(f"unresolved cross-companion references: {sorted(unresolved)}")
        if name == "absence" and self.manifest:
            if self.staged & set(self.manifest.get("deleted", set())):
                raise RuntimeError("deleted information remains in staged restore")
        if name == "report":
            self.report_generated = True
        if name == "activation_authorization":
            if not self.report_generated:
                raise RuntimeError("activation requires recovery report")
            self.operational = True
        self.completed.append(name)
