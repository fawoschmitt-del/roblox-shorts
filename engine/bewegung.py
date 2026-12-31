"""Bewegungen der Figuren. ziel() = welche Haltung soll die Figur zur Zeit T haben, haltung() = weiche Cartoon-Bewegung daraus
(kurz ausholen, ueberschwingen, Haende und Kopf kommen spaeter an), anwenden() = Figur stellen.
Alles haengt nur von T ab, damit jedes Bild einzeln auf einem anderen Rechner gerendert werden kann.
Haende: o = Abstand nach aussen von der Koerpermitte, y = -vorne, z = Hoehe ueber der Huefte (Schulter 1.11)."""
from lib import *
import zlib, numpy as np

NULL = dict(x=0, y=0, dreh=0, ox=0, z=0, yaw=0, roll=0, sq=0, hx=0, hy=0, h=0, rx=0, ry=0, rz=0, nx=0, ny=0, nz=0, nk=0, lo=.93, ly=-.08, lz=.14, ro=.93, ry_=-.08, rz_=.14, frei=0,
            ax=0, ay=0, az=0, ar=0, bx=0, by=0, bz=0, br=0, es=1, eh=1, gx=0, gz=0, bu=0, bt=0, sm=1, mo=0, mw=1, hap=0)
KEYS = list(NULL); SPAET = {'nx', 'ny', 'nz', 'nk', 'lo', 'ly', 'lz', 'ro', 'ry_', 'rz_'}; GESICHT = {'es', 'eh', 'gx', 'gz', 'bu', 'bt', 'sm', 'mo', 'mw', 'hap', 'frei'}
DT, VOR, N = 1 / 60, 6, 30
def _kern(w, z, a):
    t = np.arange(N + 1) * DT + DT / 2; wd = w * math.sqrt(1 - z * z); k = np.exp(-z * w * t) * np.sin(wd * t); k /= k.sum(); g = np.zeros(VOR + N + 1); g[VOR:] = k * (1 + a); g[:N + 1] -= k * a; return g
_K = [_kern(22, .5, .13), _kern(17, .45, .16), _kern(34, .7, 0)]; _E = np.zeros(VOR + N + 1); _E[VOR] = 1
GEW = np.stack([_E if k in ('x', 'y', 'dreh') else _K[1] if k in SPAET else _K[2] if k in GESICHT else _K[0] for k in KEYS], 1)
ZEITEN = [(VOR - j) * DT for j in range(VOR + N + 1)]

def rnd(*a): return (zlib.crc32(repr(a).encode()) % 1000) / 999
def hand(p, wer, o, y, z):
    if wer in 'lb': p['lo'], p['ly'], p['lz'] = o, y, z
    if wer in 'rb': p['ro'], p['ry_'], p['rz_'] = o, y, z
def gesicht(p, **k): p.update(k)
def fuss(p, i, x=0, y=0, z=0, r=0):
    n = 'ab'[i]; p[n + 'x'] += x; p[n + 'y'] += y; p[n + 'z'] += z; p[n + 'r'] += r
def huepf(p, u, per, hoch):
    """Hocke, Absprung, Landung. Gibt zurueck, wie weit oben die Figur ist (0..1)"""
    v = (u % per) / per; c = sin(v / .24 * pi) if v < .24 else 0; w = (v - .24) / .56; luft = 4 * w * (1 - w) if 0 < w < 1 else 0; c2 = sin((v - .8) / .2 * pi) if v > .8 else 0
    p['z'] += hoch * luft; p['h'] -= .34 * c + .3 * c2; p['sq'] += .1 * luft - .12 * c - .13 * c2
    for i in (0, 1): fuss(p, i, (-.08, .08)[i] * luft, .22 * luft, .2 * luft, .5 * luft)
    return luft

def seite(p, w, k=1, wer='b'):
    """Haende aus der Mitte vor dem Bauch zur Seite schwenken (Winkel w)"""
    w = max(-1.0, min(1.0, w)) * k
    for n, sx, a, b in (('l', -1, 'lo', 'ly'), ('r', 1, 'ro', 'ry_')):
        if wer in ('b', n): x, y = sx * p[a], p[b]; p[a], p[b] = sx * (x * cos(w) - y * sin(w)), x * sin(w) + y * cos(w)
def drehen(f, p, w, teil, grenze=.62):
    """Dreht den Koerper Richtung Ziel, aber nie so weit, dass man das Gesicht nicht mehr sieht. Gibt den Restwinkel fuer die Haende zurueck."""
    neu = max(-grenze, min(grenze, f.rot0 + p['yaw'] + teil * w)) - f.rot0; p['yaw'] = neu; return w - neu

