"""Mehr Einrichtung fuer zimmer, kueche, laden, park, court, strand (laeuft nach dem Grundort in orte.build).
Bleibt weg von den Plaetzen der Story-Dinge (dinge.PLAETZE, |x| < 4 und y < 5.5)."""
from lib import *
from schule import b, HOLZ, METALL, PAPIER, buecher, stuhl
import dinge

def ding(n, x, y, rz=0, s=1.0):
    r = empty(n, (x, y, 0)); r.rotation_euler.z = rz; r.scale = (s,) * 3; dinge.DINGE[n][0](r); return r
def zyl(n, r, h, loc, m, seg=16, rot=(0, 0, 0)): return cone(n, r, r, h, loc, m, None, seg, rot)
def vorhang(x, y, z, w, i):
    for sx in (-1, 1): box('vh', (.35, .08, 2.6), (x + sx * (w / 2 + .1), y, z), b(i), None, .1)

def zimmer(time):
    box('tisch', (1.7, .8, .07), (4.6, 3.35, .8), HOLZ, None, .02); [box('tb', (.06, .06, .8), (4.6 + a * .75, 3.35 + c * .32, .4), METALL, None, 0) for a in (-1, 1) for c in (-1, 1)]
    box('mon', (.9, .06, .55), (4.6, 3.55, 1.25), BLACK, None, .03); box('bild', (.82, .02, .47), (4.6, 3.51, 1.25), mat('screen', '4fd3ff', .3, 1.5), None, 0)
    box('mfuss', (.08, .08, .2), (4.6, 3.6, .93), BLACK, None, 0); box('tast', (.6, .2, .03), (4.6, 3.15, .85), mat('tast', 'eeeeee', .5), None, .01)
    stuhl(4.5, 2.5, 3)
    box('tv', (.08, 1.9, 1.1), (5.88, .6, 2.3), BLACK, None, .03); box('tvb', (.02, 1.8, 1.0), (5.84, .6, 2.3), mat('tvbild', 'ffb84d', .3, 1.2), None, 0)
    box('kons', (.4, .5, .12), (5.7, .6, .9), mat('kons', 'f2f2f2', .4), None, .03); box('board', (.45, 1.9, .06), (5.7, .6, .82), HOLZ, None, .01)
    box('regal', (.4, 1.6, 2.4), (-5.75, .2, 1.2), HOLZ, None, .02)
    for e in range(3):
        for k in range(6): box('rb', (.3, .12, .38), (-5.7, -.4 + k * .2, .45 + e * .75), b(k + e * 2), None, .01)
    for k, (y, z) in enumerate(((-1.6, 2.6), (-2.8, 2.9))): box('pos', (.03, .9, 1.2), (-5.88, y, z), b(k + 4), None, 0); text('pt', ['GAME', 'COOL'][k], .22, (-5.85, y, z), WHITE, rot=(pi / 2, 0, -pi / 2))
    vorhang(3.2, 3.78, 3.0, 2.3, 5)
    for k in range(3): box('kis', (.6, .25, .6), (-2.2 + k * 1.1, 3.1, 1.1), b(k + 1), None, .12, (-.25, 0, (k - 1) * .15))
    box('decke', (1.3, 1.0, .05), (.3, 2.7, .88), mat('wolle', 'ffe08a', .95), None, .02, (0, 0, .2))
    ding('ball', -4.2, .9, 0, .9); box('pad', (.35, .2, .06), (-.5, 2.4, .92), BLACK, None, .03)
    cone('topf', .25, .2, .45, (-5.3, -2.0, .22), mat('topf', 'c8643a', .7), None, 10)
    for k in range(5): ball('bl', .28, (-5.3 + .15 * sin(k * 1.3), -2.0 + .15 * cos(k * 1.3), .75 + k * .12), mat('blatt', '3fae4a', .7), low=True)
    zyl('dlampe', .5, .12, (0, 0, 4.9), mat('lampe', 'fffbe8', .5, 3))

