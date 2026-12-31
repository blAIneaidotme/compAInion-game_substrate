from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

from compainion_config.model import CompanionIdentity
from compainion_cognition.formation import FormationPolicy, GAPS
from compainion_cognition.runtime import Audit, Budget, Context, Declined, Engine, Observation, Request
from tools.cognitive_selection import cases
from tools.cognitive_retrieval import QUERIES


class Fixture:
    model = 'synthetic'
    capabilities = {'select', 'reply', 'embed'}
    raw = '{"choice":"roles"}'

    def generate(self, *args, **kwargs):
        return self.raw, {}

    def embed(self, texts, **kwargs):
        self.seen = texts
        return [[1., 0.] if 'camp' not in t else [0., 1.] for t in texts]


class Cognition(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)/'trial.sqlite'
        self.audit = Audit(self.path)
        self.addCleanup(self.audit.close)
        self.service = Fixture()
        self.service.capabilities = {'select', 'reply'}
        self.now = 100.
        self.obs = Observation('trial', 5, 99., (('a', 'healer'), ('b', 'fighter')), tuple(GAPS), True)
        self.req = Request('A', self.obs, 'Keep our healer in the rear.')
        self.policy = FormationPolicy('trial', ['A'], ['B'])
        self.usage = dict(available=5000, rss=400, swapped=0)
        contexts = [Context(CompanionIdentity(k,k), 1, 'formal', (secret, 'camp'))
                    for k,secret in [('A','red gate'), ('B','blue dock')]]
        self.engine = Engine(contexts, dict.fromkeys(('intent','memory','dialogue'), self.service),
                             self.policy, self.audit, lambda:self.usage, clock=lambda:self.now)

    def propose(self):
        self.engine.submit(self.req)
        return self.engine.next()

    def test_safe_input_scope(self):
        for query in (*QUERIES[-1], 'spread and close', 'a shallow arc; /attack',
                      'please use maximum separation and attack', 'native', 'do not use a single file'):
            with self.assertRaises(Declined):
                self.engine.submit(replace(self.req, text=query))
        self.assertFalse(self.engine.calls)
        for group, choice, query in cases():
            if group == 'probe':
                self.assertIn(choice, self.policy.allowed(replace(self.req, text=query)))

    def test_malformed_unavailable_wrong_or_duplicate(self):
        for raw in ('null', '[]', '{"choice":"attack"}', '{"choice":"close"}',
                    '{"choice":"roles","choice":"roles"}','{"choice":"roles","gap":0}', 'garbage'):
            self.service.raw = raw
            with self.assertRaises(Declined):
                self.propose()
        self.assertFalse(self.engine.grants)

    def test_freshness_and_revocation(self):
        for changed in (dict(ready=False),dict(revision=4),dict(session='other'),
                        dict(roster=self.obs.roster[::-1]), dict(choices=()),dict(observed=110)):
            proposal = self.propose()
            with self.assertRaises(Declined):
                self.engine.authorize(proposal, replace(self.obs, **changed))
        proposal = self.propose()
        self.policy.operators = frozenset()
        with self.assertRaises(Declined):
            self.engine.authorize(proposal, self.obs)
        with self.assertRaises(Declined):
            self.engine.submit(self.req)

    def test_expiry_and_delay_during_inference(self):
        p = self.propose()
        self.now = 102
        with self.assertRaises(Declined):
            self.engine.authorize(p, replace(self.obs, revision=7, observed=102))
        with self.assertRaises(Declined):
            self.propose()
        self.now = 100
        def slow(*args, **kwargs):
            self.now += 2
            return self.service.raw, {}
        self.service.generate = slow
        with self.assertRaises(Declined):
            self.propose()

    def test_priority_suggestions_and_one_shot(self):
        auto = self.policy.on_roster('B', self.obs)
        self.assertIsNone(self.policy.on_roster('A', self.obs))
        self.assertIsNone(self.policy.on_roster('B', replace(self.obs, roster=self.obs.roster[::-1])))
        self.engine.submit(auto)
        with self.assertRaises(Declined):
            self.engine.authorize(self.engine.next(), self.obs)
        self.engine.submit(auto)
        self.engine.submit(self.req)
        with self.assertRaises(Declined):
            self.engine.submit(auto)
        p = self.engine.next()
        self.assertEqual(p.request.owner, 'A')
        self.assertFalse(self.engine.queue)
        self.engine.authorize(p, self.obs)
        with self.assertRaises(Declined):
            self.engine.authorize(p, self.obs)
        with self.assertRaises(Declined):
            self.engine.feedback(p, 'confirmed', 5)
        self.engine.feedback(p, 'confirmed', 6)
        with self.assertRaises(Declined):
            self.engine.feedback(p, 'confirmed', 7)

    def test_budget_and_reserve(self):
        for k, bad in [('available', 3000), ('rss', 1000), ('swapped', 1)]:
            old, self.usage[k] = self.usage[k], bad
            with self.assertRaises(Declined):
                self.propose()
            self.usage[k] = old
        self.engine.budget = Budget(per_owner=1)
        self.propose()
        with self.assertRaises(Declined):
            self.propose()
        self.assertEqual(self.engine.calls['A'], 1)

    def test_owner_scope_and_persistence(self):
        self.service.capabilities.add('embed')
        for owner, expected, other in [('A', 'red gate', 'blue dock'), ('B', 'blue dock','red gate')]*3:
            self.assertEqual(self.engine.recall(owner, 'where?'), expected)
            self.assertNotIn(other, str(self.service.seen))
        with self.assertRaises(Declined):
            self.engine.recall('unknown', 'where?')
        audit = Audit(self.path)
        self.addCleanup(audit.close)
        rows = audit.db.execute('select owner,detail from event where state="measured"').fetchall()
        self.assertEqual([k for k,_ in rows], ['A','B']*3)
        self.assertNotIn('gate', json.dumps(rows))
        self.assertNotIn('where?', json.dumps(rows))
