"""Compare complete F1 tick groups to CGS and report measured horizontal errors."""
from collections import Counter
import itertools
import json
import math
from pathlib import Path
import sys

from tools.formation import Actor, Player, Preference, propose
from tools.native_trust.layouts import layout
from tools.native_trust.review import xyz


def measure(rows):
    first = rows[0]
    order, code = first['order'], first.get('code', 0)
    if any((r['order'], r['master'], r['zone'], r['master_xyz'], r.get('code', 0),
            r.get('rotation')) != (order, first['master'], first['zone'], first['master_xyz'],
                                   code, first.get('rotation')) for r in rows):
        raise ValueError('inconsistent group')
    if len(order) != len(set(order)) or first['master'] in order:
        raise ValueError('ambiguous roster')
    by_id = {r['trust']: r for r in rows}
    if len(rows) != len(by_id) or not by_id.keys() <= set(order):
        raise ValueError('duplicate or unknown member')
    if len(rows) != len(order):
        return 'incomplete', None
    if not code:
        for i, tid in enumerate(order):
            r = by_id[tid]
            if (r['schema'] != 'f1.roam.1' or r['slot'] != i or
                    r['follow'] != (order[i-1] if i else first['master'])):
                raise ValueError('invalid native handoff')
        return 'native', None
    if (type(code) is not int or not 1 <= len(order) <= 5 or
            type(first['rotation']) is not int or not 0 <= first['rotation'] < 256):
        raise ValueError('unsupported selection, rotation or roster')
    mode, gap = divmod(code, 10)
    actors = [Actor(str(i), 'trust', str(t), first['zone']) for i, t in enumerate(order)]
    player = Player('master', first['zone'], tuple(xyz(first['master_xyz'])),
                    -first['rotation'] * math.tau / 256, 0)
    priority = {'naji': 1, 'kupipi': -1} if mode == 6 else {}
    prefs = {a.companion_id: Preference(priority=priority.get(by_id[t]['name'], 0))
             for a, t in zip(actors, order)}
    requests = propose(layout(mode, gap), actors, player, revision=1, now=0,
                       ttl=1, max_age=0, preferences=prefs)
    errors = []
    for t, a in zip(order, actors):
        r, req = by_id[t], requests[a]
        if (r['schema'] != 'cgs.roam.1' or req.slot != r['slot'] or
                math.dist(req.goal, xyz(r['goal'])) > 0.001):
            raise ValueError(f"planner disagreement at {r['seq']}")
        before, after = xyz(r['before']), xyz(r['after'])
        if r['action'] != 'follow' and before != after:
            raise ValueError('movement without route')
        errors.append(math.dist(req.goal[::2], after[::2]))
    worst = max(errors)
    if any(r['action'] not in ('hold', 'follow') for r in rows):
        return 'deferred', worst
    return ('settled' if worst <= .26 else 'moving'), worst


def report(lines):
    rows = [json.loads(line) for line in lines]
    if not rows or any(r['seq'] != i for i, r in enumerate(rows, 1)):
        raise ValueError('empty or discontinuous trace')
    if any(a['tick_us'] > b['tick_us'] for a, b in itertools.pairwise(rows)):
        raise ValueError('reversed clock')
    segments = itertools.groupby(rows, lambda r: (r.get('code', 0), tuple(r['order'])))
    for (code, order), segment in segments:
        group = list(segment)
        ticks = [measure(list(t)) for _, t in itertools.groupby(group, lambda r: r['tick_us'])]
        yield dict(start=group[0]['seq'], end=group[-1]['seq'], code=code, size=len(order),
                   ticks=Counter(s for s, _ in ticks), actions=Counter(r['action'] for r in group),
                   last_error=ticks[-1][1])


if __name__ == '__main__':
    with Path(sys.argv[1]).open() as trace:
        for result in report(trace):
            print(json.dumps(result))
