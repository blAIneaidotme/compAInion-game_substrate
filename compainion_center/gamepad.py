"""Small SDL GameController binding using the installed SDL2 compatibility ABI.

One device per session. No device grabs, virtual OS devices or input injection.
"""
import ctypes as C
import ctypes.util
import math

BUTTONS = ('south', 'east', 'west', 'north', 'back', None, 'start', 'ls', 'rs',
           'lb', 'rb', 'up', 'down', 'left', 'right')
SUBSYSTEM = 0x2000


def library():
    lib = C.CDLL(C.util.find_library('SDL2') or 'libSDL2-2.0.so.0')
    handle, number = C.c_void_p, C.c_int
    for name, result, args in (
            ('GameControllerOpen', handle, (number,)),
            ('GameControllerClose', None, (handle,)),
            ('GameControllerGetAttached', number, (handle,)),
            ('GameControllerGetAxis', C.c_int16, (handle, number)),
            ('GameControllerGetButton', C.c_uint8, (handle, number)),
            ('GameControllerName', C.c_char_p, (handle,)),
            ('GameControllerUpdate', None, ()),
            ('IsGameController', number, (number,)),
            ('NumJoysticks', number, ()),
            ('InitSubSystem', number, (C.c_uint32,)),
            ('QuitSubSystem', None, (C.c_uint32,)),
            ('PumpEvents', None, ()),
            ('FlushEvents', None, (C.c_uint32, C.c_uint32)),
            ('SetHint', number, (C.c_char_p, C.c_char_p))):
        fn = getattr(lib, 'SDL_' + name)
        fn.argtypes, fn.restype = args, result
    return lib


class Pad:
    def __init__(self, index=None):
        self.lib = s = library()
        s.SDL_SetHint(b'SDL_JOYSTICK_HIDAPI', b'0')
        if s.SDL_InitSubSystem(SUBSYSTEM):
            raise RuntimeError('SDL controller support unavailable')
        self.index, self.device, self.name = index, None, ''
        self.active = set()

    def poll(self, threshold):
        s = self.lib
        s.SDL_PumpEvents()
        s.SDL_GameControllerUpdate()
        s.SDL_FlushEvents(0, 65535)
        if self.device and not s.SDL_GameControllerGetAttached(self.device):
            self.detach()
            return None
        if not self.device:
            for i in range(s.SDL_NumJoysticks()):
                if (self.index is None or i == self.index) and s.SDL_IsGameController(i):
                    self.device = s.SDL_GameControllerOpen(i)
                    if self.device:
                        self.name = (s.SDL_GameControllerName(self.device) or b'Gamepad').decode(
                            errors='replace')
                        break
            if not self.device:
                return None
        keys = {b for i, b in enumerate(BUTTONS)
                if b and s.SDL_GameControllerGetButton(self.device, i)}
        for axis, name in ((4, 'lt'), (5, 'rt')):
            if s.SDL_GameControllerGetAxis(self.device, axis)/32767 >= (
                    threshold/100 - (.08 if name in self.active else 0)):
                keys.add(name)
        x, y = [s.SDL_GameControllerGetAxis(self.device, i)/32767 for i in (0, 1)]
        if math.hypot(x, y) >= .6:
            keys.add('sector' + str(round(math.atan2(x, -y)*4/math.pi) % 8))
        self.active = keys
        return keys

    def detach(self):
        if self.device:
            self.lib.SDL_GameControllerClose(self.device)
        self.device, self.name, self.active = None, '', set()

    def close(self):
        self.detach()
        self.lib.SDL_QuitSubSystem(SUBSYSTEM)
