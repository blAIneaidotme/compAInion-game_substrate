import contextlib
from dataclasses import replace
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from compainion_capabilities.model import (
    ActionDefinition, Bundle, Capability, Character, Checks, GameCatalog, JobTemplate,
    Observation, Requirement, Runtime,
)
from compainion_capabilities.ffxi import diagnostics as cli
from compainion_capabilities.ffxi.extract import DEFAULT_ROOT, PIN, build, coverage, load
from compainion_capabilities.ffxi.resolve import resolve, sublevel
from compainion_capabilities.ffxi.white_mage import profile, reference, upcoming, advice


def synthetic():
    key = 'spell.cure'
    action = ActionDefinition('CastMagic', {}, 'Controls.request_cure')
    entry = Capability(key, 'spell', 1, dict(timer=key, range=20, mp_cost=8, group='white',
                       targets=['player_party', 'self'], family='cure'), {}, ['fixture'], action)
    return Bundle(GameCatalog('ffxi', PIN, {}, {key: entry}, {'spell_groups': {'white': 6}}),
                  JobTemplate('whm', {key: Requirement(1)}, {}))


class ContractTests(unittest.TestCase):
    def test_unknown_does_not_hide_failure(self):
        checks = Checks()
        self.assertTrue(checks.result)
        checks.require(None, '', 'unknown')
        self.assertIsNone(checks.result)
        checks.require(False, 'failure', '')
        self.assertIs(checks.result, False)
        self.assertEqual(checks.unknowns, ['unknown'])

    def test_roundtrip_and_version_rejection(self):
        b = synthetic()
        doc = b.export()
        self.assertEqual(Bundle.restore(doc, 'ffxi', PIN, 'whm'), b)
        for path in ('schema', 'revision', 'game', 'job', 'key'):
            doc = b.export()
            if path == 'schema':
                doc[path] = True
            elif path == 'job':
                doc['template'][path] = 'other'
            elif path == 'key':
                doc['catalog']['entries']['spell.cure'][path] = 'unknown'
            else:
                doc['catalog'][path] = 'mismatch'
            with self.assertRaises(ValueError):
                Bundle.restore(doc, 'ffxi', PIN, 'whm')

    def test_outcomes_do_not_conflate_sent_and_confirmed(self):
        sent = Observation('spell.cure', 'attempt-1', 'sent', 'local send', '1')
        confirmed = replace(sent, stage='confirmed', evidence='healing observed', observed_at='2')
        self.assertEqual(sent.attempt_id, confirmed.attempt_id)
        self.assertNotEqual(sent.stage, confirmed.stage)

    def test_snapshot_rejects_invalid_evidence(self):
        for key, value in (('statuses', 'silence'), ('abilities', [True]), ('mp_costs', [])):
            doc = cli.example()
            doc['runtime']['facts'][key] = value
            with self.assertRaises(ValueError):
                cli.snapshot(doc)
        doc = cli.example()
        doc['runtime']['permissions']['spell.cure'] = 1
        with self.assertRaises(ValueError):
            cli.snapshot(doc)
        doc = cli.example()
        doc['revision'] = 'wrong'
        with self.assertRaises(ValueError):
            cli.snapshot(doc)


