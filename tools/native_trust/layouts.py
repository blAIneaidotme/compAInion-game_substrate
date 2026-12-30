"""Compile the supported CGS layouts into local offsets for the F1 adapter."""
from dataclasses import replace
from tools.formation import Actor, Player, PRESETS, propose


# Wire order for !form. Roles uses file geometry with front-line first.
MODES = ('Single File', 'Two Columns', 'Arc', 'Close', 'Spread', 'Single File')


def layout(mode, gap):
    if not 1 <= mode <= len(MODES) or not 2 <= gap <= 5:
        raise ValueError("unsupported formation or spacing")
    return replace(PRESETS[MODES[mode - 1]], gap=gap, radius=25)


def offsets(mode, count):
    if not 1 <= count <= 5:
        raise ValueError("unsupported roster")
    actors = [Actor(str(i), 'trust', str(i), 1) for i in range(count)]
    player = Player('leader', 1, (0, 0, 0), 0, 0)
    # These layouts scale linearly. Check every supported gap with the planner.
    for gap in range(2, 6):
        batch = propose(layout(mode, gap), actors, player, revision=1, now=0, ttl=1, max_age=0)
        points = [(r.goal[0] / gap, r.goal[2] / gap) for r in batch.values()]
        if gap == 2:
            unit = points
        elif any(abs(a-b) > 1e-10 for p, q in zip(unit, points) for a, b in zip(p, q)):
            raise ValueError("nonlinear layout")
    return unit


def header():
    yield 'struct Offset { float forward, lateral; };'
    yield 'constexpr Offset layouts[][5][5] = {'
    for mode in range(1, len(MODES) + 1):
        yield '    {'
        for n in range(1, 6):
            row = ', '.join(f'{{{x:.9f}f, {z:.9f}f}}' for x, z in offsets(mode, n))
            yield '        {' + row + '},'
        yield '    },'
    yield '};'


if __name__ == '__main__':
    print(*header(), sep='\n')
