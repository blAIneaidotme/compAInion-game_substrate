"""Abstract controller snapshots. Passthrough is for an isolated test sink only."""
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import tempfile

from .catalog import HUD_PARTS

CHORDS = (('lb', 'lt', 'rb', 'rt'), ('ls', 'rs'), ('back', 'north'))
BUTTONS = dict(south='A', east='B', west='X', north='Y', lb='LB', rb='RB',
               lt='LT', rt='RT', ls='LS', rs='RS', back='View', start='Menu')
SONY = dict(south='Cross', east='Circle', west='Square', north='Triangle', lb='L1',
            rb='R1', lt='L2', rt='R2', ls='L3', rs='R3', back='Create', start='Options')
CHOICES = dict(chord=CHORDS, gesture=('Toggle', 'Hold'), hold=(500, 650, 800, 350),
               window=(180, 240, 320, 120), threshold=(65, 75, 85, 50),
               swap=(False, True), prompts=('Auto', 'Xbox', 'PlayStation'),
               hud=('Standard', 'Minimal', 'Expanded', 'Custom'))


@dataclass
class Profile:
    chord: tuple = CHORDS[0]
    gesture: str = 'Toggle'
    hold: int = 500
    window: int = 180
    threshold: int = 65
    swap: bool = False
    prompts: str = 'Auto'
    hud: str = 'Standard'
    visible: tuple = HUD_PARTS[:3]
    favorites: tuple = ()

    def cycle(self, key):
        values = CHOICES[key]
        setattr(self, key, values[(values.index(getattr(self, key))+1) % len(values)])

    def labels(self, device):
        sony = self.prompts == 'PlayStation' or (self.prompts == 'Auto' and
                any(s in device.lower() for s in ('sony', 'dualsense', 'dualshock', 'ps4', 'ps5')))
        return SONY if sony else BUTTONS

    @property
    def confirm(self):
        return 'east' if self.swap else 'south'

    @property
    def cancel(self):
        return 'south' if self.swap else 'east'

    def shows(self, name):
        return name in {'Minimal': ('Command feedback',), 'Standard': HUD_PARTS[:3],
                        'Expanded': HUD_PARTS[:4], 'Custom': self.visible}[self.hud]

    @classmethod
    def load(cls, path, enabled):
        if not path.exists():
            return cls()
        data = json.loads(path.read_text())
        for name in ('chord', 'visible', 'favorites'):
            data[name] = tuple(data[name])
        obj = cls(**data)
        for key, options in CHOICES.items():
            value = getattr(obj, key)
            if type(value) is not type(options[0]) or value not in options:
                raise ValueError('Invalid profile field ' + key)
        if (not set(obj.visible) <= set(HUD_PARTS[:4]) or not set(obj.favorites) <= enabled
                or len(set(obj.favorites)) != len(obj.favorites)):
            raise ValueError('Unknown HUD component or shortcut')
        return obj

    def save(self, path: Path):
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as stream:
            json.dump(asdict(self), stream)
        os.replace(stream.name, path)


class Arbiter:
    """Buffer only possible activation prefixes. Never inject events into another process."""
    def __init__(self, profile):
        self.profile = profile
        self.reset()

    def reset(self):
        self.state = 'drain'
        self.previous = frozenset()
        self.pending = []
        self.captured = frozenset()

    def feed(self, buttons, now, available=True):
        # Returns (menu edges, ordered native snapshots) with a neutral re-arm barrier.
        keys = frozenset(buttons)
        if not available:
            self.reset()
            return ['lost'], []
        previous, self.previous = self.previous, keys
        changed = keys != previous
        edges = keys - previous
        chord = frozenset(self.profile.chord)
        if self.state == 'drain':
            if not keys:
                self.state = 'idle'
            return [], []
        if self.state == 'menu':
            if self.held and not self.captured <= keys:
                self.reset()
                return ['close'], []
            if not self.held and self.captured:
                if not keys:
                    self.captured = frozenset()
                return [], []
            if not self.held and chord <= keys:
                self.reset()
                return ['close'], []
            # Ignore simultaneous controls. Cancellation has priority.
            edges -= self.captured
            if self.cancel in edges:
                return ['cancel'], []
            if len(edges) != 1:
                return [], []
            key = next(iter(edges))
            if key == self.confirm:
                other = keys - self.captured - {key}
                # A previously held direction can be confirmed, never a new simultaneous edge.
                if any(not k.startswith('sector') and k not in ('up','down','left','right')
                       for k in other):
                    return [], []
            return ['confirm' if key == self.confirm else key], []
        if self.state == 'idle' and keys:
            if keys <= chord:
                self.state, self.started, self.complete = 'pending', now, None
            else:
                self.state = 'pass'
        if self.state == 'pending':
            if changed:
                self.pending.append(keys)
            if (not keys <= chord or not previous <= keys or
                    (self.complete is None and now-self.started > self.profile.window/1000)):
                frames, self.pending = self.pending, []
                self.state = 'pass' if keys else 'idle'
                return [], frames
            if keys == chord:
                if self.complete is None:
                    self.complete = now
                if now-self.complete >= self.profile.hold/1000:
                    self.state, self.captured, self.pending = 'menu', chord, []
                    self.confirm, self.cancel = self.profile.confirm, self.profile.cancel
                    self.held = self.profile.gesture == 'Hold'
                    return ['open'], []
            return [], []
        if not keys:
            self.state = 'idle'
        return [], [keys] if changed else []