class CureTests(unittest.TestCase):
    def setUp(self):
        self.b = synthetic()
        self.c, self.r = cli.snapshot(cli.example())

    def evaluate(self, facts=None, target=None, **changes):
        state = replace(self.r, facts={**self.r.facts, **(facts or {})},
                        target={**self.r.target, **(target or {})}, **changes)
        return resolve(self.b, self.c, state, 'spell.cure')

    def test_six_demos(self):
        rows = cli.scenarios(self.b)
        self.assertEqual([v['executable'] for v in rows], [True, False, False, False, False, False])
        for row, phrase in zip(rows[1:], ('observed 6', 'observed 7', 'range', 'resting', 'Caster HP')):
            self.assertIn(phrase, ' '.join(row['blockers']))

    def test_no_inferred_learning_and_no_inferred_telemetry(self):
        self.c = replace(self.c, learned={})
        self.assertIsNone(self.evaluate().learned)
        self.assertIsNone(self.evaluate().available)
        self.c = replace(self.c, progression={'learned_spell_ids': []})
        self.assertTrue(self.evaluate().unlocked)
        self.assertIs(self.evaluate().available, False)
        self.c = replace(self.c, progression={'learned_spell_ids': [1]})
        result = resolve(self.b, self.c, Runtime(), 'spell.cure')
        self.assertTrue(result.learned)
        self.assertIsNone(result.available)
        self.assertIsNone(result.executable)

    def test_weakness_uses_current_mp(self):
        self.assertTrue(self.evaluate(dict(statuses=['weakness'], mp=8)).executable)
        self.assertFalse(self.evaluate(dict(statuses=['weakness'], mp=7)).available)
        self.assertIsNone(self.evaluate(dict(mp=None)).available)
        self.assertFalse(self.evaluate(dict(mp=8, mp_costs={'spell.cure': 12})).available)

    def test_statuses_and_conditional_restrictions(self):
        for effect in ('sleep_i', 'sleep_ii', 'silence', 'mute', 'stun', 'petrification', 'ko'):
            self.assertIs(self.evaluate(dict(statuses=[effect])).available, False)
        self.assertIsNone(self.evaluate(dict(statuses=['omerta'])).available)
        self.assertFalse(self.evaluate(dict(statuses=['omerta'], omerta_power=32)).available)
        self.assertTrue(self.evaluate(dict(statuses=['omerta'], omerta_power=2)).available)

    def test_runtime_blocks_and_unknowns(self):
        for facts in (dict(moving=True), dict(resting=True), dict(hp=0), dict(action_ready=False),
                      dict(zone_allowed=False)):
            self.assertIs(self.evaluate(facts).available, False)
        for key in ('statuses', 'mp', 'hp', 'moving', 'resting', 'action_ready', 'zone_allowed'):
            self.assertIsNone(self.evaluate({key: None}).available)
        self.assertFalse(self.evaluate(cooldowns={'spell.cure': 0.01}).available)
        self.assertIsNone(self.evaluate(cooldowns={}).available)
        self.assertIsNone(self.evaluate(cooldowns={'spell.cure': -1}).available)

    def test_range_and_targeting(self):
        self.assertTrue(self.evaluate(target=dict(position=[19, 0, 0])).executable)
        game_only = self.evaluate(target=dict(position=[20, 0, 0]))
        self.assertTrue(game_only.available)
        self.assertFalse(game_only.executable)
        self.assertTrue(self.evaluate(target=dict(position=[21, 0, 0], combined_hitboxes=1)).available)
        for target in (dict(in_party=False), dict(same_zone=False), dict(visible=False),
                       dict(hp=0), dict(targetable=False), dict(position=[0, 21, 0])):
            self.assertIs(self.evaluate(target=target).available, False)
        for point in (None, (0, 1), [True, 0, 0], [float('nan'), 0, 1]):
            self.assertIsNone(self.evaluate(target=dict(position=point)).available)

    def test_execution_is_stricter_than_game_eligibility(self):
        for target in (dict(name='SomeoneElse'), dict(position_age=3.001), dict(index_valid=False),
                       dict(vitals_age=-1)):
            result = self.evaluate(target=target)
            self.assertTrue(result.available)
            self.assertIs(result.executable, False)
        self.assertTrue(self.evaluate(dict(roster_age=60), dict(position_age=3, vitals_age=10)).executable)
        self.assertFalse(self.evaluate(dict(roster_age=60.01)).executable)
        self.assertFalse(self.evaluate(dict(supported_methods=[])).executable)
        self.assertFalse(self.evaluate(permissions={'spell.cure': False}).executable)
        self.assertIsNone(self.evaluate(permissions={}).executable)

    def test_qualifying_subjob_and_disallowed_subjob(self):
        self.c = replace(self.c, primary='other', secondary='whm', secondary_level=20,
                         level=10, progression={'subjob_ratio': 1})
        self.assertTrue(self.evaluate().eligible)
        self.c = replace(self.c, progression={'subjob_ratio': 0})
        self.assertFalse(self.evaluate().eligible)
        self.c = replace(self.c, progression={})
        self.assertIsNone(self.evaluate().eligible)
        self.assertEqual([sublevel(99, 99, r) for r in range(4)], [0, 49, 66, 99])
        self.assertEqual(sublevel(1, 12, 1), 1)
        self.assertEqual(sublevel(99, 11, 1), 11)

    def test_tactics_cannot_override_execution(self):
        result = self.evaluate(permissions={})
        tactics = profile(self.b)
        self.assertTrue(advice(tactics, result, self.r)['appropriate'])
        healthy = replace(self.r, target={**self.r.target, 'hp_percent': 75})
        self.assertFalse(advice(tactics, result, healthy)['appropriate'])
        self.assertIsNone(result.executable)

    def test_cli_json_and_console(self):
        for as_json in (False, True):
            out = io.StringIO()
            with patch.object(cli, 'build', return_value=self.b), contextlib.redirect_stdout(out):
                cli.main(['demo'] + (['--json'] if as_json else []))
            if as_json:
                self.assertEqual(len(json.loads(out.getvalue())['rows']), 6)
            else:
                self.assertIn('Synthetic', out.getvalue())
                self.assertIn('insufficient_mp', out.getvalue())


