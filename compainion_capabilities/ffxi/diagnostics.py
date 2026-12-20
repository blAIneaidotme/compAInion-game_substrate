"""Inspect local WHM data. No sockets, controller imports or server commands."""
import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path

from ..model import SCHEMA, Character, Runtime
from .extract import PIN, build, coverage, load
from .matrix import matrix_row, table
from .resolve import number, resolve
from .white_mage import advice, describe, profile, reference, upcoming

VIEWS = ('matrix', 'coverage', 'job', 'character', 'available', 'unavailable', 'unknown', 'executable',
         'upcoming', 'missing', 'methods', 'unsupported', 'demo', 'example')


def snapshot(document):
    if (document.get('game') != 'ffxi' or document.get('revision') != PIN
            or type(document.get('schema')) is not int or document['schema'] != SCHEMA):
        raise ValueError('Snapshot needs matching FFXI revision and schema')
    c = Character(**document['character'])
    r = Runtime(**document.get('runtime', {}))
    for value in (c.learned, c.unlocked, c.progression, r.facts, r.target, r.equipment,
                  r.permissions, r.cooldowns):
        if not isinstance(value, dict):
            raise ValueError('Expected snapshot mappings')
    for value in (c.name, c.primary, c.secondary, r.target.get('name'), r.target.get('relation')):
        if value is not None and not isinstance(value, str):
            raise ValueError('Invalid character or target label')
    for value in (c.level, c.secondary_level, c.progression.get('effective_sublevel')):
        if value is not None and (type(value) is not int or not 0 <= value <= 99):
            raise ValueError('Invalid effective job level')
    if c.level == 0:
        raise ValueError('Main level must be positive')
    for values, expected in ((c.progression.get('learned_spell_ids'), int),
                             (r.facts.get('supported_methods'), str),
                             (r.facts.get('statuses'), str), (r.facts.get('abilities'), int)):
        if values is not None and (not isinstance(values, list) or any(type(v) != expected for v in values)):
            raise ValueError('Malformed spell, ability or status list')
    if any(type(n) is not int or n < 0 for k, n in r.equipment.items()
           if k != 'weapon_skill' and n is not None):
        raise ValueError('Invalid equipment ID')
    ratio = c.progression.get('subjob_ratio')
    if ratio is not None and (type(ratio) is not int or ratio not in range(4)):
        raise ValueError('Invalid subjob ratio')
    for field in ('merits', 'skills'):
        if not isinstance(c.progression.get(field, {}), dict):
            raise ValueError('Malformed progression')
    for field in ('content', 'mp_costs'):
        if not isinstance(r.facts.get(field, {}), dict):
            raise ValueError('Malformed runtime')
    for values in (c.learned, c.unlocked, r.permissions, r.facts.get('content', {})):
        if any(v is not None and type(v) is not bool for v in values.values()):
            raise ValueError('Expected true, false or null')
    percent = r.target.get('hp_percent')
    if percent is not None and (number(percent) is None or percent > 100):
        raise ValueError('Invalid target HP percentage')
    return c, r


def example():
    return dict(schema=SCHEMA, game='ffxi', revision=PIN,
                character=dict(name='Hawtsforyou', primary='whm', level=1, secondary='none',
                               secondary_level=0, learned={'spell.cure': True},
                               source='Synthetic WHM demonstration'),
                runtime=dict(source='Synthetic example, no live observations',
                             facts=dict(hp=30, mp=26, statuses=[], resting=False, moving=False,
                                        engaged=False, action_ready=True, zone_allowed=True,
                                        position=[0, 0, 0], roster_age=2, vitals_age=1,
                                        controller_ready=True),
                             target=dict(name='Exotaru', relation='party', in_party=True,
                                         hp=50, hp_percent=50, position=[4, 0, 0], combined_hitboxes=0,
                                         position_age=1, vitals_age=1, index_valid=True,
                                         same_zone=True, visible=True, targetable=True),
                             permissions={'spell.cure': True}, cooldowns={'spell.cure': 0}))


def scenarios(bundle):
    c, r = snapshot(example())
    rows = []
    for name, facts, target in (
            ('normal', {}, {}),
            ('weakness', dict(statuses=['weakness'], hp=7, mp=6), {}),
            ('insufficient_mp', dict(mp=7), {}),
            ('out_of_range', {}, dict(position=[25, 0, 0])),
            ('resting', dict(resting=True), {}),
            ('dead', dict(hp=0, statuses=['ko']), {})):
        state = replace(r, facts={**r.facts, **facts}, target={**r.target, **target})
        result = resolve(bundle, c, state, 'spell.cure')
        rows.append(dict(scenario=name, inputs=asdict(state), **asdict(result)))
    return rows


