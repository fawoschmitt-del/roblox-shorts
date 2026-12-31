"""Dinge aus der Geschichte: was im Text vorkommt (Kuh, Pizza, Leiter ...), steht auch in der Szene.
finden() liest die Saetze, setzen() stellt die Dinge neben die Buehne. Jedes Modell schaut nach -Y, Boden bei z=0."""
import re
try: from lib import *; from orte import tree, car
except ImportError: pass                                       # ohne Blender (cloud/pruefen.py) geht nur finden()

def m(n, h, r=.6, e=0): return mat('d_' + n, h, r, e)
def zyl(n, r, h, loc, mt, p, seg=16, rot=(0, 0, 0)): return cone(n, r, r, h, loc, mt, p, seg, rot)
def augen(p, x, y, z, s=.06):
    for sx in (-1, 1): ball('au', s, (x + sx * s * 2.2, y, z), BLACK, p, (1, .5, 1.3)); ball('gl', s * .35, (x + sx * s * 2.2 + .01, y - s * .4, z + s * .4), GLOW, p)
def tisch(p):
    zyl('tp', .6, .07, (0, 0, .8), m('tisch', 'c98f5a', .6), p, 24); zyl('tb', .06, .8, (0, 0, .4), pole(), p, 8); zyl('tf', .3, .05, (0, 0, .03), pole(), p, 16); return .84
def pole(): return mat('poleS', '3a4054', .4)
def teller(p, z): zyl('te', .42, .04, (0, 0, z + .02), m('teller', 'ffffff', .3), p, 24); return z + .04

# ---------------------------------------------------------------- Tiere (lebt=True wippen leicht)
def kuh(p):
    w, s, pk = m('kuhw', 'f6f6f6', .8), m('kuhs', '2b2b33', .8), m('kuhp', 'f5a3b5', .7)
    box('kb', (1.0, 2.0, .9), (0, 0, 1.15), w, p, .15)
    for x, y, z in ((.51, .3, 1.2), (.51, -.5, 1.0), (-.51, .1, 1.25), (-.51, .7, 1.0), (0, .4, 1.61)):
        box('fl', (.04, .55, .4) if x else (.5, .6, .04), (x, y, z), s, p, .02)
    for a in (-.3, .3):
        for b in (-.7, .7): box('bein', (.26, .26, .8), (a, b, .4), w, p, .04); box('huf', (.28, .28, .14), (a, b, .07), s, p, .03)
    box('kopf', (.72, .7, .7), (0, -1.2, 1.6), w, p, .12); box('maul', (.66, .26, .36), (0, -1.62, 1.42), pk, p, .08)
    for sx in (-1, 1): cone('horn', .07, .02, .3, (sx * .26, -1.15, 2.05), m('horn', 'f2e6c8', .5), p, 8, (0, sx * .5, 0)); box('ohr', (.3, .12, .16), (sx * .5, -1.1, 1.8), s, p, .04)
    augen(p, 0, -1.56, 1.72, .07); ball('euter', .2, (0, .5, .66), pk, p, (1.2, 1, .7)); zyl('schw', .04, .8, (0, 1.05, 1.1), w, p, 6, (.3, 0, 0)); return 2.2, True
def hund(p, c='b8763e', katze=False):
    f = m('hund' + c, c, .8)
    box('hb', (.55, 1.0, .5), (0, 0, .6), f, p, .12)
    for a in (-.17, .17):
        for b in (-.35, .35): box('hl', (.16, .16, .4), (a, b, .2), f, p, .04)
    box('hk', (.55, .55, .5), (0, -.6, .95), f, p, .12); box('hs', (.3, .3, .22), (0, -.95, .85), f, p, .06); ball('hn', .07, (0, -1.1, .93), BLACK, p)
    for sx in (-1, 1):
        if katze: cone('ko', .14, .0, .3, (sx * .18, -.55, 1.3), f, p, 4)
        else: box('ho', (.14, .2, .35), (sx * .3, -.55, 1.12), m('hundo', '6b3f22', .8), p, .04, (0, sx * .3, 0))
    augen(p, 0, -.88, 1.05, .05); zyl('hsw', .05, .45, (0, .58, .85), f, p, 6, (-.6, 0, 0)); return 1.3, True
def katze(p): return hund(p, 'f08a2a', True)
def vogel(p):
    p.scale = (1.5,) * 3
    g = m('vogel', 'a7b0c0', .6); ball('vb', .28, (0, 0, .35), g, p, (.9, 1.3, .9)); ball('vk', .18, (0, -.3, .62), g, p)
    cone('vs', .07, 0, .18, (0, -.5, .6), m('schnabel', 'ffb020', .5), p, 6, (pi / 2, 0, 0)); augen(p, 0, -.45, .68, .035)
    for sx in (-1, 1): box('vf', (.05, .4, .25), (sx * .26, .05, .38), g, p, .03); zyl('vbn', .02, .15, (sx * .08, 0, .07), m('schnabel', ''), p, 6)
    return .8, True
