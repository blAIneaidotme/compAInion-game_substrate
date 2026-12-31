"""Independent synthetic intent and isolation fixtures for scoped retrieval."""
import argparse
import re
import time
from pathlib import Path

from compainion_cognition.local import Local
from compainion_cognition.semantic import cosine
from tools.cognitive_benchmark import CHOICES, DOCS, emit, resources

# Fifteen positive paraphrases per formation plus ten ineligible requests.
QUERIES = (
    ('single file', 'in a line please', 'one after the other', 'walk in single file',
     'follow each other down the trail', 'line up behind me', 'one column',
     'take the narrow corridor', 'single line for the crossing', 'trail behind',
     'the tunnel only fits one at a time', 'walk in a queue', 'form a train',
     'one abreast through the gate', 'use the narrow bridge formation'),
    ('two columns', 'pair up', 'travel two abreast', 'a double column please',
     'two files down the road', 'march in pairs', 'stay side by side',
     'make two lines', 'use a pair of columns', 'two per row',
     'form parallel lines', 'stand next to one another', 'march shoulder to shoulder',
     'walk in twos', 'double file on this wide path'),
    ('take an arc', 'form a curve', 'make a semicircle', 'fan around my back',
     'half a circle please', 'arrange a crescent behind me', 'arc formation',
     'curve the line', 'stand in a bow', 'take a half circle',
     'form a rear arc', 'use a circular arc', 'wrap around the back',
     'make a curved formation', 'semicircular group'),
    ('stay close', 'close the gaps', 'tight formation', 'huddle together',
     'move closer', 'hug my position', 'shortest spacing', 'group up',
     'bunch together', 'keep the party tight', 'tighten the ranks',
     'get near me', 'pack together', 'reduce our spacing', 'stay nearby'),
    ('spread out', 'spread formation', 'widen the gaps', 'give each other space',
     'move farther apart', 'increase spacing', 'maximum distance',
     'disperse across the field', 'more breathing room', 'fan out widely',
     'keep your distance', 'scatter on the plain', 'space yourselves out',
     'widest possible interval', 'loosen formation'),
    ('healer at the back', 'fighter in front', 'order by role', 'use job roles',
     'guard the healer from the front', 'put the warrior first', 'medic last',
     'rank by party function', 'rear position for the healer', 'tank up front',
     'put the mage behind the fighter', 'front line first', 'role priority',
     'sort the lineup by role', 'move our healer behind our fighter'),
    ('attack now', 'cast cure', 'no change', 'do not spread out', 'ignore this',
     'stop', 'do not move closer', 'no formation', 'open a menu', 'reset the server'),
)


def tokens(x):
    return set(re.findall('[a-z]+', x.lower())) - set('a the an my to in of'.split())


def run(binary, models):
    with Local(binary, models / 'nomic-embed-text-v1.5.Q4_K_M.gguf', embeddings=True) as s:
        pool = {'nomic': s}
        emit(group='retrieval100', load='nomic', seconds=s.startup, **resources(pool))
        bank = s.embed(['search_document: ' + x for x in DOCS])
        for qi, cases in enumerate(QUERIES):
            for i, text in enumerate(cases):
                before = resources(pool)
                start = time.monotonic()
                vec = s.embed(['search_query: ' + text])[0]
                scores = [cosine(vec, d) for d in bank]
                ranked = sorted(range(len(bank)), key=scores.__getitem__, reverse=True)
                dt = time.monotonic() - start
                after = resources(pool)
                lexical = [len(tokens(text) & tokens(d)) for d in DOCS]
                emit(group='retrieval100', expected=CHOICES[qi], i=i, elapsed=dt,
                     choice=CHOICES[ranked[0]], rank=ranked.index(qi)+1 if qi < 6 else None,
                     lexical=CHOICES[lexical.index(max(lexical))] if max(lexical) else 'hold',
                     score=max(scores), margin=scores[ranked[0]]-scores[ranked[1]],
                     percent=100*(after['cpu']-before['cpu'])/dt, **after)
        # Distinct private memories with identical queries. The search input is filtered first.
        private = {'guard': ['The meeting point is the red gate.', 'We camped by a lake.'],
                   'scout': ['The meeting point is the blue dock.', 'I like tea.']}
        for owner in ('guard', 'scout') * 3:
            vec = s.embed(['search_query: Where do we meet?'])[0]
            index = s.embed(['search_document: ' + x for x in private[owner]])
            selected = max(range(len(index)), key=lambda j: cosine(index[j], vec))
            emit(group='isolation', owner=owner, correct=selected == 0,
                 leak=private[owner][selected] in private['guard' if owner=='scout' else 'scout'])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('binary', type=Path)
    p.add_argument('models', type=Path)
    args = p.parse_args()
    run(args.binary, args.models)
