"""Sichtbare Gags: Zustaende und kleine Zeichen an den Figuren (Eisblock, Zzz, Konfetti, Basketball ...).
Alles haengt nur von der Zeit T ab, damit jedes Bild einzeln auf einem anderen Rechner gerendert werden kann.
film.py: bauen() einmal pro Szene, zustand() beim Lesen der Aktionen, zeigen() pro Bild nach der Pose."""
from lib import *
import zlib

DAUER = {'fly', 'land', 'sleep', 'wake', 'freeze', 'melt', 'ball', 'unball', 'baby', 'unbaby', 'old', 'young', 'mute', 'unmute', 'ghost', 'unghost', 'confetti'}
KURZ = {'slip', 'float', 'snore'}
AUTO = dict(panic='schweiss', scared='schweiss', shock='ausruf', cry='traenen', angry='dampf', slip='sterne')

def neu(): return dict(fly=0.0, sleep=None, freeze=None, ball=0.0, baby=0.0, bm=1.0, old=0.0, mute=None, ghost=False, conf=None, burst=None)
def zustand(q, a, u, t0, p):
    """a = Aktion, u = Sekunden seit Beginn, p = Feder 0..1"""
    if a == 'fly': q['fly'] += 1.0 * ss(0, .9, u)
    elif a == 'land': q['fly'] *= 1 - ss(0, .45, u)
    elif a == 'sleep': q['sleep'] = t0; q['fall'] = ss(.15, .5, u)
    elif a == 'wake': q['sleep'] = None; q['fall'] *= 1 - ss(0, .3, u)
    elif a == 'freeze': q['freeze'] = t0
    elif a == 'melt':
        if q['freeze'] is not None: q['burst'] = t0
        q['freeze'] = None
    elif a == 'ball': q['ball'] = p
    elif a == 'unball': q['ball'] = 0.0
    elif a == 'baby': q['baby'] = p; q['m'] *= lerp(1, .62, p); q['bm'] *= .62
    elif a == 'unbaby': q['m'] *= lerp(1, 1 / q['bm'], p); q['bm'] = 1.0; q['baby'] = 0.0
    elif a == 'old': q['old'] = 1.0
    elif a == 'young': q['old'] = 0.0
    elif a == 'mute': q['mute'] = t0
    elif a == 'unmute': q['mute'] = None
    elif a == 'ghost': q['ghost'] = True
    elif a == 'unghost': q['ghost'] = False
    elif a == 'confetti': q['conf'] = t0

def durchsichtig(name, c, alpha, rough=.05, emit=0):
    m = mat(name, c, rough, emit); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value = alpha
    if hasattr(m, 'surface_render_method'): m.surface_render_method = 'BLENDED'
    return m

