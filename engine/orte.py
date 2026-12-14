"""Orte. Buehne um (0,0), Kamera kommt von -Y, Hintergrund liegt bei +Y."""
from lib import *

HOUSE = ['ff8a65', '64b5f6', 'ffd54f', 'ba8cf0', 'f48fb1', '4dd0b5']; ROOF = ['b5443c', '35508f', '8a4b2a', '5a3a8a']
def house(x, y, side, i, R):
    r = empty('house', (x, y, 0)); r.rotation_euler.z = side * pi / 2
    w, d, h = R.uniform(5, 6), 5, R.choice([4.2, 5.2, 7])
    wall = mat(f'wall{i%6}', HOUSE[i % 6], .8); roof = mat(f'roof{i%4}', ROOF[i % 4], .8)
    box('w', (w, d, h), (0, 0, h / 2), wall, r, .06); cone('r', 4.6, .5, 2.2, (0, 0, h + 1.1), roof, r, 4, (0, 0, pi / 4)).scale = (w / 5.6, 1, 1)
    f = -d / 2; box('door', (1.1, .16, 2), (0, f, 1), roof, r, .04); box('step', (1.6, .7, .2), (0, f - .3, .1), WHITE, r, .04)
    glass = mat('glass', '9fe3ff', .12)
    for z in ([1.7, 4.6] if h > 5 else [1.7]):
        for wx in (-1.75, 1.75): box('fr', (1.3, .14, 1.3), (wx, f, z), WHITE, r, .03); box('gl', (1.05, .18, 1.05), (wx, f, z), glass, r, .02)
def tree(x, y, s=1, kind=0):
    r = empty('tree', (x, y, 0)); r.scale = (s,) * 3
    cone('t', .22, .16, 1.8, (0, 0, .9), mat('trunk', '8b5a35', .9), r, 8)
    for (a, b, c, q) in [(0, 0, 2.5, 1.05), (.55, .2, 2.1, .7), (-.5, -.1, 2.2, .75), (.05, .1, 3.3, .7)]:
        ball('l', q, (a, b, c), mat('leaf' + str(q > .8), '3fae49' if q > .8 else '56c95a', .9), r, low=True)
def palm(x, y, s=1):
    r = empty('palm', (x, y, 0)); r.scale = (s,) * 3
    for i in range(7): cone('st', .28 - i * .02, .26 - i * .02, .75, (i * .08, 0, .37 + i * .7), mat('palmst', 'a87a4a', .9), r, 8, (0, .06, 0))
    for i in range(7): a = i * 2 * pi / 7; box('bl', (2.6, .55, .06), (.56 + cos(a) * 1.2, sin(a) * 1.2, 5.0 - .25), mat('palmbl', '3faa4a', .8), r, .02, (0, .35, a)).scale.x = 1
def lamp(x, y): cone('p', .07, .05, 4, (x, y, 2), mat('pole', '3a4054', .4), None, 8); ball('b', .22, (x, y, 4.1), mat('bulb', 'fff3c0', .3, .5))
def clouds(R, n=12, y=(85, 150), night=False):
    cm = mat('cloudn', '8090b8', 1, .05) if night else mat('cloud', 'ffffff', 1, .12)
    for i in range(n):
        c = empty('cloud', (R.uniform(-75, 75), R.uniform(*y), R.uniform(42, 85)))
        for j in range(4): ball('c', R.uniform(3, 5), (j * 4 - 6, 0, R.uniform(-1, 1.5)), cm, c, (1.3, .8, .8))
def mountains(y=160):
    for i, (x, h, r) in enumerate([(-52, 50, 34), (-24, 34, 26), (50, 56, 36), (24, 38, 26), (0, 46, 30)]): cone('berg', r, 1, h, (x, y + i * 3, h / 2), mat('berg', '6f9fb8', 1), None, 7)
def sky_extras(time, R):
    if time == 'nacht':
        ball('mond', 6, (-30, 140, 60), mat('mond', 'fff4c4', .5, 3))
        for i in range(60): ball('st', R.uniform(.2, .45), (R.uniform(-120, 120), 170, R.uniform(15, 110)), mat('stern', 'ffffff', .5, 4), low=True)
    else: clouds(R, 12, night=False)