def krabbe(p):
    r = m('krabbe', 'e8453c', .5); ball('kb', .4, (0, 0, .3), r, p, (1.3, 1, .55))
    for sx in (-1, 1):
        ball('ks', .17, (sx * .62, -.35, .42), r, p, (1, 1.2, .8)); zyl('kst', .05, .3, (sx * .12, -.3, .55), r, p, 6); ball('kau', .07, (sx * .12, -.32, .72), BLACK, p)
        for k in range(3): box('kbn', (.4, .06, .06), (sx * .5, k * .2 - .1, .15), r, p, 0, (0, sx * .6, 0))
    return .8, True
def hai(p):
    zyl('wasser', 1.4, .04, (0, 0, .02), m('wasser', '2fa6e8', .08, .15), p, 32)
    cone('fin', .7, .02, 1.3, (0, 0, .6), m('hai', '6f7f95', .5), p, 3, (0, 0, 0)).scale.x = .2; return 1.4, True
def tornado(p):
    g = m('tornado', 'b8bec9', .9)
    for k in range(9): torus('to', .25 + k * .17, .12 + k * .03, (math.sin(k) * .15, 0, .2 + k * .42), g, p)
    return 4.0, True

# ---------------------------------------------------------------- Essen (auf Tisch)
def pizza(p):
    z = tisch(p); zyl('pk', .48, .05, (0, 0, z + .03), m('kruste', 'e8b45a', .7), p, 32); zyl('ps', .42, .03, (0, 0, z + .065), m('sosse', 'e0503a', .6), p, 32)
    for k in range(7): a = k * .9; zyl('pp', .07, .02, (cos(a) * .25, sin(a) * .25, z + .085), m('salami', 'a8282e', .5), p, 12)
    return 1.1, False
def kuchen(p):
    z = teller(p, tisch(p)); zyl('ck', .36, .36, (0, 0, z + .18), m('kuchen', 'f7c7d9', .6), p, 24); zyl('ci', .37, .07, (0, 0, z + .37), WHITE, p, 24)
    for k in range(5): a = k * 1.26; zyl('kz', .025, .18, (cos(a) * .2, sin(a) * .2, z + .48), m('kerze', 'ff4d6d'), p, 6); ball('fl', .03, (cos(a) * .2, sin(a) * .2, z + .6), m('flamme', 'ffd060', .5, 4), p)
    return 1.4, False
def sandwich(p):
    z = teller(p, tisch(p))
    for i, (h, c) in enumerate((('.07', 'e9c27a'), ('.03', '5fc24a'), ('.03', 'ffcc33'), ('.04', 'e0503a'), ('.07', 'e9c27a'))):
        box('sw', (.5, .5, float(h)), (0, 0, z + .05 + i * .06), m('sw' + c, c, .7), p, .02)
    return 1.2, False
def keks(p):
    z = teller(p, tisch(p))
    for k in range(3): zyl('kk', .14, .04, (-.2 + k * .2, 0, z + .03 + (k == 1) * .04), m('keks', 'c98a4a', .8), p, 16)
    return 1.0, False
def ananas(p):
    z = tisch(p); ball('an', .22, (0, 0, z + .3), m('ananas', 'f0b030', .8), p, (1, 1, 1.4), low=True)
    for k in range(6): cone('anb', .06, 0, .4, (0, 0, z + .7), m('blatt', '3f9e44', .8), p, 4, (cos(k) * .4, sin(k) * .4, 0))
    return 1.4, False
def gurke(p): z = teller(p, tisch(p)); ball('gu', .1, (0, 0, z + .1), m('gurke', '5a8a2a', .8), p, (1, 3.5, 1)); return 1.0, False
def brokkoli(p):
    z = teller(p, tisch(p)); zyl('bst', .08, .25, (0, 0, z + .12), m('stiel', 'a8d977', .8), p, 8)
    for k in range(6): ball('bf', .15, (cos(k) * .12, sin(k) * .12, z + .3), m('flo', '2f9e44', .95), p, low=True)
    return 1.2, False
def suess(p):
    z = tisch(p); zyl('sch', .35, .1, (0, 0, z + .05), m('glasS', 'bfe6ff', .1), p, 24)
    for k in range(12): ball('bon', .06, (cos(k * 2.4) * .2, sin(k * 2.4) * .2, z + .14), m('bon' + str(k % 4), ['ff4d6d', 'ffd23e', '4aa8ff', '7ad151'][k % 4], .3), p)
    return 1.0, False
def eis(p):
    z = tisch(p); cone('ew', .02, .15, .4, (0, 0, z + .2), m('waffel', 'd9a05b', .8), p, 12)
    ball('e1', .17, (0, 0, z + .45), m('eis1', 'ff9ec4', .6), p); ball('e2', .15, (0, 0, z + .66), m('eis2', 'fff0cf', .6), p); return 1.3, False
def donut(p): z = teller(p, tisch(p)); torus('do', .17, .09, (0, 0, z + .09), m('donut', 'ff8fc0', .5), p); return 1.0, False
def burger(p):
    z = teller(p, tisch(p))
    for i, (h, c) in enumerate(((.08, 'e9a84a'), (.07, '6b3a1f'), (.02, 'ffcc33'), (.03, '5fc24a'), (.12, 'e9a84a'))):
        zyl('bu', .25, h, (0, 0, z + .04 + i * .07), m('bu' + c, c, .7), p, 16)
    return 1.1, False

