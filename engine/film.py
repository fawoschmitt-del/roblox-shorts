"""Eine Szene rendern.  blender -b --factory-startup -P film.py -- <videoordner> <szene> anim|still"""
import bpy, sys, os, json, math, random, time, zlib
ENG = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ENG)
A = sys.argv[sys.argv.index('--') + 1:]; V, SI, MODE = os.path.abspath(A[0]), int(A[1]), A[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import orte, effekte
from mathutils import Vector

ST = json.load(open(os.path.join(V, 'story.json'), encoding='utf8')); TL = json.load(open(os.path.join(V, 'timing.json')))
SC = ST['scenes'][SI]; BEATS = [b for b in TL['beats'] if b['scene'] == SI]; S0, S1 = TL['scenes'][SI]
R = random.Random(zlib.crc32(f"{ST.get('id')}{SI}".encode()))
so, bg2 = world(SC.get('time', 'tag')); INFO = orte.build(SC['place'], SC.get('time', 'tag'), R, so, bg2)
SIZE = SC.get('size', {}); POS = SC.get('pos', {})

# ---------------------------------------------------------------- Figuren
def make(key, look, loc, rotz, size):
    shirt = col(look.get('shirt', 'blue'))
    f = figure(key, loc, rotz, size, col(look.get('skin', 'yellow'), True), shirt, col(look.get('pants', 'navy')), col(look.get('shoes', 'black')),
               col(look.get('hair', 'brown')), look.get('style', 'slab'), look.get('face', 'smile'), look.get('head', 1.0))
    extras(f, look.get('extras'), shirt)
    if look.get('hold'): prop(look['hold'], f.hand_r)
    f.base, f.rot0, f.size = Vector(loc), rotz, size; return f
CAST = {}
front = [k for k in SC['cast'] if POS.get(k, 'front') != 'back']; back = [k for k in SC['cast'] if POS.get(k) == 'back']
def row(keys, y, gap=.45):
    sz = [SIZE.get(k, ST['cast'][k]['look'].get('scale', 1)) for k in keys]; w = [max(1.0, 1.55 * s) + gap for s in sz]
    x = -sum(w) / 2
    for k, s, wi in zip(keys, sz, w):
        cx = x + wi / 2; x += wi; p = POS.get(k, ''); cx += -1.2 if p == 'left' else 1.2 if p == 'right' else 0
        CAST[k] = make(k, ST['cast'][k]['look'], (cx, y, 0), -.28 * (1 if cx > .1 else -1 if cx < -.1 else 0), s)
row(front, 0); row(back, INFO['back'], 1.5)
import dinge                                                    # Dinge aus dem Text (Kuh, Pizza ...) stehen in der Szene
PROPS = dinge.setzen(SC, ST['cast'], INFO, list(CAST.values()))
def _spec(bi): b = SC['beats'][bi]; return b.get('shot') or ('close' if b.get('say', 'narrator') in CAST else 'wide')
SEE = {d.beat: n for n, d in PROPS.items() if d.beat >= 0}   # erste Erwaehnung: Kamera zeigt das Ding
SK = ['f5c199', '8d5a3a', 'ffddb8', 'e0a878', '6f4630']; SH = ['f15fa6', '37b36a', 'ffc928', 'f2f2f2', 'ff8a3d', '43b7e8', '9a6be0']
HR = ['2a1b18', 'ff8a1f', 'f0c860', '6b3f22', '8c2f2f']; STY = ['bun', 'cap', 'long', 'slab', 'messy']
CROWD = []; (x0, x1), (y0, y1) = INFO['crowd']; y0 = min(max(y0, 1.7), y1 - .4)      # Statisten stehen klar hinter den Hauptfiguren
for i in range(SC.get('extras', 0)):
    for _ in range(40):
        p = (R.uniform(x0, x1), R.uniform(y0, y1))
        if all((p[0] - c.base.x) ** 2 + (p[1] - c.base.y) ** 2 > (2.6 if c in CROWD else 3.4) for c in CROWD + list(CAST.values()) + list(PROPS.values())): break
    j = R.randrange(100); s = SIZE.get('crowd', R.uniform(.82, 1.02))
    f = figure(f'p{i}', (*p, 0), R.uniform(-.4, .4), s, mat('sk' + SK[j % 5], SK[j % 5]), mat('sh' + SH[j % 7], SH[j % 7]),
               [mat('jeans', '35508f'), mat('dk', '3b3f4d'), mat('beige', 'd2a468')][j % 3], [WHITE, BLACK][j % 2], mat('hr' + HR[j % 5], HR[j % 5]), STY[j % 5])
    extras(f, [['glasses'], ['hood'], [], ['mustache'] if s > .9 else [], ['glasses', 'hood'], []][j % 6], mat('sh' + SH[j % 7], SH[j % 7]))
    f.base, f.rot0, f.size = Vector((*p, 0)), f.root.rotation_euler.z, s; CROWD.append(f)
ALL = list(CAST.values()) + CROWD
for i, f in enumerate(ALL): f.seed = i * 1.37
def _namen(keys):                                                # welche Aktionen macht diese Figur in dieser Szene?
    return {a for b in SC['beats'] for q in ('act', 'then') for k, al in b.get(q, {}).items() if k in keys for a in str(al).split()} | {a for k in keys for a in str(SC.get('start', {}).get(k, '')).split()}
for k, f in CAST.items(): effekte.bauen(f, _namen({k}))
for f in CROWD: effekte.bauen(f, {a for a in _namen({'crowd'}) if a in effekte.DAUER or a in ('snore',)} if len(CROWD) <= 8 else set())

# ---------------------------------------------------------------- Bewegungen
def mouth(f, o, smile=1, flat=None):
    flat = (.05 if f.flat else 1) if flat is None else flat
    f.open.scale = (1, .2, .01 + 1.0 * o); k = 1 if o < .12 else .01; f.mouth.scale = (k * smile, k, k * flat)
def blink(f, T, size=1):
    u = (T + f.seed * .77) % 2.9; b = 1 - .93 * math.exp(-((u - 1.4) / .05) ** 2)
    for e in f.eyes: e.scale = (size, 1, size * b)
def brows(f, up, tilt=0):
    for b, sx in zip(f.brows, (-1, 1)): b.location.z = .78 + up; b.rotation_euler.y = -sx * tilt      # tilt > 0 = wuetend (innen unten), < 0 = traurig (innen oben)
def arm(f, l=None, r=None):
    if l: f.arms[0].rotation_euler = l
    if r: f.arms[1].rotation_euler = r
def reset(f):
    f.root.rotation_euler = (0, 0, f.rot0); f.hip.rotation_euler = (0, 0, 0); f.head.rotation_euler = (0, 0, 0)
    for i, l in enumerate(f.legs): l.rotation_euler = (0, 0, 0); f.feet[i].location = ((-.3, .3)[i], 0, 0); f.feet[i].rotation_euler = (0, 0, 0)
    brows(f, 0); mouth(f, 0)
def idle(f, T):
    s = f.seed; blink(f, T); f.head.rotation_euler = (.03 * sin(T * 3 + s), 0, .08 * sin(T * 1.7 + s * 2))
    arm(f, (.1 * sin(T * 3 + s), .05, 0), (-.1 * sin(T * 3 + s), -.05, 0))
def walkcycle(f, T, v=6, a=.5):
    for i, q in enumerate((0, pi)):
        r = a * sin(T * v + f.seed + q); f.legs[i].rotation_euler.x = r; L = f.hip.location.z
        f.feet[i].location = (f.feet[i].location.x, L * sin(r), L * (1 - cos(r))); f.feet[i].rotation_euler.x = r; f.arms[1 - i].rotation_euler = (r * .9, 0, 0)
def act(f, a, T, u):
    s, k = f.seed, f.root.scale.x; z = f.root.location
    if a == 'jump': z.z += .55 * k * abs(sin(u * 8))
    elif a == 'cheer':
        z.z += .3 * k * abs(sin(T * 8 + s)); f.head.rotation_euler = (-.35, 0, .1 * sin(T * 9 + s)); mouth(f, .8)
        arm(f, (-2.8 + .3 * sin(T * 14 + s), .2, 0), (-2.8 + .3 * sin(T * 14 + s + 1), -.2, 0))
    elif a in ('panic', 'scared'):
        z.z += .15 * k * abs(sin(T * 12 + s)); f.head.rotation_euler = (-.1, 0, .25 * sin(T * 15 + s)); mouth(f, .95); brows(f, .1, -.35)
        arm(f, (-2.6 + .5 * sin(T * 19 + s), .3, 0), (-2.6 - .5 * sin(T * 19 + s), -.3, 0))
        if a == 'panic':
            for l, q in zip(f.legs, (0, pi)): l.rotation_euler.x = .5 * sin(T * 14 + s + q)
    elif a == 'shock':
        for e in f.eyes: e.scale = (1.2, 1, 1.25)
        brows(f, .12); mouth(f, .9); arm(f, (-.6, 1.1, 0), (-.6, -1.1, 0)); f.hip.rotation_euler.x = .1
        if u < .3: z.z += .25 * k * sin(u / .3 * pi)
    elif a == 'sad': f.head.rotation_euler = (.35, 0, .05 * sin(T * 2)); brows(f, .02, -.4); mouth(f, 0, 1, -.8); arm(f, (.05, .02, 0), (.05, -.02, 0))
    elif a == 'cry': f.head.rotation_euler = (.3, 0, .12 * sin(T * 18)); brows(f, .03, -.45); mouth(f, .45 + .1 * sin(T * 20), 1, -1); arm(f, (-2.0, .35, 0), (-2.0, -.35, 0))
    elif a == 'angry': brows(f, -.03, .45); mouth(f, 0, 1, -1); arm(f, (-.3 + .2 * sin(T * 22), .35, 0), (-.3 - .2 * sin(T * 22), -.35, 0)); z.z += .05 * k * abs(sin(T * 22))
    elif a == 'point': arm(f, None, (-1.6, -.05, 0)); f.head.rotation_euler.x = .05
    elif a == 'wave': arm(f, None, (0, -2.5 + .4 * sin(T * 10), 0))
    elif a == 'look_up': f.head.rotation_euler = (-.6, 0, .05 * sin(T * 3))
    elif a == 'laugh':
        q = abs(sin(T * 14)); z.z += .07 * k * q; f.head.rotation_euler = (-.25 + .1 * q, 0, 0); mouth(f, .55 + .4 * q)
        for e in f.eyes: e.scale = (1, 1, .3)
        arm(f, (-.8, .25, 0), (-.8, -.25, 0)); f.hip.rotation_euler.x = -.08 * q
    elif a == 'dance': f.hip.rotation_euler.y = .25 * sin(T * 8); z.z += .12 * k * abs(sin(T * 8)); arm(f, (-2.5 * (sin(T * 8) > 0), .3, 0), (-2.5 * (sin(T * 8) <= 0), -.3, 0))
    elif a == 'think': arm(f, None, (-2.35, .45, 0)); f.head.rotation_euler = (-.2, 0, .25); brows(f, .06, .15)
    elif a == 'eat': arm(f, None, (-2.4 + .15 * sin(T * 10), .35, 0)); mouth(f, .5 + .5 * sin(T * 12))
    elif a == 'slip':                                        # rutscht aus, strampelt, steht wieder auf (wiederholt sich)
        v = u % 2.1; c = ss(0, .32, v) * (1 - ss(1.45, 1.9, v)); f.root.rotation_euler.y = pi / 2 * c * f.seite; z.z += (1.05 * c + .9 * sin(min(1, v / .4) * pi)) * k; z.x -= 1.35 * k * c * f.seite; brows(f, .12, -.3); mouth(f, .95 if v < 1 else .2)
        for l, q in zip(f.legs, (0, pi)): l.rotation_euler.x = .8 * sin(T * 17 + q) * c
        arm(f, (-2.4 + .5 * sin(T * 18), .3, 0), (-2.4 - .5 * sin(T * 18), -.3, 0))
    elif a == 'snore': f.head.rotation_euler = (.28 + .06 * sin(T * 2.4), .12, 0)
    elif a == 'wobble': f.hip.rotation_euler.y = .16 * sin(T * 9); arm(f, (0, 1.2 + .3 * sin(T * 9), 0), (0, -1.2 + .3 * sin(T * 9), 0)); mouth(f, .4)
    elif a == 'facepalm': arm(f, None, (-2.5, .62, 0)); f.head.rotation_euler = (.3, 0, .1 * sin(u * 6)); mouth(f, 0, 1, -.6)
    elif a == 'flap': arm(f, (0, 1.3 + .7 * sin(T * 16), 0), (0, -1.3 - .7 * sin(T * 16), 0)); mouth(f, .7)
    elif a == 'spin': f.root.rotation_euler.z += 2 * pi * ss(0, .8, u)
    elif a == 'nod': f.head.rotation_euler.x = .22 * sin(u * 13) * math.exp(-u * 1.5)
    elif a == 'shake': f.head.rotation_euler.z = .35 * sin(u * 14) * math.exp(-u * 1.2)
    elif a == 'walk': walkcycle(f, T, 6, .45)
    elif a == 'run': walkcycle(f, T, 11, .7); f.hip.rotation_euler.x = .15
def pop(u): return 1 - math.exp(-u * 14) * cos(u * 26)
PERSIST = {'grow', 'shrink', 'big', 'small', 'walk', 'run', 'fall', 'hide', 'show', 'turn'} | effekte.DAUER
for f in ALL: f.seite = -1 if f.base.x < 0 else 1
def targets(who): return CROWD if who == 'crowd' else [CAST[who]] if who in CAST else []
def _setzen(q, a, u, t0, p, weg):
    if a == 'grow': q['h'] += .7 * p
    elif a == 'shrink': q['m'] *= lerp(1, .62, p)
    elif a == 'big': q['m'] *= lerp(1, 1.6, p)
    elif a == 'small': q['m'] *= lerp(1, .4, p)
    elif a in ('walk', 'run'): q['dy'] -= weg
    elif a == 'fall': q['fall'] = ss(0, .35, u)
    elif a == 'hide': q['hid'] = True
    elif a == 'show': q['hid'] = False; q['conf'] = None
    elif a == 'turn': q['turn'] = pi * ss(0, .4, u)
    else: effekte.zustand(q, a, u, t0, p)
def acts_at(T):
    """liefert (dauerhafte Zustaende, laufende kurze Aktionen)"""
    st = {f: dict(h=1.0, m=1.0, dy=0.0, fall=0.0, hid=False, turn=0.0, **effekte.neu()) for f in ALL}; now = []
    for who, al in SC.get('start', {}).items():                   # Zustand schon zu Beginn der Szene ("start": {"max": "fly"})
        for a in str(al).split():
            for f in targets(who): _setzen(st[f], a, 9.0, S0 - 9, 1.0, 0)
    for b in BEATS:
        sb = SC['beats'][b['beat']]
        for acts, t0 in ((sb.get('act', {}), b['t'] - .05), (sb.get('then', {}), b['t'] + b['d'] + .05)):
            if T < t0: continue
            u = T - t0
            for who, al in acts.items():
                for a in str(al).split():
                    for f in targets(who):
                        weg = min(u, max(0, b['until'] - t0)) * (1.1 if a == 'walk' else 2.4) * f.size
                        _setzen(st[f], a, u, t0, pop(u), weg)
                        if T < b['until'] and (a not in PERSIST or a in ('walk', 'run')): now.append((f, a, u))
    return st, now

def beat_at(T):
    for b in BEATS:
        if b['cut'] <= T < b['cut_end']: return b
    return BEATS[-1] if T >= BEATS[-1]['cut'] else BEATS[0]
def env(b, T):
    k = (T - b['t']) * 30; e = b['env']
    if k < 0 or k >= len(e) - 1: return 0
    i = int(k); return lerp(e[i], e[i + 1], k - i)

def pose(T):
    b = beat_at(T); spk = CAST.get(b['say']); st, now = acts_at(T); st['now'] = now
    for f in ALL:
        q = st[f]; reset(f); f.root.scale = (f.size * q['m'],) * 3; stretch(f, q['h']); hide(f.root, q['hid']); fest = q['freeze'] is not None; Tf = q['freeze'] if fest else T
        f.root.location = f.base + Vector((0, q['dy'], 0)); f.root.rotation_euler.z = f.rot0 + q['turn']; idle(f, Tf)
        if fest: act(f, 'shock', Tf, .5); continue
        if spk and f is not spk and not q['hid'] and q['sleep'] is None:                      # Zuhoerer schauen den Sprecher an
            d = spk.root.location - f.root.location; a = math.atan2(d.x, -d.y) - f.root.rotation_euler.z
            a = (a + pi) % (2 * pi) - pi; f.head.rotation_euler.z = max(-.7, min(.7, a))
            hz = (spk.size * st[spk]['m']) * (LEG * st[spk]['h'] + TOR + .5) + st[spk]['fly'] - (f.size * q['m']) * (LEG * q['h'] + TOR + .5) - q['fly']
            f.head.rotation_euler.x = -max(-.4, min(.6, math.atan2(hz, max(.5, d.length)) * .8))
    for f, a, u in now:
        if st[f]['freeze'] is None and (st[f]['sleep'] is None or a == 'snore') and not (st[f]['fall'] > .3 and a in ('jump', 'cheer', 'dance')): act(f, a, T, u)
    dinge.wippen(PROPS, T)
    if spk and b['t'] <= T <= b['t'] + b['d'] + .1 and st[spk]['freeze'] is None:
        o = min(1, env(b, T) * 1.15)
        if not any(f is spk and a == 'laugh' for f, a, u in now): mouth(spk, o)
    for f in ALL:
        q = st[f]; fl = q['fall']
        if fl: f.root.rotation_euler.y += pi / 2 * fl * f.seite; f.root.location.z += 1.08 * f.root.scale.x * fl; f.root.location.x -= 1.35 * f.seite * f.root.scale.x * fl   # kippt zur Seite, das Gesicht bleibt sichtbar
        effekte.koerper(f, q, T)
    bpy.context.view_layer.update()
    for f in ALL: effekte.zeigen(f, st[f], now, T)
    return b, st

# ---------------------------------------------------------------- Kamera
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); S.camera = CAM; CAM.data.clip_end = 600; CAM.data.clip_start = .03
def aim(pos, tgt, lens):
    CAM.data.lens = lens; CAM.location = pos; CAM.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
