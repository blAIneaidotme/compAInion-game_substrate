"""F1 voice review invariant tests. No window, game, audio or model I/O."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

from compainion_cognition.runtime import Audit, Context, Declined, Engine, Observation
from compainion_cognition.formation import FormationPolicy, GAPS
from compainion_config.model import CompanionIdentity
from compainion_voice.review import VoiceReview, confirmed_reply


class Route:
    model = 'fixture'
    capabilities = {'select'}

    def generate(self, *args, **kwargs):
        return '{"choice":"spread"}', {}


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.now = 10.
        self.enabled = True
        self.clock = lambda: self.now
        self.review = VoiceReview('F1', lambda: self.enabled, self.clock)
        self.intent = SimpleNamespace(request='Give the party more room.', choice='spread')
        self.obs = Observation('F1', 5, self.now, (('a','healer'), ('b','fighter')),
                               tuple(GAPS), True)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.audit = Audit(Path(tmp.name)/'e.sqlite')
        self.addCleanup(self.audit.close)
        self.engine = Engine([Context(CompanionIdentity('Guard', 'guard'), 1, 'Formal')],
                             {'intent': Route()}, FormationPolicy('F1', ['guard']), self.audit,
                             lambda: dict(available=6000, rss=220, swapped=0), clock=self.clock)

    def test_only_matching_human_ticket_once(self):
        with self.assertRaises(Declined):
            self.review.offer(1, 'Guard', 9, self.intent)
        with self.assertRaises(Declined):
            self.review.offer(2, 'Operator', -1, self.intent)
        ticket = self.review.offer(3, 'Operator', 9, self.intent)
        with self.assertRaises(Declined):
            self.review.offer(3, 'Operator', 9, self.intent)
        self.assertFalse(self.engine.grants)
        with self.assertRaises(Declined):
            self.review.approve(replace(ticket), self.engine, self.obs)
        with self.assertRaises(Declined):
            self.review.approve(ticket, self.engine, self.obs)

    def test_expiry_revocation_and_mismatch(self):
        ticket = self.review.offer(1, 'Operator', 9, self.intent)
        self.now = ticket.expires
        with self.assertRaises(Declined):
            self.review.approve(ticket, self.engine, replace(self.obs, observed=self.now))
        for turn, obs in enumerate([self.obs, replace(self.obs, observed=self.now, session='other'),
                                    replace(self.obs, observed=self.now, ready=False)], 2):
            ticket = self.review.offer(turn, 'Operator', self.now, self.intent)
            with self.assertRaises(Declined):
                self.review.approve(ticket, self.engine, obs)
        self.intent.choice = 'columns'
        ticket = self.review.offer(5, 'Operator', self.now, self.intent)
        with self.assertRaises(Declined):
            self.review.approve(ticket, self.engine, replace(self.obs, observed=self.now))
        self.assertFalse(self.engine.grants)
        ticket = self.review.offer(6, 'Operator', self.now, self.intent)
        self.enabled = False
        with self.assertRaises(Declined):
            self.review.approve(ticket, self.engine, replace(self.obs, observed=self.now))

    def test_success_only_after_server_outcome(self):
        ticket = self.review.offer(1, 'Operator', 9, self.intent)
        p = self.review.approve(ticket, self.engine, self.obs)
        with self.assertRaises(Declined):
            self.review.approve(ticket, self.engine, self.obs)
        with self.assertRaises(Declined):
            confirmed_reply(self.audit, p)
        self.engine.authorize(p, self.obs)
        self.audit.record(p.operation, 'guard', 'sent', revision=5)
        with self.assertRaises(Declined):
            confirmed_reply(self.audit, p)
        self.engine.feedback(p, 'confirmed', 7)
        self.assertIn('confirmed', confirmed_reply(self.audit, p))