# ---------------------------------------------------------------- Gegenstaende
def leiter(p):
    h = m('leiter', 'c9ced8', .3)
    for sx in (-1, 1): box('lh', (.08, .1, 3.2), (sx * .35, 0, 1.6), h, p, .02)
    for k in range(9): box('ls', (.7, .07, .06), (0, 0, .3 + k * .35), h, p, 0)
    return 3.2, False
def besen(p):
    zyl('bs', .035, 1.5, (0, 0, .95), m('stiel2', 'b07a45', .6), p, 8); box('bk', (.55, .14, .12), (0, 0, .22), m('besen', 'e8323c', .5), p, .03)
    box('bb', (.55, .12, .2), (0, 0, .08), m('borste', 'f2d46b', .9), p, .01); return 1.7, False
def sauger(p):
    r = m('sauger', 'e8323c', .4); ball('sk', .32, (0, 0, .32), r, p, (1, 1.3, .9)); zyl('sr', .04, 1.0, (0, -.2, .9), pole(), p, 8, (.3, 0, 0))
    box('sg', (.3, .1, .08), (0, -.36, 1.38), BLACK, p, .03); box('sd', (.5, .2, .08), (0, -.7, .04), BLACK, p, .03); return 1.4, False
def wagen(p):
    g = m('draht', 'c9ced8', .3)
    box('wb', (.8, 1.2, .06), (0, 0, .55), g, p, 0)
    for sx in (-1, 1): box('ws', (.05, 1.2, .55), (sx * .4, 0, .82), g, p, 0)
    for sy in (-1, 1): box('wv', (.8, .05, .55), (0, sy * .6, .82), g, p, 0)
    box('wg', (.9, .08, .08), (0, .75, 1.15), m('griff', 'e8323c', .5), p, .02)
    for a in (-.3, .3):
        for b in (-.45, .45): zyl('wr', .08, .06, (a, b, .08), BLACK, p, 12, (0, pi / 2, 0)); zyl('wl', .025, .45, (a, b, .32), g, p, 6)
    return 1.2, False
def kasse(p):
    box('kt', (1.6, .8, .95), (0, 0, .47), m('theke', '5aa0d8', .6), p, .04); box('kg', (.55, .45, .3), (.3, 0, 1.1), m('kasse', '3a3f4b', .5), p, .05)
    box('kd', (.45, .06, .3), (.3, -.1, 1.45), m('display', '7ad151', .3, 1.5), p, .02, (-.3, 0, 0)); return 1.6, False
def rucksack(p, c='2f7df0'):
    f = m('ruck' + c, c, .7); box('rk', (.6, .35, .75), (0, 0, .38), f, p, .12); box('rt', (.45, .1, .3), (0, -.2, .3), f, p, .05)
    box('rz', (.5, .02, .03), (0, -.255, .42), m('zipper', 'ffd23e', .4), p, 0); return .8, False
def lunchbox(p):
    z = tisch(p); box('lb', (.6, .35, .35), (0, 0, z + .18), m('lunch', 'f15fa6', .5), p, .06); torus('lg', .12, .025, (0, 0, z + .38), pole(), p, (pi / 2, 0, 0)); return 1.2, False
def buecher(p):
    z = tisch(p)
    for k, c in enumerate(('c0392b', '2f7df0', '37b36a', 'ffc928')): box('bu', (.55 - k * .04, .4, .1), (0, 0, z + .05 + k * .1), m('buch' + c, c, .6), p, .02, (0, 0, k * .2))
    return 1.2, False
def pokal(p):
    g = m('gold', 'ffc928', .25); box('ps', (.7, .7, .9), (0, 0, .45), WHITE, p, .04); zyl('pf', .2, .1, (0, 0, .95), g, p)
    zyl('ph', .05, .3, (0, 0, 1.15), g, p, 8); cone('pc', .14, .3, .45, (0, 0, 1.52), g, p, 20)
    for sx in (-1, 1): torus('pg', .1, .025, (sx * .3, 0, 1.55), g, p, (pi / 2, 0, 0))
    return 1.8, False
def geschenk(p):
    for i, (s, c, x) in enumerate(((.6, '4aa8ff', -.2), (.45, 'e8323c', .35), (.35, '37b36a', 0))):
        z = s / 2 + (.6 if i == 2 else 0); box('gk', (s, s, s), (x, 0, z), m('gift' + c, c, .5), p, .03)
        box('gb', (s + .02, .08, s + .02), (x, 0, z), m('band', 'ffd23e', .4), p, 0); box('gb2', (.08, s + .02, s + .02), (x, 0, z), m('band', ''), p, 0)
    return 1.2, False
def stein(p):
    g = m('stein', '8a8f98', .9)
    for x, s in ((0, .7), (.7, .4), (-.6, .35)): ball('st', s, (x, 0, s * .6), g, p, (1.2, 1, .8), low=True)
    return 1.0, False