def head(f): return f.head.matrix_world @ Vector((0, 0, .5))
def top(f): return max((f.head.matrix_world @ Vector((0, 0, f.top))).z, head(f).z + .5 * f.root.scale.x)
def frei(cam, f, ziel):                                         # wer zwischen Kamera und Figur steht, wird ausgeblendet
    c = Vector(cam); w = Vector(ziel) - c; n = w.length_squared
    for g in ALL:
        if g is f: continue
        for p in (g.root.location, (g.root.location + head(g)) / 2, head(g)):
            q = p - c; t = q.dot(w) / n; ab = (q - w * t).xy.length
            if -.05 < t < (1.06 if abs(g.root.rotation_euler.y) > .8 else .97) and ab < .95 * g.root.scale.x + .45 * f.root.scale.x * t and top(g) > min(c.z, ziel[2]) - .9 * f.root.scale.x: hide(g.root, True); [hide(o, True) for o in getattr(g, 'stand', [])]
def facing(f):
    d = f.root.matrix_world.to_3x3() @ Vector((0, -1, 0)); d.z = 0
    if d.length < .2: d = Vector((0, -1, 0))
    return d.normalized()
RIM = light((0, 0, 0), 1, 1.0, (.85, .93, 1))
def scharf(p, s, stark=True):                                    # Kantenlicht von hinten + leichte Unschaerfe im Hintergrund
    v = Vector(p) - CAM.location; h = Vector((v.x, v.y, 0)).normalized(); RIM.location = Vector(p) + h * 1.9 * s + Vector((-h.y, h.x, 0)) * .9 * s + Vector((0, 0, 1.6 * s))
    RIM.rotation_euler = (Vector(p) - RIM.location).to_track_quat('-Z', 'Y').to_euler(); RIM.data.energy = 170 * s * s; RIM.data.size = 1.2 * s
    d = CAM.data.dof; d.use_dof = stark; d.focus_distance = max(.1, v.length - .4 * s); d.aperture_fstop = .55 / max(.15, s)
