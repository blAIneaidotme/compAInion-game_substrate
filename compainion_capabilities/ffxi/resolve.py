"""Pure, side-effect-free WHM resolution. Unknown facts never authorize an action."""
import math

from ..model import Checks, Resolution
from .white_mage import BLOCKED


CURE_RANGE = 19
CURE_AGES = (('caster', 'roster_age', 60), ('caster', 'vitals_age', 10),
             ('target', 'vitals_age', 10), ('target', 'position_age', 3))


class _Trace(Checks):
    """Optional named slices of the same checks used to decide availability."""

    def __init__(self, details):
        super().__init__()
        self.details = details
        self.start = (0, 0)

    def finish(self, group):
        if self.details is None:
            return
        b, u = self.start
        part = Checks()
        part.blockers = self.blockers[b:]
        part.unknowns = self.unknowns[u:]
        self.details[group] = dict(ready=part.result, blockers=part.blockers,
                                   unknowns=part.unknowns)
        self.start = len(self.blockers), len(self.unknowns)


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        return None
    return value


def minimum(checks, value, threshold, label):
    n = number(value)
    checks.require(None if n is None else n >= threshold,
                   f'{label} requires {threshold}, observed {n}', f'{label} unknown')


def flag(checks, facts, key, expected=True):
    value = facts.get(key)
    text = key.replace('_', ' ')
    checks.require(None if type(value) is not bool else value == expected,
                   f'{text} must be {expected}', f'{text} unknown')


