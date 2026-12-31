"""Controller-only state machine. Rendering and browsing have no dispatch side effects."""
import time

from compainion_cognition.runtime import Audit
from .catalog import SECTIONS, WHEEL, HUD_PARTS, SETTINGS
from .governed import Gateway, Selection
from .input import Arbiter, Profile

CONFIG = ('chord', 'gesture', 'hold', 'window', 'threshold', 'swap', 'prompts')
SUBMENUS = {
    'Formations': ('formation.roles', 'formation.spread', 'formation.close',
                   'formation.file', 'formation.columns', 'formation.arc',
                   'formation.protect_me', 'formation.defend_healer'),
    'Behavior': ('behavior.aggressive', 'behavior.neutral', 'behavior.passive'),
    'Combat': ('combat.engagement_rules', 'combat.select_target', 'combat.combat_assist'),
    'Defense': ('formation.protect_me', 'formation.defend_healer', 'defense.intercept'),
    'Recovery': ('healing.automatic', 'recovery.automatic', 'resurrection.raise_acceptance'),
    'Movement': ('movement.follow', 'movement.stop', 'order.regroup', 'order.hold_position'),
    'Companions': ('companion.status', 'companion.vitals', 'party.roster', 'companion.capabilities'),
    'Communication': ('communication.ask_companion', 'knowledge.party_readiness',
                      'knowledge.quest_assistance', 'Knowledge'),
}