# ---------------------------------------------------------------- Aktionen: (f, p, u = Sekunden seit Beginn, T, w = Winkel zum Ziel, hz = Hoehe zum Ziel)
def jump(f, p, u, T, w, hz):
    l = huepf(p, u, .86, (1.0, .75)[int(u / .86) % 2]); hand(p, 'b', 1.0 + .25 * l, .4 - .6 * l, .35 + 1.65 * l); gesicht(p, mo=.45 + .5 * l, hap=1 if l > .3 else 0, sm=1.3, bu=.08)
def cheer(f, p, u, T, w, hz):
    i = int(u / .76) % 4; v = (u % .76) / .76; gesicht(p, mo=.9, mw=1.15, hap=1, sm=1.4, bu=.08); p['nx'] = -.16
    if i in (0, 2): l = huepf(p, u, .76, .85); hand(p, 'b', 1.28, -.2, 1.35 + .75 * l)
    else:
        k = sin(v * pi) ** 2; a, b = ('r', 'l') if i == 1 else ('l', 'r'); s = 1 if i == 1 else -1; hand(p, a, 1.12, -.45, 1.0 + 1.05 * k); hand(p, b, .8, -.35, .55)
        p['ry'] = -.16 * s * k; p['hx'] = .12 * s; p['h'] -= .1 * (1 - k); fuss(p, 0 if s > 0 else 1, 0, .1, .3 * k, .3 * k)
def laugh(f, p, u, T, w, hz):
    q = sin(T * 15); v = u % 2.5; g = ss(.85, 1.1, v) * (1 - ss(2.05, 2.4, v)); p['h'] -= .05 + .05 * q + .16 * g; p['sq'] += .025 * q
    p['rx'] = lerp(-.24, .42, g) + .03 * q; p['nx'] = lerp(-.24, -.3, g) + .05 * q; p['ny'] = .1 * sin(T * 2.2); hand(p, 'l', .28, -.66, .52 + .04 * q)
    s = abs(sin(T * 7.5)); hand(p, 'r', lerp(.35, .62, g), lerp(-.68, -.8, g), lerp(.62, .02 + .4 * s, g)); gesicht(p, mo=.72 + .25 * abs(q), mw=1.25, hap=1, sm=1.4, bu=.07)
def cry(f, p, u, T, w, hz):
    v = u % 2.4; g = ss(1.0, 1.25, v) * (1 - ss(2.1, 2.35, v)); q = sin(T * 10); p['h'] -= .1 + .05 * abs(q); p['rx'] = lerp(.12, -.12, g); p['nx'] = lerp(.12, -.28, g) + .04 * q; p['nz'] = .1 * sin(T * 5)
    m = MUND(f); hand(p, 'l', lerp(.7, 1.05, g), lerp(-.66, -.2, g), lerp(m + .1 * q, .3 + .05 * q, g)); hand(p, 'r', lerp(.7, 1.05, g), lerp(-.66, -.2, g), lerp(m - .1 * q, .3 - .05 * q, g)); p['frei'] = 1 - g
    gesicht(p, mo=lerp(.45 + .1 * q, 1, g), mw=lerp(1, 1.3, g), sm=-1.2, bt=-.55, bu=.04, eh=lerp(.85, .35, g))
def angry(f, p, u, T, w, hz):
    i = int(u / .42); v = (u % .42) / .42; k = sin(v * pi); wut = i % 5 == 4; fuss(p, i % 2, 0, -.08 * k, .34 * k, -.2 * k); p['h'] -= .1 * (1 - k); p['hx'] = (.09, -.09)[i % 2] * k; p['rx'] = .17; p['nx'] = .05; p['nz'] = .05 * sin(T * 30)
    z = .3 + .06 * sin(T * 26); hand(p, 'b', 1.08, -.38, z + (1.35 * k if wut else 0)); gesicht(p, bt=.55, bu=-.045, sm=-1.1, eh=.9, mo=.55 if wut else 0, mw=1.2); p['sq'] += .02 * sin(T * 26)
