"""FFXI state projection and typed operations; called only by the owner loop."""

from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
import math
import struct
import time
import threading

from .protocol import ACTION_OPERATIONS, READ_OPERATIONS, SET_OPERATIONS

CAPABILITY_DEFINITIONS = (
    ("companion.status", "status", "Read current companion status.", "read"),
    ("companion.vitals", "vitals", "Read observed party vitals.", "read"),
    ("party.roster", "party", "Read the observed party roster.", "read"),
    ("party.leave", "party_leave", "Leave after fresh party membership is observed; roster update confirms the result.", "write"),
    ("party.target", "target", "Read the configured party target.", "read"),
    ("controller.modes", "controller_modes", "Read controller mode state.", "read"),
    ("companion.capabilities", "capabilities", "Discover supported operations.", "read"),
    ("diagnostics.recent_events", "recent_events", "Read retained structured events.", "read"),
    ("movement.follow", "set_follow", "Follow prerequisites; movement is not server-confirmed.", "write"),
    ("party.invite_acceptance", "set_party_accept", "Accept eligible party invitations.", "write"),
    ("healing.automatic", "set_autoheal", "Existing automatic Cure policy.", "write"),
    ("recovery.automatic", "set_autorest", "Existing automatic recovery policy.", "write"),
    ("resurrection.raise_acceptance", "set_raise_accept", "Existing automatic Raise acceptance.", "write"),
)


@dataclass(frozen=True)
class OutboundAction:
    """Owner-loop-created protocol payload awaiting send and server observation."""

    operation: str
    payload: bytes
    packet_id: int


def _valid_xyz(value):
    if not isinstance(value, (tuple, list)) or len(value) != 3:
        return False
    try:
        return all(type(coordinate) in (int, float) and math.isfinite(coordinate)
                   for coordinate in value)
    except (OverflowError, TypeError, ValueError):
        return False


