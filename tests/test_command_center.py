"""Controller foundation. No game, physical devices, models or network required."""
import ctypes as C
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from compainion_cognition.runtime import Declined
from compainion_control.ffxi import CAPABILITY_DEFINITIONS
from compainion_center.catalog import (FREQUENCY, KNOWLEDGE, PHRASES, SECTIONS, Status,
                                       WHEEL, parse)
from compainion_center.ffxi import IsolatedTrial, Rehearsal, catalog
from compainion_center.governed import Gateway, Selection
from compainion_center.input import Arbiter, CHORDS, Profile
from compainion_center.menu import Menu, SUBMENUS
from tools.native_trust import cognitive_f1 as f1


class Fixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.now = 10.
        self.clock = lambda: self.now
        self.a = Rehearsal(self.clock)
        self.c = catalog()
        self.m = Menu(self.root, self.c, self.a, self.clock)
        self.addCleanup(self.m.close)

    def tap(self, *buttons):
        self.now += .01
        self.m.update(buttons)
        self.m.update(())

    def wheel(self):
        self.m.update(())
        self.m.update(CHORDS[0])
        self.now += .51
        self.m.update(CHORDS[0])
        self.m.update(())
        self.assertEqual(self.m.page, 'wheel')

    def request(self, key='formation.spread', seq=1, age=0, scope='Party'):
        return Selection(key, scope, self.a.session, seq, self.now-age)


class Navigation(Fixture):
    def test_wheel_confirm_then_verify(self):
        self.wheel()
        self.tap('south')
        self.tap('right')
        self.assertEqual(self.m.current(), 'formation.spread')
        self.assertFalse(self.a.mode)
        self.tap('south')
        self.assertEqual(self.m.page, 'hud')
        self.assertEqual(self.m.result.status, 'confirmed')
        self.assertEqual(self.a.mode, 'spread')
        self.assertAlmostEqual(self.a.positions[1][2]-self.a.positions[0][2], 5)
        self.assertEqual(self.a.revision, 3)

    def test_no_highlight_cancel_or_repeat(self):
        self.wheel()
        for _ in range(6):
            self.m.update({'south'})
        self.assertEqual(self.m.page, 'sub')
        self.tap('east', 'south')
        self.assertEqual(self.m.page, 'wheel')
        self.tap('east')
        self.assertFalse(self.m.result)
        self.assertEqual(self.m.audit.db.execute('select count(*) from event').fetchone()[0], 0)

    def test_analog_and_scope(self):
        self.wheel()
        self.tap('sector1')
        self.tap('south')
        self.assertEqual(self.m.section, 'Behavior')
        for _ in range(3):
            self.tap('south')
            self.tap('right')
        self.assertIsNone(self.m.result)
        self.tap('west')
        self.tap('east')
        self.tap('up')
        self.tap('south')
        self.tap('south')
        self.assertFalse(self.a.mode)

    def test_controller_only_every_section(self):
        self.wheel()
        self.tap('north')
        for section in SECTIONS:
            self.assertEqual(self.m.section, section)
            self.assertTrue(self.m.rows())
            if section in ('Communication', 'Knowledge'):
                labels = {self.c[k].title for k in self.m.rows()}
                self.assertTrue(set(KNOWLEDGE if section == 'Knowledge' else FREQUENCY) <= labels)
                for _ in range(len(labels)):
                    self.tap('south')
                    self.tap('down')
                self.assertFalse(self.m.result)
            self.tap('right')
        self.assertEqual(self.m.section, 'Overview')

    def test_favorites_and_profiles(self):
        self.wheel()
        self.tap('south')
        self.tap('west')
        self.tap('start')
        self.assertEqual(self.m.current(), 'formation.roles')
        self.tap('north')
        while self.m.section != 'Controller':
            self.tap('right')
        self.tap('south')
        self.tap('right')
        self.tap('south')
        p = Profile.load(self.m.path, self.a.enabled)
        self.assertEqual((p.chord, p.hud, p.favorites), (CHORDS[1], 'Minimal', ('formation.roles',)))
        self.tap('down')
        self.tap('south')
        self.assertEqual(self.m.profile.hud, 'Custom')
        self.assertTrue(self.m.profile.shows('Formation'))

    def test_isolated_downstream_and_restoration(self):
        self.m.update(())
        self.tap('lb')
        self.assertEqual(self.m.transitions, 2)
        self.wheel()
        self.tap('south')
        self.tap('east')
        self.tap('east')
        self.assertEqual(self.m.transitions, 2)
        self.m.update(('south',))
        self.assertEqual(self.m.passthrough, {'south'})
        self.m.update(None)
        self.assertFalse(self.m.passthrough)

    def test_focus_and_disconnect_rearm(self):
        for lost in (None, {'south'}):
            self.wheel()
            self.tap('south')
            self.m.update(lost, focused=lost is None)
            self.m.update({'south'})
            self.assertEqual(self.m.page, 'hud')
            self.assertFalse(self.a.mode)

    def test_catalog(self):
        self.assertTrue(all(e.section in SECTIONS for e in self.c.values()))
        self.assertTrue({k for k,*_ in CAPABILITY_DEFINITIONS} <= self.c.keys())
        self.assertEqual(tuple(SUBMENUS), WHEEL)
        for group in SUBMENUS.values():
            self.assertTrue(all(k in self.c or k in SECTIONS for k in group))
        for name in ('aggressive', 'neutral', 'passive'):
            key = 'behavior.' + name
            self.assertEqual(self.c[key].status, Status.PARTIAL)
            self.assertEqual(key, parse('Party, set ' + name, self.c))