def shock(f, p, u, T, w, hz):
    k = sin(u / .34 * pi) if u < .34 else 0; g = ss(1.15, 1.4, u); z = .015 * sin(T * 34); p['z'] += .5 * k; p['sq'] += .16 * k; p['hy'] = .16 * ss(0, .2, u) * (1 - g); p['rx'] = lerp(-.2, .1, g); p['nk'] = lerp(.05, .1, g); p['h'] -= .06
    if k: fuss(p, 0, -.12, .1, .1); fuss(p, 1, .12, .1, .1)
    hand(p, 'b', lerp(1.32, HALB(f) + .3, g) + z, lerp(-.4, -.3, g), lerp(1.3, MUND(f) - .05, g)); gesicht(p, es=1.25, eh=1.12, bu=.15, mo=1, mw=.8, sm=.3)
def panic(f, p, u, T, w, hz):
    q = T * 14 + f.seed; p['x'] += .2 * sin(T * 3.1 + f.seed) * f.size; p['yaw'] += .3 * cos(T * 3.1 + f.seed); p['rx'] = .06; p['nz'] = .25 * sin(T * 9); p['nx'] = -.08; p['h'] -= .05 + .05 * sin(q * 2)
    for i in (0, 1): c = sin(q + i * pi); fuss(p, i, 0, .25 * cos(q + i * pi), .42 * max(0, c), .5 * max(0, c))
    hand(p, 'l', 1.25 + .15 * sin(T * 17), -.05 + .25 * sin(T * 13), 1.75 + .32 * sin(T * 16)); hand(p, 'r', 1.25 - .15 * sin(T * 17), -.05 - .25 * sin(T * 13), 1.75 - .32 * sin(T * 16))
    gesicht(p, mo=.95, mw=1.25, sm=-1, bt=-.45, bu=.11, es=1.1)
def scared(f, p, u, T, w, hz):
    z = sin(T * 38); i = int((T + f.seed) / .55); r = rnd(f.name, i) * 2 - 1; p['h'] -= .24 + .015 * z; p['hx'] = .03 * z; p['rx'] = .1; p['nk'] = -.05; p['nz'] = .4 * r; p['gx'] = .05 * r; p['nx'] = -.05
    fuss(p, 0, .1); fuss(p, 1, -.1); hand(p, 'b', .27 + .02 * z, -.7, .88 + .03 * z); gesicht(p, mo=.42, mw=1.35, sm=-1, bt=-.5, bu=.08, es=1.12)
def sad(f, p, u, T, w, hz):
    v = u % 1.7; k = sin((v - .9) / .5 * pi) if .9 < v < 1.4 else 0; p['h'] -= .05; p['rx'] = .2; p['nx'] = .22; p['nz'] = .12 * sin(T * 1.6); p['hx'] = .07 * sin(T * 1.6); hand(p, 'b', .9, -.28 + .04 * sin(T * 1.6), .13)
    fuss(p, 1, 0, .2 * (1 if .7 < v < .95 else 0) - .4 * k, .12 * k); gesicht(p, sm=-1.1, bt=-.5, bu=.03, eh=.72, gz=-.035)
def point(f, p, u, T, w, hz):
    r = drehen(f, p, w, .45); a, b = ('r', 'l') if r >= 0 else ('l', 'r'); hol = 1 - ss(.1, .2, u); j = .16 * max(0, sin((u - .5) * 9)) if u > .5 else 0; L = 1.12 - j
    v = Vector((abs(sin(r)) * .9 + .06, -cos(r), max(-.55, min(.6, hz)))).normalized() * L; z = Vector((.8, -.05, 1.0)) if hol > .5 else Vector((.8, 0, SCHULTER)) + v
    hand(p, a, *z); hand(p, b, .74, -.1, .42); p['rx'] = lerp(.16, -.12, hol); p['rz'] = (.3 if a == 'l' else -.3) * (1 - 2 * hol) * -1 * .5; p['h'] -= .05; gesicht(p, bu=.05, bt=.12)
def wave(f, p, u, T, w, hz):
    q = sin(T * 11); hand(p, 'r', 1.2 + .3 * q, -.3, 1.95 - .08 * abs(q)); p['ry'] = -.1 + .03 * q; p['hx'] = -.06; p['h'] -= .03 * abs(q); p['ny'] = .1; gesicht(p, sm=1.3, bu=.05)
def look_up(f, p, u, T, w, hz):
    p['nx'] = -.42; p['rx'] = -.14; p['nz'] = .16 * sin(T * 1.8); hand(p, 'b', 1.0, -.1, .2); gesicht(p, gz=.05, mo=.35, mw=.75, bu=.1)
