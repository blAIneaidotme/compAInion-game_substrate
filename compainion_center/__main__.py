"""Local training host. No X11 input synthesis, microphone, controller grab or server."""
import argparse
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time

from .ffxi import Rehearsal, catalog
from .gamepad import Pad
from .menu import Menu


def input_blocker(proc=Path('/proc')):
    """Best-effort Linux rehearsal guard. A filtered process list is inconclusive."""
    unknown = 'Cannot verify the host process view.'
    try:
        # The local Deck host uses systemd. A private process namespace can
        # otherwise hide xiloader while the desktop and input devices are shared.
        if (proc/'1/comm').read_text().strip() not in ('systemd', 'init'):
            return unknown
        if (proc/'self/ns/pid').readlink() != Path('pid:[4026531836]'):
            return unknown  # Linux initial PID namespace (PROC_PID_INIT_INO).
        for file in proc.glob('[0-9]*/comm'):
            try:
                name = file.read_bytes().strip().lower()
            except FileNotFoundError:
                continue  # Process exited between enumeration and read.
            if name in (b'xiloader.exe', b'pol.exe', b'polboot.exe', b'ffxi.exe'):
                return 'FFXI detected.'
    except (OSError, UnicodeError):
        return unknown
    return None


def main():
    args = argparse.ArgumentParser(description=__doc__)
    mode = args.add_mutually_exclusive_group()
    mode.add_argument('--check-controller', action='store_true',
                      help='Show rehearsal prompts and log menu transitions locally')
    mode.add_argument('--demo', action='store_true', help='Short scripted tour without controller I/O')
    devices = args.add_mutually_exclusive_group()
    devices.add_argument('--linux-pad', metavar='PATH', help='Read a standard Linux gamepad event node')
    devices.add_argument('--index', type=int, help='SDL device index')
    args.add_argument('--fullscreen', action='store_true')
    options = args.parse_args()
    if not options.demo:
        reason = input_blocker()
        if reason:
            sys.exit(reason + ' Rehearsal cannot shield native inputs. Use --demo for a passive tour.')
    import gi
    from .view import View
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk, GLib
    if not Gtk.init_check()[0]:
        sys.exit('Display unavailable')
    base = Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state')
    with TemporaryDirectory() as tmp:
        root = Path(tmp) if options.demo else base/'compainion-center/ffxi/rehearsal'
        menu = Menu(root, catalog(), Rehearsal())
        if options.demo:
            pad = None
        elif options.linux_pad:
            from .linux_pad import LinuxPad
            pad = LinuxPad(options.linux_pad)
        else:
            pad = Pad(options.index)
        view = View(menu)
        check = None
        if options.check_controller:
            from .check import ControllerCheck
            check = ControllerCheck(root/'checks', 'linux' if options.linux_pad else 'sdl')
            view.check = check
        window = Gtk.Window(title='CompAInion • Controller rehearsal')
        window.set_default_size(1120, 660)
        window.set_size_request(800, 450)
        window.connect('destroy', lambda *_: Gtk.main_quit())
        if options.demo:
            window.set_accept_focus(False)
            window.set_focus_on_map(False)
        # Keep the test field and transparent menu on separate GTK drawing surfaces.
        layers = Gtk.Overlay()
        field, overlay = Gtk.DrawingArea(), Gtk.DrawingArea()
        layers.add(field)
        layers.add_overlay(overlay)
        window.add(layers)

        def background(widget, c):
            w, h = widget.get_allocated_width(), widget.get_allocated_height()
            scale = min(w/1280, h/720)
            c.set_source_rgb(.04,.07,.11)
            c.paint()
            c.translate((w-1280*scale)/2, (h-720*scale)/2)
            c.scale(scale,scale)
            c.set_source_surface(view.map, 0, 0)
            c.paint()
            return True

        def draw(widget, c):
            view.render(c, widget.get_allocated_width(), widget.get_allocated_height(), True)
            return True

        field.connect('draw', background)
        overlay.connect('draw', draw)
        def blur(*_):
            menu.update(None, False)
            overlay.queue_draw()
            return False

        window.connect('focus-out-event', blur)
        window.show_all()
        if options.fullscreen:
            window.fullscreen()
        start = time.monotonic()
        # Deliberately feed edges through the same recognizer and authorization path.
        tour = [(0, ()), (.2, menu.profile.chord), (.85, ()), (1.75, ('south',)),
                (1.9, ()), (2.2, ('right',)), (2.35, ()), (3.2, ('south',)),
                (3.35, ()), (4.2, menu.profile.chord), (4.95, ()), (5.1, ('north',)),
                (5.25, ()), (5.7, ('down',)), (5.8, ()), (6., ('down',)), (6.1, ()),
                (6.3, ('south',)), (6.4, ()), (6.6, ('down',)), (6.7, ())]
        previous = None
        next_check = 0
        keys = ()
        frames = 0

        def tick():
            nonlocal previous, next_check, keys, frames
            now = time.monotonic()
            if options.demo:
                if now-start >= 8.2:
                    print('Scripted GTK tour', menu.page, menu.section, menu.adapter.mode,
                          'redraw requests', frames)
                    Gtk.main_quit()
                    return False
                menu.device = 'Scripted controller'
                if tour and now-start >= tour[0][0]:
                    keys = tour.pop(0)[1]
                menu.update(keys)
            else:
                if now >= next_check:
                    next_check = now + 1
                    if input_blocker():
                        menu.update(None)
                        Gtk.main_quit()
                        return False
                keys = pad.poll(menu.profile.threshold)
                if menu.device != pad.name:
                    menu.changed = now
                menu.device = pad.name
                focused = window.is_active()
                menu.update(keys, focused)
                if check:
                    check.observe(menu, focused)
                if menu.exit_requested:
                    Gtk.main_quit()
                    return False
            sink = menu.transitions if menu.profile.shows('Runtime') else None
            state = (check.hint if check else None, sink, menu.device, menu.page, menu.changed, menu.scope, menu.result,
                     now-menu.changed < 12, now-menu.last_result < 5)
            if previous != state:
                frames += 1
                overlay.queue_draw()
                previous = state
            return True

        def guarded_tick():
            try:
                return tick()
            except Exception:
                menu.update(None)
                Gtk.main_quit()
                raise

        GLib.timeout_add(16, guarded_tick)
        try:
            Gtk.main()
        finally:
            if check:
                check.close()
            menu.close()
            if pad:
                pad.close()


if __name__ == '__main__':
    main()