class Arbitration(unittest.TestCase):
    def test_prefix_and_native(self):
        a = Arbiter(Profile())
        a.feed([], 0)
        self.assertEqual(a.feed(['south'], .1), ([], [{'south'}]))
        a.feed([], .2)
        self.assertEqual(a.feed(['lb'], .3), ([], []))
        self.assertEqual(a.feed(['lb'], .5), ([], [{'lb'}]))
        a.feed([], .6)
        a.feed(['lb'], .7)
        self.assertEqual(a.feed([], .8), ([], [{'lb'}, set()]))
        a.feed(['lt'], 1)
        self.assertEqual(a.feed(['lt','south'], 1.04), ([], [{'lt'}, {'lt','south'}]))

    def test_every_candidate_and_hold_release(self):
        for chord in CHORDS:
            a = Arbiter(Profile(chord=chord, gesture='Hold'))
            a.feed([], 0)
            for i in range(len(chord)):
                self.assertEqual(a.feed(chord[:i+1], 1+i*.04), ([], []))
            self.assertEqual(a.feed(chord, 1.4), ([], []))
            self.assertEqual(a.feed(chord, 1.7), (['open'], []))
            self.assertEqual(a.feed([*chord,'south'], 1.8), (['confirm'], []))
            self.assertEqual(a.feed([], 1.9), (['close'], []))
            a.feed([], 2)
            self.assertEqual(a.feed(['left'], 2.1), ([], [{'left'}]))

    def test_release_before_hold(self):
        a = Arbiter(Profile())
        a.feed([], 0)
        a.feed(CHORDS[0], 1)
        self.assertEqual(a.feed([], 1.49), ([], [set(CHORDS[0]), set()]))
        self.assertEqual(a.state, 'idle')