def sublevel(level, trained, ratio):
    if ratio == 0 or trained == 0:
        return 0
    if level is None or trained is None or ratio not in (1, 2, 3):
        return None
    cap = {1: level // 2, 2: level * 2 // 3, 3: level}[ratio]
    return min(trained, max(1, cap))


def eligibility(checks, character, requirement, job):
    level = number(character.level)
    if character.primary == job:
        pass
    elif requirement.primary_only:
        checks.require(False if character.primary else None, f'Requires {job.upper()} main job',
                       'Main job unknown')
        return
    elif character.secondary == job:
        observed = character.progression.get('effective_sublevel')
        level = number(observed) if observed is not None else sublevel(
            level, number(character.secondary_level), character.progression.get('subjob_ratio'))
        minimum(checks, level, 1, 'Active subjob level')
    else:
        known = character.primary and character.secondary
        checks.require(False if known else None, 'No applicable WHM job route',
                       'Main or subjob unknown')
        return
    if requirement.level is not None:
        minimum(checks, level, max(1, requirement.level), 'WHM level')


def progression(checks, character, key, gates):
    stats = character.progression
    if key in character.unlocked:
        checks.require(character.unlocked[key], 'Explicitly locked', 'Unlock state unknown')
    if 'main_level' in gates:
        minimum(checks, character.level, gates['main_level'], 'Main level')
    if 'jp_spent' in gates:
        minimum(checks, stats.get('jp_spent'), gates['jp_spent'], 'WHM JP spent')
    if 'merit' in gates:
        merit = gates['merit']
        minimum(checks, stats.get('merits', {}).get(merit), 1, 'Merit ' + merit)
    if gates.get('points'):
        skill = gates['skill']
        minimum(checks, stats.get('skills', {}).get(skill), gates['points'], skill + ' skill')
    if 'unlock' in gates and key not in character.unlocked:
        checks.unknowns.append('Weapon skill unlock unknown')


def possession(checks, bundle, row, gates, character, runtime):
    learned = equipped = None
    if 'gear' in gates:
        slot, item = next(iter(gates['gear'].items()))
        current = runtime.equipment.get(slot)
        equipped = None if current is None else current == item
        checks.require(equipped, f'Requires item {item} in {slot}', f'{slot} equipment unknown')
    elif row.kind in ('spell', 'trust'):
        ids = character.progression.get('learned_spell_ids')
        learned = character.learned.get(row.key, None if ids is None else row.native_id in ids)
        checks.require(learned, 'Spell not learned', 'Spell learning unknown')
    elif row.kind == 'ability':
        abilities = runtime.facts.get('abilities')
        checks.require(None if abilities is None else row.native_id in abilities,
                       'Absent from current ability list', 'Current ability list unknown')
    elif row.kind == 'weapon_skill':
        item = runtime.equipment.get('main')
        weapon = bundle.catalog.reference['equipment'].get(str(item))
        skill = runtime.equipment.get('weapon_skill')
        if weapon:
            skill = weapon['weapon_skill']
        if item == 0:
            equipped = False
        elif skill is not None:
            equipped = skill == gates['skill']
        checks.require(equipped, 'Requires ' + gates['skill'], 'Main weapon type unknown')
    return learned, equipped


def status_checks(checks, notes, row, runtime, bundle):
    facts = runtime.facts
    statuses = facts.get('statuses')
    if statuses is None:
        checks.unknowns.append('Status effects unknown')
        return
    effects = bundle.catalog.reference.get('effects')
    if effects and any(s not in effects for s in statuses):
        checks.unknowns.append('Unrecognized status effect')
    for effect in BLOCKED[row.kind]:
        if effect in statuses:
            checks.blockers.append('Blocked by ' + effect)
    if 'weakness' in statuses:
        notes.append('Weakness affects maximum HP/MP and speed. Use observed MP and cooldowns.')
    if 'omerta' in statuses and row.kind in ('spell', 'trust'):
        mask = facts.get('omerta_power')
        bit = bundle.catalog.reference['spell_groups'][row.mechanics['group']] - 1
        checks.require(None if type(mask) is not int else not mask & (1 << bit),
                       'Omerta blocks this magic group', 'Omerta power unknown')
    if 'impairment' in statuses and row.kind in ('ability', 'weapon_skill'):
        power = facts.get('impairment_power')
        blocked = (1, 3) if row.kind == 'ability' else (2, 3)
        checks.require(None if type(power) is not int else power not in blocked,
                       'Impairment blocks this action', 'Impairment power unknown')


def distance(runtime):
    def point(value):
        return (isinstance(value, (list, tuple)) and len(value) == 3
                and all(type(x) in (int, float) and math.isfinite(x) for x in value))
    actor = runtime.facts.get('position')
    target = runtime.target.get('position')
    if not point(actor) or not point(target):
        return None
    return math.dist(actor, target)


def target_checks(checks, row, runtime):
    target = runtime.target
    relation = target.get('relation')
    rules = row.mechanics
    allowed = set(rules['targets'])
    if relation is None:
        checks.unknowns.append('Target relation unknown')
        checks.finish('target')
        checks.unknowns.append('Range applicability unknown without target relation')
        checks.finish('range')
        return
    if relation == 'self':
        checks.require('self' in allowed and not rules.get('exclude_self'),
                       'Cannot target self', '')
        checks.finish('target')
        return
    flag(checks, target, 'same_zone')
    flag(checks, target, 'visible')
    flag(checks, target, 'targetable')
    hp = number(target.get('hp'))
    if 'player_dead' in allowed:
        checks.require(None if hp is None else hp == 0, 'Requires a dead target', 'Target HP unknown')
        if relation == 'npc':
            flag(checks, target, 'raisable')
        elif relation in ('party', 'alliance', 'player'):
            flag(checks, target, 'raise_pending', False)
        else:
            checks.blockers.append('Invalid Raise target')
    else:
        kinds = {'party': {'party', 'player_party', 'player', 'friendly', 'player_alliance'},
                 'alliance': {'player_alliance', 'player', 'alliance', 'friendly'},
                 'player': {'player', 'friendly'}, 'enemy': {'enemy', 'hostile'}, 'npc': {'npc'}}
        checks.require(bool(kinds.get(relation, set()) & allowed), 'Target type not allowed', '')
        minimum(checks, hp, 1, 'Target HP')
    if relation == 'party':
        flag(checks, target, 'in_party')
    if row.kind == 'weapon_skill':
        flag(checks, target, 'facing')
    checks.finish('target')
    gap = distance(runtime)
    limit = rules.get('range')
    bonus = number(target.get('combined_hitboxes'))
    if gap is None or limit is None:
        checks.unknowns.append('Distance or range unknown')
    elif gap > 40 and row.kind in ('spell', 'trust'):
        checks.blockers.append('Beyond absolute spell range')
    elif gap > limit:
        checks.require(None if bonus is None else gap <= limit + bonus,
                       f'Out of range at {gap:.2f} yalms', 'Beyond base range, hitboxes unknown')
    checks.finish('range')


def mp_cost(row, runtime):
    return runtime.facts.get('mp_costs', {}).get(row.key, row.mechanics['mp_cost'])


def runtime_checks(checks, notes, row, runtime, bundle):
    facts, rules = runtime.facts, row.mechanics
    minimum(checks, facts.get('hp'), 1, 'Caster HP')
    flag(checks, facts, 'resting', False)
    flag(checks, facts, 'action_ready')
    flag(checks, facts, 'zone_allowed')
    if row.kind in ('spell', 'trust'):
        flag(checks, facts, 'moving', False)
    checks.finish('casting' if row.kind in ('spell', 'trust') else 'action')
    status_checks(checks, notes, row, runtime, bundle)
    checks.finish('status')
    if row.kind in ('spell', 'trust'):
        cost = mp_cost(row, runtime)
        if number(cost) is None:
            checks.unknowns.append('MP cost unknown')
        elif cost:
            minimum(checks, facts.get('mp'), cost, 'MP')
    if 'min_hp' in rules:
        minimum(checks, facts.get('hp'), rules['min_hp'], 'Sacrifice HP')
    if 'min_tp' in rules:
        minimum(checks, facts.get('tp'), rules['min_tp'], 'TP')
    checks.finish('resources')
    if 'min_tp' in rules:
        if facts.get('engaged') is not True and facts.get('prevent_unengaged_ws') is not False:
            if facts.get('prevent_unengaged_ws') is True:
                flag(checks, facts, 'engaged')
            else:
                checks.unknowns.append('Engagement or unengaged weapon skill policy unknown')
        checks.finish('combat')
    if 'timer' in rules:
        remaining = number(runtime.cooldowns.get(rules['timer']))
        checks.require(None if remaining is None else remaining == 0,
                       f'Cooldown remaining {remaining}s', f"Cooldown {rules['timer']} unknown")
        checks.finish('cooldown')
    if row.key == 'spell.cure' and runtime.target.get('relation') == 'enemy':
        flag(checks, runtime.target, 'valid_cure_enemy')
    target_checks(checks, row, runtime)
    checks.unknowns.extend(row.uncertainties)
    checks.finish('evidence')


def execution_checks(row, runtime, details=None):
    checks = _Trace(details)
    if not row.action or not row.action.controller:
        checks.blockers.append('Controller method not implemented' if row.action else 'Passive or trained skill')
        checks.finish('support')
        return checks
    checks.require(runtime.permissions.get(row.key), 'Permission denied', 'Permission unknown')
    if 'supported_methods' in runtime.facts:
        methods = runtime.facts['supported_methods']
        checks.require(None if methods is None else row.action.controller in methods,
                       'Method absent from active controller', 'Active controller methods unknown')
    checks.finish('support')
    if row.key == 'spell.cure':
        target = runtime.target
        name = target.get('name')
        checks.require(None if name is None else name.casefold() == 'exotaru',
                       'Controller only targets Exotaru', 'Target identity unknown')
        flag(checks, target, 'in_party')
        relation = target.get('relation')
        checks.require(None if relation is None else relation == 'party',
                       'Controller requires a party target', 'Party relation unknown')
        flag(checks, target, 'index_valid')
        flag(checks, runtime.facts, 'controller_ready')
        minimum(checks, runtime.facts.get('mp'), 8, 'Controller Cure MP')
        gap = distance(runtime)
        checks.require(None if gap is None else gap <= CURE_RANGE, f'Outside controller range of {CURE_RANGE} yalms',
                       'Controller range unknown')
        checks.finish('controller')
        for owner, key, limit in CURE_AGES:
            obj = target if owner == 'target' else runtime.facts
            age = obj.get(key)
            label = ('Target ' if owner == 'target' else 'Controller ') + key
            checks.require(None if age is None else number(age) is not None and age <= limit,
                           label + ' stale or invalid', label + ' unknown')
            checks.finish(owner + '.' + key)
    return checks


def resolve(bundle, character, runtime, key, *, details=None):
    row = bundle.catalog.entries[key]
    rule = bundle.template.requirements[key]
    checks = _Trace(details)
    notes = []
    eligibility(checks, character, rule, bundle.template.job)
    checks.finish('eligibility')
    eligible = checks.result
    progression(checks, character, key, rule.gates)
    checks.finish('progression')
    unlocked = checks.result
    content = row.mechanics.get('content')
    if content:
        checks.require(runtime.facts.get('content', {}).get(content), f'{content} disabled',
                       f'{content} access unknown')
        checks.finish('content')
    learned, equipped = possession(checks, bundle, row, rule.gates, character, runtime)
    checks.finish('possession')
    if row.action:
        runtime_checks(checks, notes, row, runtime, bundle)
    else:
        notes.append('Passive progression only')
    available = checks.result
    execution = execution_checks(row, runtime, details)
    implemented = bool(row.action and row.action.controller)
    executable = execution.result
    if available is False:
        executable = False
    elif available is None and executable is True:
        executable = None
    return Resolution(key, True, eligible, unlocked, learned, equipped, available,
                      implemented, executable, checks.blockers, checks.unknowns,
                      execution.blockers + execution.unknowns, notes)