class Menu:
    def __init__(self, directory, catalog, adapter, clock=time.monotonic):
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = directory / 'profile.json'
        self.profile = Profile.load(self.path, adapter.enabled)
        self.input = Arbiter(self.profile)
        self.catalog, self.adapter, self.clock = catalog, adapter, clock
        self.audit = Audit(directory / 'operations.sqlite')
        self.authority = False
        self.gateway = Gateway(catalog, adapter, self.audit, lambda: self.authority, clock)
        self.submit = self.gateway.bind('controller', lambda: self.authority)
        self.exit_requested = False
        self.serial = 0
        self.page = 'hud'
        self.scope = 'Party'
        self.section, self.index = 'Overview', 0
        self.device = ''
        self.result = None
        self.changed = clock()
        self.last_result = 0
        self.passthrough = frozenset()
        self.transitions = 0

    def close(self):
        self.authority = False
        self.input.reset()
        self.audit.close()

    def rows(self):
        if self.page == 'wheel':
            return WHEEL
        if self.page == 'favorites':
            return self.profile.favorites
        if self.page == 'sub':
            return SUBMENUS[self.section]
        if self.section == 'Overview':
            return ('Formations', 'Behavior', 'Knowledge', 'Communication', 'Governance',
                    'Controller', 'HUD', 'Diagnostics')
        return tuple(k for k, e in self.catalog.items() if e.section == self.section)

    def current(self):
        return self.rows()[self.index]

    def label(self, key):
        if key not in self.catalog:
            return key
        e = self.catalog[key]
        return {'formation.protect_me': 'Protect Me',
                'formation.defend_healer': 'Defend Healer'}.get(key, e.title)

    def available(self, key):
        return (self.scope == 'Party' and key in self.adapter.enabled
                and self.gateway.engine.calls['operator'] < self.gateway.engine.budget.per_owner
                and self.adapter.ready() and self.adapter.mode != key.split('.')[-1])

    def setting(self, key):
        p = self.profile
        e = self.catalog.get(key)
        if not e:
            return ''
        if e.section == 'Controller':
            labels = p.labels(self.device)
            return dict(zip(SETTINGS, (
                ' + '.join(labels[k] for k in p.chord), p.gesture, f'{p.hold} ms',
                f'{p.window} ms', f'{p.threshold}%', labels[p.confirm] + ' / ' + labels[p.cancel],
                p.prompts, str(len(p.favorites)), 'Shared input blocked', 'Close')))[e.title]
        if e.section == 'HUD':
            if e.title == 'Display profile':
                return p.hud
            if e.title in HUD_PARTS[:4]:
                return 'Shown' if p.shows(e.title) else 'Hidden'
        return ''

    def change(self, page, section='Overview', index=0):
        self.page, self.section, self.index = page, section, index

    def update(self, buttons, focused=True):
        now = self.clock()
        self.authority = focused and buttons is not None
        actions, native = self.input.feed(buttons or (), now, self.authority)
        # Local test sink downstream of arbitration. It never drives an OS device.
        if not self.authority:
            self.passthrough = frozenset()
        for snapshot in native:
            self.passthrough = snapshot
            self.transitions += 1
        for action in actions:
            self.changed = now
            self.navigate(action)
        if self.page == 'hud' and self.input.state == 'menu':
            self.input.reset()
        return native

    def navigate(self, action):
        if action in ('lost', 'close'):
            self.change('hud')
            self.scope = 'Party'
            return
        if action == 'open':
            self.change('wheel')
            return
        if self.page == 'hud':
            return
        rows = self.rows()
        if action == 'cancel':
            if self.page == 'wheel':
                self.change('hud')
                self.scope = 'Party'
            else:
                self.change('wheel', index=WHEEL.index(self.section) if self.section in WHEEL else 0)
        elif action == 'north':
            self.change('center', self.section if self.page == 'sub' else 'Overview')
        elif action == 'start':
            if self.profile.favorites:
                self.change('favorites')
        elif action == 'west':
            key = self.current()
            if key in self.adapter.enabled:
                fav = self.profile.favorites
                self.profile.favorites = tuple(x for x in fav if x != key) if key in fav else fav+(key,)
                self.profile.save(self.path)
                if self.page == 'favorites':
                    self.change('wheel')
            elif self.page == 'center' or self.section == 'Behavior':
                choices = ('Party', *self.adapter.members)
                self.scope = choices[(choices.index(self.scope)+1) % len(choices)]
        elif action in ('rb', 'lb', 'right', 'left') and self.page == 'center':
            delta = 1 if action in ('rb', 'right') else -1
            self.change('center', SECTIONS[(SECTIONS.index(self.section)+delta) % len(SECTIONS)])
        elif action in ('up', 'down', 'right', 'left'):
            self.index = (self.index + (1 if action in ('down', 'right') else -1)) % len(rows)
        elif action.startswith('sector'):
            sector = int(action[-1])
            if self.page == 'center':
                self.index = (self.index + (1 if 2 < sector < 6 else -1)) % len(rows)
            else:
                self.index = round(sector * len(rows) / 8) % len(rows)
        elif action == 'confirm':
            self.select(self.current())

    def select(self, key):
        if key in SECTIONS:
            self.change('sub' if self.page == 'wheel' else 'center', key)
            return
        entry = self.catalog[key]
        if key == 'controller.exit_rehearsal':
            self.exit_requested = True
        elif self.page == 'center' and entry.section == 'Controller' and entry.title in SETTINGS[:7]:
            self.profile.cycle(CONFIG[SETTINGS.index(entry.title)])
            self.profile.save(self.path)
            self.input.confirm, self.input.cancel = self.profile.confirm, self.profile.cancel
        elif self.page == 'center' and key == 'hud.display_profile':
            self.profile.cycle('hud')
            self.profile.save(self.path)
        elif self.page == 'center' and entry.section == 'HUD' and entry.title in HUD_PARTS[:4]:
            part = entry.title
            shown = [name for name in HUD_PARTS[:4] if self.profile.shows(name)]
            if part in shown:
                shown.remove(part)
            else:
                shown.append(part)
            self.profile.visible = tuple(shown)
            self.profile.hud = 'Custom'
            self.profile.save(self.path)
        elif self.available(key) and self.authority:
            self.serial += 1
            self.result = self.submit(Selection(key, self.scope, self.adapter.session,
                                                self.serial, self.clock()))
            self.last_result = self.clock()
            self.change('hud')