class Governance(Fixture):
    def setUp(self):
        super().setUp()
        self.m.authority = True
        self.g = self.m.gateway

    def test_equivalent_inputs_all_presets(self):
        for i, name in enumerate(PHRASES, 1):
            key = 'formation.' + name
            for source in ('controller', 'text', 'voice'):
                a = Rehearsal(self.clock)
                gateway = Gateway(self.c, a, self.m.audit, lambda: True, self.clock)
                command = key if source == 'controller' else 'Party, form ' + name + '.'
                result = gateway.bind(source, lambda: True)(
                    Selection(command, 'Party', a.session, i, self.now), confidence=.92)
                self.assertEqual((result.status,result.command,a.mode), ('confirmed',key,name))

    def test_no_grant_by_syntax(self):
        with self.assertRaises(Declined):
            self.g.bind('conversation', lambda: True)
        for n, text in enumerate(('Guard, form spread', 'Party, do not form spread',
                                  'Party, form spread?', 'Party, form spread and attack',
                                  'Should we spread out?', 'Party, form spread.\n/attack',
                                  'Party, defend healer', 'Party, set aggressive'), 1):
            result = self.g.bind('text', lambda: True)(self.request(text,n))
            self.assertEqual(result.status, 'declined')
        self.assertEqual(parse('Squad, form file', self.c, prefix='Squad'), 'formation.file')
        for n, value in enumerate((None, .64, float('nan'), True, 1.01), 1):
            self.assertEqual(self.g.bind('voice', lambda: True)(
                self.request('Party, form spread', n), confidence=value).status, 'declined')
        self.assertFalse(self.a.mode)

    def test_all_other_capabilities_denied(self):
        for i,key in enumerate(sorted(self.c.keys()-self.a.enabled), 1):
            self.assertEqual(self.m.submit(self.request(key,i)).status, 'declined')
        self.assertFalse(self.a.mode)

    def test_stale_revoked_and_duplicate(self):
        bad = self.g.bind('controller', lambda: False)
        self.assertEqual(bad(self.request()).status,'declined')
        for req in (self.request(age=3), self.request(age=-1), self.request(scope='Naji'),
                    self.request(), self.request(seq=0)):
            self.assertEqual(self.m.submit(req).status,'declined')
        self.assertFalse(self.a.mode)
        self.a.active = False
        self.assertEqual(self.m.submit(self.request(seq=3)).status,'declined')

    def test_revoked_before_authorize(self):
        def revoked(engine, proposal, before):
            self.m.authority = False
            engine.authorize(proposal, self.a.fresh()[0])
        self.a.send = revoked
        self.assertEqual(self.m.submit(self.request()).status,'declined')
        self.assertFalse(self.g.engine.grants)

    def test_input_expired_despite_fresh_observation(self):
        def delayed(engine, proposal, before):
            self.now += .5
            engine.authorize(proposal, self.a.fresh()[0])
        self.a.send = delayed
        self.assertEqual(self.m.submit(self.request(age=1.8)).status, 'declined')
        self.assertFalse(self.g.engine.grants)
        self.assertFalse(self.g.engine.inflight)

    def test_rehearsal_detects_unsettled_outcome(self):
        observe = self.a.observe
        def drift(code, slots):
            self.a.positions[0] = (90, 0, 0)
            return observe(code, slots)
        self.a.observe = drift
        self.assertEqual(self.m.submit(self.request()).status, 'unconfirmed')
        self.assertFalse(self.g.engine.inflight)

    def test_missing_outcome_never_success(self):
        def lost(engine, proposal, before):
            engine.authorize(proposal, self.a.fresh()[0])
            raise TimeoutError
        self.a.send = lost
        self.assertEqual(self.m.submit(self.request()).status, 'unconfirmed')
        self.assertFalse(self.g.engine.inflight)
        self.assertFalse(self.g.engine.grants)

    def test_real_trial_sender_with_mock_window_and_trace(self):
        trial = object.__new__(f1.Trial)
        trial.session, trial.window, trial.path = self.a.session, ('42', '1'), 'fixture'
        live, _ = self.a.fresh()
        before = SimpleNamespace(sequence=1, position=(0,0,0), mode=0, roster=live.roster)
        trial.fresh = trial.observe = lambda: (live, before)
        isolated = [False]
        adapter = IsolatedTrial(trial, lambda: isolated[0], lambda _: True)
        g = Gateway(self.c, adapter, self.m.audit, lambda: True, self.clock)
        submit = g.bind('controller', lambda: True)
        with self.assertRaises(Declined):
            g.bind('voice', lambda: True)
        def sample(n):
            return SimpleNamespace(position=before.position, roster=before.roster, mode=55,
                                   sequence=n, stamp=101, state='settled', separation=5, error=0)
        with patch.object(f1,'verified_window',return_value=trial.window), \
                patch.object(f1.subprocess,'check_output',return_value='42'), \
                patch.object(f1.subprocess,'run') as send, patch.object(f1,'emit'), \
                patch.object(f1.time,'monotonic',self.clock), patch.object(f1.time,'sleep'), \
                patch.object(f1.time,'time',return_value=100), \
                patch.object(f1,'recent',return_value=(sample(3),sample(5))):
            self.assertEqual(submit(self.request()).status,'declined')
            send.assert_not_called()
            isolated[0] = True
            self.assertEqual(submit(self.request(seq=2)).status,'confirmed')
            self.assertEqual(send.call_count,2)
            self.assertEqual(send.call_args.args[0][-1],'Return')


