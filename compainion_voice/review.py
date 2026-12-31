"""V3 preflight. A trusted host owns session identity, explicit approval and dispatch.

The voice endpoint cannot approve a turn or send a command. Use one reviewer per
authenticated connection. Discard the reviewer and pending ticket on disconnect.
"""
from dataclasses import dataclass
import time

from compainion_cognition.runtime import Declined, Request, current
from compainion_cognition.formation import GAPS


@dataclass(frozen=True)
class Review:
    turn: int
    request: str
    choice: str
    spacing: int
    expires: float


class VoiceReview:
    def __init__(self, session, permitted, clock=time.monotonic):
        # permitted() is host policy, rechecking both pinned peer and active permission.
        self.session = session
        self.permitted = permitted
        self.clock = clock
        self.last_turn = 0
        self.pending = None

    def offer(self, turn, source, finished, preview):
        # The transport supplies the source and monotonic turn ID, never the transcript.
        if type(turn) is not int or turn <= self.last_turn:
            raise Declined('replayed voice event')
        self.last_turn = turn
        self.pending = None
        now = self.clock()
        if (source != 'Operator' or not self.permitted() or not 0 <= now-finished <= 10
                or not preview.request or preview.choice not in GAPS):
            raise Declined('ineligible turn')
        self.pending = Review(turn, preview.request, preview.choice, GAPS[preview.choice], now+12)
        return self.pending

    def cancel(self):
        self.pending = None

    def approve(self, ticket, engine, observation):
        """Only for an independent, local human confirmation of the exact displayed ticket."""
        pending, self.pending = self.pending, None
        now = self.clock()
        if (pending is None or pending is not ticket or now >= ticket.expires
                or not self.permitted() or not current(observation, now)
                or observation.session != self.session):
            raise Declined('expired, revoked or replaced review')
        request = Request('guard', observation, ticket.request)
        if engine.policy.allowed(request).get(ticket.choice) != ticket.spacing:
            raise Declined('capability or policy mismatch')
        # Use a dedicated engine with the existing FormationPolicy and Nomic route.
        if engine.queue or engine.grants or engine.inflight:
            raise Declined('another operation is pending')
        operation = engine.submit(request)
        proposal = engine.next()
        if (proposal.operation != operation or proposal.request is not request
                or (proposal.choice, proposal.spacing) != (ticket.choice, ticket.spacing)
                or self.clock() >= ticket.expires or not self.permitted()):
            engine.grants.pop(operation, None)
            engine.audit.record(operation, 'guard', 'rejected')
            raise Declined('intent changed during review')
        # Still requires normal adapter revalidation and one-shot Engine.authorize().
        return proposal


def confirmed_reply(audit, proposal):
    """Fail closed until the trusted adapter has recorded a later confirmed observation."""
    events = audit.db.execute(
        'SELECT state FROM event WHERE operation=? AND owner=? ORDER BY id',
        (proposal.operation, 'guard')).fetchall()
    states = [state for state, in events]
    if states != ['received', 'validated', 'authorized', 'sent', 'confirmed']:
        raise Declined('no verified outcome')
    return 'Formation confirmed, Captain.'