class FFXIAdapter:
    """Thin projection/dispatch layer. It contains no FFXI decision policy."""

    def __init__(self, controls, journal, wall_clock=None, monotonic=None,
                 audit_health=None, heartbeat=None):
        self.controls = controls
        self.journal = journal
        self.audit_health = audit_health
        self.heartbeat = heartbeat
        self.owner_thread = threading.get_ident()
        self.wall_clock = wall_clock or (lambda: datetime.now(timezone.utc).isoformat())
        self.monotonic = monotonic or time.monotonic

    def snapshot(self, operation, arguments):
        self._assert_owner()
        now = self.monotonic()
        c = self.controls
        if operation == "status":
            result = {
                "snapshot_at": self.wall_clock(),
                "dead": c.dead,
                "position": list(c.pos) if _valid_xyz(c.pos) else None,
                "position_available": _valid_xyz(c.pos),
                "position_age_seconds": self._age(now, getattr(c, "position_observed_at", None)),
                "target_id": c.target,
                "rest_state": c.rest,
                "casting": c.casting is not None,
                "cast_timed_out": c.cast_timed_out,
                "cast_hold": c.follow_suspended_for_cast(now),
                "cure_failures": c.cure_failures,
                "recovering_mp": c.recovering,
                "quit_requested": c.quit,
                "audit_health": (self.audit_health.snapshot()
                                 if self.audit_health is not None else None),
                "event_loop_health": (self.heartbeat.snapshot()
                                      if self.heartbeat is not None else None),
            }
        elif operation == "vitals":
            values = {}
            for uid, (vitals, stamp) in c.vitals.items():
                age = now - stamp
                values[str(uid)] = {"hp": vitals[0], "mp": vitals[1],
                                    "hp_percent": vitals[2], "mp_percent": vitals[3],
                                    "observed_age_seconds": age,
                                    "fresh": 0 <= age <= 10.0,
                                    "observation_diagnostic": ("monotonic_clock_regression"
                                        if age < 0 else None)}
            result = {"snapshot_at": self.wall_clock(), "members": values,
                      "freshness_limit_seconds": 10.0}
        elif operation == "party":
            party_state = c.party_observation_state(now)
            party_age = c.party_observation_age(now)
            result = {"snapshot_at": self.wall_clock(),
                      "observed_age_seconds": party_age,
                      "observation_state": party_state,
                      "observation_diagnostic": ("monotonic_clock_regression"
                          if party_age is not None and party_age < 0 else None),
                      "members": [{"id": uid, "zone": zone, "name": self._name(c, uid),
                                   "label": c.labels.get(uid)}
                                  for uid, zone in sorted(c.party.items())]}
        elif operation == "target":
            uid = c.target
            party_state = c.party_observation_state(now)
            party_age = c.party_observation_age(now)
            result = {"snapshot_at": self.wall_clock(), "id": uid,
                      "name": self._name(c, uid) if uid is not None else None,
                      "zone": c.party.get(uid) if uid is not None else None,
                      "observed_age_seconds": party_age,
                      "observation_state": party_state,
                      "observation_diagnostic": ("monotonic_clock_regression"
                          if party_age is not None and party_age < 0 else None)}
        elif operation == "controller_modes":
            result = {"snapshot_at": self.wall_clock(), "follow": c.follow,
                      "party_accept": c.accept, "autoheal": c.autoheal,
                      "autorest": c.autorest, "raise_accept": c.autoraise,
                      "dead": c.dead, "rest_state": c.rest,
                      "pending_party_invite": c.invite,
                      "raise_offer_pending": c.raise_offer is not None}
        elif operation == "capabilities":
            result = {"protocol_version": 2,
                      "capabilities": [self._capability(c, ident, op, description, classification, now)
                                       for ident, op, description, classification in CAPABILITY_DEFINITIONS]}
        elif operation == "recent_events":
            result = self.journal.read(arguments["after"], arguments["limit"])
        else:
            raise ValueError("unsupported read operation")
        return deepcopy(result)

    @staticmethod
    def _name(c, uid):
        raw = c.names.get(uid)
        if raw is None:
            return None
        return raw.decode("ascii", "replace") if isinstance(raw, bytes) else str(raw)

    @staticmethod
    def _age(now, stamp):
        return None if stamp is None else now - stamp

    @staticmethod
    def _capability(c, ident, operation, description, classification, now):
        enabled, enable, effective, reason = None, "available", "no", None
        restrictions = []
        if classification == "read":
            schema = ({"after": {"type": "integer", "minimum": 0, "required": False},
                       "limit": {"type": "integer", "minimum": 1, "maximum": 100,
                                 "default": 50, "required": False}}
                      if operation == "recent_events" else {})
            return {"id": ident, "operations": [{"name": operation,
                    "classification": "read", "argument_schema": schema}],
                    "description": description, "availability": {"read": "available"}, "effective": "yes",
                    "effectiveness_reason": "read_only_operation", "restrictions": []}
        if operation == "party_leave":
            party_state = c.party_observation_state(now)
            if party_state != "fresh":
                enable = "unknown"
                reason = "party_observation_" + party_state
                restrictions.append(reason)
                effective = "unknown"
            elif c.cid not in c.party:
                enable = "unavailable"
                reason = "not_in_party"
                effective = "no"
                restrictions.append(reason)
            else:
                reason = "fresh_party_membership_observed"
                effective = "yes"
            return {"id": ident,
                    "operations": [{"name": operation, "classification": "write",
                                    "argument_schema": {}}],
                    "description": description,
                    "controllable": {"execute": enable},
                    "effective": effective, "effectiveness_reason": reason,
                    "restrictions": restrictions}
        if operation == "set_follow":
            enabled = c.follow
            party_state = c.party_observation_state(now)
            if c.dead is None:
                enable = "unknown"
                restrictions.append("alive_state_not_observed")
            elif c.dead:
                enable = "unavailable"
                restrictions.append("character_dead")
            if party_state in ("never_observed", "stale"):
                enable = "unknown" if enable == "available" else enable
                restrictions.append("party_target_" + party_state)
                if enabled:
                    effective, reason = "unknown", "party_target_" + party_state
            elif c.target is None:
                enable = "unavailable"
                restrictions.append("follow_target_unavailable")
                reason = "follow_target_unavailable"
            else:
                if not enabled:
                    effective, reason = "no", "follow_disabled"
                elif c.dead is True:
                    effective, reason = "no", "character_dead"
                elif c.dead is None:
                    effective, reason = "unknown", "alive_state_not_observed"
                elif c.lock:
                    effective, reason = "no", "controller_locked"
                elif c.follow_suspended_for_cast(now) or c.preparing is not None:
                    effective, reason = "no", "cast_hold"
                elif c.rest != "idle":
                    effective, reason = "no", "rest_not_idle"
                elif c.pos is None:
                    effective, reason = "no", "controller_position_missing"
                elif not _valid_xyz(c.pos):
                    effective, reason = "no", "controller_position_invalid"
                else:
                    point, stamp = c.visible.get(c.target, (None, None))
                    age = None if stamp is None else now - stamp
                    if point is None:
                        effective, reason = "no", "target_position_not_observed"
                        restrictions.append("target_position_not_observed")
                    elif not _valid_xyz(point):
                        effective, reason = "no", "target_position_invalid"
                        restrictions.append("target_position_invalid")
                    elif age is not None and 0 <= age <= 3:
                        distance = c.target_distance(now)
                        if distance is None and c.same_party_target(now):
                            effective, reason = "no", "target_update_required"
                        elif distance is None or distance > 35:
                            effective, reason = "no", "target_zone_or_distance_precondition_failed"
                        else:
                            effective, reason = "yes", "follow_controller_prerequisites_met"
                    elif age is not None and age < 0:
                        effective, reason = "unknown", "target_position_clock_regression"
                    else:
                        effective, reason = "no", "target_position_stale"
                        restrictions.append("target_position_stale")
            if enabled and c.recovering:
                effective, reason = "no", "recovering_mp"
        elif operation == "set_party_accept":
            enabled = c.accept
            party_state = c.party_observation_state(now)
            if party_state == "stale":
                enable = "unknown"
                restrictions.append("party_observation_stale")
            elif party_state == "fresh" and c.target is not None:
                enable = "unavailable"
                restrictions.append("already_grouped_with_target")
            if party_state != "fresh" and enabled:
                effective = "unknown"
                reason = "party_state_not_fresh"
            else:
                effective = "yes" if enabled and c.reply_due and c.invite and c.target is None else "no"
            if effective == "no":
                restrictions.append("no_observed_pending_invitation")
                reason = "no_eligible_invitation_now" if enabled else "party_acceptance_disabled"
            elif effective == "yes":
                reason = "eligible_invitation_pending_not_acceptance_confirmation"
        elif operation in ("set_autoheal", "set_autorest"):
            enabled = c.autoheal if operation == "set_autoheal" else c.autorest
            party_state = c.party_observation_state(now)
            if party_state != "fresh":
                enable = "unknown"
                restrictions.append("party_observation_" + party_state)
            elif c.target is None:
                enable = "unavailable"
                restrictions.append("target_required")
            if c.dead is None:
                enable = "unknown" if enable != "unavailable" else enable
                restrictions.append("alive_state_not_observed")
            elif c.dead:
                enable = "unavailable"
                restrictions.append("character_dead")
            if not enabled:
                effective, reason = "no", "mode_disabled"
            elif c.dead is True or (party_state == "fresh" and c.target is None):
                effective, reason = "no", "required_prerequisite_missing"
            elif party_state != "fresh":
                effective, reason = "unknown", "party_observation_" + party_state
            else:
                effective, reason = "unknown", "controller_policy_checks_owned_by_controls"
                restrictions.append("controller_policy_checks_owned_by_controls")
        elif operation == "set_raise_accept":
            enabled = c.autoraise
            if c.dead is None:
                effective = "unknown"
                restrictions.append("alive_state_not_observed")
                reason = "alive_state_not_observed"
            elif enabled and c.dead is True and c.raise_offer is not None and not c.raise_sent:
                effective = "yes"
            else:
                restrictions.append("no_eligible_pending_raise_offer")
                reason = "raise_acceptance_disabled" if not enabled else "no_eligible_pending_raise_offer"
        return {"id": ident, "description": description, "enabled": enabled,
                "operations": [{"name": operation, "classification": "write",
                                "argument_schema": {"enabled": {"type": "boolean", "required": True}}}],
                "controllable": {"enable": enable, "disable": "available"},
                "effective": effective, "effectiveness_reason": reason,
                "restrictions": list(dict.fromkeys(restrictions))}

    def execute(self, request, on_commit=None, *, seq=None, now=None):
        self._assert_owner()
        op, args = request.operation, request.arguments
        if op in READ_OPERATIONS:
            result = self.snapshot(op, args)
            return {"outcome": "read_completed", "result": result,
                    "reason": None, "server_confirmation": "not_applicable"}
        if op in ACTION_OPERATIONS:
            if seq is None:
                return {"outcome": "controller_rejected",
                        "reason": "event_loop_sequence_unavailable", "result": None,
                        "server_confirmation": "not_applicable"}
            accepted, reason, payload = self.controls.prepare_party_leave(
                seq, self.monotonic() if now is None else now)
            if not accepted:
                return {"outcome": "controller_rejected", "reason": reason,
                        "result": {"party_left": False},
                        "server_confirmation": "not_applicable"}
            return OutboundAction(operation=op, payload=payload, packet_id=0x06F)
        if op not in SET_OPERATIONS:
            return {"outcome": "controller_rejected", "reason": "unsupported_operation",
                    "result": None, "server_confirmation": "not_applicable"}
        enabled = args["enabled"]
        method = {
            "set_follow": self.controls.set_follow,
            "set_party_accept": self.controls.set_party_accept,
            "set_autoheal": self.controls.set_autoheal,
            "set_autorest": self.controls.set_autorest,
            "set_raise_accept": self.controls.set_raise_accept,
        }[op]
        mode_name = {
            "set_follow": "follow",
            "set_party_accept": "accept",
            "set_autoheal": "autoheal",
            "set_autorest": "autorest",
            "set_raise_accept": "autoraise",
        }[op]
        accepted, reason = method(enabled)
        # This is the setter commit boundary. Capture the minimal local result
        # into the request record before constructing the adapter return value.
        committed_value = enabled if accepted else getattr(self.controls, mode_name)
        outcome = "controller_accepted" if accepted else "controller_rejected"
        captured = {"outcome": outcome, "reason": reason,
                    "result": {"mode": mode_name, "enabled": committed_value},
                    "server_confirmation": "not_required" if accepted else "not_applicable"}
        if accepted and on_commit is not None:
            on_commit(captured)
        return self._build_setter_outcome(captured)

    @staticmethod
    def _build_setter_outcome(captured):
        """Build the ordinary adapter result from the already captured outcome."""
        return deepcopy(captured)

    def _assert_owner(self):
        if threading.get_ident() != self.owner_thread:
            raise RuntimeError("FFXI controller access is restricted to its event-loop thread")