def dance(f, p, u, T, w, hz):
    q = sin(u * 2 * pi / .6); c = cos(u * 2 * pi / .6); i = int(u / 1.8) % 3; p['h'] -= .1 + .08 * abs(c); gesicht(p, hap=1, mo=.55, mw=1.15, sm=1.4); p['nz'] = .1 * c
    if i == 0: p['hx'] = -.2 * q; p['ry'] = .12 * q; y = -.62 if c > 0 else -.1; hand(p, 'l', .55 - .62 * q, y, .28); hand(p, 'r', .55 + .62 * q, y, .28)             # Floss
    elif i == 1: k = .5 + .5 * q; hand(p, 'r', lerp(-.1, 1.15, k), lerp(-.72, -.45, k), lerp(.35, 2.0, k)); hand(p, 'l', .74, -.1, .42); p['hx'] = .16 * q; p['ry'] = -.1 * q; p['nz'] = .25 * q       # Disco
    else: l = abs(q); p['z'] += .22 * l; hand(p, 'l', 1.15 - .25 * q, -.3, 1.95 + .1 * q); hand(p, 'r', 1.15 + .25 * q, -.3, 1.95 - .1 * q); p['ry'] = .14 * q; fuss(p, 0, 0, 0, .25 * max(0, q)); fuss(p, 1, 0, 0, .25 * max(0, -q))
def think(f, p, u, T, w, hz):
    hand(p, 'r', .2, VORN(f) + .02, MUND(f) - .42 + .03 * sin(T * 8)); hand(p, 'l', -.05, -.6, .5); p['ny'] = .16; p['nx'] = -.1; p['nz'] = .16 + .14 * sin(T * 1.3); p['hx'] = .07 * sin(T * 1.3); p['frei'] = 1; fuss(p, 0, 0, 0, 0, -.35 * max(0, sin(T * 9)))
    gesicht(p, gx=.05, gz=.055, bu=.07, bt=.1, sm=-.35)
def eat(f, p, u, T, w, hz):
    v = (u % .95) / .95; k = ss(.05, .22, v) * (1 - ss(.38, .55, v)); hand(p, 'r', lerp(.62, .3, k), lerp(-.72, VORN(f) - .12, k), lerp(.55, MUND(f) - .7, k)); hand(p, 'l', .55, -.62, .5); p['frei'] = 1; kau = v > .4
    p['nx'] = .16 * k; p['rx'] = .06 * k; p['h'] -= .04 * abs(sin(T * 9)); p['ny'] = 0 if not kau else .08 * sin(T * 9); gesicht(p, mo=.25 + .22 * sin(T * 17) if kau else .95, mw=1.1, hap=1 if kau else 0, sm=1.2, bu=.07)
def slip(f, p, u, T, w, hz):
    v = u % 2.1; c = ss(0, .3, v) * (1 - ss(1.45, 1.85, v)); sp = sin(min(1, v / .42) * pi); p['roll'] += pi / 2 * c * f.seite; p['z'] += 1.05 * c + 1.0 * sp; p['ox'] -= .95 * c * f.seite; q = sin(T * 17)
    for i in (0, 1): fuss(p, i, 0, (.45 * sin(T * 17 + i * pi)) * c - .3 * sp, .3 * c, -.4 * sp)
    hand(p, 'l', 1.25, -.3 + .3 * q, 1.5 + .4 * q); hand(p, 'r', 1.25, -.3 - .3 * q, 1.5 - .4 * q); gesicht(p, bu=.13, bt=-.3, mo=.95 if v < 1 else .25, sm=-1, es=1.2)
def snore(f, p, u, T, w, hz): p['nx'] = .2 + .06 * sin(T * 2.4)
def wobble(f, p, u, T, w, hz):
    q = sin(T * 6.5); p['ry'] = .2 * q; p['hx'] = .13 * q; p['nz'] = .15 * sin(T * 3); p['ny'] = -.14 * q; hand(p, 'l', 1.25, -.25, .85 + .35 * q); hand(p, 'r', 1.25, -.25, .85 - .35 * q); fuss(p, 0, 0, 0, .2 * max(0, q)); fuss(p, 1, 0, 0, .2 * max(0, -q))
    gesicht(p, sm=-.5, bt=-.3, bu=.06, gx=.045 * (1 if sin(T * 3) > 0 else -1))