def group(keys, st):
    fs = [CAST[k] for k in keys if k in CAST and not st[CAST[k]]['hid']]
    return fs or [f for f in ALL if not st[f]['hid']] or ALL
def shot(b, st, u):
    global T_; T_ = b['cut'] + u * max(.01, b['cut_end'] - b['cut']); CAM.data.dof.use_dof = False; RIM.data.energy = 0
    sb = SC['beats'][b['beat']]; spec = sb.get('shot') or (f"close:{b['say']}" if b['say'] in CAST else 'wide')
    if b['beat'] in SEE and u < .42 and (SI or b['beat']): spec = 'see:' + SEE[b['beat']]   # erst das Ding, dann die Reaktion
    kind, _, who = spec.partition(':'); who = [w.strip() for w in who.split(',') if w.strip()]
    dr = (zlib.crc32(f"{SI}{b['beat']}".encode()) % 3 - 1) * .5
    if kind == 'see' and who and who[0] in PROPS:
        d = PROPS[who[0]]; c = d.root.location; h = d.h; tg = Vector((c.x, c.y, h * .45))
        off = Vector(((-.45 if INFO['indoor'] else .5) * (1 if c.x >= 0 else -1) + .2 * dr, -1, 0)).normalized() * (1.2 * h + 2.2) * (1 - .06 * u)
        cam = tg + off + Vector((0, 0, .3 * h + .4)); aim(cam, tg, 22)
        for f in ALL:                                           # wer zwischen Kamera und Ding steht, wird kurz ausgeblendet
            q = f.root.location - c; t = q.dot(off) / off.length_squared
            if 0 < t < 1.1 and (q - off * t).xy.length < .9 + .5 * f.size: hide(f.root, True)
        return
    if kind in ('close', 'medium', 'low') and who and who[0] in CAST and not st[CAST[who[0]]]['hid']:
        f = CAST[who[0]]; d = facing(f); side = Vector((-d.y, d.x, 0)); hp = head(f); s = f.head.matrix_world.to_scale().x; base = f.root.location
        H = max(.4, top(f) - base.z)
        k = 1 + .16 * math.exp(-(T_ - b['cut']) * 10); d0 = d          # jeder Schnitt "springt" leicht heran
        if f.fx.get('bball') and st[f]['ball'] or st[f]['ghost'] and kind != 'low': tg = Vector((base.x, base.y, max(.3 * s, hp.z - base.z if not st[f]['ghost'] else .35 * s))); aim(tg + d * 3.6 * s * k + Vector((0, 0, .5 * s)), tg, 32)
        elif st[f]['fall'] > .5: aim(hp + Vector((.5 * dr, -4.4 * k, 1.15)) * s, hp + Vector((-.5 * f.seite * s, 0, 0)), 30)   # liegt auf der Seite: flach von vorne
        elif kind == 'close': aim(hp + d * (3.7 * s * k * (1 - .07 * u)) + side * (.5 * s * dr) + Vector((0, 0, .15 * s)), hp + Vector((0, 0, -.12 * s)), 32)
        elif kind == 'medium': tg = Vector((base.x, base.y, base.z + .55 * H)); aim(tg + d * ((1.2 * H + .5 + (.35 * H if st[f]['freeze'] is not None or st[f]['mute'] is not None else 0)) * k * (1 - .06 * u)) + side * (.25 * H * dr) + Vector((0, 0, .1 * H)), tg, 30)
        else: h0 = Vector((base.x, base.y, 0)); fl = base.z; aim(h0 + d * (max(1.1, .8 * H) + .75 * fl) * k * (1 - .05 * u) + side * (.3 * dr) + Vector((0, 0, .22 * min(1.5, H))), Vector((base.x, base.y, fl + (.8 if fl < .3 else .5) * H)), 20)
        frei(CAM.location, f, hp); scharf(hp, f.root.scale.x); return
    fs = group(who if kind == 'two' else [], st) if kind in ('two',) else [f for f in CAST.values() if not st[f]['hid']] or group([], st)
    xs = [f.root.location.x for f in fs] + [f.base.x + f.seite * 1.7 * f.root.scale.x for f in fs if st[f]['fall'] > .3 or any(g is f and a == 'slip' for g, a, _ in st['now'])]; ys = [f.root.location.y for f in fs]; Hm = max(top(f) for f in fs)
    w = max(xs) - min(xs) + 1.6 * max(f.root.scale.x for f in fs); cx = (max(xs) + min(xs)) / 2; cy = sum(ys) / len(ys)
    if kind == 'top':
        zc = 4.5 if INFO['indoor'] else max(9, 2.2 * Hm); aim((cx + .3 * dr, cy - .35 * zc, zc * (1 - .06 * u)), (cx, cy, 0), 16 if INFO['indoor'] else 26); return
    w = min(w, 6.2); dist = max((w / 2 + .34) / .36, (Hm * .6) / .643 + .6, 3.2) * (1 - .07 * u) * (1 + .1 * math.exp(-(T_ - b['cut']) * 10))
    aim((cx + dr * .6 + .4 * u * dr, min(ys) - dist, min(Hm * .55, 2.4) + .25), (cx, cy, Hm * .45), 28)