class Platform(Fixture):
    def test_interactive_host_guard(self):
        from compainion_center.__main__ import input_blocker
        proc = self.root / 'proc'
        self.assertTrue(input_blocker(proc))
        (proc/'1').mkdir(parents=True)
        (proc/'1/comm').write_text('systemd\n')
        (proc/'self/ns').mkdir(parents=True)
        ns = proc/'self/ns/pid'
        ns.symlink_to('pid:[4026533812]')
        self.assertTrue(input_blocker(proc))
        ns.unlink()
        ns.symlink_to('pid:[4026531836]')
        self.assertIsNone(input_blocker(proc))
        (proc/'42').mkdir()
        (proc/'42/comm').write_text('XILoader.exe\n')
        self.assertEqual(input_blocker(proc), 'FFXI detected.')

    def test_sdl_virtual_pad(self):
        from compainion_center.gamepad import Pad
        try:
            pad = Pad()
        except OSError:
            self.skipTest('SDL2 not installed')
        self.addCleanup(pad.close)
        s = pad.lib
        if not hasattr(s, 'SDL_JoystickAttachVirtual'):
            self.skipTest('No SDL virtual device support')
        i = s.SDL_JoystickAttachVirtual(1, 6, 16, 1)
        self.assertGreaterEqual(i,0)
        pad.index = i
        s.SDL_JoystickOpen.restype = C.c_void_p
        j = C.c_void_p(s.SDL_JoystickOpen(i))
        self.assertTrue(j)
        def poll():
            self.m.update(pad.poll(65))
        def button(b, down):
            s.SDL_JoystickSetVirtualButton(j,b,down)
            poll()
        try:
            poll()
            button(9,1)
            button(10,1)
            for axis in (4,5):
                s.SDL_JoystickSetVirtualAxis(j,axis,32767)
            poll()
            self.now += .6
            poll()
            self.assertEqual(self.m.page,'wheel')
            for axis in (4,5):
                s.SDL_JoystickSetVirtualAxis(j,axis,-32768)
            button(9,0)
            button(10,0)
            button(0,1)
            button(0,0)
            s.SDL_JoystickSetVirtualAxis(j,0,30000)
            s.SDL_JoystickSetVirtualAxis(j,1,-30000)
            poll()
            self.assertEqual(self.m.current(),'formation.spread')
            self.assertIsNone(self.m.result)
            for axis in (0,1):
                s.SDL_JoystickSetVirtualAxis(j,axis,0)
            poll()
            button(0,1)
            self.assertEqual(self.m.result.status,'confirmed')
        finally:
            s.SDL_JoystickClose(j)
            s.SDL_JoystickDetachVirtual(i)
        poll()
        self.assertFalse(self.m.authority)

    @unittest.skipUnless(importlib.util.find_spec('cairo'), 'Cairo not installed')
    def test_resolution_and_sections(self):
        import cairo
        from compainion_center.view import View
        view = View(self.m)
        for w,h in ((1280,720),(1280,800),(1920,1080),(2560,1440),(3840,2160)):
            surface = cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h)
            view.render(cairo.Context(surface),w,h)
            for page, names in [('wheel', ['Overview']),('sub',WHEEL),('center',SECTIONS)]:
                for name in names:
                    self.m.change(page,name)
                    view.render(cairo.Context(surface),w,h,True)


