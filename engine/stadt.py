"""Detaillierte Stadt fuer place 'strasse'. Hauptstrasse laeuft von der Kamera weg (+Y), Querstrasse bei y=30..38,
dahinter eine Ladenzeile und Hochhaeuser. Die Figuren stehen bei y=0 auf dem Zebrastreifen."""
from lib import *
from orte import tree, car, bench, hydrant, bin_, flowerpot, mailbox, sign, sky_extras

WAND = ['e9b48a', 'f3dfb5', '9fc7c4', 'e98a7a', 'b9cde8', 'f2d46b', 'c9c3bb', 'a9d6a0', 'd98c5f', 'f4ece0']
DACH = ['9c3b32', '4a5568', '7a4a2a', '3f5f8a']
MARK = ['e8323c', '2f7df0', '37b36a', 'ff8a1f', '7a3fc4']
TUER = ['c0392b', '2f6bd0', '2d6e3e', '6b3f22']
SHOPS = ['PIZZA', 'CAFE', 'TOYS', 'BURGER', 'BOOKS', 'BAKERY', 'GAMES', 'DONUTS', 'SHOES', 'PETS', 'ICE CREAM', 'MUSIC']

def pole(): return mat('poleS', '3a4054', .4)
def zyl(name, r, h, loc, m, p=None, seg=12, rot=(0, 0, 0)): return cone(name, r, r, h, loc, m, p, seg, rot)
def prism(name, w, d, h, loc, m, p):
    """Satteldach, First laeuft entlang x."""
    bm = bmesh.new(); v = [bm.verts.new(q) for q in ((-w/2, 0, 0), (w/2, 0, 0), (w/2, d, 0), (-w/2, d, 0), (-w/2, d/2, h), (w/2, d/2, h))]
    for f in ((0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj(name, bm, loc, m, p)

# ---------------------------------------------------------------- Fassade (lokal: Front bei y=0 schaut nach -Y)
def fenster(p, x, z, w, h, rahmen, glas, kreuz=True, laeden=False):
    box('fr', (w + .24, .12, h + .24), (x, -.04, z), rahmen, p, .03); box('gl', (w, .1, h), (x, -.07, z), glas, p, 0)
    if kreuz: box('k1', (.07, .06, h), (x, -.13, z), rahmen, p, 0); box('k2', (w, .06, .07), (x, -.13, z + h * .15), rahmen, p, 0)
    box('si', (w + .45, .3, .1), (x, -.16, z - h / 2 - .14), rahmen, p, .02)
    if laeden:
        for sx in (-1, 1): box('la', (.4, .07, h + .1), (x + sx * (w / 2 + .36), -.05, z), mat('laden', '2f6b52', .6), p, .02)
def balkon(p, x, z, w, m, rail):
    box('bp', (w, 1.0, .14), (x, -.5, z), m, p, .03); box('br', (w, .06, .07), (x, -.97, z + 1.0), rail, p, 0)
    for k in range(7): box('bs', (.05, .05, .95), (x - w / 2 + .1 + k * (w - .2) / 6, -.97, z + .5), rail, p, 0)
    for sx in (-1, 1): box('bsd', (.06, 1.0, .07), (x + sx * (w / 2 - .03), -.5, z + 1.0), rail, p, 0)
def dachkram(p, w, d, H, R):
    for _ in range(R.randint(1, 3)):
        k = R.random(); x = R.uniform(-w / 3, w / 3); y = R.uniform(d * .3, d * .8)
        if k < .4: box('klimaD', (1.4, 1.0, .9), (x, y, H + .45), mat('klima', 'e6e6e6', .5), p, .06)
        elif k < .7:
            for a in (-1, 1):
                for b in (-1, 1): zyl('tb', .06, 1.4, (x + a * .55, y + b * .55, H + .7), pole(), p, 6)
            zyl('tank', .85, 1.6, (x, y, H + 2.2), mat('tank', '9c7a5a', .8), p, 16); cone('tankd', .9, .1, .6, (x, y, H + 3.3), mat('tank', ''), p, 16)
        else: zyl('ant', .03, 3, (x, y, H + 1.5), pole(), p, 6); box('antq', (1.2, .04, .04), (x, y, H + 2.6), pole(), p, 0); box('antq', (.8, .04, .04), (x, y, H + 2.2), pole(), p, 0)

def gebaeude(x, y, rz, w, kind, R, i, d=7.0, shop=None):
    r = empty('geb', (x, y, 0)); r.rotation_euler.z = rz
    wand = rauh(mat(f'wandS{i % 10}', WAND[i % 10], .85), 1.5, .07); deko = mat('deko', 'f4f0e8', .6); glas = verlauf('glasF', '2c4f73', 'bfe6ff')
    rahmen = mat('rahmen', 'ffffff', .5); dunkel = mat('dunkel', '3a3f4b', .6)
    warm = mat('glasW', 'ffc46b', .3, 2.5) if ABEND else None
    n = {'haus': 2, 'laden': R.choice([2, 3]), 'block': R.choice([4, 5, 6])}[kind]
    fl = 3.0; g = 4.0 if kind == 'laden' else fl                           # g = Hoehe Erdgeschoss
    H = g + (n - 1) * fl + .2
    box('w', (w, d, H), (0, d / 2, H / 2), wand, r, .04); box('sockel', (w + .1, .2, .55), (0, -.03, .27), dunkel, r, .03)
    for k in range(n - 1): box('ges', (w + .16, .26, .16), (0, -.06, g + k * fl), deko, r, .02)
    zyl('rohr', .07, H, (w / 2 - .18, -.1, H / 2), dunkel, r, 8)
    nx = max(1, int(w // 2.3)); xs = [-w / 2 + (j + .5) * w / nx for j in range(nx)]; ww = min(1.3, w / nx - 1.0)
    bal = R.randrange(nx) if kind == 'block' else -1
    for k in range(1, n):
        z = g + (k - 1) * fl + fl * .52
        for j, wx in enumerate(xs):
            fenster(r, wx, z, ww, 1.5, rahmen, warm if warm and R.random() < .35 else glas, kind != 'block', kind == 'haus')
            if j == bal: balkon(r, wx, g + (k - 1) * fl + .1, ww + 1.0, deko, dunkel)
            elif R.random() < .18: box('klima', (.7, .45, .5), (wx + ww / 2 + .55, -.25, z - .45), mat('klima', 'e6e6e6', .5), r, .04)
    if kind == 'laden':
        tx = w / 2 - .9
        box('sf', (w - 2.4, .2, 2.5), (-.7, -.05, 1.6), dunkel, r, .03); box('sg', (w - 2.6, .14, 2.3), (-.7, -.1, 1.6), glas, r, 0)
        box('td', (1.2, .2, 2.6), (tx, -.05, 1.3), dunkel, r, .03); box('tg', (.9, .14, 2.2), (tx, -.1, 1.25), glas, r, 0)
        aw = mat(f'markise{i % 5}', MARK[i % 5], .8)
        box('mk', (w - .4, 1.6, .08), (0, -.8, 3.0), aw, r, .02, (.35, 0, 0)); box('mkv', (w - .4, .06, .32), (0, -1.56, 2.6), aw, r, .01)
        box('sch', (w - 1.2, .16, .72), (0, -.1, 3.62), mat(f'schildL{i % 5}', MARK[(i + 2) % 5], .5), r, .05)
        text('st', shop or SHOPS[i % len(SHOPS)], .42, (0, -.2, 3.6), WHITE, r)
    else:
        dx = 0 if kind == 'haus' else -w / 2 + 1.3
        box('tr', (1.5, .2, 2.6), (dx, -.05, 1.3), rahmen, r, .03); box('tu', (1.1, .16, 2.3), (dx, -.1, 1.15), mat(f'tuer{i % 4}', TUER[i % 4], .5), r, .02)
        ball('knauf', .06, (dx + .4, -.2, 1.15), mat('gold', 'ffc928', .3), r)
        box('vd', (1.9, 1.0, .12), (dx, -.5, 2.75), deko, r, .03); box('stufe', (1.8, .6, .18), (dx, -.3, .09), deko, r, .03)
        for wx in xs:
            if abs(wx - dx) > 1.6: fenster(r, wx, 1.7, ww, 1.5, rahmen, glas, kind != 'block', kind == 'haus')
    if kind == 'haus':
        prism('dach', w + .5, d + 1.0, 2.6, (0, -.5, H), mat(f'dach{i % 4}', DACH[i % 4], .8), r)
        box('kamin', (.6, .6, 1.8), (w / 4, d * .6, H + 1.6), mat('ziegel', 'a5523f', .8), r, .03)
    else:
        box('attika', (w + .3, .45, .35), (0, -.08, H + .1), deko, r, .02); dachkram(r, w, d, H, R)
    return r

# ---------------------------------------------------------------- Strassenmoebel
def laterne(x, y, s):
    p = pole(); zyl('lp', .09, 5.5, (x, y, 2.75), p); zyl('lf', .18, .5, (x, y, .25), p)
    box('la', (1.4, .1, .1), (x + s * .65, y, 5.45), p, None, .02); box('lk', (.7, .35, .18), (x + s * 1.3, y, 5.35), p, None, .05)
    box('lg', (.6, .28, .06), (x + s * 1.3, y, 5.24), mat('lampglas', 'fff3c0', .3, 2), None, .02)
def ampel(x, y, s, strasse):
    p = pole(); zyl('ap', .1, 5.2, (x, y, 2.6), p); box('aa', (3.2, .12, .12), (x + s * 1.6, y, 5.0), p, None, .02)
    zyl('aah', .04, .5, (x + s * 2.9, y, 4.9), p, None, 6)
    for ax, z in ((x + s * 2.9, 4.2), (x, 2.9)):
        box('ak', (.45, .4, 1.35), (ax, y - .3, z), mat('ampelk', '2b2f38', .5), None, .06)
        for k, c in enumerate(('ff3b30', 'ffcc00', '34c759')):
            cone('al', .14, .14, .06, (ax, y - .52, z + .4 - k * .4), mat('ampel' + c, c, .3, 2.5 if k == 2 else .2), None, 12, (pi / 2, 0, 0))
    box('ss', (1.8, .06, .4), (x, y - .05, 5.65), mat('strschild', '2f7d4a', .5), None, .02); text('sst', strasse, .25, (x, y - .1, 5.65), WHITE)
def haltestelle(x, y, s):
    p = pole(); gl = mat('glasH', 'cfeeff', .05)
    for dy in (-1.8, 1.8):
        for dx in (-.6, .6): zyl('hp', .05, 2.6, (x + dx, y + dy, 1.3), p, None, 8)
    box('hd', (1.7, 4.0, .15), (x, y, 2.65), p, None, .03)
    box('hr', (.05, 3.6, 2.0), (x + s * .62, y, 1.35), gl, None, 0); box('hs', (1.2, .05, 2.0), (x, y + 1.82, 1.35), gl, None, 0)
    box('hb', (.5, 2.4, .1), (x + s * .3, y, .55), mat('bank', 'a0623a', .7), None, .02)
    for dy in (-1, 1): box('hbb', (.08, .08, .55), (x + s * .3, y + dy, .27), p, None, 0)
    box('hw', (.08, 1.2, 1.7), (x + s * .62, y - 2.6, 1.3), mat('werbung', 'ffd23e', .4, .4), None, .03)
    zyl('bsp', .05, 2.8, (x - s * .7, y - 2.4, 1.4), p, None, 8); box('bss', (.7, .06, .7), (x - s * .7, y - 2.45, 2.7), mat('busS', '2f7df0', .4), None, .05)
    text('bst', 'BUS', .25, (x - s * .7, y - 2.5, 2.7), WHITE)
def poller(x, y): zyl('po', .11, .9, (x, y, .45), pole(), None, 10); ball('pok', .11, (x, y, .9), pole())
def parkuhr(x, y): zyl('pu', .04, 1.1, (x, y, .55), pole(), None, 8); box('puk', (.22, .16, .32), (x, y, 1.25), mat('silber', 'c9ced8', .3), None, .05)
def radstaender(x, y):
    for k in range(3): torus('rad', .38, .03, (x, y + k * .7, .1), pole(), None, (pi / 2, 0, pi / 2))
def zeitung(x, y, c):
    box('zb', (.5, .45, 1.0), (x, y, .65), mat('zeit' + c, c, .5), None, .05); box('zf', (.36, .47, .3), (x, y, .85), mat('glasF', ''), None, .02)
def kuebel(x, y, R):
    box('kb', (1.2, .6, .5), (x, y, .4), mat('beton', 'b9b4aa', .8), None, .05)
    for k in range(3): ball('kbu', R.uniform(.28, .36), (x - .4 + k * .4, y, .75), mat('busch', '3aa047', .9), low=True)
def baum(x, y, R):
    box('gitter', (1.3, 1.3, .03), (x, y, .17), pole(), bevel=0); tree(x, y, R.uniform(.85, 1.05))
def wimpel(y, z, w, dip, R):
    arc('kabel', w, dip, .02, (0, y, z), None)
    for k in range(int(2 * w / .9)):
        t = -1 + (k + .5) * .9 / w; cz = z + dip * (t * t - 1)
        cone('wi', .28, .0, .5, (t * w, y, cz - .3), mat(f'wi{k % 5}', MARK[k % 5], .7), None, 3, (pi, 0, 0)).scale.y = .15

# ---------------------------------------------------------------- Stadt
ABEND = False
def build(time, R):
    global ABEND; ABEND = time != 'tag'
    asph = rauh(mat('asph', '4a4e58', .9), 2, .12); curb = rauh(mat('curb', 'b9b4aa', .7), 4); walk = rauh(mat('walk', 'cfcac0', .85), 1.2, .08); weiss = mat('mark', 'f4f4f4', .6)
    box('boden', (400, 400, .1), (0, 60, -.16), mat('bodenS', '8f8a80', .9), bevel=0)
    box('road', (8, 70, .1), (0, 3, -.05), asph, bevel=0); box('quer', (200, 8, .1), (0, 34, -.05), asph, bevel=0)
    for s in (-1, 1):                                                       # Gehwege mit Platten + Bordstein
        box('bord', (.3, 58, .2), (s * 4.0, -1, .1), curb, bevel=.04)
        for y in range(-30, 28, 2):
            for cx in (4.9, 6.4): box('pl', (1.46, 1.96, .15), (s * cx + (0 if s > 0 else 0), y + 1, .075), walk, bevel=.03)
        box('bordq', (36, .3, .2), (s * 22, 30, .1), curb, bevel=.04); box('wq', (36, 3, .15), (s * 22, 28.5, .075), walk, bevel=.03)
    box('bordh', (200, .3, .2), (0, 38, .1), curb, bevel=.04)
    for x in range(-60, 60, 3): box('plh', (2.96, 2.96, .15), (x + 1.5, 39.6, .075), walk, bevel=.03)
    for y in range(-28, 27, 4): box('dash', (.18, 2, .02), (0, y, .012), weiss, bevel=0)  # Markierungen
    for x in (-3.3, -2.3, -1.3, -.3, .7, 1.7, 2.7): box('zebra', (.55, 3.2, .02), (x + .3, 0, .013), weiss, bevel=0)
    box('stop', (3.8, .4, .02), (2, 28.6, .013), weiss, bevel=0)
    for x in range(-40, 40, 4):
        if abs(x) > 6: box('dashq', (2, .18, .02), (x, 34, .012), weiss, bevel=0)
    t = text('slow', 'SLOW', 1.3, (2, 14, .015), weiss, rot=(0, 0, 0)); t.scale.y = 1.8
    for x, y in ((1.6, 9), (-1.8, 21), (1.2, -9), (-1.5, 34)): zyl('gully', .45, .04, (x, y, .01), pole(), None, 16)
    for s in (-1, 1):
        for y in range(-22, 27, 12): box('rost', (.35, .8, .03), (s * 3.7, y, .01), mat('rost', '23262d', .5), bevel=0)

    k = 0                                                                     # Haeuser links/rechts
    for s in (-1, 1):
        y = -30.0
        while y < 25:
            w = R.choice([6, 7, 8, 9]); kind = R.choices(['haus', 'laden', 'block'], [3, 4, 3])[0]
            if y + w > 27: w = 27 - y
            if w >= 5: gebaeude(s * 7.15, y + w / 2, -s * pi / 2, w, kind, R, k); k += 1
            y += w + R.choice([0, 0, .6])
    x = -46.0                                                                 # Ladenzeile hinter der Kreuzung
    while x < 44:
        w = R.choice([7, 8, 9, 10]); kind = 'block' if abs(x + w / 2) < 5 else R.choices(['laden', 'block', 'haus'], [5, 4, 1])[0]
        gebaeude(x + w / 2, 41.15, 0, w, kind, R, k, 8); k += 1; x += w
    for i in range(22):                                                       # Hochhaeuser im Hintergrund
        tx, ty = R.uniform(-80, 80), R.uniform(62, 130); tw, th = R.uniform(8, 15), R.uniform(18, 22 + ty * .3)
        tm = mat(f'turm{i % 5}', ['c3cad6', 'a7b8cc', 'd8cfc0', '9fb5b0', 'e0d6e8'][i % 5], .5)
        box('turm', (tw, tw, th), (tx, ty, th / 2), tm, bevel=.1)
        b = box('band', (tw + .5, tw + .5, .45), (tx, ty, 2.2), verlauf('turmg', '3d5f86', 'a9cdf0', .15, .3 if ABEND else 0), bevel=0)
        a = b.modifiers.new('a', 'ARRAY'); a.use_relative_offset = False; a.use_constant_offset = True
        a.constant_offset_displace = (0, 0, 3.0); a.count = max(1, int((th - 3) / 3))
        if R.random() < .5: zyl('tant', .1, 6, (tx, ty, th + 3), pole(), None, 6)

    for s in (-1, 1):                                                         # Gehweg-Ausstattung
        for y in range(-26, 26, 12):
            if not -4 < y < 9: laterne(s * 4.55, y, -s)
            if not -4 < y + 6 < 9: baum(s * 4.9, y + 6, R)
        for y in range(-27, 26, 3):
            if -5 < y < 10 or R.random() < .45: continue
            c = R.randrange(9); xi, xa = s * 4.55, s * 6.5
            if c == 0: hydrant(xi, y)
            elif c == 1: parkuhr(xi, y)
            elif c == 2: poller(xi, y); poller(xi, y + .9)
            elif c == 3: bin_(xa, y, R.choice(['3d8a4a', '2f6bd0', '9a9a9a']))
            elif c == 4: bench(xa, y, s * pi / 2)
            elif c == 5: kuebel(xa, y, R)
            elif c == 6: zeitung(xa, y, R.choice(['e8323c', '2f7df0', 'ffd23e']))
            elif c == 7: radstaender(xa, y)
            else: flowerpot(xa, y, y)
    haltestelle(5.5, 15, 1)
    for j, y in enumerate((-24, -17, 12, 19, 24)):                            # geparkte Autos
        for sd in (-1, 1):
            if R.random() < .75 and not (sd > 0 and 11 < y < 20): car(sd * 2.9, y + R.uniform(-.5, .5), pi if sd > 0 else 0, j * 2 + (sd > 0) + R.randint(0, 5))
    car(-8, 33, pi / 2, 3); car(13, 35.5, -pi / 2, 1)                         # Verkehr auf der Querstrasse
    ampel(4.6, 28.6, -1, 'MAIN ST'); ampel(-4.6, 28.6, 1, 'OAK AVE')
    for x in (-5.5, 5.5): poller(x, 27.6); poller(x - .8 * (1 if x > 0 else -1), 27.6)
    wimpel(10, 7.2, 7.2, 1.0, R); wimpel(21, 7.6, 7.2, .9, R)
    lamp_l = laterne(-4.55, 8, 1); sign(4.6, 8.3, 'STOP', 'e8323c'); hydrant(4.6, 1.8); flowerpot(-4.9, 1.6, 1); mailbox(-6.3, 4.5)
    sky_extras(time, R)