# ---------------------------------------------------------------- Render
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = int(os.environ.get('SAMPLES', 24))
for k_, v_ in (('use_raytracing', False), ('use_shadows', True), ('use_fast_gi', True)):
    if hasattr(S.eevee, k_): setattr(S.eevee, k_, v_)
S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.fps = 30; S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = -.18
S.render.image_settings.file_format = 'PNG'; S.render.use_persistent_data = True
if os.environ.get('CLAY') == '1':                                  # graues Grundgeruest zum Pruefen der Formen
    bpy.context.view_layer.material_override = mat('clay', 'bdbdbd', .7)
def render(T, path):
    b, st = pose(T); bpy.context.view_layer.update(); shot(b, st, (T - b['cut']) / max(.01, b['cut_end'] - b['cut']))
    knall = [b['t']] * any(x in ('crash', 'hit', 'glass', 'fall') for x in SC['beats'][b['beat']].get('sfx', [])) + [b['t'] + .3 for f, a, u in st['now'] if a == 'slip'][:1]
    for t0 in knall:                                             # Wackelkamera bei Krach
        w = T - t0
        if w > 0: q = .045 * math.exp(-w * 5); CAM.rotation_euler.x += q * sin(w * 61); CAM.rotation_euler.z += q * .8 * sin(w * 47 + 1)
    if os.environ.get('CAM'): aim(*json.loads(os.environ['CAM']))             # feste Kamera zum Pruefen
    S.render.filepath = path; bpy.ops.render.render(write_still=True)
