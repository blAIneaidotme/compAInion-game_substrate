"""Compare serial reloads and a resident pair on the same two synthetic interactions."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import time

from compainion_cognition.local import Local
from tools.cognitive_benchmark import MODELS, available, emit, resources
from tools.cognitive_selection import index, rank


def run(binary, models, resident):
    group = 'resident' if resident else 'sequential'
    pool = {}

    def load(stack, name):
        if name in pool:
            return pool[name]
        suffix = '.Q4_K_M.gguf' if name == 'nomic' else '-Q4_K_M.gguf'
        path = models / (MODELS[name] + suffix)
        if available() < 4096 + path.stat().st_size/2**20:
            raise MemoryError('reserve')
        adapter = stack.enter_context(Local(binary, path, embeddings=name == 'nomic'))
        pool[name] = adapter
        emit(group=group, load=name, seconds=adapter.startup, **resources(pool))
        return adapter

    def complete(stack):
        if not resident:
            stack.close()
            pool.clear()

    with ExitStack() as stack:
        bank = None
        for n, (owner, title, text, expected) in enumerate([
                ('guard', 'Captain', 'Keep our healer in the rear.', 'roles'),
                ('scout', 'pal', 'Spread out for extra space.', 'spread')]):
            start = time.monotonic()
            encoder = load(stack, 'nomic')
            if bank is None:
                bank = index(encoder.embed)
            vec, = encoder.embed(['search_query: ' + text])
            choice, score, margin = rank(bank, vec)
            emit(group=group, task='intent', i=n, correct=choice == expected, choice=choice,
                 score=score, margin=margin, elapsed=time.monotonic()-start, **resources(pool))
            complete(stack)
            generator = load(stack, 'small')
            options = [f'Understood, {title}.', f'Ready, {title}!']
            raw, timings = generator.generate(
                f'Acknowledge the {choice} proposal for {title}. Choose one reply.', options)
            try:
                valid = json.loads(raw) in [{'choice': o} for o in options]
            except ValueError:
                valid = False
            emit(group=group, task='exchange', i=n, owner=owner, valid=valid,
                 elapsed=time.monotonic()-start, stats=timings, **resources(pool))
            complete(stack)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('binary', type=Path)
    parser.add_argument('models', type=Path)
    args = parser.parse_args()
    for resident in (False, True):
        run(args.binary, args.models, resident)