def facepalm(f, p, u, T, w, hz):
    k = ss(.18, .28, u); zieh = ss(.7, 1.8, u); hand(p, 'r', lerp(1.05, .1, k), lerp(-.7, VORN(f) - .02, k), lerp(1.5, STIRN(f) - .3 * zieh * f.hs, k)); p['nx'] = lerp(-.12, .2, k); p['nz'] = .1 * sin(u * 4.5) * k; p['rx'] = .1 * k; p['h'] -= .07 * k; p['frei'] = 1
    gesicht(p, sm=-.9, bt=-.15, eh=lerp(1, .12, k))
def flap(f, p, u, T, w, hz):
    q = sin(T * 13); hand(p, 'b', 1.4, -.15, 1.1 + .75 * q); p['h'] += .03 * q; p['rx'] = .12; p['nx'] = -.12; gesicht(p, mo=.6, sm=1.2, bu=.1)
    for i in (0, 1): fuss(p, i, 0, .28 * sin(T * 11 + i * pi), .12 + .1 * sin(T * 11 + i * pi), .3)
def spin(f, p, u, T, w, hz): p['dreh'] = 4 * pi * ss(.12, 1.15, u); k = ss(.1, .3, u) * (1 - ss(1.0, 1.3, u)); hand(p, 'b', .95 + .45 * k, -.1, .2 + .95 * k); p['z'] += .3 * k; gesicht(p, mo=.6 * k)
def nod(f, p, u, T, w, hz): q = sin(u * 8.5) * math.exp(-u * .55); p['nx'] = .3 * q + .04; p['rx'] = .06 + .06 * q; p['h'] -= .06 * abs(q)
def shake(f, p, u, T, w, hz):
    q = sin(u * 10.5) * math.exp(-u * .45); p['nz'] = .5 * q; p['rz'] = -.14 * q; hand(p, 'b', .5 + .38 * abs(sin(u * 5.2)), -.72, .72); gesicht(p, sm=-.7, bt=.12)
def shrug(f, p, u, T, w, hz):
    k = .8 + .2 * sin(u * 3); hand(p, 'b', 1.1 + .06 * k, -.5, .95 * k + .05); p['nk'] = -.06 * k; p['ny'] = .2; p['hx'] = .06; gesicht(p, bu=.12, sm=-.4)
def hips(f, p, u, T, w, hz): hand(p, 'b', .74, -.12, .42); p['rx'] = -.05; p['nx'] = .06; p['hx'] = .1; fuss(p, 0, 0, -.1, 0, -.4 * max(0, sin(T * 10))); gesicht(p, bt=.35, bu=-.02, sm=-.7)
def crossed(f, p, u, T, w, hz): hand(p, 'l', -.2, -.6, .72); hand(p, 'r', -.12, -.72, .6); p['rx'] = -.06; p['ny'] = .1; p['hx'] = -.08; fuss(p, 1, 0, -.1, 0, -.4 * max(0, sin(T * 10))); gesicht(p, bt=.3, bu=-.02, sm=-.6)
def clap(f, p, u, T, w, hz): k = abs(sin(T * 11)); hand(p, 'b', .22 + .4 * k, -.72, .95); p['h'] -= .05 * k; p['ny'] = .08 * sin(T * 5.5); gesicht(p, hap=1, mo=.5, sm=1.3)
def brag(f, p, u, T, w, hz): k = .5 + .5 * sin(u * 8); hand(p, 'r', .16, -.5 - .16 * k, .78); hand(p, 'l', .74, -.1, .42); p['rx'] = -.16; p['nx'] = -.12; p['ny'] = -.12; p['h'] += .0; p['nk'] = .05; gesicht(p, sm=1.4, bu=.06, eh=.7)
def tap(f, p, u, T, w, hz): point(f, p, .3, T, w, hz); k = abs(sin(u * 9)); n = 'l' if w < 0 else 'r'; p['ly' if n == 'l' else 'ry_'] += .3 * k; p['bu'] = .08; p['ny'] = .15
def push(f, p, u, T, w, hz):
    k = ss(.22, .34, u) * (1 - ss(.75, 1.05, u)); r = drehen(f, p, w, .8, .8); hand(p, 'b', .42, lerp(-.35, -1.02, k), .95); seite(p, r, k); p['rx'] = lerp(-.14, .32, k); p['hy'] = -.25 * k; fuss(p, 1, 0, -.35 * k, 0); gesicht(p, bt=.4, mo=.5 * k, sm=.6)
def geschubst(f, p, u, T, w, hz):
    k = math.exp(-u * 2.2); drehen(f, p, w, .3); p['rx'] = -.42 * k; p['hy'] = .15 * k; p['z'] += .28 * max(0, sin(u / .35 * pi)) if u < .35 else 0; hand(p, 'b', 1.25, -.75 * k - .1, 1.0 + .3 * sin(T * 16) * k); gesicht(p, mo=.9, es=1.2, bu=.14, sm=-.6)