def eimer(p):
    cone('ei', .28, .2, .45, (0, 0, .23), m('eimer', '2f7df0', .5), p, 16); torus('eg', .25, .02, (0, 0, .48), pole(), p, (pi / 2, 0, 0))
    box('sp', (.18, .06, .5), (.45, 0, .25), m('schaufel', 'ffd23e', .5), p, .02, (0, .3, 0)); return .8, False
def sandburg(p):
    s = m('sand', 'e9cf96', .95); box('sb', (1.4, 1.0, .5), (0, 0, .25), s, p, .05)
    for x in (-.55, .55):
        zyl('tu', .22, .7, (x, -.3, .85), s, p, 12); cone('td', .25, .02, .3, (x, -.3, 1.35), s, p, 12)
    box('tor', (.3, .06, .3), (0, -.51, .2), m('tor', '8a6a40', .9), p, .02); box('fa', (.02, .25, .15), (.65, -.3, 1.55), m('fahne', 'e8323c', .5), p, 0)
    return 1.6, False
def muschel(p):
    cone('mu', .55, .02, .3, (0, 0, .15), m('muschel', 'ffc3c8', .4), p, 10).scale.y = .7; return .5, False
def schirm(p):
    zyl('sst', .04, 2.4, (0, 0, 1.2), WHITE, p, 8)
    for k in range(8): cone('ss', 1.3, .02, .5, (0, 0, 2.4), m('sch' + str(k % 2), 'ff4d6d' if k % 2 else 'ffffff', .6), p, 8)
    return 2.7, False
def stelzen(p):
    for sx in (-1, 1): box('stz', (.08, .08, 2.6), (sx * .3, 0, 1.3), m('stiel2', 'b07a45', .6), p, .02, (0, sx * .06, 0)); box('stf', (.2, .14, .06), (sx * .3, -.08, .8), pole(), p, .01)
    return 2.6, False
def wuerfel(p):
    for x, z, rz in ((-.35, .3, .3), (.4, .3, -.2), (0, .9, .1)):
        w = empty('wf', (x, 0, z), p); w.rotation_euler.z = rz; box('wk', (.6, .6, .6), (0, 0, 0), WHITE, w, .08)
        for dx, dz in ((-.15, .15), (0, 0), (.15, -.15)): ball('wp', .055, (dx, -.3, dz), BLACK, w, (1, .3, 1))
        for dx, dy in ((-.15, -.15), (.15, .15)): ball('wp', .055, (dx, dy, .3), BLACK, w, (1, 1, .3))
    return 1.3, False
def brettspiel(p):
    z = tisch(p); box('br', (.8, .8, .04), (0, 0, z + .02), m('brett', 'f4ece0', .6), p, .01)
    for k in range(4): cone('fig', .06, .03, .2, (-.25 + k * .17, -.1 + (k % 2) * .2, z + .14), m('fig' + str(k), ['e8323c', '2f7df0', '37b36a', 'ffd23e'][k], .4), p, 10)
    return 1.1, False
def uhr(p):
    box('uk', (.9, .5, 2.2), (0, 0, 1.1), m('holz', '8a5a33', .6), p, .05); zyl('uz', .33, .06, (0, -.27, 1.75), WHITE, p, 24, (pi / 2, 0, 0))
    box('uzg', (.04, .02, .25), (0, -.31, 1.83), BLACK, p, 0); box('uzk', (.18, .02, .04), (.08, -.31, 1.75), BLACK, p, 0)
    zyl('pend', .12, .03, (0, -.26, .8), m('gold', 'ffc928', .25), p, 16, (pi / 2, 0, 0)); return 2.2, False
def tv(p):
    box('tvs', (1.8, .5, .6), (0, 0, .3), m('holz', '8a5a33', .6), p, .04); box('tv', (1.6, .1, .95), (0, 0, 1.15), BLACK, p, .03)
    box('tvb', (1.45, .02, .8), (0, -.06, 1.15), m('tvbild', '4ab0ff', .3, 1.2), p, 0); return 1.7, False
def statue(p):
    g = m('stein2', 'b9bdc4', .8); box('sock', (1.3, 1.3, 1.0), (0, 0, .5), g, p, .04)
    f = figure('stat', (0, 0, 1.0), 0, 1.0, g, g, g, g, g, 'crown', 'flat'); f.root.parent = p; arm_zu(f, 1, (1.05, -.25, 2.05)); return 5.0, False
def baum(p): tree(0, 0, 1.2).parent = p; return 4.5, False
def auto(p): car(0, 0, pi / 2, 4).parent = p; return 2.0, False
def lkw(p):
    f = m('lkw', '2f7df0', .4); box('lc', (1.9, 1.5, 1.6), (0, -1.6, 1.2), f, p, .1); box('lw', (1.7, .06, .7), (0, -2.36, 1.55), mat('glasF', '8fc9e8', .08), p, .02)
    box('ll', (2.0, 3.6, 2.2), (0, .9, 1.5), WHITE, p, .06)
    for b in (-1.6, .2, 1.8):
        for a in (-1, 1): zyl('lr', .42, .3, (a * .95, b, .42), m('reifen', '222630', .8), p, 14, (0, pi / 2, 0))
    return 2.7, False