@unittest.skipUnless((DEFAULT_ROOT / 'data/spells.yaml').exists(), 'Local pinned FFXI source required')
class PinnedExtractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = build()

    def setUp(self):
        self.c, self.r = cli.snapshot(cli.example())

    def check_row(self, key, **state):
        return resolve(self.b, self.c, replace(self.r, **state), key)

    def test_determinism_round_trip_and_provenance(self):
        def encode(bundle):
            return json.dumps(bundle.export(), allow_nan=False, sort_keys=True, separators=(',', ':'))
        first = encode(self.b)
        self.assertEqual(first, encode(build()))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'whm.json'
            path.write_text(first)
            self.assertEqual(load(path), self.b)
        digest = hashlib.sha256((DEFAULT_ROOT / 'data/spells.yaml').read_bytes()).hexdigest()
        self.assertEqual(self.b.catalog.provenance['files']['data/spells.yaml'], digest)

    def test_whm_only_and_full_level_coverage(self):
        info = coverage(self.b)
        self.assertEqual(info['counts'], dict(spell=114, ability=9, trait=23, skill=9,
                                              weapon_skill=25, trust=122))
        self.assertEqual(info['controllers'], ['spell.cure'])
        self.assertEqual(info['unknown_routes'], ['spell.diaga_ii'])
        self.assertEqual(info['equipment'], 5242)
        self.assertEqual(self.b.template.job, 'whm')
        self.assertEqual(set(map(int, self.b.template.progression['experience'])), set(range(1, 100)))
        self.assertEqual(len(self.b.catalog.entries['skill.club'].mechanics['caps']), 99)
        for row in self.b.catalog.entries.values():
            self.assertNotIn('jobs', row.mechanics)
            self.assertTrue(row.sources)
            if row.acquisition['route'] == 'scroll':
                self.assertIsInstance(row.acquisition['item'], int)

    def test_white_magic_data_and_acquisition(self):
        rows = self.b.catalog.entries
        cure = rows['spell.cure']
        self.assertEqual(cure.acquisition['item'], 4609)
        self.assertEqual(cure.native_id, 1)
        self.assertEqual([cure.mechanics[k] for k in ('mp_cost', 'cast_time', 'recast_time', 'range')],
                         [8, 2, 5, 20])
        self.assertEqual(rows['spell.cure_ii'].mechanics['cast_time'], 2.25)
        self.assertEqual(rows['spell.addle'].acquisition['item'], 4849)
        self.assertEqual(rows['spell.raise'].mechanics['targets'], ['player_dead'])
        self.assertTrue(rows['ability.asylum'].uncertainties)
        self.assertTrue(rows['spell.full_cure'].uncertainties)
        self.assertTrue(rows['spell.shellra_v'].uncertainties)

    def test_reference_and_progression_are_not_possession(self):
        tags = set(profile(self.b).tags.values())
        self.assertTrue({'healing', 'status_removal', 'resurrection', 'protection',
                         'enhancement', 'enfeebling', 'offensive_magic'} <= tags)
        self.assertEqual(len(reference(self.b)['capabilities']), 302)
        self.assertIn((11, 'spell.cure_ii'), upcoming(self.b, 10))
        self.assertEqual(upcoming(self.b, 99), [])
        self.assertFalse(self.check_row('spell.cure_ii').eligible)
        self.c = replace(self.c, level=11)
        self.assertTrue(self.check_row('spell.cure_ii').eligible)
        self.assertIsNone(self.check_row('spell.cure_ii').learned)

    def test_subjob_main_only_and_effective_level(self):
        self.c = replace(self.c, primary='other', secondary='whm', level=99, secondary_level=99,
                         progression={'effective_sublevel': 49})
        self.assertFalse(self.check_row('ability.benediction').eligible)
        self.assertFalse(self.check_row('ability.afflatus_solace').eligible)
        self.assertTrue(self.check_row('ability.divine_seal').eligible)
        self.assertTrue(self.check_row('spell.cure_iv').eligible)
        self.assertFalse(self.check_row('spell.cure_v').eligible)
        self.assertFalse(self.check_row('spell.reraise_iv').eligible)

    def test_merits_ability_list_and_sacrifice_hp(self):
        self.c = replace(self.c, level=75, progression={'merits': {'martyr': 0}})
        self.assertFalse(self.check_row('ability.martyr').unlocked)
        self.c = replace(self.c, progression={'merits': {'martyr': 1}})
        facts = dict(self.r.facts, abilities=[153], content={'toau': True})
        for hp, expected in [(3, False), (4, True)]:
            result = self.check_row('ability.martyr', facts=dict(facts, hp=hp),
                                    cooldowns={'ability.27': 0})
            self.assertIs(result.available, expected)
            self.assertFalse(result.executable)
        self.assertFalse(self.check_row('ability.martyr', facts=dict(facts, abilities=[])).available)
        self.assertTrue(self.check_row('ability.divine_seal').unlocked)

    def test_job_point_gift_thresholds(self):
        for key, n in [('spell.reraise_iv', 100), ('spell.full_cure', 1200)]:
            self.c = replace(self.c, level=99, progression={'jp_spent': n - 1})
            self.assertFalse(self.check_row(key).unlocked)
            self.c = replace(self.c, progression={'jp_spent': n})
            self.assertTrue(self.check_row(key).unlocked)
            self.assertIsNone(self.check_row(key).learned)

    def test_equipment_grants_are_temporary(self):
        self.c = replace(self.c, level=99)
        key = 'spell.dispelga'
        self.assertIsNone(self.check_row(key).equipped)
        self.assertFalse(self.check_row(key, equipment={'main': 0, 'sub': 22040}).equipped)
        row = self.check_row(key, equipment={'main': 22040}, facts=dict(self.r.facts, mp=200),
                             target=dict(self.r.target, relation='enemy'), cooldowns={key: 0})
        self.assertIsNone(row.learned)
        self.assertTrue(row.available)
        self.assertFalse(row.executable)

    def test_weapon_skill_and_combat_state(self):
        self.c = replace(self.c, progression={'skills': {'club': 5}})
        key = 'weapon_skill.shining_strike'
        target = dict(self.r.target, position=[2, 0, 0], relation='enemy', facing=True)
        facts = dict(self.r.facts, prevent_unengaged_ws=True, engaged=True, tp=1000)
        def evaluate(**changes):
            return self.check_row(key, equipment={'main': 22040}, target=target,
                                  facts={**facts, **changes})
        self.assertTrue(evaluate().available)
        self.assertFalse(evaluate(engaged=False).available)
        self.assertFalse(evaluate(tp=999).available)
        self.assertFalse(evaluate(statuses=['impairment'], impairment_power=2).available)
        self.assertFalse(self.check_row('weapon_skill.hexa_strike').unlocked)
        self.assertFalse(self.check_row('weapon_skill.dagan').unlocked)

    def test_raise_and_scholar_only_flag(self):
        self.c = replace(self.c, level=99, learned={'spell.raise': True, 'spell.poisona': True})
        self.assertTrue(self.check_row('spell.poisona', cooldowns={'spell.poisona': 0}).available)
        for hp, pending, ok in [(0, False, True), (1, False, False), (0, True, False)]:
            row = self.check_row('spell.raise', target=dict(self.r.target, hp=hp, raise_pending=pending),
                                 facts=dict(self.r.facts, mp=150), cooldowns={'spell.raise': 0})
            self.assertIs(row.available, ok)

    def test_read_only_views_and_partitions(self):
        reports = {v: cli.report(self.b, v, self.c, self.r) for v in cli.VIEWS if v != 'example'}
        for data in reports.values():
            json.dumps(data, allow_nan=False)
            self.assertTrue(list(cli.readable(data)))
        def keys(view):
            return {item['key'] for item in reports[view]['rows']}
        self.assertEqual(keys('methods'), {'spell.cure'})
        self.assertEqual(keys('executable'), {'spell.cure'})
        self.assertEqual(len(keys('unsupported')), 269)
        self.assertEqual(len(keys('available') | keys('unavailable') | keys('unknown')), 270)
        self.assertFalse(keys('unknown') & keys('missing'))
        self.assertEqual(keys('character'), set(self.b.catalog.entries))

    def test_missing_excludes_unverified_gifts_and_unknown_abilities(self):
        c = replace(self.c, level=11, learned={}, progression={'learned_spell_ids': [1]})
        report = cli.report(self.b, 'missing', c, self.r)
        keys = {v['key'] for v in report['rows']}
        self.assertIn('spell.cure_ii', keys)
        self.assertNotIn('spell.reraise_iv', keys)
        self.assertNotIn('ability.benediction', keys)

    def test_unknown_status_and_passive_content_do_not_pass(self):
        row = self.check_row('spell.cure', facts=dict(self.r.facts, statuses=['unrecognized']))
        self.assertIsNone(row.available)
        self.c = replace(self.c, level=50)
        self.assertIsNone(self.check_row('trait.divine_veil.1').available)
        self.assertFalse(self.check_row('trait.divine_veil.1', facts={'content': {'cop': False}}).available)

    def test_synthetic_cure_cases_match_existing_controller_without_sending(self):
        from psms_ffxi_control_v1 import Controls
        for row in cli.scenarios(self.b):
            with self.subTest(case=row['scenario']):
                inputs = row['inputs']
                facts, target = inputs['facts'], inputs['target']
                c = Controls(1, spell_cast_times={1: ('Cure', 2)})
                c.dead = facts['hp'] == 0
                c.pos = tuple(facts['position'])
                c.rest = 'resting' if facts['resting'] else 'idle'
                c.target = 2
                c.party = {1: 10, 2: 10}
                c.names[2] = b'exotaru'
                c.indices[2] = 4
                c.party_observed_at = 98
                c.visible[2] = tuple(target['position']), 99
                c.vitals[1] = (facts['hp'], facts['mp'], 100, 100), 99
                c.vitals[2] = (target['hp'], 0, target['hp_percent'], 0), 99
                self.assertEqual(c.cure_blocker(100) is None, row['executable'])
