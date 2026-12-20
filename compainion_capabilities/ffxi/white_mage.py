"""WHM reference presentation and proposed tactics, separate from resolution."""
from dataclasses import asdict
from ..model import Tactics

INCAPACITATING = ('ko', 'sleep_i', 'sleep_ii', 'petrification', 'lullaby', 'penalty',
                  'stun', 'terror')
BLOCKED = {
    'spell': INCAPACITATING + ('silence', 'mute'),
    'trust': INCAPACITATING + ('silence', 'mute'),
    'ability': INCAPACITATING + ('amnesia',),
    'weapon_skill': INCAPACITATING + ('amnesia',),
}


def classification(row):
    name = row.key.split('.')[1]
    family = row.mechanics.get('family')
    if row.kind in ('trait', 'skill', 'trust'):
        return row.kind
    if row.kind == 'weapon_skill':
        return 'resource_support' if name in ('starlight', 'moonlight', 'dagan', 'mystic_boon',
                                               'spirit_taker') else 'weapon_offense'
    if family in ('raise', 'reraise'):
        return 'resurrection'
    if family in ('na',) or name in ('sacrifice', 'erase', 'esuna', 'divine_caress'):
        return 'status_removal'
    if family in ('cure', 'cura', 'curaga', 'regen') or name in ('benediction', 'martyr'):
        return 'healing'
    if family in ('protect', 'protectra', 'shell', 'shellra', 'status_bar_ra', 'ele_bar_ra') or name in (
            'blink', 'stoneskin', 'aquaveil', 'sacrosanctity', 'asylum'):
        return 'protection'
    if name == 'devotion':
        return 'resource_support'
    if family in ('recall', 'teleport') or name in ('invisible', 'sneak', 'deodorize'):
        return 'travel'
    if row.mechanics.get('skill') == 'enfeebling_magic' or name in ('flash', 'repose'):
        return 'enfeebling'
    if 'enemy' in row.mechanics.get('targets', []):
        return 'offensive_magic'
    return 'enhancement'


def profile(bundle):
    return Tactics('party healer', dict(healing=90, status_removal=80, resurrection=75,
                   protection=60, enhancement=50, resource_support=45, enfeebling=30,
                   offensive_magic=20, weapon_offense=10),
                   {key: classification(row) for key, row in bundle.catalog.entries.items()},
                   'Proposed priorities only. Preserve MP, help injured allies and avoid unnecessary casts.')


def advice(tactics, result, runtime):
    """Offer context only. No permission changes, scheduling or dispatch."""
    tag = tactics.tags[result.key]
    priority = tactics.preferences.get(tag)
    if result.available is not True:
        return dict(tag=tag, priority=None, appropriate=None, reason='Availability unconfirmed or blocked')
    if result.key == 'spell.cure':
        percent = runtime.target.get('hp_percent')
        if percent is None or runtime.target.get('relation') != 'party':
            return dict(tag=tag, priority=None, appropriate=None, reason='Need ally health and relation')
        return dict(tag=tag, priority=100 if percent <= 40 else priority,
                    appropriate=percent < 75, reason='Proposed ally threshold below 75%, urgent at 40% or less')
    return dict(tag=tag, priority=priority, appropriate=None, reason='Requires a situational judgment')


def describe(bundle, key, tactics):
    row = bundle.catalog.entries[key]
    return dict(**asdict(row), requirement=asdict(bundle.template.requirements[key]),
                blocked_statuses=BLOCKED.get(row.kind, ()),
                conditional_status='omerta' if row.kind in ('spell', 'trust') else
                'impairment' if row.kind in ('ability', 'weapon_skill') else None,
                proposed_role=tactics.tags[key])


def upcoming(bundle, level):
    if level is None:
        return None
    return sorted(((r.level, key) for key, r in bundle.template.requirements.items()
                   if r.level is not None and r.level > level))


def reference(bundle):
    tactics = profile(bundle)
    return dict(schema=bundle.schema, revision=bundle.catalog.revision, job=bundle.template.job,
                progression=bundle.template.progression,
                tactics=asdict(tactics),
                capabilities=[describe(bundle, k, tactics) for k in sorted(bundle.template.requirements)])