def report(bundle, view, c, r, key=None):
    data = dict(schema=SCHEMA, game='ffxi', revision=PIN, job='whm', view=view)
    if view == 'coverage':
        return dict(data, **coverage(bundle))
    if view == 'demo':
        return dict(data, source='Synthetic Hawtsforyou WHM 1 and Exotaru', rows=scenarios(bundle))
    tactics = profile(bundle)
    if view == 'job':
        if key:
            return dict(data, capabilities=[describe(bundle, key, tactics)])
        return dict(data, **{k: v for k, v in reference(bundle).items() if k not in data})
    data.update(character=asdict(c), runtime_source=r.source)
    rows = []
    if view == 'upcoming':
        levels = upcoming(bundle, c.level if c.primary == 'whm' else c.progression.get('whm_level'))
        if levels is None:
            return dict(data, rows=None, reason='WHM level unknown')
        return dict(data, rows=[dict(level=n, key=k, gates=asdict(bundle.template.requirements[k]),
                                    acquisition=bundle.catalog.entries[k].acquisition)
                                for n, k in levels if key is None or key == k])
    for k in ([key] if key else sorted(bundle.template.requirements)):
        row = bundle.catalog.entries[k]
        if view == 'matrix':
            rows.append(matrix_row(bundle, c, r, k, tactics))
            continue
        if view in ('methods', 'unsupported'):
            if row.action and bool(row.action.controller) == (view == 'methods'):
                rows.append(dict(key=k, **asdict(row.action)))
            continue
        result = resolve(bundle, c, r, k)
        if view != 'character' and not row.action:
            continue
        if view in ('available', 'unavailable', 'unknown') and result.available is not {
                'available': True, 'unavailable': False, 'unknown': None}[view]:
            continue
        if view == 'executable' and result.executable is not True:
            continue
        if view == 'missing':
            if result.eligible is not True:
                continue
            if not ((result.learned is False and result.unlocked is True) or (row.kind == 'ability' and
                    (result.unlocked is False or 'Absent from current ability list' in result.blockers))):
                continue
        rows.append(dict(**asdict(result), advice=advice(tactics, result, r),
                         acquisition=row.acquisition))
    return dict(data, rows=rows)


def readable(data):
    view = data['view']
    yield f"WHM | {view} | LandSandBoat {PIN[:10]}"
    if view == 'coverage':
        for key, value in data.items():
            if key not in ('schema', 'game', 'revision', 'job', 'view'):
                yield f'{key}  {value}'
        return
    if view == 'job':
        for row in data['capabilities']:
            req, m = row['requirement'], row['mechanics']
            yield f"{row['key']}  level={req['level']}  main_only={req['primary_only']}  {row['proposed_role']}"
            yield f"  gates={req['gates']}  acquisition={row['acquisition']}"
            yield '  ' + '  '.join(f'{k}={v}' for k, v in m.items())
            if row['action']:
                yield f"  blocked={row['blocked_statuses']}  conditional={row['conditional_status']}  {row['action']}"
            if row['uncertainties']:
                yield '  Review ' + ', '.join(row['uncertainties'])
        return
    if view == 'demo':
        yield data['source']
    elif view not in ('methods', 'unsupported'):
        c = data['character']
        yield f"{c['name']}  {c['primary']} {c['level']}  {c['source'] or 'undated'}"
        yield f"Runtime  {data['runtime_source'] or 'unobserved'}"
    if data['rows'] is None:
        yield data['reason']
        return
    if view == 'matrix':
        yield from table(data['rows'])
        return
    for row in data['rows']:
        if view == 'upcoming':
            yield f"Lv {row['level']:2}  {row['key']}  {row['acquisition']['route']}  {row['gates']['gates']}"
        elif view in ('methods', 'unsupported'):
            yield f"{row['key']}  {row['method']}  {row['controller'] or 'unsupported'}"
        else:
            flags = ('eligible', 'unlocked', 'learned', 'equipped', 'available', 'implemented', 'executable')
            state = {True: 'yes', False: 'no', None: '?'}
            yield row.get('scenario', row['key']) + '  ' + '  '.join(f'{k}={state[row[k]]}' for k in flags)
            for key in ('blockers', 'unknowns', 'execution_reasons', 'notes'):
                if row[key]:
                    yield '  ' + key + '  ' + ', '.join(row[key])
            if row.get('advice'):
                yield '  Proposed  ' + str(row['advice'])
    yield f"{len(data['rows'])} entries"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('view', choices=VIEWS)
    parser.add_argument('--catalog', type=Path)
    parser.add_argument('--snapshot', type=Path)
    parser.add_argument('--key')
    parser.add_argument('--kind', choices=('spell', 'ability', 'skill', 'trait', 'weapon_skill', 'trust'))
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.view == 'example':
            print(json.dumps(example(), indent=2))
            return
        bundle = load(args.catalog) if args.catalog else build()
        if args.key and args.key not in bundle.template.requirements:
            parser.error('Unknown WHM key')
        if args.view == 'demo' and (args.snapshot or args.key or args.kind):
            parser.error('The demo uses fixed synthetic inputs')
        if args.snapshot:
            c, r = snapshot(json.loads(args.snapshot.read_text()))
        else:
            c, r = Character('Hawtsforyou'), Runtime()
        data = report(bundle, args.view, c, r, args.key)
        if args.kind:
            field = 'capabilities' if args.view == 'job' else 'rows'
            if field not in data:
                parser.error('This view does not contain capability rows')
            if data[field] is not None:
                data[field] = [v for v in data[field] if bundle.catalog.entries[v['key']].kind == args.kind]
        if args.json:
            print(json.dumps(data, allow_nan=False, sort_keys=True))
        else:
            for line in readable(data):
                print(line)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as exc:
        parser.error(f'Invalid or inaccessible local input ({type(exc).__name__})')