def bauen(f, namen):
    """Baut nur, was in dieser Szene vorkommt. f.fx: Name -> Liste von Objekten"""
    f.fx = {}; rnd = random.Random(zlib.crc32(f.name.encode())); n = f.name; H = LEG + TOR + 1.1
    f.koerper = [o for o in f.hip.children_recursive if o is not f.head and o not in set(f.head.children_recursive)] + [f.becken] + [o for l in f.legs + f.shins for o in l.children]
    f.fuesse = [o for ft in f.feet for o in ft.children]; f.kopfhaut = [o for o in f.head.children if o.name.split('.')[0].endswith('face') or 'cheek' in o.name or 'ohr' in o.name]
    f.haare = [o for o in f.head.children if o.type == 'MESH' and o.name.split('.')[0][len(n):] in ('h', 'h2', 'h3', 'spike', 'fringe', 'brow')]
    if 'freeze' in namen:
        eis = durchsichtig('eisblock', '8fdcff', .34); w = empty('eis', (0, 0, 0), f.root)
        L = [box('eis1', (2.5, 1.7, H + .5), (0, 0, (H + .5) / 2), eis, w, .16)]
        L += [box('kante', (.05, .02, .5 + .3 * k), (-1.0 + k * .16, -.87, H - .35 - k * .2), mat('eisglanz', 'ffffff', .1, 1.2), w, 0, (0, .5, 0)) for k in range(3)]
        for k in range(9): L.append(cone('zapfen', .09, .0, rnd.uniform(.25, .6), (-1.1 + k * .275, -.85, .02 + H * .98), mat('eisfest', 'd8f4ff', .1, .15), w, 6, (pi, 0, 0)))
        for k in range(6): L.append(ball('schneeh', rnd.uniform(.14, .26), (-1.1 + k * .44, rnd.uniform(-.5, .3), H + .5), WHITE, w, (1, 1, .55), low=True))
        f.fx['eis'] = L
        f.fx['splitter'] = [];
        for k in range(34):
            o = cone('splitter', rnd.uniform(.1, .26), 0, rnd.uniform(.2, .5), (0, 0, 0), eis if k % 3 else mat('eisfest', ''), None, 4); a = rnd.uniform(0, 2 * pi); v = rnd.uniform(1.2, 4.2)
            o['v'] = (cos(a) * v, sin(a) * v * .7 - .8, rnd.uniform(1.5, 6)); o['r'] = [rnd.uniform(-9, 9) for _ in range(3)]; o['z'] = rnd.uniform(.2, H); f.fx['splitter'].append(o)
    if 'sleep' in namen or 'snore' in namen:
        f.fx['zzz'] = [text('z', 'Z', .55, (0, 0, 0), mat('zblau', '4a7dff', .4, .8)) for _ in range(4)]
        for z in f.fx['zzz']: z.data.extrude = .05
        f.fx['blase'] = [ball('blase', .16, (.07, -.6, .4), durchsichtig('rotz', 'bfeaff', .55), f.head)]
    if 'ball' in namen:
        r = empty('bballw', (0, 0, .49), f.head); L = [ball('bball', .505, (0, 0, 0), mat('bballk', 'f07a26', .75), r)]
        for rot in ((0, 0, 0), (0, pi / 2, 0)): L.append(torus('naht', .505, .012, (0, 0, 0), BLACK, r, rot))
        for sx in (-1, 1): L.append(torus('naht2', .40, .012, (sx * .3, 0, 0), BLACK, r, (0, pi / 2, 0)))
        f.fx['bball'] = L
    if 'baby' in namen:
        pk, bl = mat('schnuller', 'ff7ab8', .35), mat('schnuller2', '5ac8ff', .35)
        f.fx['baby'] = [cone('sn1', .15, .15, .05, (0, -.52, .3), pk, f.head, 20, (pi / 2, 0, 0)), torus('sn2', .08, .022, (0, -.57, .25), bl, f.head, (pi / 2, 0, 0)), ball('sn3', .05, (0, -.56, .3), bl, f.head),
                        box('latz', (.8, .05, .6), (0, -.345, TOR - .38), WHITE, f.hip, .06), text('latzt', 'BABY', .22, (0, -.38, TOR - .4), mat('latzr', 'ff5a8a'), f.hip),
                        box('windel', (1.3, .74, .42), (0, 0, .02), WHITE, f.hip, .12), box('win1', (.26, .05, .1), (-.42, -.38, .1), bl, f.hip, .02), box('win2', (.26, .05, .1), (.42, -.38, .1), bl, f.hip, .02)]
    if 'old' in namen:
        g = mat('bart', 'eceae4', .9); L = [box('ba1', (.98, .16, .3), (0, -.47, .12), g, f.head, .07)]
        for k in range(7): L.append(cone('ba2', .15, .02, rnd.uniform(.5, .85), (-.4 + k * .133, -.5, -.18 - .12 * (3 - abs(k - 3))), g, f.head, 6, (pi, 0, 0)))
        L += [box('ba3', (.27, .09, .09), (sx * .15, -.54, .42), g, f.head, .03, (0, sx * .25, 0)) for sx in (-1, 1)]
        gm = mat('brille', '222233', .3); L += [torus('gl', .15, .025, (sx * .2, -.5, .58), gm, f.head, (pi / 2, 0, 0)) for sx in (-1, 1)]; L.append(box('steg', (.1, .03, .03), (0, -.52, .6), gm, f.head, 0))
        L.append(cone('stock', .05, .05, 1.5, (0, -.05, -.72), HOLZ_, f.hand[1], 8)); f.fx['old'] = L
    if 'mute' in namen:
        r = empty('stummw', (0, 0, H + .95), f.root); r.scale = (1.15,) * 3
        L = [box('st1', (1.35, .16, 1.0), (0, 0, 0), mat('stummb', '20242f', .4), r, .2), box('st2', (.2, .08, .3), (-.38, -.1, 0), WHITE, r, .02), cone('st3', .34, .13, .3, (-.2, -.1, 0), WHITE, r, 4, (0, -pi / 2, 0))]
        L[2].scale.y = .3; L += [box('st4', (.62, .08, .13), (.3, -.12, 0), mat('stummr', 'ff3b4a', .4, .7), r, .03, (0, q * pi / 4, 0)) for q in (-1, 1)]
        L.append(box('pflaster', (.62, .05, .2), (0, -.51, .3), mat('tape', 'c3c9d4', .5), f.head, .02)); f.fx['stumm'] = L
    if 'confetti' in namen:
        c = ['ff4d6d', 'ffd23e', '4aa8ff', '55e07a', 'b98cff', 'ff8a1f']; L = []
        for k in range(150):
            o = box('konf', (.15, .02, .1), (0, 0, 0), mat('konf' + str(k % 6), c[k % 6], .5, .15), None, 0); a = rnd.uniform(0, 2 * pi); r = rnd.uniform(.4, 3.4)
            o['v'] = (cos(a) * r, sin(a) * r * .8 - .3, rnd.uniform(2.5, 8)); o['r'] = (rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(0, 6)); o['z'] = rnd.uniform(.2, 2.4); L.append(o)
        f.fx['konfetti'] = L
    auto = {AUTO[a] for a in namen if a in AUTO}
    if 'schweiss' in auto: f.fx['schweiss'] = [ball('tropfen', .075, (0, 0, 0), mat('tropfen', '7fd4ff', .08, .3), f.head, (.8, .8, 1.5)) for _ in range(6)]
    if 'traenen' in auto: f.fx['traenen'] = [ball('traene', .06, (0, 0, 0), mat('tropfen', '7fd4ff', .08, .3), f.head, (.8, .8, 1.4)) for _ in range(8)]
    if 'ausruf' in auto:
        r = empty('ausrufw', (0, -.1, f.top + .5), f.head); g = mat('ausruf', 'ffd21e', .35, .6)
        f.fx['ausruf'] = [cone('aus1', .06, .15, .5, (0, 0, .2), g, r, 12), ball('aus2', .1, (0, 0, -.18), g, r)]
        for sx in (-1, 1): f.fx['ausruf'] += [cone('aus3', .04, .1, .34, (sx * .36, 0, .12), g, r, 10, (0, sx * .45, 0)), ball('aus4', .07, (sx * .27, 0, -.14), g, r)]
        f.ausruf = r
    if 'dampf' in auto: f.fx['dampf'] = [ball('dampf', .16, (0, 0, 0), durchsichtig('dampf', 'ffffff', .75, .9, .3), f.head, low=False) for _ in range(8)]
    if 'sterne' in auto:
        g = mat('gstern', 'ffd21e', .35, .7); f.fx['sterne'] = []
        for _ in range(5):
            s = empty('sternw', (0, 0, 0), f.head); f.fx['sterne'].append(s)
            for k in range(5): cone('stz', .06, .0, .2, (sin(k * 1.257) * .09, 0, cos(k * 1.257) * .09), g, s, 4, (0, k * 1.257, 0))
    f.stand = [o for L in f.fx.values() for o in L]; f.alt = False
    for o in f.stand: hide(o, True)
