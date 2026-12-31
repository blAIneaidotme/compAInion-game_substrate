"""Cairo overlay, scaled from a 1280 × 720 safe area. No game data in the backdrop."""
import math
import random
import cairo

from .catalog import SECTIONS, WHEEL, HUD_PARTS, SETTINGS

INK, PAPER, DIM = '101722', 'E7EDF5', 'A5B8CE'
EDGE, BLUE, GOLD, GREEN, RED = '415770', '82CEFF', 'E8C187', '87D9B7', 'FF9999'
PI = math.pi


class View:
    def __init__(self, menu):
        self.m = menu
        self.check = None
        self.map = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720)
        self.c = cairo.Context(self.map)
        self.terrain()

    def color(self, hexcode, alpha=1):
        self.c.set_source_rgba(*(v/255 for v in bytes.fromhex(hexcode)), alpha)

    def box(self, x, y, w, h, fill=INK, border=EDGE, alpha=.96, radius=9):
        c = self.c
        c.new_path()
        for i, (u, v) in enumerate(((x+w-radius, y+radius), (x+w-radius, y+h-radius),
                                     (x+radius, y+h-radius), (x+radius, y+radius))):
            c.arc(u, v, radius, (i-1)*PI/2, i*PI/2)
        c.close_path()
        self.color(fill, alpha)
        c.fill_preserve()
        self.color(border)
        c.set_line_width(1.2)
        c.stroke()

    def line(self, points, color, width=2, alpha=1):
        c = self.c
        c.new_path()
        for x, y in points:
            c.line_to(x, y)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_width(width)
        self.color(color, alpha)
        c.stroke()

    def dot(self, x, y, radius, color):
        self.c.arc(x, y, radius, 0, 2*PI)
        self.color(color)
        self.c.fill()

    def text(self, x, y, label, size=17, color=PAPER, bold=False, center=False, width=None):
        c = self.c
        c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, int(bold))
        c.set_font_size(size)
        advance = c.text_extents(label).x_advance
        if width and advance > width:
            c.set_font_size(max(12, size*width/advance))
            advance = c.text_extents(label).x_advance
        self.color(color)
        c.move_to(x-advance/2 if center else x, y)
        c.show_text(label)

    def wrap(self, x, y, content, width=290):
        line = ''
        self.c.select_font_face('DejaVu Sans')
        self.c.set_font_size(16)
        for word in content.split():
            if self.c.text_extents(line+word).x_advance > width:
                self.text(x, y, line, 16)
                y += 23
                line = ''
            line += word + ' '
        self.text(x, y, line, 16)
        return y+24

    def terrain(self):
        # Static abstract contour map. Keeping it separate also permits alpha-only rendering.
        self.color('172E37')
        self.c.paint()
        rng = random.Random(9)
        for u, v, a, b in [(92, 115, 340, 240), (670, 340, 320, 365),
                            (1220, 650, 320, 260), (1170, 64, 150, 140), (110, 681, 180, 200)]:
            for i in range(26):
                points = []
                for j in range(181):
                    t = j*PI/90
                    r = (1-i/27)*(1+.11*math.cos(3*t+i*.04)+.06*math.sin(6*t)+.018*math.sin(13*t))
                    points.append((u+a*r*math.cos(t), v+b*r*math.sin(t)))
                self.line(points, '83AC98', 1.4 if i%4 == 0 else .8, .26)
        river = [(380-120*math.sin(y/158)+16*math.sin(y/32), y) for y in range(-60, 810, 4)]
        for w, color in [(47,'577A85'), (44,'24536B'), (34,'20455C')]:
            self.line(river, color, w)
        for _ in range(420):
            x, y = rng.uniform(0,1280), rng.uniform(0,720)
            if math.sin(x/64)+math.cos(y/62) < .9:
                continue
            for j in range(6):
                u, v = x+rng.randrange(-19,20), y+rng.randrange(-19,20)
                self.line([(u-3,v), (u,v-6), (u+3,v)], '79A48C', 2, .32)
        road = [(-5,520),(133,489),(218,498),(345,415),(491,407),(640,322),
                (792,285),(825,252),(919,235),(991,170),(1240,118),(1300,100)]
        for w, color in [(10,'354949'), (5,'998A71')]:
            self.line(road, color, w, .78)
        self.c.set_dash([2,9])
        self.line(road, 'DBCEAA', 1.5)
        self.c.set_dash([])
        for x, y, name in [(132,489,'WEST PASS'), (990,170,'LOOKOUT'), (1110,557,'HIGH RIDGE')]:
            self.dot(x, y, 6, GOLD)
            self.dot(x, y, 3, INK)
            self.text(x, y+27, name, 13, 'B7C9C4', True, True)

    def icon(self, x, y, name, color, scale=1):
        c = self.c
        c.save()
        c.translate(x,y)
        c.scale(scale,scale)
        def stroke(*points):
            self.line(points, color, 2.6)
        if name == 'Formations':
            stroke((-10,7),(0,-10),(10,7),(-10,7))
            for u,v in ((-11,8),(0,-11),(11,8)):
                self.dot(u,v,5,INK)
                self.dot(u,v,3.7,color)
        elif name == 'Behavior':
            for j in range(8):
                c.rotate(PI/4)
                stroke((0,9),(0,14))
            self.dot(0,0,11,color)
            self.dot(0,0,6,INK)
        elif name == 'Defense':
            stroke((0,-14),(12,-9),(10,4),(6,10),(0,14),(-6,10),(-10,4),(-12,-9),(0,-14))
            stroke((0,-9),(0,9))
        elif name == 'Combat':
            for _ in range(2):
                stroke((-12,12),(12,-12),(11,-6),(-7,7))
                stroke((-12,3),(-3,12))
                c.scale(-1,1)
        elif name == 'Recovery':
            self.line([(0,-10),(0,10)], GREEN, 9)
            self.line([(-10,0),(10,0)], GREEN, 9)
        elif name == 'Movement':
            self.dot(7,-12,4,color)
            stroke((-12,1),(-6,-5),(3,-5),(8,1),(14,0))
            stroke((2,-4),(-4,4),(-11,10),(-15,8))
            stroke((-3,3),(6,6),(5,14))
        elif name == 'Companions':
            for u,v in [(-11,2),(11,2),(0,-2)]:
                self.dot(u,v-5,4,color)
                stroke((u-5,v+8),(u-4,v+3),(u,v+2),(u+4,v+3),(u+5,v+8))
        elif name == 'Communication':
            stroke((-13,-10),(13,-10),(13,7),(-3,7),(-10,13),(-10,7),(-13,7),(-13,-10))
            for u in [-6,0,6]:
                self.dot(u,-1,1.6,color)
        else:
            stroke((0,-13),(12,0),(0,13),(-12,0),(0,-13))
        c.restore()

    def diagram(self, x, y, name, color, scale=1):
        slots = self.m.adapter.preview(name)
        self.line([(x-4*scale,y+2),(x,y-4*scale),(x+4*scale,y+2),(x-4*scale,y+2)], GOLD, 2)
        for slot in slots:
            self.dot(x+slot.goal[2]*6*scale,y-slot.goal[0]*4*scale,3.6*scale,color)

    def render(self, c, w, h, transparent=False):
        self.c = c
        c.save()
        if not transparent:
            self.color(INK)
            c.paint()
        scale = min(w/1280, h/720)
        c.translate((w-1280*scale)/2, (h-720*scale)/2)
        c.scale(scale,scale)
        m = self.m
        if not transparent:
            c.set_source_surface(self.map, 0, 0)
            c.paint()
        if m.page != 'hud':
            self.color('080F1A', .48)
            c.paint()
        self.labels = m.profile.labels(m.device)
        self.text(40, 42, 'CGS   /   CompAInion', 20, PAPER, True)
        self.text(905, 42, 'ISOLATED REHEARSAL   •   GAME OFF', 16, GOLD, True)
        if m.page == 'center':
            self.center()
        elif m.page == 'hud':
            self.hud()
        else:
            self.wheel()
        if self.check and self.check.hint:
            self.box(295,5,595,53,'153B59',BLUE)
            self.text(592,39,self.check.hint,22,PAPER,True,True,569)
        if m.result and (m.result.status != 'confirmed' or
                         (m.profile.shows('Command feedback') and m.clock()-m.last_result < 5)):
            good = m.result.status == 'confirmed'
            offset = 58 if self.check and m.page == 'hud' else 0
            self.box(400,9+offset,480,44,INK,GREEN if good else RED)
            self.text(640,37+offset,m.result.message,17,GREEN if good else RED,True,True,450)
        c.restore()

    def hud(self):
        m, p, a = self.m, self.m.profile, self.m.adapter
        if p.shows('Formation'):
            self.box(934,76,310,106)
            self.text(953,104,'FORMATION   /   SIMULATION',14,BLUE,True)
            self.text(953,137,a.mode.title() or 'Unassigned',22,PAPER,True)
            if a.mode:
                self.diagram(1170,115,a.mode,BLUE,1.5)
                gap = m.catalog['formation.'+a.mode].gap
                self.text(953,164,f'Player  •  {gap} {a.unit}',16,DIM)
        if p.shows('Runtime'):
            self.box(36,76,365,130)
            self.text(55,108,m.device or 'No gamepad',17,BLUE,True,width=320)
            self.text(55,140,'Local planner   /   No game transport',15)
            passed = ' + '.join(self.labels.get(k, k) for k in sorted(m.passthrough))
            self.text(55,177,f'Test sink  •  {m.transitions} changes  /  '+(passed or 'Idle'),
                      15,DIM,width=321)
        self.dot(640,320,15,INK)
        self.icon(640,320,'Defense',GOLD,.7)
        for pos, name in zip(a.positions, a.members, strict=True):
            x, y = 640+pos[2]*39,320-pos[0]*39
            self.dot(x,y,12,INK)
            self.dot(x,y,7,BLUE)
            self.text(x,y+30,name,15,PAPER,True,True)
        if not m.device or (p.shows('Controller hints') and m.clock()-m.changed < 12):
            chord = ' + '.join(self.labels[k] for k in p.chord)
            self.box(245,611,790,81)
            self.text(640,644, f'Hold  {chord}  for {p.hold} ms   •   Party Commands'
                      if m.device else 'Connect a controller to start',21,PAPER,True,True)
            self.text(640,672,'Training only   /   Do not use with a game receiving this controller',
                      16,GOLD,False,True)

    def wheel(self):
        m, c = self.m, self.c
        keys = m.rows()
        cx, cy, radius = 640, 340, 258
        for i,key in enumerate(keys):
            theta = -PI/2 + 2*PI*i/len(keys)
            side = PI/len(keys)-.006
            active = i == m.index
            enabled = key in SECTIONS or m.available(key)
            c.new_path()
            c.arc(cx,cy,radius,theta-side,theta+side)
            c.arc_negative(cx,cy,106,theta+side,theta-side)
            c.close_path()
            self.color(('1C527A' if enabled else '344357') if active else '132031', .96)
            c.fill_preserve()
            self.color(BLUE if active else EDGE)
            c.set_line_width(3 if active else 1.5)
            c.stroke()
            x, y = cx+181*math.cos(theta), cy+181*math.sin(theta)
            color = PAPER if enabled else DIM
            if key in m.adapter.enabled:
                self.diagram(x,y-24,key.split('.')[-1],color)
            else:
                self.icon(x,y-12,key,color)
            self.text(x,y+23,m.label(key),17,color,True,True,129)
            if not enabled:
                self.text(x,y+42,'Locked',13,GOLD,False,True)
        self.dot(cx,cy,101,INK)
        key = m.current()
        if m.page=='wheel':
            self.icon(cx,cy-39,'Companions',BLUE,1.15)
            self.text(cx,cy+8,'PARTY',22,PAPER,True,True)
            self.text(cx,cy+36,'COMMANDS',22,PAPER,True,True)
        else:
            self.text(cx,cy-34,m.scope.upper(),14,BLUE,True,True)
            self.text(cx,cy,m.label(key),19,PAPER,True,True,174)
            entry = m.catalog.get(key)
            status = 'Open section' if not entry else entry.status.value + ' • Locked'
            if m.available(key):
                status = f'Player • {entry.gap} {m.adapter.unit}'
            self.text(cx,cy+31,status,15,GOLD if entry and not m.available(key) else BLUE,False,True,169)
            if m.section == 'Behavior':
                self.text(cx,cy+55,'Policy only',13,DIM,False,True)
        self.footer()

    def footer(self):
        m,p,b = self.m, self.m.profile, self.labels
        center = m.page == 'center'
        key = m.current()
        extra = ('Favorite' if key in m.adapter.enabled else 'Scope' if center or m.section=='Behavior' else '')
        action = 'Simulate' if m.available(key) else 'Select' if key in SECTIONS else 'Change' if (
            center and self.editable(key)) else 'Locked'
        prompts = [('D-pad','Browse'),(b[p.confirm],action),(b[p.cancel],'Back')]
        if extra:
            prompts.append((b['west'],extra))
        prompts.append(('← →','Sections') if center else (b['north'],'Command Center'))
        if p.favorites:
            prompts.append((b['start'],'Favorites'))
        self.box(38,635,1204,57)
        width = 1180/len(prompts)
        for i,(button,label) in enumerate(prompts):
            self.text(50+(i+.5)*width,670,button+'   '+label,17,BLUE if i==1 else PAPER,
                      True,True,width-8)

    def editable(self,key):
        e = self.m.catalog.get(key)
        return e and ((e.section=='Controller' and e.title in (*SETTINGS[:7], 'Exit rehearsal')) or
                      (e.section=='HUD' and e.title in ('Display profile', *HUD_PARTS[:4])))

    def center(self):
        m = self.m
        self.box(38,65,1204,551,'101B29',EDGE,.975)
        self.text(62,105,'CGS AI COMMAND CENTER',24,PAPER,True)
        self.text(963,103,'Scope   /   '+m.scope,17,BLUE,True)
        self.line([(39,124),(1240,124)],EDGE,1)
        self.line([(289,125),(289,615)],EDGE,1)
        self.line([(865,125),(865,615)],EDGE,1)
        for i,name in enumerate(SECTIONS):
            y = 151+i*32
            selected = m.section == name
            if selected:
                self.box(49,y-21,228,29,'203956','385978',1,5)
            self.text(66,y,name,16,BLUE if selected else DIM,selected)
        self.text(314,158,m.section.upper(),16,BLUE,True)
        keys = m.rows()
        self.text(752,158,f'{m.index+1:02} / {len(keys):02}',15,DIM)
        first = max(0,min(m.index-4,len(keys)-9))
        for i,k in enumerate(keys[first:first+9]):
            y = 202+i*46
            active = i+first == m.index
            if active:
                self.box(305,y-28,543,41,'234866',BLUE)
            e = m.catalog.get(k)
            if not e:
                tag = 'Open  ›'
            elif k == 'diagnostics.last_result':
                tag = m.result.status.title() if m.result else 'No request'
            elif k == 'diagnostics.controller_detection':
                tag = 'Connected' if m.device else 'No device'
            elif k == 'diagnostics.input_arbitration':
                tag = 'Rehearsal only'
            elif self.editable(k):
                tag = self.m.setting(k)
            elif m.available(k):
                tag = 'Simulate'
            else:
                tag = e.status.value + '  /  Locked'
            label = ('★  ' if k in m.profile.favorites else '') + m.label(k)
            self.text(320,y,label,17,PAPER if active or not e or self.editable(k) or m.available(k)
                      else DIM,active,width=290)
            self.text(624,y,tag,15,BLUE if active else DIM,width=208)
        key = m.current()
        entry = m.catalog.get(key)
        self.text(890,158,'DETAILS',15,BLUE,True)
        self.text(890,199,m.label(key),20,PAPER,True,width=325)
        if entry:
            self.text(890,236,entry.status.value.upper(),15,GOLD,True)
            y = self.wrap(890,271,entry.detail,318)
            if key in m.adapter.enabled:
                self.diagram(1035,y+25,key.split('.')[-1],BLUE,2)
                self.text(890,y+98,f'Gap    {entry.gap} {m.adapter.unit}',17)
                self.text(890,y+125,'Affects the entire simulated party.',15,DIM)
                remaining = m.gateway.engine.budget.per_owner-m.gateway.engine.calls['operator']
                self.text(890,y+151,f'Session selections left    {remaining}',15,DIM)
            elif key == 'controller.native_conflict':
                self.wrap(890,y+20,'Shared game input is blocked. The shoulder controls overlap run, chat and macros.')
            elif m.setting(key):
                self.wrap(890,y+20,m.setting(key),306)
            if m.section == 'Knowledge':
                self.wrap(890,475,'Local RAG is not implemented. No profile or permission is active.')
            if m.section == 'Behavior':
                self.wrap(890,475,'Execution permissions remain in effect.')
        else:
            self.wrap(890,242,'Browse capabilities and evidence. Only simulation commands and local settings are enabled.')
            self.text(890,373,'TRAINING PARTY',14,BLUE,True)
            self.text(890,409,'   /   '.join(m.adapter.members),18)
            self.text(890,448,'No game connected',17,GOLD)
        self.text(890,579,'Controller   /   '+(m.device or 'Disconnected'),14,DIM,width=321)