def hug(f, p, u, T, w, hz): r = drehen(f, p, w, .85, .8); hand(p, 'b', .5, -.98, .85); seite(p, r); p['rx'] = .14; p['ny'] = .2; p['hx'] = .05 * sin(T * 4); gesicht(p, hap=1, sm=1.4)
def give(f, p, u, T, w, hz): r = drehen(f, p, w, .5); k = ss(.05, .3, u); hand(p, 'r', .55, lerp(-.6, -1.0, k), .85 + .3 * max(-.6, min(.6, hz))); seite(p, r, k, 'r'); p['rx'] = .14 * k; p['nx'] = .05; gesicht(p, sm=1.2, bu=.05)
def put(f, p, u, T, w, hz):
    k = ss(.05, .4, u) * (1 - ss(1.0, 1.4, u)); r = drehen(f, p, w, .7, .7); hand(p, 'b', .38, -.98 * k - .4 * (1 - k), .75 + max(-.6, min(.75, hz * .9)) * k); seite(p, r, k); p['rx'] = .2 * k; p['h'] -= .08 * k; gesicht(p, sm=1.2)
def carry(f, p, u, T, w, hz): hand(p, 'b', .42, -.82, .62); p['rx'] = -.08; p['h'] -= .05
def idle(f, p, u, T, w, hz): pass
talk = idle
def walk(f, p, u, T, w, hz, v=8.5, A=.36, hub=.18, rx=.07):
    q = T * v + f.seed; p['h'] -= .06 + .035 * cos(2 * q); p['rx'] = rx; p['ry'] = .05 * sin(q); p['nz'] = .05 * sin(q); wer = 'l'
    for i in (0, 1):
        c, s = cos(q + i * pi), sin(q + i * pi); fuss(p, i, 0, A * c, hub * max(0, s), .55 * max(0, s) * (A / .55)); hand(p, 'lr'[i], .84, .5 * c * A / .36 * -1 * .7 - .12, (.3 if A < .5 else .62) + .22 * abs(c))
def run(f, p, u, T, w, hz): walk(f, p, u, T, w, hz, 14.5, .55, .46, .28); p['z'] += .1 * abs(sin(T * 14.5 + f.seed)); p['nx'] = -.14
AKT = {n: o for n, o in list(globals().items()) if callable(o) and getattr(o, '__code__', None) and o.__code__.co_varnames[:6] == ('f', 'p', 'u', 'T', 'w', 'hz')}
KOPF = {'nod', 'shake', 'look_up', 'snore', 'sad'}               # nur Kopf und Koerper: die Haende duerfen beim Sprechen mitreden
RUHE = {'idle', 'talk'}
def MUND(f): return TOR + .02 + .31 * f.hs
def STIRN(f): return TOR + .02 + .86 * f.hs
def VORN(f): return -.47 * f.hs - .27
def HALB(f): return .5 * f.hs

def reden(f, p, u, T, nr, laut, kopf):
    """Gesten beim Sprechen: alle 0.8 s eine andere, betont mit der Lautstaerke"""
    i = int(u / .8); g = int(rnd(f.name, nr, i) * 5.99); l = laut; p['h'] -= .05 * l; p['sq'] += .035 * l; p['rx'] += .07; p['hx'] += .07 * (1 if i % 2 else -1); p['nz'] += .08 * (rnd(i, nr) * 2 - 1); p['ny'] += .12 * (rnd(nr, i, 1) * 2 - 1)
    if not kopf: p['nx'] += .05 - .14 * l
    p['bu'] += .08 * l; hoch = .22 * l
    if g == 0: hand(p, 'b', .82, -.72, .72 + hoch)
    elif g == 1: hand(p, 'r', .85, -.6, 1.35 + hoch); hand(p, 'l', .74, -.1, .42)
    elif g == 2: hand(p, 'r', .2, -.62, .74); hand(p, 'l', .9, -.5, .55 + hoch)
    elif g == 3: hand(p, 'b', 1.2, -.45, .82 + hoch)
    elif g == 4: hand(p, 'l', .8, -.75, .95 + hoch); hand(p, 'r', .9, -.2, .3)
    else: hand(p, 'r', .7, -.85, .8 + hoch); hand(p, 'l', .9, -.2, .3)

