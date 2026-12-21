"""WHM snapshot projection. All readiness decisions come from resolve()."""
from dataclasses import asdict

from .resolve import CURE_AGES, CURE_RANGE, distance, mp_cost, resolve
from .white_mage import describe


def matrix_row(bundle, character, runtime, key, tactics):
    checks = {}
    result = resolve(bundle, character, runtime, key, details=checks)
    row = bundle.catalog.entries[key]
    info = describe(bundle, key, tactics)
    m = row.mechanics
    facts, target = runtime.facts, runtime.target
    resources = {}
    for resource, field in (('mp', 'mp_cost'), ('hp', 'min_hp'), ('tp', 'min_tp')):
        if field in m:
            required = mp_cost(row, runtime) if resource == 'mp' else m[field]
            resources[resource] = dict(base=m[field], required=required, observed=facts.get(resource))
    ages = {}
    for owner, field, limit in CURE_AGES:
        label = owner + '.' + field
        observed = (target if owner == 'target' else facts).get(field)
        ages[label] = dict(seconds=observed, limit=limit if label in checks else None,
                           fresh=checks[label]['ready'] if label in checks else None)
    timer = m.get('timer')
    return dict(**asdict(result), kind=row.kind, native_id=row.native_id,
                category=info['proposed_role'], requirement=info['requirement'],
                acquisition=row.acquisition, action=info['action'], checks=checks,
                support='passive' if not row.action else
                'implemented' if result.implemented else 'unsupported',
                resources=resources, equipment=runtime.equipment,
                status=dict(observed=facts.get('statuses'), blocked=list(info['blocked_statuses']),
                            conditional=info['conditional_status']),
                target=dict(relation=target.get('relation'), allowed=m.get('targets'),
                            exclude_self=m.get('exclude_self'), distance=distance(runtime),
                            base_range=m.get('range'), combined_hitboxes=target.get('combined_hitboxes'),
                            controller_range=CURE_RANGE if 'controller' in checks else None),
                timing=dict(cast_seconds=m.get('cast_time'), recast_seconds=m.get('recast_time'),
                            timer=timer, remaining_seconds=runtime.cooldowns.get(timer),
                            moving=facts.get('moving'), action_ready=facts.get('action_ready'),
                            controller_ready=facts.get('controller_ready')),
                freshness=ages)


def show(value):
    if value is None:
        return '?'
    if type(value) is bool:
        return 'yes' if value else 'no'
    return str(value)


def table(rows):
    yield 'WHM capability matrix    ? unknown    - inapplicable    times in seconds'
    yield (f'{"Capability":32} {"Category":18} {"Lv":>3} {"Learn":5} {"Gear":4} '
           'Cost Cast CD  Tgt Rng Pos Game Controller   Exec')
    for row in rows:
        req, checks = row['requirement'], row['checks']
        def ready(group):
            return show(checks[group]['ready']) if group in checks else '-'
        pos = ready('target.position_age')
        gear = 'gear' in req['gates'] or row['kind'] == 'weapon_skill'
        learned = row['kind'] in ('spell', 'trust') and not gear
        yield (f"{row['key']:32} {row['category']:18} {show(req['level']):>3} "
               f"{show(row['learned']) if learned else '-':5} "
               f"{show(row['equipped']) if gear else '-':4} "
               f"{ready('resources'):4} {ready('casting'):4} {ready('cooldown'):3} "
               f"{ready('target'):3} {ready('range'):3} {pos:3} {show(row['available']):4} "
               f"{row['support']:12} {show(row['executable']) if row['action'] else '-'}")
    yield 'Cost resources sufficient | CD cooldown ready | Tgt target valid | Rng in range | Pos position fresh'
    for row in rows:
        req, status, checks = row['requirement'], row['status'], row['checks']
        yield row['key']
        yield (f"  {row['acquisition'].get('route', '?')}  eligible={show(row['eligible'])} "
               f"unlocked={show(row['unlocked'])} main_only={show(req['primary_only'])} "
               f"gates={req['gates']} equipment={row['equipment']}")
        if row['action']:
            time, target = row['timing'], row['target']
            yield '  ' + '  '.join(f"{k}={show(checks[k]['ready'])}" for k in
                                    ('resources', 'status', 'casting', 'action', 'combat',
                                     'cooldown', 'target', 'range', 'support', 'controller') if k in checks)
            costs = ' '.join(f"{k.upper()}={show(v['observed'])}/{show(v['required'])}"
                             for k, v in row['resources'].items())
            yield (f"  {costs}  cast={show(time['cast_seconds'])} recast={show(time['recast_seconds'])}"
                   f" remaining={show(time['remaining_seconds'])}  target={show(target['relation'])}"
                   f" allowed={show(target['allowed'])} distance={show(target['distance'])}"
                   f" base_range={show(target['base_range'])} controller_range={show(target['controller_range'])}")
            yield (f"  statuses={show(status['observed'])} blocked={','.join(status['blocked'])}"
                   f" conditional={show(status['conditional'])}")
            yield '  ages ' + '  '.join(
                f"{k}={show(v['seconds'])}" + (f"/{v['limit']} fresh={show(v['fresh'])}"
                                              if v['limit'] is not None else '')
                for k, v in row['freshness'].items())
        for field in ('blockers', 'unknowns', 'execution_reasons', 'notes'):
            if row[field]:
                yield f"  {field}  " + ', '.join(row[field])
    yield f'{len(rows)} entries'
