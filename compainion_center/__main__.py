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
from .view import View


def game_running():
    for file in Path('/proc').glob('[0-9]*/comm'):
        try:
            if file.read_text().strip().lower() in ('xiloader.exe', 'pol.exe', 'ffxi.exe'):
                return True
        except (OSError, UnicodeError):
            continue
    return False


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--demo', action='store_true', help='Short scripted tour without controller I/O')
    args.add_argument('--index', type=int, help='SDL device index')
    args.add_argument('--fullscreen', action='store_true')
    options = args.parse_args()
    if not options.demo and game_running():
        sys.exit('FFXI detected. Rehearsal cannot shield native inputs. Use --demo for a passive tour.')
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk, GLib
    if not Gtk.init_check()[0]:
        sys.exit('Display unavailable')
    base = Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state')
    with TemporaryDirectory() as tmp:
        root = Path(tmp) if options.demo else base/'compainion-center/ffxi/rehearsal'
        menu = Menu(root, catalog(), Rehearsal())
        pad = None if options.demo else Pad(options.index)
        view = View(menu)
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
                    if game_running():
                        menu.update(None)
                        Gtk.main_quit()
                        return False
                keys = pad.poll(menu.profile.threshold)
                if menu.device != pad.name:
                    menu.changed = now
                menu.device = pad.name
                menu.update(keys, window.is_active())
                if menu.exit_requested:
                    Gtk.main_quit()
                    return False
            sink = menu.transitions if menu.profile.shows('Runtime') else None
            state = (sink, menu.device, menu.page, menu.changed, menu.scope, menu.result,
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
            menu.close()
            if pad:
                pad.close()


if __name__ == '__main__':
    main()