def ziel(f, T, q, now, blick, rede, haelt):
    """q = Zustand, now = [(Aktion, u, Winkel, Hoehe)], blick = (Winkel, Hoehe, Anteil Koerper) oder None, rede = (u, Nummer, Lautstaerke) oder None"""
    p = dict(NULL); s = f.seed; p['x'], p['y'] = q['px'], q['py']; a = sin(T * 2.3 + s); b = sin(T * .9 + s * 2)
    p['h'] = -.02 + .014 * a; p['sq'] = .012 * a; p['hx'] = .06 * b; p['ry'] = -.03 * b; p['ny'] = .04 * b; p['nx'] = .03 * sin(T * 1.7 + s); hand(p, 'l', .95, -.1 + .05 * b, .15 + .02 * a); hand(p, 'r', .95, -.1 - .05 * b, .15 + .02 * a)
    i = int((T + s) / 1.4); p['gx'] = .035 * (rnd(f.name, i) * 2 - 1); p['yaw'] = q['turn']
    if haelt: hand(p, 'r', .78, -.68, .5 + .02 * a)
    if q['fly']:
        for i in (0, 1): fuss(p, i, 0, .16 + .14 * sin(T * 3 + i * 2.2 + s), .1 + .08 * sin(T * 3 + i * 2.2 + s), .5)
        hand(p, 'b', 1.15, -.2, .75 + .12 * sin(T * 3 + s))
    if blick:
        w, hz, kp = blick; w = max(-.95 - f.rot0, min(.95 - f.rot0, w)); p['yaw'] += kp * w; r = max(-.6, min(.6, w * (1 - kp))); p['nz'] += .8 * r; p['nx'] -= max(-.24, min(.42, hz * .7)); p['gx'] = .05 * max(-1, min(1, r * 2)); p['gz'] = .04 * max(-1, min(1, hz * 1.5))
    namen = {n for n, *_ in now}; gehen = q['geh']
    if q['old']: p['rx'] += .26; p['nx'] -= .16; p['h'] -= .1; hand(p, 'r', .98, -.62, .28 + .03 * sin(T * 9)); hand(p, 'l', .55, .3, .3); p['nz'] += .03 * sin(T * 13)
    if gehen:
        w = (gehen[0] - f.rot0 + pi) % (2 * pi) - pi; p['yaw'] = w * .9; (run if gehen[1] else walk)(f, p, 1, T, 0, 0); p['nx'] += .0
    if rede and not (namen - KOPF - RUHE) and not gehen: reden(f, p, rede[0], T, rede[1], rede[2], bool(namen & KOPF))
    for n, u, w, hz in now:
        if n in AKT and not (gehen and n in ('walk', 'run')): AKT[n](f, p, u, T, w, hz)
    if rede and namen - KOPF - RUHE: p['nx'] -= .08 * rede[2]; p['h'] -= .03 * rede[2]; p['sq'] += .03 * rede[2]
    if haelt and not namen & {'eat', 'give', 'put', 'cheer', 'jump', 'wave', 'dance', 'panic', 'slip', 'carry', 'point', 'push', 'hug'}: hand(p, 'r', .82, -.66, max(.45, min(p['rz_'], .72)))
    if q['freeze'] is not None:                                   # mitten in der Bewegung erwischt
        if not namen - RUHE and not gehen: run(f, p, 1, 1.13 - f.seed / 14.5, 0, 0); p['z'] = 0; hand(p, 'r', 1.15, -.35, 1.75)
        gesicht(p, es=1.22, eh=1.1, bu=.15, bt=-.2, mo=.8, mw=.85, sm=-.6, hap=0, gx=0, gz=0); p['frei'] = 0
    if q['fall']: fl = q['fall']; p['roll'] += pi / 2 * fl * f.seite; p['z'] = p['z'] * (1 - fl) + 1.08 * fl; p['ox'] -= 1.35 * f.seite * fl; p['yaw'] *= 1 - fl; p['h'] *= 1 - fl
    if q['sleep'] is not None: hand(p, 'b', .95, -.25, .25); gesicht(p, mo=.3 + .25 * sin(T * 2.4), eh=.1, sm=.3, bt=-.1)
    return p

def haltung(ziele):
    """ziele: ziel() zu allen ZEITEN. Ergebnis: gefederte Haltung"""
    return dict(zip(KEYS, (np.array([[z[k] for k in KEYS] for z in ziele]) * GEW).sum(0)))

