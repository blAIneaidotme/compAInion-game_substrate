"""Optional on-screen coaching and local rehearsal evidence. No input injection."""
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile


class ControllerCheck:
    def __init__(self, directory: Path, backend='fixture'):
        self.backend = backend
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.log = tempfile.NamedTemporaryFile(mode='w', prefix='controller-', suffix='.jsonl',
                                               dir=directory, delete=False)
        self.last = None
        self.seen = set()
        self.hint = ''
        print('Controller rehearsal evidence', Path(self.log.name).name, flush=True)

    def record(self, **fields):
        data = dict(utc=datetime.now(timezone.utc).isoformat(), kind='rehearsal', backend=self.backend, **fields)
        line = json.dumps(data, sort_keys=True)
        self.log.write(line+'\n')
        self.log.flush()
        print(line, flush=True)

    def close(self):
        self.record(event='end', observed=sorted(self.seen))
        self.log.close()

    def observe(self, menu, focused):
        p = menu.profile
        current = menu.current() if menu.page != 'hud' else ''
        state = dict(page=menu.page, section=menu.section, choice=current,
                     focused=bool(focused), attached=bool(menu.device),
                     device_family='DualSense Edge' if 'dualsense edge' in menu.device.lower()
                     else 'other' if menu.device else 'none',
                     phase=menu.input.state, armed=menu.authority and menu.input.state in ('idle', 'menu') and
                     (not menu.input.captured or p.gesture=='Hold'),
                     simulations=menu.serial, outcome=menu.result.status if menu.result else '',
                     layout=menu.adapter.mode, downstream=menu.transitions,
                     activation=p.chord, hold_ms=p.hold, window_ms=p.window,
                     trigger_percent=p.threshold, gesture=p.gesture, hud=p.hud)
        previous = self.last
        if state == previous:
            return
        if previous:
            if previous['attached'] and not state['attached']:
                self.seen.add('disconnect')
                if previous['page'] != 'hud' and state['page']=='hud':
                    self.seen.add('dismissed_on_detach')
            if 'disconnect' in self.seen and state['attached'] and state['phase']=='idle':
                self.seen.add('rearmed')
            if (previous['page']=='center' and state['page']=='wheel'):
                self.seen.add('back_to_wheel')
            if (previous['choice']=='formation.spread' and state['page']=='wheel'
                    and previous['simulations']==state['simulations']):
                self.seen.add('cancel_spread')
            if (state['layout']=='spread' and state['outcome']=='confirmed'
                    and state['simulations']>previous['simulations']):
                self.seen.add('simulated_spread')
            if ('simulated_spread' in self.seen and state['page']=='hud'
                    and state['phase']=='idle' and state['downstream']>previous['downstream']):
                self.seen.add('test_sink_restored')
        if state['page']=='center' and state['section']=='HUD':
            self.seen.add('hud_settings')
        self.last = state
        self.hint = self.prompt(menu, focused, current)
        self.record(event='transition', observed=sorted(self.seen), **state)

    def prompt(self, menu, focused, key):
        p = menu.profile
        b = p.labels(menu.device)
        confirm, back = b[p.confirm], b[p.cancel]
        if not menu.device:
            return 'Connect the controller to continue.'
        if not focused:
            return 'Focus the rehearsal window.'
        if menu.input.state == 'drain' or (menu.input.captured and p.gesture=='Toggle'):
            return 'Release the controls and center the stick.'
        if 'test_sink_restored' in self.seen and 'hud_settings' in self.seen and 'cancel_spread' in self.seen:
            if menu.page == 'hud' and menu.result and menu.result.status == 'confirmed':
                layout = menu.catalog[menu.result.command]
                return f'Simulation: {layout.title}   •   {layout.gap} {menu.adapter.unit}'
            if menu.page == 'sub' and menu.section == 'Formations' and menu.available(key):
                return f'{confirm}   Simulate {menu.label(key)}   /   {back}   Back'
            return 'Practice complete   •   Free navigation'
        if menu.page == 'hud':
            if 'simulated_spread' in self.seen and 'test_sink_restored' not in self.seen:
                return 'Tap D-pad up to check local input restoration.'
            if 'test_sink_restored' in self.seen:
                return 'Local test input restored. No game is connected.'
            chord = ' + '.join(b[k] for k in p.chord)
            return f'Hold {chord} together for {p.hold} ms.'
        if menu.page == 'center':
            if 'hud_settings' in self.seen:
                return f'{back}   Return to the wheel.'
            if menu.section=='Overview' and key=='HUD':
                return f'{confirm}   Open HUD settings.'
            if menu.section=='Overview':
                return 'Use D-pad up or down to highlight HUD.'
            return 'Use D-pad left or right to reach HUD.'
        if menu.page=='wheel':
            if 'hud_settings' not in self.seen:
                return f"{b['north']}   Open the Command Center."
            if key!='Formations':
                return 'Highlight Formations.'
            return f'{confirm}   Open Formations.'
        if menu.page=='sub' and menu.section=='Formations':
            if key!='formation.spread':
                return 'Highlight Spread with the stick or D-pad.'
            if 'cancel_spread' not in self.seen:
                return f'{back}   Cancel without submitting.'
            if menu.available(key):
                return f'{confirm}   Simulate Spread.'
        return f'{back}   Return to the wheel.'
