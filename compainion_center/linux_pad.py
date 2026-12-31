"""Opt-in standard Linux gamepad semantics for Desktop rehearsal.

Query current state only. No grabs, remapping, output events or raw input log.
"""
import math
from pathlib import Path
import re
import time


class LinuxPad:
    def __init__(self, path):
        if not re.fullmatch(r'/dev/input/event[0-9]+', path):
            raise ValueError('Choose a gamepad event node under /dev/input')
        import evdev
        self.api = evdev
        self.path = path
        self.device = None
        self.name = ''
        self.retry = 0
        self.identity = None
        self.active = set()
        self.open(path)

    def open(self, path):
        e = self.api.ecodes
        d = self.api.InputDevice(path)
        try:
            caps = d.capabilities()
            buttons = set(caps.get(e.EV_KEY, []))
            axes = dict(caps.get(e.EV_ABS, []))
            required = (e.ABS_X, e.ABS_Y, e.ABS_Z, e.ABS_RZ, e.ABS_HAT0X, e.ABS_HAT0Y)
            if (not {e.BTN_SOUTH, e.BTN_EAST, e.BTN_TL, e.BTN_TR} <= buttons or
                    e.KEY_A in buttons or any(k not in axes or axes[k].max <= axes[k].min
                                              for k in required)):
                raise ValueError('Expected a gamepad with standard independent analog triggers')
            identity = (d.info, d.name, d.uniq or d.phys or path)
            if self.identity is not None and self.identity != identity:
                raise ValueError('Gamepad changed')
        except Exception:
            d.close()
            raise
        self.identity = identity
        self.device, self.name, self.path = d, d.name, path

    def reconnect(self):
        # A different event number is possible after Bluetooth power cycling.
        # Filter names before opening anything. open() still compares the device
        # identity, which stays in memory and never enters the evidence log.
        for file in Path('/sys/class/input').glob('event[0-9]*/device/name'):
            try:
                if file.read_text().strip() == self.identity[1]:
                    self.open('/dev/input/' + file.parents[1].name)
                    return
            except (OSError, ValueError, SystemError):
                continue

    def poll(self, threshold):
        if self.device is None:
            now = time.monotonic()
            if now < self.retry:
                return None
            self.retry = now + 1
            self.reconnect()
            if self.device is None:
                return None
        try:
            return self.sample(threshold)
        except (OSError, SystemError):
            # evdev on this host can raise SystemError from EVIOCG_bits on unplug.
            self.close()
            return None

    def sample(self, threshold):
        d, e = self.device, self.api.ecodes
        buttons = set(d.active_keys())
        mapping = {e.BTN_SOUTH: 'south', e.BTN_EAST: 'east', e.BTN_WEST: 'west',
                   e.BTN_NORTH: 'north', e.BTN_TL: 'lb', e.BTN_TR: 'rb',
                   e.BTN_SELECT: 'back', e.BTN_START: 'start',
                   e.BTN_THUMBL: 'ls', e.BTN_THUMBR: 'rs'}
        keys = {name for code, name in mapping.items() if code in buttons}
        for axis, low, high in ((e.ABS_HAT0X, 'left', 'right'), (e.ABS_HAT0Y, 'up', 'down')):
            value = d.absinfo(axis).value
            if value:
                keys.add(low if value < 0 else high)

        def normalized(axis):
            sample = d.absinfo(axis)
            return (sample.value - sample.min) / (sample.max - sample.min)

        for axis, name in ((e.ABS_Z, 'lt'), (e.ABS_RZ, 'rt')):
            if normalized(axis) >= threshold/100 - (.08 if name in self.active else 0):
                keys.add(name)
        x, y = (2*normalized(axis)-1 for axis in (e.ABS_X, e.ABS_Y))
        if math.hypot(x, y) >= .6:
            keys.add('sector' + str(round(math.atan2(x, -y)*4/math.pi) % 8))
        self.active = keys
        return keys

    def close(self):
        if self.device:
            self.device.close()
        self.device, self.name, self.active = None, '', set()