if MODE == 'still':
    S.render.resolution_percentage = int(os.environ.get('PCT', 35)); os.makedirs(os.path.join(V, 'stills'), exist_ok=True)
    for b in BEATS:
        if os.environ.get('BEAT') and str(b['beat']) not in os.environ['BEAT'].split(','): continue
        if os.environ.get('OHNE') and SC['beats'][b['beat']].get('shot', '').startswith(os.environ['OHNE']): continue
        for q in map(float, os.environ.get('BEI', '.25,.85').split(',')):
            render(lerp(b['cut'], b['cut_end'], q), os.path.join(V, 'stills', f'{SI:02d}_{b["beat"]:02d}_{int(q*100):02d}.png'))
else:
    S.render.resolution_percentage = int(os.environ.get('PCT', 100)); os.makedirs(os.path.join(V, 'frames'), exist_ok=True); tt = time.time(); c = 0
    PART, OF = (int(A[3]), int(A[4])) if len(A) > 4 else (0, 1)   # Aufteilen auf mehrere Rechner
    for fr in range(round(S0 * 30), round(S1 * 30)):
        if fr % OF != PART: continue
        p = os.path.join(V, 'frames', f'f_{fr:05d}.png')
        if not os.path.exists(p): render(fr / 30, p); c += 1
    print(f'SZENE {SI} {c} Bilder {time.time() - tt:.0f}s', flush=True)
print('FERTIG')