class Evidence(Fixture):
    def test_coaching_never_submits_and_keeps_only_transitions(self):
        from contextlib import redirect_stdout
        from io import StringIO
        import json
        from compainion_center.check import ControllerCheck

        self.m.device = 'DualSense Edge sensitive id'
        with redirect_stdout(StringIO()):
            check = ControllerCheck(self.root / 'checks')
            def observe(*keys, focus=True):
                self.m.update(keys if self.m.device else None, focus)
                check.observe(self.m, focus)
                self.now += .01

            def step(*keys):
                observe(*keys)
                observe()

            def wheel():
                observe(*self.m.profile.chord)
                self.now += .6
                observe(*self.m.profile.chord)
                observe()

            observe()
            observe()
            self.assertIn('L1', check.hint)
            wheel()
            step('north')
            for _ in range(2):
                step('up')
            step('south')
            self.assertIn('hud_settings', check.seen)
            step('east')
            step('south')
            step('right')
            self.assertIn('Cancel', check.hint)
            step('east')
            self.assertEqual(self.m.serial, 0)
            step('south')
            step('right')
            self.assertIn('Simulate', check.hint)
            step('south')
            self.assertEqual(self.m.serial, 1)
            step('up')
            self.assertIn('Spread', check.hint)
            wheel()
            step('south')
            step('right')
            step('right')
            self.assertIn('Simulate Close', check.hint)
            step('east')
            self.m.device = ''
            observe()
            self.assertFalse(self.m.authority)
            self.m.device = 'DualSense Edge'
            observe('south')
            self.assertNotIn('rearmed', check.seen)
            observe()
            check.close()

        text = Path(check.log.name).read_text()
        self.assertNotIn('sensitive id', text)
        self.assertNotIn('south', text)
        records = [json.loads(s) for s in text.splitlines()]
        self.assertEqual(records[1]['phase'], 'pending')
        self.assertEqual(set(records[-1]['observed']),
                         {'hud_settings', 'back_to_wheel', 'cancel_spread',
                          'simulated_spread', 'test_sink_restored', 'disconnect',
                          'dismissed_on_detach', 'rearmed'})
        self.assertEqual(self.m.serial, 1)


class LinuxInput(Fixture):
    def test_standard_trigger_axes_and_disconnect(self):
        from compainion_center.linux_pad import LinuxPad
        fields = ('BTN_SOUTH BTN_EAST BTN_WEST BTN_NORTH BTN_TL BTN_TR BTN_SELECT BTN_START '
                  'BTN_THUMBL BTN_THUMBR ABS_HAT0X ABS_HAT0Y ABS_Z ABS_RZ ABS_X ABS_Y ABS_RX ABS_RY')
        e = SimpleNamespace(**{k: k for k in fields.split()})
        axes = dict(ABS_X=128, ABS_Y=128, ABS_RX=255, ABS_RY=255)
        buttons = set()

        def axis(code):
            return SimpleNamespace(value=axes.get(code, 0), min=0, max=255)
        device = SimpleNamespace(active_keys=lambda: buttons, absinfo=axis, close=lambda: None)
        pad = LinuxPad.__new__(LinuxPad)
        pad.device, pad.api, pad.active = device, SimpleNamespace(ecodes=e), set()
        def poll():
            self.m.update(pad.poll(65))
        poll()
        buttons.update([e.BTN_TL, e.BTN_TR])
        poll()
        self.assertEqual(pad.active, {'lb', 'rb'})
        axes.update(ABS_Z=255, ABS_RZ=255)
        self.now += .06
        poll()
        self.now += .55
        poll()
        self.assertEqual(self.m.page, 'wheel')
        buttons.clear()
        axes.update(ABS_Z=0, ABS_RZ=0)
        poll()
        buttons.add(e.BTN_NORTH)
        poll()
        self.assertEqual(self.m.page, 'center')
        device.active_keys = unittest.mock.Mock(side_effect=OSError)
        poll()
        self.assertEqual(self.m.page, 'hud')
        self.assertFalse(self.m.authority)
        self.assertFalse(self.m.serial)

    def test_bluetooth_power_cycle_library_error(self):
        from compainion_center.linux_pad import LinuxPad
        pad = LinuxPad.__new__(LinuxPad)
        pad.name, pad.active, pad.retry = 'fixture', {'lb'}, 0
        pad.device = unittest.mock.Mock()
        pad.sample = unittest.mock.Mock(side_effect=SystemError('ioctl_EVIOCG_bits'))
        self.wheel()
        self.m.update(pad.poll(65))
        self.assertIsNone(pad.device)
        self.assertEqual(self.m.page, 'hud')
        self.assertFalse(self.m.authority)
        self.assertFalse(pad.active)
        pad.reconnect = unittest.mock.Mock()
        self.assertIsNone(pad.poll(65))
        self.assertFalse(self.m.serial)
        self.m.update({'south'})
        self.assertEqual(self.m.input.state, 'drain')
        self.m.update(())
        self.assertEqual(self.m.input.state, 'idle')