HOLZ_ = mat('stockh', '8a5a33', .6)

def _an(f, name, an=True):
    for o in f.fx.get(name, []): hide(o, not an)

def koerper(f, q, T):
    """Verformt die Figur (nach act, vor dem Rendern)"""
    f.head.scale = (f.hs * (1 + .35 * q['baby']),) * 3
    if q['fly']: f.root.location.z += q['fly'] * (1.0 + .1 * sin(T * 2.6 + f.seed)); f.root.rotation_euler.y += .1 * sin(T * 1.9 + f.seed) * min(1, q['fly'])
    if q['ball']:
        h = abs(sin(T * 5.2 + f.seed)); f.hip.location = (0, 0, -(TOR + .02) + .02 + .9 * h); f.hip.rotation_euler = (0, .22 * sin(T * 2.6 + f.seed), 0); f.head.rotation_euler = (0, 0, 0); f.head.location = (0, 0, TOR + .02); f.root.scale = (f.size * q['m'],) * 3
        s = 1 - .22 * max(0, 1 - h * 5); g = f.hs * 1.5; f.head.scale = (g * (2 - s) ** .5, g * (2 - s) ** .5, g * s)

def zeigen(f, q, now, T):
    if not hasattr(f, 'fx'): return
    akt = {a: u for g, a, u in now if g is f}; hid = q['hid'] or q['conf'] is not None
    for o in f.stand: hide(o, True)
    if q['conf'] is not None:
        hide(f.root, True); u = T - q['conf']; b = f.root.location + Vector((0, 0, 1.6 * f.size))
        for o in f.fx.get('konfetti', []):
            v, z0 = o['v'], o['z'] * f.size; fall = max(.0, b.z + z0 * .4 + v[2] * u * math.exp(-u * 1.6) - 1.7 * u * u * .55); w = 1 - math.exp(-u * 2.2)
            o.location = (b.x + v[0] * w, b.y + v[1] * w, max(.03, fall)); st = 1 if fall > .03 else 0; r = o['r']; o.rotation_euler = (r[0] * u * st, r[1] * u * st, r[2]); hide(o, False)
        return
    if q['old'] != f.alt and 'old' in f.fx:
        for o in f.haare: o.data.materials[0] = mat('bart', '') if q['old'] else f.haarm
        f.alt = q['old']
    if hid: return
    if q['burst'] is not None and T - q['burst'] < 1.6:           # Eis zerspringt
        u = T - q['burst']; g = f.size
        for o in f.fx.get('splitter', []):
            v = o['v']; w = (1 - math.exp(-u * 2)) / 2; z = o['z'] * g + v[2] * g * u - 5.5 * u * u; r_ = o['r']; st = min(u, .8); o.location = f.root.location + Vector((v[0] * w, v[1] * w, 0)) * g * 1.6; o.location.z = max(.06, z)
            o.rotation_euler = [x * st for x in r_]; o.scale = (g * 1.2 * min(1, (1.6 - u) * 3),) * 3; hide(o, False)
    if q['ghost']:
        hide(f.root, True)
        for o in f.fuesse: hide(o, False)
        return
    _an(f, 'old', bool(q['old']))
    if q['ball']:
        for o in f.koerper + f.fuesse + f.kopfhaut: hide(o, True)
        _an(f, 'bball')
    if q['baby']: _an(f, 'baby')
    if q['freeze'] is not None:
        _an(f, 'eis'); u = T - q['freeze']; p = 1 - math.exp(-u * 11) * cos(u * 13) if u < 2 else 1; w = f.fx['eis'][0].parent; w.scale = (1 + .12 * math.exp(-u * 7) * sin(u * 30) if u < 2 else 1, 1, max(.02, p))
    if q['mute'] is not None: _an(f, 'stumm'); w = f.fx['stumm'][0].parent; w.rotation_euler.z = .25 * sin(T * 2); w.scale = (1.15 * (1 + .5 * math.exp(-(T - q['mute']) * 7)),) * 3
    if (q['sleep'] is not None or 'snore' in akt) and 'zzz' in f.fx:
        hp = f.head.matrix_world @ Vector((.1, -.5, .9)); s = f.root.scale.x
        for i, z in enumerate(f.fx['zzz']):
            u = (T * .55 + i / 4) % 1; z.location = hp + Vector((.35 * sin(u * 7 + i) + u * .8, -.1, u * 2.1)) * s; k = s * (.45 + .9 * u) * min(1, (1 - u) * 6); z.scale = (k,) * 3; z.rotation_euler = (pi / 2, .25 * sin(u * 8), 0); hide(z, False)
        _an(f, 'blase'); f.fx['blase'][0].scale = (.35 + .75 * (.5 + .5 * sin(T * 2.4)),) * 3
    if q['freeze'] is not None: return
    if 'panic' in akt or 'scared' in akt:
        for i, o in enumerate(f.fx.get('schweiss', [])): u = (T * 1.9 + i / 6) % 1; sx = 1 if i % 2 else -1; o.location = (sx * (.5 + .75 * u), -.3, .85 + .65 * u - 1.0 * u * u + .1 * (i // 2)); hide(o, False)
    if 'cry' in akt or 'laugh' in akt:
        for i, o in enumerate(f.fx.get('traenen', [])): u = (T * 1.6 + i / 8) % 1; sx = 1 if i % 2 else -1; o.location = (sx * (.28 + .5 * u), -.52 - .1 * u, .55 + .5 * u - 1.7 * u * u); hide(o, False)
    if 'shock' in akt and akt['shock'] < 1.1 and 'ausruf' in f.fx: _an(f, 'ausruf'); u = akt['shock']; f.ausruf.scale = ((1 - math.exp(-u * 13) * cos(u * 24)) * (1 if u < .95 else max(.01, (1.1 - u) / .15)),) * 3
    if 'angry' in akt:
        for i, o in enumerate(f.fx.get('dampf', [])): u = (T * 1.5 + i / 8) % 1; sx = 1 if i % 2 else -1; o.location = (sx * (.55 + .8 * u), -.05, .5 + .45 * u); o.scale = ((.35 + 1.0 * u) * min(1, (1 - u) * 4),) * 3; hide(o, False)
    if 'slip' in akt and akt['slip'] > .45:
        for i, o in enumerate(f.fx.get('sterne', [])): a = T * 4 + i * 1.257; o.location = (cos(a) * .7, sin(a) * .7, f.top + .3 + .08 * sin(T * 7 + i)); hide(o, False)
