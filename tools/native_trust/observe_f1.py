"""Read-only F1 sampling for the isolated two-Trust cognition experiment."""
from dataclasses import dataclass
import itertools
import json
import math
import time

from tools.native_trust.check_governed import measure
from tools.native_trust.review import xyz


@dataclass(frozen=True)
class Sample:
    sequence: int
    stamp: float
    roster: tuple
    position: tuple
    mode: int
    state: str
    error: float | None
    separation: float


def sample(rows):
    """Only complete, same-tick, stationary-eligible samples can support a trial."""
    if len(rows) != 2 or len({r['tick_us'] for r in rows}) != 1:
        raise ValueError('need a complete two-member tick')
    first, last = rows
    if (first['master'] != 1001 or first['zone'] != 100 or
            {r['name'] for r in rows} != {'kupipi', 'naji'} or
            first['seq'] + 1 != last['seq'] or
            not 0 <= last['utc_ms'] - first['utc_ms'] < 250):
        raise ValueError('wrong F1 scope or discontinuous sample')
    state, error = measure(rows)
    if state == 'native' and any(r['action'] != 'hold' for r in rows):
        state = 'moving'
    roster = tuple((tid, next(r['name'] for r in rows if r['trust'] == tid))
                   for tid in first['order'])
    gap = math.dist(*(xyz(r['after'])[::2] for r in rows))
    return Sample(last['seq'], first['utc_ms']/1000, roster,
                  tuple(xyz(first['master_xyz'])), first.get('code', 0), state, error, gap)


def read_trace(path):
    with path.open('rb') as stream:
        lines = stream.readlines()
    if lines and not lines[-1].endswith(b'\n'):
        lines.pop()
    rows = list(map(json.loads, lines))
    if len(rows) > 4500 or any(r['seq'] != n for n, r in enumerate(rows, 1)):
        raise ValueError('discontinuous F1 trace')
    if any(a['tick_us'] > b['tick_us'] or a['utc_ms'] > b['utc_ms']
           for a, b in itertools.pairwise(rows)):
        raise ValueError('reversed F1 clock')
    return rows


def recent(path, now=time.time):
    rows = read_trace(path)
    if len(rows) < 4 or len(rows) >= 4480:
        raise ValueError('missing samples or trace near cutoff')
    a, b = sample(rows[-4:-2]), sample(rows[-2:])
    if (not 0 <= now() - b.stamp <= 1.8 or not 0 < b.stamp - a.stamp <= 2 or
            (a.roster, a.position, a.mode) != (b.roster, b.position, b.mode)):
        raise ValueError('stale or unstable observation')
    return a, b


def cadence(rows):
    """Roaming intervals are a server responsiveness proxy, not client frame times."""
    times = [k for k, _ in itertools.groupby(rows, key=lambda r: r['tick_us'])]
    intervals = sorted((b-a)/1e6 for a,b in itertools.pairwise(times))
    if not intervals:
        raise ValueError('insufficient ticks')
    return dict(n=len(intervals), median=intervals[len(intervals)//2],
                p95=intervals[math.ceil(.95*len(intervals))-1], maximum=max(intervals))
