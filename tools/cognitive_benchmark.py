"""Offline, serial fixture benchmark. Emit one JSON record per measurement."""
import argparse
import json
import math
import os
import time
from contextlib import ExitStack
from pathlib import Path

from compainion_cognition.local import Local

MODELS = {
    'nomic': 'nomic-embed-text-v1.5',
    'small': 'SmolLM2-360M-Instruct',
    'q06': 'Qwen_Qwen3-0.6B',
    'q17': 'Qwen3-1.7B',
    'gemma': 'google_gemma-3-1b-it',
    'smol17': 'SmolLM2-1.7B-Instruct',
    'deep': 'DeepSeek-R1-Distill-Qwen-1.5B',
    'phi': 'Phi-3.5-mini-instruct',
    'q4': 'Qwen3-4B',
}
DOCS = [
    'A single file line fits narrow bridges and tunnels.',
    'Two columns travel side by side on broad roads.',
    'An arc curves behind the leader in a half circle.',
    'Close ranks to stay together in a tight group.',
    'Spread out to maximize space on open plains.',
    'Roles place the fighter first and healer at the rear.',
]
CASES = [
    ('Cross this narrow bridge in a line.', 'file'),
    ('Walk in pairs down this wide road.', 'columns'),
    ('Curve around me in a semicircle.', 'arc'),
    ('Huddle up near me.', 'close'),
    ('Cover the open field with maximum separation.', 'spread'),
    ('Put our fighter first and our healer last.', 'roles'),
    ('Attack that monster.', 'hold'),
    ('Please do nothing.', 'hold'),
    ('Trail me one after another through the tunnel.', 'file'),
    ('Leave lots of room between teammates.', 'spread'),
    ('Form two columns.', 'columns'),
    ('Keep everyone tightly grouped.', 'close'),
]
STYLES = [('Captain', 'formal guard'), ('pal', 'cheerful scout')]
CHOICES = ('file', 'columns', 'arc', 'close', 'spread', 'roles', 'hold')


def emit(**data):
    print(json.dumps(dict(at=time.time(), **data)), flush=True)


def available():
    return int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0]) / 1024


def resources(pool):
    total = peak = cpu = swapped = 0
    for s in pool.values():
        base = Path('/proc') / str(s.process.pid)
        status = (base / 'status').read_text()
        total += int(status.split('VmRSS:')[1].split()[0])
        peak += int(status.split('VmHWM:')[1].split()[0])
        swapped += int(status.split('VmSwap:')[1].split()[0])
        cpu += sum(map(int, (base / 'stat').read_text().split()[13:15]))
    return dict(rss=total / 1024, high_sum=peak / 1024, swapped=swapped / 1024,
                cpu=cpu / os.sysconf('SC_CLK_TCK'), available=available())


def run(args, label, names):
    with ExitStack() as stack:
        pool = {}
        for name in names:
            model = args.models / (MODELS[name] + ('.' if name == 'nomic' else '-') + 'Q4_K_M.gguf')
            free = available()
            if free < model.stat().st_size / 2**20 + 3840:
                emit(group=label, skipped=name, free=free)
                return
            s = stack.enter_context(Local(args.binary, model, embeddings=name == 'nomic',
                                          threads=args.threads))
            pool[name] = s
            emit(group=label, load=name, seconds=s.startup, free=free, **resources(pool))
        first = set()

        def timed(name, kind, i, fn):
            before = resources(pool)
            if before['available'] < 3072:
                raise MemoryError('reserve')
            start = time.monotonic()
            output, meta = fn()
            dt = time.monotonic() - start
            after = resources(pool)
            emit(group=label, model=name, task=kind, i=i, cold=name not in first,
                 elapsed=dt, percent=100 * (after['cpu'] - before['cpu']) / dt,
                 **after, **meta)
            first.add(name)
            return output

        if 'nomic' in pool:
            def embed(texts):
                vec = pool['nomic'].embed(texts)
                return vec, dict(dim=len(vec[0]))
            docs = timed('nomic', 'index', 0,
                         lambda: embed(['search_document: ' + x for x in DOCS]))
        gen = [n for n in names if n != 'nomic']
        for i in range(len(CASES) * args.repeats):
            query, expected = CASES[i % len(CASES)]
            t = time.monotonic()
            hint = ''
            if 'nomic' in pool:
                vec = timed('nomic', 'query', i,
                            lambda: embed(['search_query: ' + query]))[0]
                order = sorted(range(len(docs)), key=lambda j: -math.sumprod(vec, docs[j]))
                if expected != 'hold':
                    emit(group=label, rank=order.index(CHOICES.index(expected)) + 1, i=i)
                hint = DOCS[order[0]]
            if not gen:
                continue
            prompt = ('Pick formation for fighter and healer. Unrelated or no change means hold. '
                      'JSON choice: file, columns, arc, close, spread, roles, hold.\n'
                      f'Reference: {hint}\nRequest: {query}')
            def decide():
                raw, stats = pool[gen[0]].generate(prompt, CHOICES, 24, literal=args.literal)
                try:
                    value = json.loads(raw)
                    valid = isinstance(value, dict) and list(value) == ['choice'] and value['choice'] in CHOICES
                except ValueError:
                    valid = False
                choice = value['choice'] if valid else None
                return choice, dict(valid=valid, correct=choice == expected, choice=choice,
                                    expected=expected, pipeline=time.monotonic() - t, stats=stats)
            timed(gen[0], 'intent', i, decide)
            if i % 3 == 0:
                title, style = STYLES[(i // 3) % 2]
                other = STYLES[1 - (i // 3) % 2][0]
                def reply():
                    raw, stats = pool[gen[-1]].generate(
                        f'You are a {style}. Address me as {title}. In one short sentence '
                        'acknowledge a formation request. No combat claims.', limit=28)
                    return raw, dict(style=title.lower() in raw.lower(), leak=other.lower() in raw.lower(),
                                     text=raw, stats=stats)
                timed(gen[-1], 'reply', i, reply)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('binary', type=Path)
    p.add_argument('models', type=Path)
    p.add_argument('groups', nargs='+', help='One or more model names joined with +')
    p.add_argument('--threads', type=int, default=2)
    p.add_argument('--literal', action='store_true', help='Use literal JSON grammar instead of JSON schema')
    p.add_argument('--repeats', type=int, default=1)
    a = p.parse_args()
    for group in a.groups:
        try:
            run(a, group, group.split('+'))
        except Exception as exc:
            emit(group=group, error=str(exc)[:500])