def fahrrad(p):
    f = m('rad', 'e8323c', .4)
    for y in (-.55, .55): torus('fr', .33, .04, (0, y, .37), BLACK, p, (0, pi / 2, 0))
    box('fr1', (.05, 1.0, .05), (0, 0, .6), f, p, 0); box('fr2', (.05, .05, .5), (0, .1, .65), f, p, 0, (.3, 0, 0))
    box('sat', (.15, .3, .06), (0, .2, .92), BLACK, p, .02); box('len', (.5, .05, .05), (0, -.5, .95), BLACK, p, 0); return 1.0, False
def ballon(p):
    for k, c in enumerate(('ff4d6d', '4aa8ff', 'ffd23e')):
        x = (k - 1) * .4; ball('ba', .3, (x, 0, 2.5 + (k % 2) * .3), m('ballon' + c, c, .25), p, (1, 1, 1.2)); zyl('bfa', .006, 2.2, (x * .5, 0, 1.2 + (k % 2) * .15), WHITE, p, 4, (0, -x * .15, 0))
    return 3.0, True
def drachen(p):
    d = empty('dr', (0, 0, 3.0), p); d.rotation_euler = (0, .2, 0)
    box('dk', (1.0, .04, 1.0), (0, 0, 0), m('drachen', 'e8323c', .5), d, .01, (0, pi / 4, 0)); box('dq', (.04, .05, 1.4), (0, -.02, 0), m('drachen2', 'ffd23e', .5), d, 0)
    for k in range(4): box('ds', (.2, .03, .1), (.1 * k, 0, -.9 - k * .35), m('drachen2', ''), d, 0, (0, .5, 0))
    zyl('dsch', .006, 3.3, (-.7, 0, 1.5), WHITE, p, 4, (0, .45, 0)); return 3.8, True
def tonne(p):
    zyl('to', .35, 1.0, (0, 0, .5), m('tonne', '3d8a4a', .6), p, 14); zyl('td', .4, .08, (0, 0, 1.04), pole(), p, 14)
    ball('mull', .15, (.1, 0, 1.12), m('mull', 'd9c49a', .9), p, low=True); return 1.2, False
def briefkasten(p):
    zyl('bp', .06, 1.0, (0, 0, .5), pole(), p, 8); box('bk', (.5, .7, .45), (0, 0, 1.2), m('post', '2f7df0', .5), p, .1)
    box('bfl', (.04, .2, .3), (.27, .1, 1.45), m('flagge', 'e8323c', .5), p, 0); return 1.5, False
def blumen(p):
    for k in range(7):
        x, y = cos(k * 2.4) * .4 * (k > 0), sin(k * 2.4) * .3 * (k > 0); zyl('bs', .02, .5, (x, y, .25), m('stiel', 'a8d977', .8), p, 6)
        ball('bl', .12, (x, y, .55), m('blu' + str(k % 4), ['ff6b8a', 'ffd23e', 'ffffff', 'b07cff'][k % 4], .6), p, (1, 1, .6))
    return .8, False
def schneemann(p):
    w = m('schnee', 'ffffff', .9)
    for z, r in ((.5, .55), (1.25, .4), (1.85, .3)): ball('sn', r, (0, 0, z), w, p)
    cone('nase', .06, 0, .3, (0, -.4, 1.85), m('karotte', 'ff8a1f', .6), p, 8, (pi / 2, 0, 0)); augen(p, 0, -.27, 1.95, .04)
    zyl('hut', .22, .35, (0, 0, 2.3), BLACK, p); zyl('hutr', .35, .04, (0, 0, 2.12), BLACK, p); return 2.5, False
def roboter(p):
    g = m('robo', 'c9ced8', .3); box('rb', (.8, .55, .9), (0, 0, 1.0), g, p, .06); box('rk', (.6, .5, .5), (0, 0, 1.75), g, p, .06)
    for sx in (-1, 1): box('rbn', (.25, .3, .55), (sx * .22, 0, .28), g, p, .04); box('rar', (.2, .25, .7), (sx * .55, 0, .95), g, p, .04); ball('rau', .08, (sx * .14, -.26, 1.78), m('roboau', '4ab0ff', .3, 3), p)
    zyl('ran', .02, .3, (0, 0, 2.15), pole(), p, 6); ball('rak', .06, (0, 0, 2.32), m('robol', 'ff3b30', .3, 3), p); return 2.4, False
def gitarre(p):
    g = m('gitarre', 'd9822b', .4); ball('g1', .35, (0, 0, .45), g, p, (1, .35, 1)); ball('g2', .27, (0, 0, .9), g, p, (1, .35, 1))
    zyl('gl', .09, .05, (0, -.12, .7), BLACK, p, 16, (pi / 2, 0, 0)); box('gh', (.1, .06, .9), (0, 0, 1.5), m('holz', '8a5a33', .6), p, .01); return 2.0, False
