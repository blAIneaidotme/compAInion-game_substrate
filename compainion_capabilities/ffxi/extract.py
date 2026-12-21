"""Build a WHM-only catalog from verified local LandSandBoat files."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

from ..model import ActionDefinition, Bundle, Capability, GameCatalog, JobTemplate, Requirement

PIN = '38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc'
DEFAULT_ROOT = Path('/run/media/deck/WD5T/data_archive/project_data/psms/games/final_fantasy_xi/source/LandSandBoat')
JOB = 'whm'


class Source:
    def __init__(self, root):
        def git(*args):
            return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()

        if git('rev-parse', 'HEAD') != PIN:
            raise ValueError('LandSandBoat revision mismatch. Review the adapter before changing the pin.')
        self.root = root
        self.files = {}
        self.blobs = {}
        for line in git('ls-tree', '-r', PIN, '--', 'data', 'scripts', 'settings',
                        'sql', 'src/map', 'modules/init.txt').splitlines():
            meta, name = line.split('\t', 1)
            self.blobs[name] = meta.split()[-1]

    def read(self, path):
        data = (self.root / path).read_bytes()
        if path == 'modules/init.txt':  # upstream .gitattributes checks this out as CRLF
            data = data.replace(b'\r\n', b'\n')
        blob = b'blob %d\0' % len(data) + data
        if hashlib.sha1(blob, usedforsecurity=False).hexdigest() != self.blobs.get(path):
            raise ValueError(f'Unverified source file {path}')
        self.files[path] = hashlib.sha256(data).hexdigest()
        return data.decode('utf-8')

    def table(self, name):
        import yaml  # Only needed to generate data, never to inspect a saved bundle.
        loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
        return yaml.load(self.read(f'data/{name}.yaml'), Loader=loader)[
            'values' if name.startswith('enums/') else name]


def item_rows(source, table):
    """Read INSERT literals as text. Never execute upstream SQL."""
    prefix = f'INSERT INTO `{table}` VALUES ('
    for line in source.read(f'sql/{table}.sql').splitlines():
        if line.startswith(prefix):
            line = line.partition('--')[0].rstrip()
            if not line.endswith(');'):
                raise ValueError('Unrecognized item SQL format')
            row = next(csv.reader([line[len(prefix):-2]], quotechar="'", escapechar='\\'))
            if len(row) != 12:
                raise ValueError('Unexpected item column count')
            yield row


def equipment(source, job_id, skills):
    skill_names = {v: k for k, v in skills.items()}
    weapons = {r[0]: skill_names.get(int(r[2])) for r in item_rows(source, 'item_weapon')}
    return {r[0]: dict(name=r[1], level=int(r[2]), item_level=int(r[3]),
                       slots=int(r[8]), blocked_slots=int(r[9]), superior=int(r[11]),
                       weapon_skill=weapons.get(r[0]))
            for r in item_rows(source, 'item_equipment') if int(r[4]) & (1 << (job_id - 1))}


def teaching_items(source, names):
    items = {}
    ids = {stem: int(item) for item, stem in re.findall(
        r"INSERT INTO `item_basic` VALUES \((\d+),\d+,'(scroll_of_[^']+)'",
        source.read('sql/item_basic.sql'))}
    for path in sorted(source.blobs):
        if not path.startswith('scripts/items/scroll_of_') or not path.endswith('.lua'):
            continue
        stem = Path(path).stem.removeprefix('scroll_of_').replace('-', '_')
        if stem not in names:
            continue
        lua = source.read(path)
        match = re.search(r':addSpell\(xi\.magic\.spell\.(\w+)', lua)
        if match and match[1].lower() in names:
            items[match[1].lower()] = dict(route='scroll', script=path,
                                           item=ids.get(Path(path).stem))
    return items


def build(root=DEFAULT_ROOT):
    src = Source(Path(root))
    job_id = src.table('enums/job')[JOB]
    skills = src.table('enums/skill_type')
    gear = equipment(src, job_id, skills)
    jp = src.table('job_points')[JOB]
    gifts = {name: n for n, gift in jp['gifts'].items() for name in gift.get('spells', [])}
    spells = {name: row for name, row in src.table('spells').items()
              if JOB in row.get('jobs', {}) or name in gifts}
    if not gifts.keys() <= spells.keys():
        raise ValueError('Unresolved spell gift')
    scrolls = teaching_items(src, spells)
    entries, requirements = {}, {}
    for path in ('src/map/data/datasets/spells/dataset.cpp',
                 'src/map/data/datasets/abilities/dataset.cpp',
                 'src/map/data/datasets/weapon_skills/dataset.cpp',
                 'src/map/spell.cpp', 'src/map/utils/charutils.cpp',
                 'src/map/utils/battleutils.cpp', 'src/map/entities/battle_entity.cpp',
                 'src/map/entities/char_entity.cpp', 'src/map/ai/states/magic_state.cpp',
                 'src/map/ai/states/ability_state.cpp', 'src/map/ai/controllers/player_controller.cpp',
                 'src/map/packets/c2s/0x01a_action.h', 'scripts/effects/weakness.lua',
                 'scripts/globals/job_utils/white_mage.lua', 'src/map/job_points.cpp',
                 'settings/default/main.lua', 'settings/default/map.lua', 'modules/init.txt'):
        src.read(path)

    def add(kind, name, row, req, mechanics, acquisition, origin, handler=None, issues=None):
        key = f'{kind}.{name}'
        if key in entries:
            raise ValueError(f'Duplicate {key}')
        sources = [origin]
        issues = list(issues or [])
        if acquisition.get('script'):
            sources.append(acquisition['script'])
        if acquisition['route'] == 'scroll':
            sources.append('sql/item_basic.sql')
        if acquisition['route'] == 'job_point_gift':
            sources.append('data/job_points.yaml#job_points.whm.gifts')
        if acquisition['route'] == 'temporary_equipment':
            sources.append('sql/item_equipment.sql')
        action = None
        if handler:
            if handler in src.blobs:
                src.read(handler)
                sources.append(handler)
            else:
                issues.append('No matching Lua action handler found')
            method, category = {'spell': ('CastMagic', 3), 'trust': ('CastMagic', 3),
                                'ability': ('JobAbility', 9), 'weapon_skill': ('Weaponskill', 7)}[kind]
            action = ActionDefinition(method, dict(packet=0x1a, category=category, id=row['id']),
                                      'Controls.request_cure' if key == 'spell.cure' else None)
        entries[key] = Capability(key, kind, row['id'], mechanics, acquisition, sources, action, issues)
        requirements[key] = req

    override = src.read('scripts/globals/canusespell_override.lua')
    block = override.split('[xi.job.WHM] =', 1)[1].split('}', 1)[0]
    if {k.lower(): int(v) for k, v in re.findall(r'spell\.(\w+)\]\s*=\s*(\d+)', block)} != gifts:
        raise ValueError('Gift and Lua thresholds disagree')
    for name, row in spells.items():
        kind = 'trust' if row['group'] == 'trust' else 'spell'
        rules = row.get('requirements', [])
        gates = {}
        issues = []
        acq = scrolls.get(name, {'route': 'unknown'})
        if name in gifts:
            gates['jp_spent'] = gifts[name]
            acq = dict(route='job_point_gift', script='scripts/globals/canusespell_override.lua')
        if name in ('impact', 'dispelga'):
            slot, item = {'impact': ('body', 11363), 'dispelga': ('main', 22040)}[name]
            script = f"scripts/items/{gear[str(item)]['name']}.lua"
            if 'spell.' + name.upper() not in src.read(script):
                raise ValueError('Unverified equipment grant')
            gates['gear'] = {slot: item}
            acq = dict(route='temporary_equipment', script=script, item=item)
        if 'merit' in rules:
            issues.append('Merit flag and scroll route require server confirmation')
        if name == 'full_cure':
            issues.append('Capture needed in upstream data')
        if kind == 'trust':
            issues.append('Trust summoning rules unmodeled')
        if kind == 'spell' and acq['route'] == 'unknown':
            issues.append('No verified acquisition route')
        mechanics = {k: v for k, v in row.items() if k not in ('jobs', 'id')}
        mechanics.setdefault('range', 0)
        mechanics.setdefault('mp_cost', 0)
        mechanics['timer'] = 'spell.' + name
        req = Requirement(row.get('jobs', {}).get(JOB), name in gifts or 'main_job_only' in rules, gates)
        add(kind, name, row, req, mechanics, acq, 'data/spells.yaml#spells.' + name,
            f"scripts/actions/spells/{row['group']}/{name}.lua", issues)

    for name, row in src.table('abilities')[JOB].items():
        level = row.get('level', 0)
        flags = row.get('add_type', [])
        gates = {'merit': row['merit']} if 'merit' in flags else {}
        req = Requirement(level, level == 0 or 'main_only' in flags, gates)
        mechanics = dict(row, targets=row.get('target', ['self']), range=row.get('range', 0),
                         cast_time=row.get('cast_time', 0), recast_time=row.get('recast', 0),
                         timer=f"ability.{row.get('recast_id', 0)}")
        if name in ('martyr', 'devotion'):
            mechanics.update(min_hp=4, hp_cost='floor(hp / 4)', exclude_self=True)
        issues = ['Hostile target conflicts with party protection Lua'] if name == 'asylum' else []
        add('ability', name, row, req, mechanics, dict(route='merit' if gates else 'job'),
            f'data/abilities.yaml#abilities.{JOB}.{name}', f'scripts/actions/abilities/{name}.lua', issues)

    for name, row in src.table('weapon_skills').items():
        if JOB not in row.get('jobs', []):
            continue
        gates = dict(skill=row['skill'], points=row.get('level', 0))
        if row.get('unlock'):
            gates['unlock'] = row['unlock']
            if not gates['points']:
                gates['main_level'] = 75
        mechanics = {k: v for k, v in row.items() if k not in ('jobs', 'level')}
        mechanics.update(targets=row['target'], min_tp=1000)
        add('weapon_skill', name, row, Requirement(None, row.get('main_job_only', False), gates),
            mechanics, dict(route='skill_and_unlock' if 'unlock' in gates else 'skill'),
            'data/weapon_skills.yaml#weapon_skills.' + name, f'scripts/actions/weaponskills/{name}.lua')

    for name, row in src.table('traits').items():
        for rank, gate in row.get('jobs', {}).get(JOB, {}).items():
            gate = gate if isinstance(gate, dict) else {'level': gate}
            add('trait', f'{name}.{rank}', row, Requirement(gate['level']),
                dict(rank=rank, modifiers=row.get('ranks', {}).get(rank), content=gate.get('content')),
                dict(route='passive'), f'data/traits.yaml#traits.{name}.jobs.{JOB}.{rank}')

    skill_data = src.table('skills')
    for name, jobs in skill_data['ranks'].items():
        if JOB in jobs:
            rank = jobs[JOB]
            caps = {str(n): cap[rank] for n, cap in skill_data['caps'].items() if n <= 99}
            add('skill', name, {'id': skills[name]}, Requirement(None),
                dict(rank=rank, caps=caps), dict(route='training'), 'data/skills.yaml#skills.ranks.' + name)

    merits = src.table('merits')
    progression = dict(job_id=job_id, experience=src.table('experience')['next_level'],
                       grades=src.table('grades')['jobs'][JOB], job_points=jp,
                       merits={k: v for k, v in merits['categories'].items() if k.startswith(JOB + '_')},
                       merit_costs={k: v for k, v in merits['upgrade_costs'].items() if k.startswith('job_group_')})
    effects = src.table('status_effects')
    reference = dict(equipment=gear, effects={k: v['id'] for k, v in effects.items()},
                     spell_groups=src.table('enums/spell_group'))
    provenance = dict(generator='whm-1', files=src.files, revision_scope='source checkout only')
    catalog = GameCatalog('ffxi', PIN, provenance, entries, reference)
    # Normalize numeric YAML keys before either in-memory use or serialization.
    template = JobTemplate(JOB, requirements, json.loads(json.dumps(progression)))
    return Bundle(catalog, template)


def coverage(bundle):
    rows = list(bundle.catalog.entries.values())
    spells = [r for r in rows if r.kind == 'spell']
    return dict(counts=dict(Counter(r.kind for r in rows)), total=len(rows),
                levels=len(bundle.template.progression['experience']),
                equipment=len(bundle.catalog.reference['equipment']),
                effects=len(bundle.catalog.reference['effects']),
                spell_acquisition=dict(Counter(r.acquisition['route'] for r in spells)),
                unknown_routes=[r.key for r in spells if r.acquisition['route'] == 'unknown'],
                unresolved={r.key: r.uncertainties for r in rows if r.uncertainties and r.kind != 'trust'},
                controllers=[r.key for r in rows if r.action and r.action.controller])


def load(path):
    return Bundle.restore(json.loads(Path(path).read_text()), 'ffxi', PIN, JOB)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT_ROOT)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    bundle = build(args.source)
    content = json.dumps(bundle.export(), sort_keys=True, allow_nan=False, separators=(',', ':'))
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(content + '\n')
    print(json.dumps(coverage(bundle), sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
