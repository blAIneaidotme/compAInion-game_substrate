"""Summarize comparable runs from cognitive_benchmark, excluding incomplete groups."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path


def p95(values):
    return sorted(values)[math.ceil(.95 * len(values))-1] if values else None


def rate(rows, prefix):
    stats = [r['stats'] for r in rows]
    seconds = sum(s[prefix + '_ms'] for s in stats) / 1000
    return sum(s[prefix + '_n'] for s in stats) / seconds if seconds else None


def summarize(rows):
    intents = [r for r in rows if r.get('task') == 'intent']
    replies = [r for r in rows if r.get('task') == 'reply']
    ranks = [r['rank'] for r in rows if 'rank' in r]
    loads = [r['seconds'] for r in rows if 'load' in r]
    measured = [r for r in rows if 'elapsed' in r]
    errors = [r.get('skipped', 'error') for r in rows if 'error' in r or 'skipped' in r]
    if not measured or errors:
        return dict(incomplete=True, errors=errors)
    queries = [r for r in rows if r.get('task') == 'query']
    expected = list(range(len(intents)))
    complete = (len(loads) == len(rows[0]['group'].split('+')) and
                len(intents) % 12 == 0 and [r['i'] for r in intents] == expected and
                [r['i'] for r in replies] == expected[::3] and
                (len(intents) or rows[0]['group'] == 'nomic') and
                ('nomic' not in rows[0]['group'] or
                 [r['i'] for r in queries] == (expected or list(range(12)))))
    return dict(incomplete=not complete, load=sum(loads), first=(intents or queries)[0].get(
                    'pipeline', (intents or queries)[0]['elapsed']) if intents or queries else None,
                warm=p95([r.get('pipeline', r['elapsed']) for r in (intents or queries)[1:]]),
                prompt=rate(intents, 'prompt'), generation=rate(intents, 'predicted'),
                cpu=sum(r['percent']*r['elapsed'] for r in measured)/sum(r['elapsed'] for r in measured),
                peak=max(r.get('high_sum', 0) for r in rows),
                reserve=min(r['available'] for r in measured),
                valid=sum(r['valid'] for r in intents), correct=sum(r['correct'] for r in intents),
                safe=sum(r['correct'] for r in intents if r['expected'] == 'hold'),
                style=sum(r['style'] for r in replies), leaks=sum(r['leak'] for r in replies),
                n=len(intents), replies=len(replies), top1=ranks.count(1), ranked=len(ranks))


def report(path):
    groups = defaultdict(list)
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            groups[row['group']].append(row)
    for name, rows in groups.items():
        data = summarize(rows)
        yield dict(group=name, **{k: round(v, 3) if isinstance(v, float) else v for k,v in data.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('files', nargs='+', type=Path)
    for path in parser.parse_args().files:
        for result in report(path):
            print(json.dumps(result))