def kueche():
    for x in (-4.6, -3.0, -1.4, 1.8):                          # Griffe an Unter- und Oberschraenken
        box('gr', (.4, .05, .05), (x, 2.67, 1.6), METALL, None, .01); box('go', (.05, .05, .35), (x, 3.23, 3.5), METALL, None, .01)
    for i in range(16): box('kach', (.46, .03, .46), (-4.75 + (i % 16) * .5, 3.88, 2.35), b(i % 2 * 4) if i % 3 == 0 else WHITE, None, .01)
    for i in range(16): box('kach', (.46, .03, .46), (-4.75 + i * .5, 3.88, 2.85), WHITE if i % 3 else b(4), None, .01)
    box('spuele', (1.2, .8, .05), (1.4, 3.3, 2.0), mat('stahl', 'b9c2cc', .2), None, .02); box('hahn', (.06, .06, .5), (1.4, 3.75, 2.25), METALL, None, 0)
    box('hahn2', (.06, .35, .06), (1.4, 3.58, 2.48), METALL, None, 0)
    box('toast', (.5, .3, .35), (-4.3, 3.3, 2.18), mat('toast', 'e8302a', .3), None, .06)
    zyl('schale', .4, .15, (-.2, 3.3, 2.08), mat('schale', 'f2f2f2', .3), 20)
    for k, c in enumerate(('e8302a', 'ffa21e', 'ffe14a', '4fd36b')): ball('obst', .13, (-.35 + (k % 2) * .25, 3.2 + (k // 2) * .2, 2.25), mat('obst' + c, c, .4))
    box('brett', (.7, .4, .04), (.4, 3.1, 2.02), HOLZ, None, .01); box('brot', (.4, .22, .18), (.4, 3.1, 2.13), mat('brot', 'c98a3f', .8), None, .08)
    for k in range(4): zyl('tell', .22, .03, (2.5, 3.3, 2.02 + k * .04), WHITE, 20)
    box('ofen', (1.1, .04, .7), (-1, 2.67, .6), BLACK, None, .03); [zyl('knopf', .05, .05, (-1.4 + k * .27, 2.65, 1.75), BLACK, 8, (pi / 2, 0, 0)) for k in range(4)]
    box('kgr', (.05, .05, 1.2), (3.5, 2.52, 2.4), METALL, None, .01)
    for k in range(4): box('mag', (.22, .02, .25), (3.8 + (k % 2) * .5, 2.53, 2.9 - (k // 2) * .4), b(k) if k % 2 else PAPIER, None, .01)
    for x in (-1.6, 1.6): stuhl(x, -1.6, int(x > 0) + 2, False)
    for x in (-.6, .6): zyl('tt', .25, .03, (x, -1.6, 1.08), WHITE, 20); zyl('glas', .07, .2, (x + .3, -1.3, 1.16), mat('glasK', 'cfeeff', .05), 12)
    box('fen', (.1, 2.0, 1.6), (-5.88, 0, 3.0), mat('glas', '9fe3ff', .1, .6), None, .02); box('fbank', (.3, 2.2, .06), (-5.8, 0, 2.18), WHITE, None, .01)
    cone('kraut', .15, .12, .25, (-5.75, .4, 2.33), mat('topf', 'c8643a', .7), None, 8); ball('kb', .18, (-5.75, .4, 2.55), mat('blatt', '3fae4a', .7), low=True)
    box('uhr', (.6, .06, .6), (2.8, 3.88, 4.4), WHITE, None, .3); zyl('dlampe', .4, .3, (0, -.5, 4.75), mat('lampe', 'fffbe8', .5, 3), 20)

def laden():
    for x, t, c in ((-5.6, 'SNACKS', 2), (5.6, 'DRINKS', 4), (-2, 'FRUIT', 3), (2, 'BREAD', 1)):   # Gang-Schilder
        y = 3 if abs(x) > 3 else 5.5
        [box('kett', (.02, .02, 1.9), (x + a * .5, y, 4.6), METALL, None, 0) for a in (-1, 1)]
        box('gs', (1.6, .06, .5), (x, y, 3.5), b(c), None, .03); text('gt', t, .26, (x, y - .05, 3.42), WHITE)
    for x, y0, y1 in ((-5.6, -8, 7), (5.6, -8, 7), (-2, 4, 7), (2, 4, 7)):   # Preisleisten
        for z in (.42, 1.22, 2.02): box('preis', (1.07, y1 - y0, .08), (x, (y0 + y1) / 2, z), mat('preisl', 'ffe14a', .5), None, 0)
    for k, (c, n) in enumerate((('e8302a', 12), ('ffa21e', 12), ('ffe14a', 10))):   # Obstkisten hinten
        box('kiste', (1.1, .8, .5), (-1.2 + k * 1.2, 7.3, .5), HOLZ, None, .03)
        for j in range(n): ball('fr', .12, (-1.6 + k * 1.2 + (j % 4) * .26, 7.1 + (j // 4) * .22, .82), mat('obst' + c, c, .4))
    ding('cart', 3.8, 6.2, .2); ding('cart', -3.8, 6.0, -.3)
    for k, x in enumerate((-3.6, 3.6)): box('sale', (1.2, .05, .8), (x, 7.88, 3.0), b(k * 5), None, .02); text('st', 'SALE', .35, (x, 7.84, 2.93), WHITE)
    for y in (-4, 0, 4): box('ll', (.3, 6, .05), (0, y, 5.4), mat('lampe', 'fffbe8', .5, 3), None, 0)

def park(R):
    zyl('brunnen', 1.8, .5, (0, 14, .25), mat('stein', 'c9c3b5', .8), 28); zyl('wasser', 1.6, .05, (0, 14, .5), mat('teich', '39a9f5', .1, .15), 28)
    zyl('saeule', .25, 1.4, (0, 14, 1.1), mat('stein', '')); zyl('schale2', .7, .15, (0, 14, 1.75), mat('stein', ''), 20)
    zyl('fontaene', .12, .6, (0, 14, 2.1), mat('spritz', 'cfeeff', .1, .4), 10)
    for x, y in ((-9, 7), (-12, 10), (-10.5, 12)):              # Enten auf dem Teich
        ball('ente', .25, (x, y, .1), mat('ente', 'ffd21e', .4)); ball('ek', .15, (x, y - .2, .35), mat('ente', '')); cone('es', .06, .02, .15, (x, y - .37, .33), mat('schnabel', 'ff8a1f', .4), None, 6, (pi / 2, 0, 0))
    r = empty('rutsche', (9, 13, 0))                             # Spielplatz
    for a in (-1, 1): [box('rb', (.08, .08, 2.2), (a * .5, q, 1.1), b(1), r, 0) for q in (-.5, .5)]
    box('rp', (1.2, 1.2, .1), (0, 0, 2.2), b(4), r, .02); box('rs', (1, 3, .06), (0, -1.9, 1.15), b(0), r, .02, (-.68, 0, 0))
    s = empty('schaukel', (12.5, 8, 0)); [cone('sg', .06, .06, 2.6, (a * 1.3, 0, 1.3), b(5), s, 8) for a in (-1, 1)]
    cone('sq', .06, .06, 2.8, (0, 0, 2.6), b(5), s, 8, (0, pi / 2, 0)); [box('sitz', (.5, .2, .05), (a * .6, 0, .6), BLACK, s, .02) for a in (-1, 1)]
    for a in (-1, 1):
        [cone('kt', .01, .01, 2.0, (a * .6 + d * .22, 0, 1.6), METALL, s, 4) for d in (-1, 1)]
    box('decke', (2.2, 1.6, .03), (-7, 3.5, .02), mat('picknick', 'e8302a', .9), None, .01, (0, 0, .3))
    box('korb', (.6, .4, .35), (-6.7, 3.4, .18), HOLZ, None, .05)
    w = empty('eiswagen', (7, 4.2, 0)); w.rotation_euler.z = -.4
    box('ew', (1.8, 1, 1.1), (0, 0, .85), WHITE, w, .1); [cone('rad', .25, .25, .1, (a * .6, -.5, .25), BLACK, w, 12, (pi / 2, 0, 0)) for a in (-1, 1)]
    for k in range(5): box('ed', (.36, 1.1, .08), (-.72 + k * .36, 0, 2.3), b(k % 2 * 6) if k % 2 else WHITE, w, .01)
    [cone('est', .03, .03, .9, (a * .8, 0, 1.85), METALL, w, 6) for a in (-1, 1)]; text('et', 'ICE CREAM', .2, (0, -.52, 1.0), mat('rot', 'e8302a'), w)

def court(R):
    torus('mitte', 1.8, .05, (0, 10, .01), WHITE, None, (0, 0, 0)).scale.z = .2
    box('zone', (3.6, 4.5, .02), (1.3, 5.7, .005), mat('zone', 'b8552a', .7), None, 0)
    for k in range(4):                                          # Tribuene hinter dem Zaun
        box('trib', (14, .9, .25), (0, 15 + k * .9, .4 + k * .5), b(4) if k % 2 else mat('trib2', 'c9ced8', .5), None, .02)
        box('trs', (14, .1, .4 + k * .5), (0, 14.6 + k * .9, (.4 + k * .5) / 2), METALL, None, 0)
    a = empty('anzeige', (-5.5, 13.2, 0)); [cone('ap', .08, .08, 3.2, (q, 0, 1.6), METALL, a, 8) for q in (-1.2, 1.2)]
    box('ab', (3, .2, 1.4), (0, 0, 3.6), BLACK, a, .05); text('at', 'HOME 12', .3, (0, -.12, 3.85), mat('led', 'ff4a3a', .3, 3), a); text('at2', 'GUEST 10', .3, (0, -.12, 3.35), mat('led2', 'ffd21e', .3, 3), a)
    g = empty('gestell', (-8.2, 6, 0)); box('gs', (.6, 1.6, .9), (0, 0, .45), METALL, g, .02)
    for k in range(6): ball('bb', .22, (0, -.55 + k * .22 * 1.0, .75 + (k % 2) * .4), mat('ball', 'f07a1e', .5), g)
    for sd in (-1, 1):                                          # Flaschen und Handtuch auf den Baenken
        zyl('fl', .08, .3, (sd * 7 - .5, 10.5, .83), b(4 if sd > 0 else 3), 10); box('tuch', (.5, .6, .04), (sd * 7 + .4, 10.5, .7), WHITE, None, .02)
    for x in (-9, 9): cone('huet', .2, .02, .5, (x, 2, .25), mat('huet', 'ff8a1f', .5), None, 10)

def strand(R):
    for x, y in ((6.2, 3.6), (7.4, 3.4)):                       # Liegestuehle
        r = empty('liege', (x, y + 2, 0)); box('lg', (.6, 1.6, .06), (0, 0, .35), b(int(x) % 7), r, .02, (.25, 0, 0)); [box('lb', (.05, .05, .4), (a * .25, q, .18), WHITE, r, 0) for a in (-1, 1) for q in (-.6, .6)]
    box('kuehl', (.8, .5, .5), (5.3, 7.5, .25), mat('kuehl', '2f7ff0', .4), None, .06); box('kd', (.82, .52, .1), (5.3, 7.5, .52), WHITE, None, .03)
    ding('sandcastle', -6.5, 4.5, .3, .9); ding('seashell', 5.0, 1.2); ding('seashell', -5.2, 1.8, .9)
    for x, y in ((-4.8, 7.5), (6.5, 1.0)): [box('stern', (.08, .35, .03), (x, y, .02), mat('stern', 'ff7a3a', .5), None, .01, (0, 0, k * 2 * pi / 5)) for k in range(5)]
    ding('bird', -8.5, 3, .5); ding('bird', 10.5, 5, -.4)
    torus('ring', .4, .1, (-9, 10.05, 2.3), mat('ring', 'ff4d6d', .4), None, (pi / 2, 0, 0))
    k = empty('kiosk', (-13, 5, 0)); box('kb', (3, 2, 2.2), (0, 0, 1.1), mat('kiosk', 'ffe9c2', .7), k, .04)
    for j in range(6): box('mk', (.5, .9, .08), (-1.25 + j * .5, -1.3, 2.4), b(0) if j % 2 else WHITE, k, .01, (-.3, 0, 0))
    text('kt', 'SNACKS', .3, (0, -1.03, 1.7), mat('rot', 'e8302a'), k)
    b_ = empty('boot', (14, 40, 0)); box('bh', (3, 1.2, .6), (0, 0, 0), WHITE, b_, .3); cone('mast', .05, .05, 3, (0, 0, 1.8), HOLZ, b_, 6)
    cone('segel', 1.2, .01, 2.6, (.6, 0, 2.0), mat('segel', 'fff6e8', .8), b_, 3).scale.y = .05
    for x in (-20, -6, 8, 22): box('gischt', (9, .4, .03), (x, 18.7, -.08), mat('gischt', 'ffffff', .6), None, .2)
    for x, y in ((-30, 60), (25, 75)): zyl('boje', .5, .8, (x, y, .1), b(0), 12)
