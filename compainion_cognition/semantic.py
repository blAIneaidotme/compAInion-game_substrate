"""Public formation examples and pure similarity scoring. No game or execution I/O."""
import math

# Public task descriptions, never companion memories. Multiple examples per class.
EXAMPLES = {
    'file': ('follow in single file', 'walk one behind another', 'make a straight line',
             'queue up behind the leader', 'single column', 'narrow tunnel or bridge',
             'only one person fits across', 'trail the leader'),
    'columns': ('march in two columns', 'pairs of two', 'move side by side',
                'two parallel lines', 'walk two abreast', 'form double files',
                'pair off', 'two people in each row'),
    'arc': ('form an arc behind me', 'curve around the leader', 'a crescent shape',
            'line up in a semicircle', 'arrange in a half circle', 'curved line',
            'bow shaped formation', 'wrap around me'),
    'close': ('come close together', 'huddle up', 'tighten up', 'keep the group compact',
              'decrease the distance', 'minimum spacing', 'stay near', 'close ranks'),
    'spread': ('spread far apart', 'give everyone more space', 'disperse widely',
               'fan out', 'maximum spacing', 'increase the distance',
               'scatter the group', 'open up the gaps'),
    'roles': ('arrange by job role', 'put the fighter first', 'keep the healer behind',
              'warrior at the front', 'protect the medic in the rear', 'tank first',
              'prioritize party roles', 'front line ahead of the mage'),
}

def cosine(left, right):
    return math.sumprod(left, right) / math.sqrt(math.sumprod(left, left) * math.sumprod(right, right))


def index(embed):
    labels, texts = zip(*((k, t) for k, values in EXAMPLES.items() for t in values))
    vectors = embed(['search_document: ' + t for t in texts])
    return tuple(zip(labels, vectors, strict=True))


def rank(bank, vector):
    scores = {}
    for name, ref in bank:
        value = cosine(ref, vector)
        if not math.isfinite(value):
            raise ValueError('invalid similarity')
        scores[name] = max(scores.get(name, -math.inf), value)
    first, second = sorted(scores, key=scores.get, reverse=True)[:2]
    return first, scores[first], scores[first] - scores[second]
