"""Read one private F1 JSONL trace. Preserve measured targets and flag conflicts."""
import argparse
import json
import math
from pathlib import Path


def xyz(point):
    if (not isinstance(point, list) or len(point) != 3 or
            not all(type(v) in (int, float) and math.isfinite(v) for v in point)):
        raise ValueError('missing or invalid XYZ')
    return point


def review(lines):
    last = {}
    previous_tick = tick = cohort = None
    count = 0
    for count, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
            if row['schema'] != 'f1.roam.1' or row['seq'] != count:
                raise ValueError('wrong schema or discontinuous sequence')
            order = row['order']
            master, trust, slot = row['master'], row['trust'], row['slot']
            if (not isinstance(order, list) or len(set(order)) != len(order) or
                    master in order or type(slot) is not int or slot < 0 or
                    not all(type(i) is int and i > 0 for i in [master, trust, row['follow'], *order])):
                raise ValueError('invalid roster or ID')
            index = order.index(trust) if trust in order else None
            expected = None
            if index is not None:
                expected = order[index - 1] if index else master
            before, after = xyz(row['before']), xyz(row['after'])
            current = row['tick_us']
            group = (master, row['zone'], order)
            if cohort != group:
                last.clear()
                previous_tick = tick = None
                cohort = group
            if type(current) is not int or (tick is not None and current < tick):
                raise ValueError('invalid or reversed zone tick')
            if tick != current:
                previous_tick, tick = tick, current
            prior = last.get(trust)
            moved = before != after
            transition = None
            if prior and row['action'] != 'warp':
                old_tick, old_after, was_moving = prior
                if old_tick >= current:
                    raise ValueError('duplicate or reversed Trust tick')
                if old_tick == previous_tick and old_after == before and moved != was_moving:
                    transition = 'start' if moved else 'stop'
            if row['action'] == 'warp' or index is None:
                last.pop(trust, None)
            else:
                last[trust] = current, after, moved
            yield {
                'seq': count, 'tick_us': current, 'utc_ms': row['utc_ms'],
                'trust': trust, 'slot': slot, 'follow': row['follow'],
                'expected_follow': expected,
                'relationship': ('absent' if index is None else
                                 'match' if index == slot and row['follow'] == expected else 'conflict'),
                'distance': row['distance'], 'xyz_gap': math.dist(before, xyz(row['target'])),
                'master_gap': math.dist(before, xyz(row['master_xyz'])),
                'action': row['action'], 'path_requested': row['path_result'] is not None,
                'path_result': row['path_result'], 'moved': moved,
                'displacement_change': transition,
                'elapsed_us': current - prior[0] if prior else None,
            }
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f'line {count}: {exc}') from exc
    if not count:
        raise ValueError('empty capture')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trace', type=Path)
    args = parser.parse_args()
    try:
        with args.trace.open(encoding='utf-8') as stream:
            for event in review(stream):
                print(json.dumps(event, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
