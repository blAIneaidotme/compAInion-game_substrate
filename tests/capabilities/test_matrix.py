import contextlib
from dataclasses import asdict, replace
import io
import json
import unittest
from unittest.mock import patch

from compainion_capabilities.ffxi import diagnostics as cli
from compainion_capabilities.ffxi.extract import DEFAULT_ROOT, build
from compainion_capabilities.ffxi.resolve import resolve
from compainion_capabilities.model import Runtime


@unittest.skipUnless((DEFAULT_ROOT / "data/spells.yaml").exists(), "Local pinned FFXI source required")
class MatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = build()

    def setUp(self):
        self.c, self.r = cli.snapshot(cli.example())

    def row(self, key='spell.cure', **changes):
        r = replace(self.r, **changes)
        return cli.report(self.bundle, 'matrix', self.c, r, key)['rows'][0]

    def test_whole_template_matches_resolver(self):
        rows = cli.report(self.bundle, 'matrix', self.c, self.r)['rows']
        self.assertEqual(len(rows), 302)
        self.assertEqual({row['key'] for row in rows}, set(self.bundle.template.requirements))
        for row in rows:
            expected = asdict(resolve(self.bundle, self.c, self.r, row['key']))
            self.assertEqual({k: row[k] for k in expected}, expected)
            for field in ('blockers', 'unknowns'):
                self.assertEqual([msg for part in row['checks'].values() for msg in part[field]
                                  if msg in expected[field]], expected[field])

    def test_cure_identity_and_requirements(self):
        row = self.row()
        self.assertEqual((row['native_id'], row['category'], row['requirement']['level']),
                         (1, 'healing', 1))
        self.assertEqual(row['acquisition']['item'], 4609)
        self.assertEqual(row['resources']['mp'], dict(base=8, required=8, observed=26))
        self.assertEqual(row['timing']['cast_seconds'], 2)
        self.assertEqual(row['timing']['recast_seconds'], 5)
        self.assertEqual(row['target']['distance'], 4)
        self.assertTrue(row['executable'])
        self.assertIn('silence', row['status']['blocked'])

    def test_independent_reasons_and_overridden_mp(self):
        row = self.row(facts=dict(self.r.facts, moving=True, statuses=['silence'],
                                   mp_costs={'spell.cure': 30}),
                       cooldowns={'spell.cure': 1.5},
                       target=dict(self.r.target, hp=0, position=[25, 0, 0]))
        for key in ('resources', 'casting', 'status', 'cooldown', 'range', 'target'):
            self.assertIs(row['checks'][key]['ready'], False)
            self.assertTrue(row['checks'][key]['blockers'])
        self.assertEqual(row['resources']['mp']['required'], 30)
        self.assertEqual(row['timing']['remaining_seconds'], 1.5)
        self.assertFalse(row['executable'])

    def test_freshness_and_controller_range_are_execution_only(self):
        for age, fresh in ((None, None), (3, True), (3.001, False), (-1, False)):
            row = self.row(target=dict(self.r.target, position_age=age))
            self.assertIs(row['freshness']['target.position_age']['fresh'], fresh)
            self.assertTrue(row['available'])
            self.assertIs(row['executable'], fresh)
        row = self.row(target=dict(self.r.target, position=[20, 0, 0]))
        self.assertTrue(row['checks']['range']['ready'])
        self.assertFalse(row['executable'])
        self.assertTrue(row['execution_reasons'])

    def test_unknown_runtime_and_learning_stay_unknown(self):
        self.c = replace(self.c, learned={})
        self.r = Runtime()
        row = self.row()
        for key in ('available', 'executable', 'learned'):
            self.assertIsNone(row[key])
        for key in ('target', 'resources', 'cooldown', 'casting', 'status'):
            self.assertIsNone(row['checks'][key]['ready'])
        self.assertTrue(row['unknowns'])

    def test_unsupported_equipment_and_passive(self):
        row = self.row('spell.dispelga', equipment={'main': 22040})
        self.assertEqual(row['support'], 'unsupported')
        self.assertTrue(row['equipped'])
        self.assertFalse(row['eligible'])
        self.assertFalse(self.row('spell.dispelga', equipment={'main': 0})['equipped'])
        self.assertEqual(self.row('skill.club')['support'], 'passive')
        self.assertEqual(self.row('weapon_skill.shining_strike')['resources']['tp']['base'], 1000)

    def test_cli_table_and_json(self):
        def run(*args):
            with patch.object(cli, 'build', return_value=self.bundle), contextlib.redirect_stdout(io.StringIO()) as out:
                cli.main(['matrix', '--key', 'spell.cure', *args])
                return out.getvalue()
        self.assertIn('WHM capability matrix', run())
        self.assertIn('target.position_age', run())
        self.assertEqual(json.loads(run('--json'))['rows'][0]['key'], 'spell.cure')
        self.assertFalse(json.loads(run('--kind', 'ability', '--json'))['rows'])