def grass(c='5fc24a'): box('gras', (300, 300, .1), (0, 40, -.17), mat('gras' + c, c, .9), bevel=0)
def room(wall, floor_m, w=12, back=4.0, h=5.2, ceil=True):
    box('floor', (w + 2, 40, .1), (0, -14, -.05), floor_m, bevel=0); box('back', (w, .2, h), (0, back, h / 2), wall, bevel=0)
    for sx in (-1, 1): box('side', (.2, 40, h), (sx * w / 2, back - 20, h / 2), wall, bevel=0)
    if ceil: box('ceil', (w, 40, .15), (0, back - 20, h), mat('decke', 'f3efe6', .9), bevel=0)
    box('lei', (w, .1, .25), (0, back - .12, .12), WHITE, bevel=0)
def indoor_lights(so, bg2, warm=(1, .93, .82), amb=.55, h=5.0):
    so.data.energy = 0; bg2.inputs[1].default_value = amb
    light((0, -1.5, h - .3), 380, 5, warm, (0, -1, 0)); light((2.5, -8, 3.5), 320, 4, warm, (0, 1, 1.4)); light((-3, -4, 3), 120, 3, (.9, .95, 1), (0, 1, 1))

def build(place, time, R, so, bg2):
    """Gibt Infos zurueck: indoor, back (y fuer Riesen), crowd-Zone"""
    info = dict(indoor=False, back=6, crowd=((-4.5, 4.5), (2.6, 5.5)), width=9)
    if place == 'strasse':
        grass(); box('road', (7, 160, .1), (0, 30, -.05), mat('road', '565b6b', .85), bevel=0)
        for sx in (-1, 1): box('walk', (2.4, 160, .22), (sx * 4.7, 30, 0), mat('walk', 'c9c5bd', .85), bevel=.04)
        for i in range(-16, 34): box('dash', (.2, 1.4, .02), (0, i * 2.8, .012), mat('dash', 'ffd84a', .7), bevel=0)
        k = 0
        for y in range(-34, 70, 7):
            for s in (-1, 1):
                house(s * 9.3, y + R.uniform(-.4, .4), s, k, R); k += 1
                if k % 2: tree(s * 5.4, y + 3.5, R.uniform(.8, 1.05))
                else: lamp(s * 4.1, y + 3.5)
        mountains(); sky_extras(time, R); info['width'] = 6.5
    elif place == 'park':
        grass('62c752'); box('weg', (3.2, 160, .05), (0, 30, -.1), mat('weg', 'd9c49a', .9), bevel=0)
        box('see', (12, 9, .1), (-11, 9, -.08), mat('teich', '39a9f5', .1, .15), bevel=.5)
        for i in range(26):
            x = R.choice((-1, 1)) * R.uniform(5, 22); y = R.uniform(-30, 40)
            if not (-16 < x < -5 and 4 < y < 14): tree(x, y, R.uniform(.9, 1.4))
        bk = mat('bank', 'a0623a', .7)
        for dx in (-3.5, 3.5):
            box('bs', (2.4, .7, .12), (dx, 6, .7), bk); box('bl', (2.4, .12, .7), (dx, 6.35, 1.1), bk); [box('bb', (.1, .6, .7), (dx + q, 6, .35), mat('pole', '3a4054')) for q in (-1, 1)]
        for i in range(40): ball('blume', .14, (R.uniform(-9, 9), R.uniform(3, 14), .1), mat(f'bl{i%4}', ['ff6b8a', 'ffd23e', 'ffffff', 'b07cff'][i % 4], .6), low=True)
        mountains(); sky_extras(time, R)
    elif place == 'court':
        grass(); box('court', (18, 30, .1), (0, 4, -.05), mat('court', 'e07b3c', .7), bevel=0)
        for x in (-3.2, 3.2): box('line', (.12, 8, .02), (x, 5, .01), WHITE, bevel=0)
        box('line', (6.5, .12, .02), (0, 1, .01), WHITE, bevel=0); mountains(90)
        for i in range(12): tree(-18 + i * 3.3, 16 + (i % 2) * 2, 1.4)
        box('post', (.25, .25, 5), (1.3, 8, 2.5), mat('pole', '3a4054'), bevel=.03); box('board', (2.6, .12, 1.7), (1.3, 7.8, 5.2), WHITE, bevel=.04)
        box('sq', (1, .14, .7), (1.3, 7.78, 4.95), mat('red', 'e8323c'), bevel=.02); torus('rim', .5, .045, (1.3, 7.15, 4.5), mat('rim', 'ff5a1f'))
        for i in range(10): a = i * pi / 5; cone('net', .015, .015, .75, (1.3 + cos(a) * .42, 7.15 + sin(a) * .42, 4.13), WHITE, None, 5, (sin(a) * .2, -cos(a) * .2, 0))
        sky_extras(time, R)
    elif place == 'strand':
        box('sand', (300, 60, .1), (0, -10, -.1), mat('sand', 'f3d9a4', .95), bevel=0); box('meer', (300, 200, .1), (0, 120, -.25), mat('meer', '2fa6e8', .08, .1), bevel=0)
        box('nass', (300, 4, .1), (0, 20.5, -.14), mat('nass', 'd6b97f', .6), bevel=0)
        for x, y in ((-7, 6), (7.5, 9), (-12, 14), (12, 3)): palm(x, y, R.uniform(1, 1.3))
        sch = empty('schirm', (4, 5, 0)); cone('sst', .05, .05, 2.8, (0, 0, 1.4), WHITE, sch, 8)
        for i in range(8): a = i * pi / 4; cone('ss', 1.6, .02, .6, (0, 0, 2.9), mat(f'sc{i%2}', 'ff4d6d' if i % 2 else 'ffffff', .6), sch, 8)
        box('tuch', (1.4, 2.4, .03), (-3.5, 4, .0), mat('tuch', '4aa8ff', .8), None, .01)
        if time != 'nacht': ball('sonne', 9, (40, 170, 40), mat('sonne', 'fff1a8', .5, 3))
        sky_extras(time, R); info['crowd'] = ((-6, 6), (3, 8))
    elif place == 'klasse':
        H = 5.2; room(mat('wallK', 'ffe3a8', .9), mat('wood', 'c98f5a', .6), 14, 5, H)
        box('board', (6.6, .1, 2.3), (0, 4.86, 2.4), mat('boardg', '2f6b52', .8), bevel=.02); box('fr', (6.9, .16, .14), (0, 4.84, 3.6), mat('wood3', '8a5a33'))
        text('tx', '2 + 2 = 4', .55, (-1.5, 4.79, 3.0), WHITE); text('tx', 'ABC', .5, (1.9, 4.79, 1.9), mat('kreide', 'ffd76a'))
        for x in (-4.6, 4.6):
            for y in (1.0, 3.2):
                box('desk', (1.6, .9, .1), (x, y, .95), mat('wood', '')); [box('bein', (.08, .08, .92), (x + a * .7, y + b * .35, .46), mat('pole', '3a4054'), bevel=0) for a in (-1, 1) for b in (-1, 1)]
        for sx in (-1, 1):
            for y in (-3, 1): box('fen', (.1, 2.2, 1.8), (sx * 6.88, y, 2.8), mat('glas', '9fe3ff', .1, .6), None, .02)
        box('uhr', (.7, .08, .7), (4.6, 4.88, 4.1), WHITE, None, .3)
        indoor_lights(so, bg2, (1, .95, .85), .6); info.update(indoor=True, back=3.5, crowd=((-5.2, 5.2), (.5, 3.5)), width=8)
    elif place == 'flur':
        room(mat('wandF', 'fff0cf', .9), mat('fl1', 'cfd8e3', .35), 9, 22, 6)
        f2 = mat('fl2', 'a9c9e8', .35)
        for i in range(-4, 5):
            for j in range(-20, 22):
                if (i + j) % 2: box('fl', (1, 1, .02), (i, j, .005), f2, bevel=0)
        for sx in (-1, 1):
            for j in range(-14, 26):
                c = [mat('sp1', '2f7df0'), mat('sp2', 'ff6b5a'), mat('sp3', 'ffc928')][j // 3 % 3]
                box('sp', (.5, .8, 2.5), (sx * 4.2, j * .84, 1.3), c, None, .04); box('gr', (.06, .06, .25), (sx * 3.92, j * .84 + .25, 1.3), BLACK, None, .01)
        box('tuer', (2.4, .1, 3.4), (0, 21.85, 1.7), mat('glasT', '9fe3ff', .1, .5))
        for j in range(-3, 5): box('lam', (1.4, .6, .08), (0, j * 5, 5.85), mat('lampe', 'fffbe8', .5, 3), bevel=.02)
        indoor_lights(so, bg2, (1, .96, .88), .5, 6); light((0, 8, 5.6), 300, 3, (1, .96, .88), (0, 8, 0))
        info.update(indoor=True, back=8, crowd=((-3, 3), (3, 9)), width=6)
    elif place == 'zimmer':
        room(mat('wandZ', '6fa8a0', .9), mat('woodZ', 'b87d4b', .5), 12, 4, 5)
        box('tep', (5.4, 4, .06), (0, .6, .03), mat('tep', 'd8506a', .95), None, .02)
        box('fe', (2.3, .1, 2.3), (3.2, 3.86, 3.0), WHITE); box('na', (2, .12, 2), (3.2, 3.84, 3.0), mat('nacht', '16255c', .4, .5) if time != 'tag' else mat('tagf', '9fe3ff', .3, .8), None, 0)
        sofa = mat('sofa', '4a67c9', .85); box('s1', (4.4, 1.5, .8), (-1.2, 2.8, .45), sofa, None, .15); box('s2', (4.4, .5, 1.7), (-1.2, 3.5, .95), sofa, None, .18)
        [box('s3', (.5, 1.6, 1.2), (-1.2 + s * 2.3, 2.8, .6), sofa, None, .15) for s in (-1, 1)]; box('ki', (.8, .3, .8), (-2.7, 2.9, 1.2), mat('gold', 'ffc928'), None, .12, (-.3, .2, 0))
        cone('lf', .04, .04, 3.2, (-4.6, 3, 1.6), BLACK); cone('ls', .6, .35, .7, (-4.6, 3, 3.4), mat('schirm', 'ffd98a', .8, 2.5), None, 24)
        box('bi', (1.3, .08, 1), (-1.2, 3.85, 3.4), mat('wood3', '8a5a33')); box('bi2', (1.1, .1, .8), (-1.2, 3.83, 3.4), mat('himmel', '9fe3ff', .8), None, 0)
        indoor_lights(so, bg2, (1, .86, .7), .4); light((-4.4, 2.3, 3.2), 130, .5, (1, .72, .42), kind='POINT')
        info.update(indoor=True, back=2, crowd=((-4, 4), (1.5, 2.5)), width=8)
    elif place == 'kueche':
        room(mat('wandK2', 'fff3d6', .9), mat('fliese', 'e8e2d6', .4), 12, 4, 5)
        for x in range(-5, 6): box('ft', (.04, 40, .01), (x, -14, .002), mat('fuge', 'b9b2a4'), bevel=0)
        box('theke', (8, 1.2, 1.9), (-1, 3.3, .95), mat('schrank', '5aa0d8', .6), None, .04); box('platte', (8.2, 1.3, .1), (-1, 3.3, 1.95), mat('platte', 'f2f2f2', .3), None, .02)
        box('oben', (8, .7, 1.3), (-1, 3.6, 3.9), mat('schrank', ''), None, .04); box('kueh', (1.6, 1.3, 3.6), (4.2, 3.2, 1.8), mat('kuehl', 'e9edf2', .3), None, .08)
        box('herd', (1.2, .05, .9), (-1, 2.67, 1.2), BLACK, None, .02); cone('topf', .35, .35, .45, (-2.5, 3.2, 2.25), mat('topf', 'd0283a', .3), None, 20)
        box('tisch', (2.6, 1.6, .12), (0, -1.6, 1.0), mat('wood', 'c98f5a', .6), None, .03); [box('tb', (.1, .1, 1), (q, -1.6 + r, .5), mat('wood', '')) for q in (-1.1, 1.1) for r in (-.6, .6)]
        indoor_lights(so, bg2, (1, .95, .85), .55); info.update(indoor=True, back=2, crowd=((-4, 4), (1, 2)), width=8)
    elif place == 'laden':
        room(mat('wandL', 'f4f4f4', .9), mat('boden', 'dfe6ee', .4), 14, 8, 5.5)
        cols = ['ff6b5a', 'ffc928', '37b36a', '2f7df0', 'f15fa6', 'ff8a1f']
        for x in (-5.2, 5.2, -1.8, 1.8):
            for y0 in ((2, 7) if abs(x) < 3 else (-6, 7)):
                pass
        for x, y0, y1 in ((-5.6, -8, 7), (5.6, -8, 7), (-2, 4, 7), (2, 4, 7)):
            L = y1 - y0; box('reg', (1, L, 2.6), (x, (y0 + y1) / 2, 1.3), mat('regal', 'c9ced8', .5), None, .03)
            for z in (.7, 1.5, 2.3):
                for j in range(int(L / .5)): box('pk', (1.05, .4, .5), (x, y0 + .25 + j * .5, z), mat('pk' + cols[(j + int(z * 3)) % 6], cols[(j + int(z * 3)) % 6], .6), None, .03)
        text('sch', 'SUPER MARKET', .6, (0, 7.85, 4.3), mat('rot', 'e8323c'))
        indoor_lights(so, bg2, (1, .98, .95), .6); info.update(indoor=True, back=3, crowd=((-4, 4), (2, 5)), width=8)
    else: raise ValueError('Unbekannter Ort ' + place)
    return info