def trommel(p):
    zyl('tr', .45, .5, (0, 0, .4), m('trommel', 'e8323c', .4), p, 24); zyl('tf', .46, .03, (0, 0, .66), WHITE, p, 24)
    for sx in (-1, 1): zyl('ts', .02, .5, (sx * .15, -.1, .85), m('stiel2', 'b07a45', .6), p, 6, (.4, sx * .4, 0))
    return 1.0, False
def rakete(p):
    w = WHITE; zyl('rk', .45, 2.4, (0, 0, 1.6), w, p, 20); cone('rs', .45, 0, .9, (0, 0, 3.25), m('rakete', 'e8323c', .4), p, 20)
    zyl('rf', .18, .04, (0, -.45, 2.2), m('fenster', '8fc9e8', .08), p, 16, (pi / 2, 0, 0))
    for k in range(3): a = k * 2.09; box('rfl', (.06, .5, .7), (cos(a) * .5, sin(a) * .5, .55), m('rakete', ''), p, .02, (0, 0, a + pi / 2))
    return 3.7, False
def ball_(p):
    ball('bb', .3, (0, 0, .3), m('basket', 'f07a26', .7), p)
    for r in ((0, 0, 0), (pi / 2, 0, 0)): torus('bn', .3, .012, (0, 0, .3), BLACK, p, r)
    return .7, False

# ---------------------------------------------------------------- Dinge fuer die Hand
def mantel(p, c='c0392b'):
    f = stoff(m('mantel' + c, c, .8)); g = m('mantelk', 'ffc928', .4); box('mt', (.9, .34, 1.15), (0, 0, .62), f, p, .12); box('mu', (1.02, .4, .3), (0, 0, .16), f, p, .1); box('mk', (.62, .42, .2), (0, -.02, 1.22), m('mantelp', 'f2e3c9', .9), p, .09)
    for sx in (-1, 1): box('ma', (.28, .3, .95), (sx * .56, 0, .68), f, p, .1, (0, sx * -.18, 0))
    for k in range(3): ball('mb', .05, (0, -.18, .35 + k * .28), g, p)
    return 1.3, False
def geschirr(p):
    for k in range(4): zyl('gs', .4 - .02 * k, .05, (.02 * (-1) ** k, 0, .05 + k * .1), m('teller', 'ffffff', .3), p, 24); zyl('gr', .28, .06, (.02 * (-1) ** k, 0, .06 + k * .1), m('tellerr', '7fb6ff', .3), p, 24)
    return .45, False
def sack(p):
    f = m('sack', '2f3440', .35); ball('sk', .42, (0, 0, .4), f, p, (1, .9, 1)); cone('sz', .16, .05, .22, (0, 0, .85), f, p, 10); cone('so', .05, .2, .16, (0, 0, 1.0), f, p, 8); torus('sb', .08, .03, (0, 0, .92), m('sackb', 'ff4d4d', .5), p); return 1.1, False
def dose(p):
    zyl('ds', .3, .95, (0, 0, .5), m('dose', '3ddc63', .25, .3), p, 24); zyl('dr', .27, 1.05, (0, 0, .525), pole(), p, 24); ball('dk', .15, (0, -.24, .56), m('teller', 'ffffff', .3), p, (1, .5, 1))
    for sx in (-1, 1): ball('da', .045, (sx * .06, -.32, .58), BLACK, p)
    return 1.05, False
def zettel(p):
    box('ze', (.8, .04, 1.0), (0, 0, .5), m('teller', 'ffffff', .3), p, .01, (0, 0, .1))
    for k in range(5): box('zl', (.5 - .08 * (k % 3), .02, .04), (-.02 * k, -.03, .85 - k * .16), m('tinte', '3b57c4', .6), p, 0, (0, .1 * (-1) ** k, .1))
    return 1.0, False
def netz(p):
    zyl('ns', .04, 1.3, (0, 0, .6), m('stiel2', 'b07a45', .6), p, 8); torus('nr', .36, .035, (0, 0, 1.6), pole(), p, (pi / 2, 0, 0)); cone('nn', .34, .05, .6, (0, .3, 1.6), m('netz', 'e9f4ff', .8), p, 12, (-pi / 2, 0, 0)); return 2.0, False
def helm(p): h = m('helm', 'ff5a36', .25); ball('he', .62, (0, 0, .1), h, p, (1, 1, .85)); box('hr', (1.3, 1.3, .1), (0, -.05, .05), h, p, .05); box('hs', (.2, 1.25, .12), (0, 0, .56), m('teller', 'ffffff', .3), p, .05); return .7, False
def melone(p):
    ball('me', .5, (0, 0, .45), m('melone', '2f9e44', .45), p, (1.15, 1, .9))
    for k in range(5): torus('ml', .49, .025, (0, 0, .45), m('melone2', '1d6b2c', .5), p, (pi / 2, 0, k * pi / 5)).scale = (1.1, .92, 1)
    return .9, False
def glas(p):
    zyl('gl', .32, .7, (0, 0, .38), m('gurkgl', 'bfe8a8', .1), p, 20); zyl('gd', .34, .14, (0, 0, .8), m('deckel', 'e8323c', .4), p, 20); box('ge', (.4, .02, .3), (0, -.32, .38), m('teller', 'ffffff', .3), p, 0); ball('gg', .09, (0, -.33, .38), m('melone', '2f9e44', .45), p, (.6, .3, 1.4)); return .9, False