def stellen(f, p, q):
    """Koerper und Kopf, noch ohne Arme und Beine"""
    g = f.size * q['m']; s = max(-.25, min(.3, p['sq'])); f.root.scale = (g * (1 - .5 * s), g * (1 - .5 * s), g * (1 + s)); z = max(0, p['z']) if q['fall'] < .5 else p['z']
    f.root.location = f.base + Vector((p['x'] + p['ox'] * g, p['y'], z * g)); f.root.rotation_euler = (0, p['roll'], f.rot0 + p['yaw'] + p['dreh'])
    H = max(.5, LEG * q['h'] + p['h']); f.hip.location = (p['hx'], p['hy'], H); f.hip.rotation_euler = (p['rx'], p['ry'], p['rz']); f.becken.location = f.hip.location; f.becken.rotation_euler = (p['rx'] * .35, p['ry'] * .5, p['rz'] * .5)
    f.head.location = (0, 0, TOR + .02 + p['nk']); f.head.rotation_euler = (p['nx'], p['ny'], p['nz'])
    for i, n in enumerate('ab'): bein_zu(f, i, (p['hx'] + (-.3, .3)[i], p['hy'], H), ((-.3, .3)[i] + p[n + 'x'], p[n + 'y'], max(0, p[n + 'z'])), p[n + 'r'], q['h'])
def arme(f, p, andere):
    """Haende setzen: nicht vors eigene Gesicht und nicht durch andere Figuren. andere: [(Mitte, Radius, Oberkante)]"""
    M = f.root.matrix_basis @ f.hip.matrix_basis; Mi = M.inverted_safe(); frei = max(0, min(1, p['frei'])); rand = HALB(f) + .3
    for i, (o, y, z) in enumerate(((p['lo'], p['ly'], p['lz']), (p['ro'], p['ry_'], p['rz_']))):
        sx = (-1, 1)[i]
        if z > TOR - .2 and y < .1 and o < rand: o = lerp(rand, o, max(frei, 1 - ss(TOR - .2, TOR + .05, z)))
        w = M @ Vector((sx * o, y, z)); alt = w.copy()
        for c, r, oben in andere:
            d = Vector((w.x - c.x, w.y - c.y)); r2 = r + .27 * f.root.scale.x
            if w.z < oben and d.length < r2: e = (f.root.location - c).xy.normalized(); k = d.dot(e); e *= math.sqrt(max(0, k * k - d.length_squared + r2 * r2)) - k; w.x += e.x; w.y += e.y       # zurueck zur eigenen Seite, ohne Sprung
        arm_zu(f, i, Mi @ w if w != alt else (sx * o, y, z))
    hq = f.hip.rotation_euler.to_quaternion()
    for i in (0, 1): f.hand[i].rotation_mode = 'QUATERNION'; f.hand[i].rotation_quaternion = (hq @ f.fore[i].rotation_quaternion).inverted()       # Dinge in der Hand bleiben aufrecht
def mimik(f, p, T, laut, form, wach=True):
    """Augen, Brauen, Mund. laut = Lautstaerke oder None (spricht nicht), form = Breite der Silbe. Das Gefuehl bleibt auch beim Sprechen."""
    u = (T + f.seed * .77) % 2.9; bl = 1 - .93 * math.exp(-((u - 1.4) / .05) ** 2) if wach else 1; hap = p['hap'] > .5
    for i, e in enumerate(f.eyes):
        e.location = ((-.2, .2)[i] + p['gx'], -.475, .58 + p['gz']); e.scale = (.01,) * 3 if hap else (p['es'], 1, p['es'] * p['eh'] * bl); f.lach[i].scale = (1, 1, 1) if hap else (.01,) * 3
    for b, sx in zip(f.brows, (-1, 1)): b.location.z = .78 + p['bu']; b.rotation_euler.y = -sx * p['bt']      # bt > 0 = wuetend, < 0 = traurig
    o = max(0, min(1, p['mo'] if laut is None else max(laut, .35 * p['mo'] if laut > .1 else 0))); w = p['mw'] * (form if laut is not None else 1); sm = p['sm'] * (.05 if f.flat and p['sm'] > 0 else 1); offen = o > .13; um = p['sm'] < -.75
    f.open.scale = (.37 * w, 1, (-1 if um else 1) * (.08 + .3 * o)) if offen else (.01,) * 3; f.open.location.z = (.37 if not um else .3 - .24 * o)
    f.mouth.scale = (.01,) * 3 if offen else (min(1.25, .9 + .2 * abs(sm)), 1, sm if abs(sm) > .04 else .04)
