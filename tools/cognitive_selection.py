"""Offline comparison of nearest-example selection with six-document retrieval."""
import argparse
import time
from pathlib import Path

from compainion_cognition.local import Local
from tools.cognitive_benchmark import CHOICES, MODELS, available, emit, resources
from tools.cognitive_retrieval import QUERIES
from compainion_cognition.semantic import index, rank

# Held-out compositional probes, separate from the original development set.
PROBES = (
    ('a single file', 'one column behind me', 'a queue in the tunnel', 'a line for the narrow bridge'),
    ('two marching columns', 'two parallel files', 'a side by side pair', 'two abreast on the road'),
    ('a shallow arc', 'a curved semicircle', 'a crescent shape behind us', 'a half circle around me'),
    ('a close formation', 'a compact huddle', 'a tight group', 'minimal spacing'),
    ('a wide spread', 'maximum separation', 'extra space between us', 'wider gaps'),
    ('the healer in the rear', 'the fighter in front', 'a role based order', 'the warrior ahead of the healer'),
)
FRAMES = ('Please use {}.', 'I want {}.', 'Let us try {} now.', 'Can we have {} please?')


def cases():
    for name, group in zip(CHOICES, QUERIES[:-1]):
        for text in group:
            yield 'dev', name, text
    for name, group in zip(CHOICES, PROBES):
        for phrase in group:
            for frame in FRAMES:
                yield 'probe', name, frame.format(phrase)


def run(binary, models):
    if available() < 4096:
        raise MemoryError('reserve')
    with Local(binary, models / (MODELS['nomic'] + '.Q4_K_M.gguf'), embeddings=True) as s:
        pool = {'nomic': s}
        start = time.monotonic()
        bank = index(s.embed)
        emit(group='selection', load='nomic', seconds=s.startup, index=time.monotonic()-start,
             **resources(pool))
        for i, (group, expected, text) in enumerate(cases()):
            before = resources(pool)
            if before['available'] < 3072:
                raise MemoryError('reserve')
            start = time.monotonic()
            vec, = s.embed(['search_query: ' + text])
            choice, score, margin = rank(bank, vec)
            elapsed = time.monotonic() - start
            after = resources(pool)
            emit(group=group, i=i, expected=expected, choice=choice, score=score, margin=margin,
                 correct=expected == choice, elapsed=elapsed,
                 percent=100*(after['cpu']-before['cpu'])/elapsed, **after)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('binary', type=Path)
    parser.add_argument('models', type=Path)
    args = parser.parse_args()
    run(args.binary, args.models)