def schuessel(p, inhalt, c):
    cone('sc', .28, .52, .36, (0, 0, .2), m('schuessel', '5aa9ff', .3), p, 24); zyl('si', .48, .05, (0, 0, .37), m(inhalt, c, .5), p, 24)
def suppe(p):
    schuessel(p, 'suppe', 'ff9d2e'); ball('su', .07, (.15, -.1, .4), m('melone2', '1d6b2c', .5), p); zyl('sl', .03, .8, (.3, 0, .6), pole(), p, 8, (0, .5, 0)); return .9, False
def salat(p):
    schuessel(p, 'salat', '5fbf3a')
    for k in range(7): ball('sb', .17, (.28 * cos(k * .9), .28 * sin(k * .9), .44 + .05 * (k % 3)), m('salat' + str(k % 2), ('7ed957', '4caf50')[k % 2], .8), p, (1.2, 1, .6), low=True)
    for k in range(3): ball('st', .09, (.2 * cos(k * 2.1), .2 * sin(k * 2.1) - .1, .6), m('tomate', 'ff3b30', .35), p)
    return .7, False
def packung(p, x, z, k):
    c = m('pack' + str(k % 3), ('ff5a36', '3f7bff', 'ffc928')[k % 3], .5); box('pk', (.5, .22, .7), (x, 0, z), c, p, .02); box('pb', (.4, .02, .22), (x, -.115, z + .15), m('teller', 'ffffff', .3), p, 0); ball('pf', .1, (x, -.12, z - .14), m('flocke', 'e0a244', .7), p, (1, .3, 1), low=True)
def turm(p):
    k = 0
    for reihe, n in enumerate((4, 3, 2, 1)):
        for i in range(n): packung(p, (i - (n - 1) / 2) * .54, .36 + reihe * .72, k); k += 1
    return 2.9, False
def schild(p):
    g = m('warn', 'ffd21f', .4)
    for sy in (-1, 1): box('ws', (.6, .05, 1.2), (0, sy * .2, .58), g, p, .02, (sy * .3, 0, 0))
    box('wx', (.36, .03, .08), (0, -.24, .75), BLACK, p, 0, (-.3, .6, 0)); box('wy', (.36, .03, .08), (0, -.3, .5), BLACK, p, 0, (-.3, -.6, 0)); return 1.25, False
def waffeln(p):
    zyl('wt', .55, .05, (0, 0, .03), m('teller', 'ffffff', .3), p, 24)
    for k in range(3):
        box('wa', (.72, .72, .12), (0, 0, .13 + k * .14), m('waffel2', 'e0a244', .7), p, .04, (0, 0, .15 * k))
        for j in (-1, 0, 1): box('wr', (.7, .04, .03), (0, j * .2, .2 + k * .14), m('waffel3', 'b97a2a', .7), p, 0, (0, 0, .15 * k))
    box('wb', (.2, .2, .1), (0, 0, .55), m('butter', 'ffe97a', .4), p, .02); ball('ws', .3, (.05, -.1, .5), m('sirup', '8a4a12', .15), p, (1, 1, .12)); return .62, False

# ---------------------------------------------------------------- Woerterbuch: Name -> (Modell, Suchwoerter)
NIE = r'(?!)'
DINGE = dict(
    cow=(kuh, r'cows?|calf'), dog=(hund, r'dogs?|pupp(y|ies)|doggy'), cat=(katze, r'cats?|kitt(y|en|ens)'), bird=(vogel, r'birds?|pigeons?|seagulls?|ducks?|parrots?'),
    crab=(krabbe, r'crabs?'), shark=(hai, r'sharks?'), tornado=(tornado, r'tornado(e?s)?'),
    pizza=(pizza, r'pizzas?'), cake=(kuchen, r'cakes?|cupcakes?'), sandwich=(sandwich, r'sandwich(es)?'), cookie=(keks, r'cookies?'),
    pineapple=(ananas, r'pineapples?'), pickle=(gurke, r'pickles?'), broccoli=(brokkoli, r'broccoli'), candy=(suess, r'cand(y|ies)|sweets'),
    icecream=(eis, r'ice ?creams?'), donut=(donut, r'donuts?|doughnuts?'), burger=(burger, r'burgers?|hamburgers?'),
    ladder=(leiter, r'ladders?'), broom=(besen, r'brooms?|mop'), vacuum=(sauger, r'vacuum( cleaner)?'), cart=(wagen, r'(shopping )?carts?'),
    register=(kasse, r'(cash )?register'), backpack=(rucksack, r'backpacks?|school ?bags?'), lunchbox=(lunchbox, r'lunch ?box(es)?'),
    books=(buecher, r'books?|homeworks?'), trophy=(pokal, r'troph(y|ies)|medals?'), gift=(geschenk, r'gifts?|presents'),
    rock=(stein, r'rocks?|stones?|boulders?'), bucket=(eimer, r'buckets?|shovel'), sandcastle=(sandburg, r'sand ?castles?'), seashell=(muschel, r'(sea)?shells?'),
    umbrella=(schirm, r'umbrellas?'), stilts=(stelzen, r'stilts'), dice=(wuerfel, r'dice'), boardgame=(brettspiel, r'board ?games?|chess'),
    clock=(uhr, r'clocks?'), tv=(tv, r'tv|television'), statue=(statue, r'statues?'), tree=(baum, r'trees?'), car=(auto, r'cars?'),
    truck=(lkw, r'trucks?'), bike=(fahrrad, r'bikes?|bicycles?'), balloon=(ballon, r'balloons?'), kite=(drachen, r'kites?'),
    trash=(tonne, r'trash( can)?|garbage|bins?'), mailbox=(briefkasten, r'mailbox(es)?|letters?'), flowers=(blumen, r'flowers?|roses?'),
    snowman=(schneemann, r'snow ?m[ae]n'), robot=(roboter, r'robots?'), guitar=(gitarre, r'guitars?'), drum=(trommel, r'drums?'),
    rocket=(rakete, r'rockets?'), coat=(mantel, r'coats?|jacket'), dishes=(geschirr, r'dish(es)?|plates?'), trashbag=(sack, r'trash ?bags?'),
    can=(dose, NIE), note=(zettel, NIE), net=(netz, NIE), helmet=(helm, NIE), melon=(melone, NIE), jar=(glas, NIE), soup=(suppe, NIE), salad=(salat, NIE), waffles=(waffeln, NIE),
    cereal=(turm, r'cereal( tower)?'), sign=(schild, r'floor sign'),
    ball=(ball_, r'balls?|basketballs?'),
)
OHNE = dict(tree={'klasse', 'flur', 'zimmer', 'kueche', 'laden'}, car={'klasse', 'flur', 'zimmer', 'kueche', 'laden', 'strasse'},
            ball={'court'}, shark={'klasse', 'flur', 'zimmer', 'kueche', 'laden'})   # schon im Ort oder passt nicht

def finden(sc, cast):
    """Dinge der Szene in Reihenfolge ihrer ersten Erwaehnung: [(name, beat)]; Beat -1 = aus 'props'."""
    gehalten = {cast[k]['look'].get('hold') for k in sc['cast'] if k in cast} | {str(v).partition('@')[0] for b in sc['beats'] for q in ('hand', 'auf') for v in b.get(q, {}).values()}
    out = [(n, -1) for n in sc.get('props', []) if n in DINGE]
    for bi, b in enumerate(sc['beats']):
        t = re.sub(r"\blike an? \w+|rock,? paper|o'clock", '', b['text'].lower())   # Vergleiche zeigen wir nicht
        for n, (_, kw) in DINGE.items():
            if n in gehalten or sc['place'] in OHNE.get(n, ()) or any(n == o for o, _ in out): continue
            if re.search(r'\b(' + kw + r')\b', t): out.append((n, bi))
    return out[:4]

PLAETZE = [(3.0, 2.2), (-3.0, 2.2), (3.9, 4.6), (-3.9, 4.6), (1.6, 5.2), (-1.6, 5.2)]
class Ding: pass
def setzen(sc, cast, info, figs):
    """Stellt die Dinge auf freie Plaetze neben der Buehne. figs: Figuren mit .base (nicht zudecken)."""
    out = {}; frei = [Vector((x, min(y, info['back'] + 1.5 if info['indoor'] else y), 0)) for x, y in PLAETZE]
    for n, bi in finden(sc, cast):
        for i, q in enumerate(frei):
            if q is not None and all((q - f.base).length > 1.5 for f in figs): break
        else: break
        frei[i] = None; d = Ding(); d.name, d.beat, d.base = n, bi, q; d.seed = len(out) * 1.7
        d.root = empty('ding_' + n, q); d.root.rotation_euler.z = (-1 if q.x > 0 else 1) * .9 + (.25 if q.x > 0 else -.25)
        d.h, d.lebt = DINGE[n][0](d.root); out[n] = d
    return out

def handding(name, parent, gross):
    """Kleines Modell fuer die Hand oder auf den Kopf: groesste Seite = gross, steht auf z=0 von parent"""
    global tisch; alt, tisch = tisch, lambda p: 0; r = empty('hd_' + name, (0, 0, 0), parent)
    try: k = empty('hdk', (0, 0, 0), r); DINGE[name][0](k) if name in DINGE else prop(name, k)
    finally: tisch = alt
    bpy.context.view_layer.update(); Mi = r.matrix_world.inverted(); P = [Mi @ o.matrix_world @ Vector(c) for o in k.children_recursive if o.type == 'MESH' for c in o.bound_box]
    lo, hi = [Vector([f(q[i] for q in P) for i in range(3)]) for f in (min, max)]; s = gross / max(hi - lo); k.scale = k.scale * s; k.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)) * s; r['h'] = (hi.z - lo.z) * s; return r

def wippen(dinge, T):
    for d in dinge.values():
        if d.lebt: d.root.location.z = d.base.z + abs(sin(T * 2.2 + d.seed)) * .06; d.root.rotation_euler.y = sin(T * 1.3 + d.seed) * .04
