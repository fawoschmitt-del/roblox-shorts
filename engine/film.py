"""Eine Szene rendern.  blender -b --factory-startup -P film.py -- <videoordner> <szene> anim|still"""
import bpy, sys, os, json, math, random, re, time, zlib
ENG = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ENG)
A = sys.argv[sys.argv.index('--') + 1:]; V, SI, MODE = os.path.abspath(A[0]), int(A[1]), A[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import orte, effekte, bewegung
from functools import lru_cache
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
    f.hold = look.get('hold'); f.key = key; f.base, f.rot0, f.size = Vector(loc), rotz, size; return f
CAST = {}
front = [k for k in SC['cast'] if POS.get(k, 'front') != 'back']; back = [k for k in SC['cast'] if POS.get(k) == 'back']
def row(keys, y, gap=.3):
    sz = [SIZE.get(k, ST['cast'][k]['look'].get('scale', 1)) for k in keys]; w = [max(1.0, 1.55 * s) + gap for s in sz]
    x = -sum(w) / 2
    for k, s, wi in zip(keys, sz, w):
        cx = x + wi / 2; x += wi; yv = y - .4 * (s < max(sz) - .2 and y == 0)        # Kleine stehen etwas weiter vorne
        p = POS.get(k, ''); cx += -1.2 if p == 'left' else 1.2 if p == 'right' else 0
        CAST[k] = make(k, ST['cast'][k]['look'], (cx, yv, 0), -.28 * (1 if cx > .1 else -1 if cx < -.1 else 0), s)
row(front, 0); row(back, INFO['back'], 1.5)
import dinge                                                    # Dinge aus dem Text (Kuh, Pizza ...) stehen in der Szene
PROPS = dinge.setzen(SC, ST['cast'], INFO, list(CAST.values()))
def _spec(bi): b = SC['beats'][bi]; return b.get('shot') or ('close' if b.get('say', 'narrator') in CAST else 'wide')
SEE = {d.beat: n for n, d in PROPS.items() if d.beat >= 0}   # erste Erwaehnung: Kamera zeigt das Ding
SK = ['f5c199', '8d5a3a', 'ffddb8', 'e0a878', '6f4630']; SH = dict(pink='f15fa6', red='e5484d', yellow='ffc928', white='f2f2f2', orange='ff8a3d', blue='43b7e8', purple='9a6be0'); SH = [h for n, h in SH.items() if n not in {c['look'].get('shirt') for k, c in ST['cast'].items() if k in SC['cast']}]   # Gruen traegt nur Max, und niemand traegt die Farbe einer Hauptfigur
HR = ['2a1b18', 'ff8a1f', 'f0c860', '6b3f22', '8c2f2f']; STY = ['bun', 'cap', 'long', 'slab', 'messy']
CROWD = []; (x0, x1), (y0, y1) = INFO['crowd']; y0 = min(max(y0, 1.7), y1 - .4)      # Statisten stehen klar hinter den Hauptfiguren
for i in range(SC.get('extras', 0)):
    for _ in range(40):
        p = (R.uniform(x0, x1), R.uniform(y0, y1))
        if all((p[0] - c.base.x) ** 2 + (p[1] - c.base.y) ** 2 > (2.6 if c in CROWD else 3.4) for c in CROWD + list(CAST.values()) + list(PROPS.values())): break
    j = R.randrange(100); s = SIZE.get('crowd', R.uniform(.82, 1.02))
    f = figure(f'p{i}', (*p, 0), R.uniform(-.4, .4), s, mat('sk' + SK[j % 5], SK[j % 5]), mat('sh' + SH[j % len(SH)], SH[j % len(SH)]),
               [mat('jeans', '35508f'), mat('dk', '3b3f4d'), mat('beige', 'd2a468')][j % 3], [WHITE, BLACK][j % 2], mat('hr' + HR[j % 5], HR[j % 5]), STY[j % 5])
    extras(f, [['glasses'], ['hood'], [], ['mustache'] if s > .9 else [], ['glasses', 'hood'], []][j % 6], mat('sh' + SH[j % len(SH)], SH[j % len(SH)]))
    f.base, f.rot0, f.size, f.hold, f.key = Vector((*p, 0)), f.root.rotation_euler.z, s, None, f'p{i}'; CROWD.append(f)
ALL = list(CAST.values()) + CROWD
for i, f in enumerate(ALL): f.seed = i * 1.37
def _namen(keys):                                                # welche Aktionen macht diese Figur in dieser Szene?
    return {a for b in SC['beats'] for q in ('act', 'then') for k, al in b.get(q, {}).items() if k in keys for a in re.sub(r'[:@]\S*', '', str(al)).split()} | {a for k in keys for a in str(SC.get('start', {}).get(k, '')).split()}
for k, f in CAST.items(): effekte.bauen(f, _namen({k}))
for f in CROWD: effekte.bauen(f, {a for a in _namen({'crowd'}) if a in effekte.DAUER or a in ('snore',)} if len(CROWD) <= 8 else set())

# ---------------------------------------------------------------- Bewegungen (Haltungen: bewegung.py)
def pop(u): return 1 - math.exp(-u * 14) * cos(u * 26)
GEHEN = {'to', 'enter', 'exit', 'back', 'away'}
PERSIST = {'grow', 'shrink', 'big', 'small', 'walk', 'run', 'fall', 'hide', 'show', 'turn'} | effekte.DAUER | GEHEN
for f in ALL: f.seite = -1 if f.base.x < 0 else 1
RAND = 4.3 if INFO['indoor'] else 6.5
def targets(who): return CROWD if who == 'crowd' else [CAST[who]] if who in CAST else []
from lesen import zeit, lesen
PLAN = []                                                          # alle Aktionen der Szene mit Zeiten: (Start, Ende, Figur, Aktion, Ziel)
for b in BEATS:
    sb = SC['beats'][b['beat']]
    for acts, t0 in ((sb.get('act', {}), b['t'] - .05), (sb.get('then', {}), b['t'] + b['d'] + .05)):
        for who, al in acts.items():
            for a, z, t in lesen(b, al, t0): PLAN += [(t - .6 if t == t0 < S0 + .5 and SI == 0 and a not in PERSIST else t, b['until'] + .1, f, a, CAST.get(z)) for f in targets(who)]   # ganz am Anfang schon mitten in der Bewegung
KOMMT = {}
for t, e, f, a, z in PLAN:
    if a in GEHEN and f not in KOMMT: KOMMT[f] = t if a == 'enter' else -99
def _setzen(q, a, u, t0, p, weg):
    if a == 'grow': q['h'] += .7 * p
    elif a == 'shrink': q['m'] *= lerp(1, .62, p)
    elif a == 'big': q['m'] *= lerp(1, 1.6, p)
    elif a == 'small': q['m'] *= lerp(1, .4, p)
    elif a in ('walk', 'run'): q['py'] -= weg
    elif a == 'fall': q['fall'] = ss(0, .35, u)
    elif a == 'hide': q['hid'] = True
    elif a == 'show': q['hid'] = False; q['conf'] = None
    elif a == 'turn': q['turn'] = pi * ss(0, .4, u)
    else: effekte.zustand(q, a, u, t0, p)
def _gehen(st, f, a, z, u):
    q = st[f]; x0, y0 = q['px'], q['py']; bx, by = f.base.x, f.base.y; weit = RAND * f.seite - bx
    if a == 'enter': x0, y0, x1, y1 = weit, 0, 0, 0
    elif a == 'exit': x1, y1 = weit, y0
    elif a == 'back': x1, y1 = 0, 0
    elif a == 'away': x1, y1 = x0 + 1.1 * f.seite * f.size, y0
    else:
        g = z or next(iter(CAST.values())); gx, gy = g.base.x + st[g]['px'], g.base.y + st[g]['py']; s = 1 if bx + x0 >= gx else -1
        x1, y1 = gx + s * (.72 * f.size * q['m'] + (1.35 if st[g]['freeze'] is not None else .72) * g.size * st[g]['m'] + .38) - bx, gy - .12 - by
    d = math.hypot(x1 - x0, y1 - y0); dauer = max(.3, min(1.15, d / 4.4)); k = ss(0, 1, u / dauer); q['px'], q['py'] = lerp(x0, x1, k), lerp(y0, y1, k)
    q['geh'] = (math.atan2(x1 - x0, -(y1 - y0)), d / dauer > 1.7) if u < dauer and d > .12 else None
@lru_cache(4096)
def stand(T):
    """(dauerhafte Zustaende, laufende kurze Aktionen) zur Zeit T"""
    st = {f: dict(h=1.0, m=1.0, px=RAND * f.seite - f.base.x if T < KOMMT.get(f, -99) else 0.0, py=0.0, geh=None, fall=0.0, hid=False, turn=0.0, **effekte.neu()) for f in ALL}; now = {f: [] for f in ALL}
    for who, al in SC.get('start', {}).items():                   # Zustand schon zu Beginn der Szene ("start": {"max": "fly"})
        for a in str(al).split():
            for f in targets(who): _setzen(st[f], a, 9.0, S0 - 9, 1.0, 0)
    for t0, ende, f, a, z in PLAN:
        if T < t0: continue
        u = T - t0
        if a in GEHEN: _gehen(st, f, a, z, u); continue
        _setzen(st[f], a, u, t0, pop(u), min(u, max(0, ende - .1 - t0)) * (1.2 if a == 'walk' else 2.8) * f.size)
        if a == 'push' and z and u > .3:                         # der Geschubste fliegt ein Stueck weg
            st[z]['px'] += .55 * (1 if z.base.x + st[z]['px'] > f.base.x + st[f]['px'] else -1) * ss(0, .3, u - .3)
            if u < 1.8: now[z].append(('geschubst', u - .3, f))
        if T < ende and (a not in PERSIST or a in ('walk', 'run')): now[f] = [x for x in now[f] if x[0] != a] + [(a, u, z)]     # zweimal ausrutschen: das zweite Mal zaehlt
    return st, now

def beat_at(T):
    for b in BEATS:
        if b['cut'] <= T < b['cut_end']: return b
    return BEATS[-1] if T >= BEATS[-1]['cut'] else BEATS[0]
def env(b, T):
    k = (T - b['t']) * 30; e = b['env']
    if k < 0 or k >= len(e) - 1: return 0
    i = int(k); return lerp(e[i], e[i + 1], k - i)
def silbe(b, T):                                                   # Mundbreite nach dem Vokal des Wortes
    w = next((w[0].lower() for w in b['words'] if w[1] <= T <= w[2] + .05), ''); v = next((c for c in w if c in 'aeiou'), ''); return dict(o=.62, u=.6, e=1.05, i=1.12, a=1.0).get(v, .9)
def ort(f, st): return f.base + Vector((st[f]['px'], st[f]['py'], st[f]['fly'] * f.size))
def kopfhoehe(f, st): q = st[f]; return .5 * f.size + st[f]['fly'] if q['ball'] or q['fall'] > .5 else (LEG * q['h'] + TOR + .5 * f.hs) * f.size * q['m'] + q['fly']
def zu(f, g, st):
    """Winkel und Hoehe von f zu g, gesehen von der Grundrichtung von f"""
    d = ort(g, st) - ort(f, st); w = math.atan2(d.x, -d.y) - f.rot0 - st[f]['turn']; w = (w + pi) % (2 * pi) - pi; return w, math.atan2(kopfhoehe(g, st) - kopfhoehe(f, st), max(.5, d.xy.length))
def sichtbar(f, st): return not (st[f]['hid'] or st[f]['conf'] is not None) and abs(ort(f, st).x) < RAND - .1
def ziel(f, T):
    st, now = stand(T); q = st[f]; b = beat_at(T); spk = CAST.get(b['say']); akt = SC['beats'][b['beat']].get('act', {}); rede = None; blick = None
    andere = [g for g in CAST.values() if g is not f and sichtbar(g, st)]
    if spk is f and b['t'] <= T <= b['t'] + b['d'] and q['freeze'] is None: rede = (T - b['t'], b['beat'] * 31 + SI, min(1, env(b, T) * 1.2))
    if q['sleep'] is None and not q['ball']:
        if spk and spk is not f: blick = (*zu(f, spk, st), .4)
        elif spk is f and andere and bewegung.rnd(f.key, b['beat'], int((T - b['cut']) / 1.2)) < .6: blick = (*zu(f, andere[0], st), .3)
        elif not spk:
            held = next((CAST[k] for k in akt if k in CAST and CAST[k] is not f and sichtbar(CAST[k], st)), None)
            if f in CROWD or f.key not in akt: held = held or CAST.get('max'); blick = (*zu(f, held, st), .3) if held and held is not f else None
    mach = [(a, u, *(zu(f, z, st) if z else zu(f, andere[0], st) if andere and a == 'point' else (-.5 * f.seite, .25))) for a, u, z in now[f]]
    return bewegung.ziel(f, T, q, mach, blick, rede, bool(greift(f, T)))

# Dinge in der Hand ("hand") und auf dem Kopf ("auf"): {"mom": "coat@coats"}, "" = wieder weg
TRAGEN = {'hand': {}, 'auf': {}}
for art, H_ in TRAGEN.items():
    for k, f in CAST.items():
        L = [(S0 - 9, f.hold)] if art == 'hand' and f.hold else []
        for b in BEATS:
            v = SC['beats'][b['beat']].get(art, {}).get(k)
            for tok in ([''] if v == '' else (v or '').split()): n, _, w = tok.partition('@'); L.append((zeit(b, w, b['cut'] - .5 if not w else b['t']), n))   # "coat@she @good" = nehmen bei she, loslassen bei good
        if L: H_[f] = [(t, dinge.handding(n, f.hand[1] if art == 'hand' else None, .62 if art == 'hand' else 2.2 if n == 'cereal' else 1.0) if n else None) for t, n in L]
def _traegt(art, f, T):
    r = (0, None)
    for t, o in TRAGEN[art].get(f, ()):
        if T >= t: r = (t, o)
    return r
def greift(f, T): return _traegt('hand', f, T)[1]
def tragen(st, T):
    for art, H_ in TRAGEN.items():
        for f, L in H_.items():
            t, o = _traegt(art, f, T); q = st[f]; weg = bool(not sichtbar(f, st) or q['ghost'] or q['ball'])
            for _, x in L:
                if x: hide(x, x is not o or weg)
            if not o or weg: continue
            u = T - t; k = pop(u) if u < 1.5 else 1
            if art == 'hand': o.scale = (max(.01, k),) * 3; o.location = (0, -.06, .1)
            else:                                                 # faellt von oben auf den Kopf oder den Eisblock
                g = f.size * q['m']; eis = q['freeze'] is not None; M = f.root.matrix_world if eis else f.head.matrix_world; sq = math.exp(-(u - .3) * 7) * sin((u - .3) * 24) * .25 if u > .3 else 0
                o.location = M @ Vector((0, -.1, LEG + TOR + 1.72 if eis else f.top - .22)) + Vector((0, 0, 3.2 * (1 - min(1, u / .3)) ** 1.5 * (u < .3))); o.rotation_euler = (0, f.root.rotation_euler.y + .05 * sin(T * 2.1), f.root.rotation_euler.z); g = max(g, min(.45, 2 * g)); o.scale = (g * (1 + .5 * sq), g * (1 + .5 * sq), g * (1 - sq))     # auf Winzlingen wirkt eine Katze gross
STAUB = {f: [ball('staub', .14, (0, 0, -9), effekte.durchsichtig('staub', 'f3ead9', .6, .9), None) for _ in range(6)] for f in CAST.values() if f in KOMMT or any(x[2] is f and x[3] in ('run', 'panic') for x in PLAN)}
def stauben(st, T):
    for f, L in STAUB.items():
        n = int(T / .09)
        for i, o in enumerate(L):
            te = (n - i) * .09; a = (T - te) / .54; s2, n2 = stand(te); lauf = s2[f]['geh'] and s2[f]['geh'][1] or any(x[0] in ('run', 'panic') for x in n2[f]); hide(o, not (lauf and sichtbar(f, s2)) or a >= 1)
            r = bewegung.rnd(f.key, n - i); g = f.size; o.location = ort(f, s2) + Vector(((r - .5) * .7 * g, .25 * g, (.08 + .5 * a) * g)); o.scale = (g * (.5 + 1.3 * a) * min(1, (1 - a) * 2.5),) * 3

def pose(T):
    b = beat_at(T); spk = CAST.get(b['say']); st, now = stand(T); P = {}
    for f in ALL:
        q = st[f]; hide(f.root, not sichtbar(f, st)); Tf = min(T, q['freeze'] + .22) if q['freeze'] is not None else T
        P[f] = bewegung.haltung([ziel(f, min(t, Tf + .1)) for t in (Tf + d for d in bewegung.ZEITEN)]); P[f]['x'], P[f]['y'] = (q['px'], q['py']) if q['freeze'] is not None else (P[f]['x'], P[f]['y']); bewegung.stellen(f, P[f], q); effekte.koerper(f, q, T)
    for f in ALL:
        q = st[f]; paar = {z for a, u, z in now[f] if a in ('tap', 'hug', 'push', 'put', 'give')}; ak = [(a, u, 0) for a, u, z in now[f]]
        nah = [(g.root.location, (1.38 if st[g]['freeze'] is not None else .82) * g.root.scale.x, g.root.location.z + (LEG * st[g]['h'] + TOR + .02 + (.95 * g.hs if st[g]['freeze'] is None else 1.7)) * g.root.scale.z)
               for g in ALL if g is not f and g not in paar and sichtbar(g, st) and not st[g]['ball'] and abs(g.root.rotation_euler.y) < .5 and (g.root.location - f.root.location).xy.length < 3.2 * (g.size + f.size)]
        if q['fall'] < .5: bewegung.arme(f, P[f], nah)
        else: bewegung.arme(f, P[f], [])
        p = P[f]; laut = None
        if q['freeze'] is not None:                               # im Eis bewegen sich nur noch die Augen
            i = int((T + f.seed) / .7); g = spk if spk and spk is not f else None; w, hz = zu(f, g, st) if g else (0, 0); p['gx'] = max(-.07, min(.07, w * .07)) if g else .07 * (bewegung.rnd(f.key, i) * 2 - 1); p['gz'] = max(-.04, min(.05, hz * .1))
        elif spk is f and b['t'] <= T <= b['t'] + b['d'] + .1: laut = min(1, env(b, T) * 1.15)
        bewegung.mimik(f, p, T, laut, silbe(b, T), q['sleep'] is None)
        if q['mute'] is not None: f.open.scale = f.mouth.scale = (.01,) * 3          # unter dem Klebeband
    dinge.wippen(PROPS, T); bpy.context.view_layer.update()
    for f in ALL: effekte.zeigen(f, st[f], [(f, a, u) for a, u, z in now[f] if T - u > b['cut'] - .1], T)   # Zeichen (Dampf, Traenen) enden mit dem Schnitt
    tragen(st, T); stauben(st, T); st['now'] = [(f, a, u) for f in ALL for a, u, z in now[f]]
    return b, st

# ---------------------------------------------------------------- Kamera
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); S.camera = CAM; CAM.data.clip_end = 600; CAM.data.clip_start = .03
def aim(pos, tgt, lens):
    CAM.data.lens = lens; CAM.location = pos; CAM.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
def head(f): return f.head.matrix_world @ Vector((0, 0, .5))
def top(f): return max((f.head.matrix_world @ Vector((0, 0, f.top))).z, head(f).z + .5 * f.root.scale.x)
def weg(g): hide(g.root, True); [hide(o, True) for o in getattr(g, 'stand', [])]; [hide(o, True) for H_ in TRAGEN.values() for _, o in H_.get(g, ()) if o]
RIM = light((0, 0, 0), 1, 1.0, (.85, .93, 1)); FILL = light((0, 0, 0), 0, 1.5, (1, .93, .84)); HELL = dict(abend=7, nacht=6).get(SC.get('time', 'tag'), 0)     # abends liegen Gesichter sonst im Schatten
def scharf(p, s, stark=True):                                    # Kantenlicht von hinten + leichte Unschaerfe im Hintergrund
    v = Vector(p) - CAM.location; h = Vector((v.x, v.y, 0)).normalized(); RIM.location = Vector(p) + h * 1.9 * s + Vector((-h.y, h.x, 0)) * .9 * s + Vector((0, 0, 1.6 * s))
    RIM.rotation_euler = (Vector(p) - RIM.location).to_track_quat('-Z', 'Y').to_euler(); RIM.data.energy = 170 * s * s; RIM.data.size = 1.2 * s
    d = CAM.data.dof; d.use_dof = stark; d.focus_distance = max(.1, v.length - .4 * s); d.aperture_fstop = .55 / max(.15, s)
def art_von(b, u=1.0):
    sb = SC['beats'][b['beat']]; spec = sb.get('shot') or (f"close:{b['say']}" if b['say'] in CAST else 'wide')
    if b['beat'] in SEE and b['say'] == 'narrator' and not sb.get('hand') and not sb.get('auf') and u * (b['cut_end'] - b['cut']) < min(1.1, .4 * (b['cut_end'] - b['cut'])) and (SI or b['beat']): spec = 'see:' + SEE[b['beat']]   # erst das Ding, dann die Reaktion
    tut = [k for k in sb.get('act', {}) if k in CAST]; dauer = b['cut_end'] - b['cut']
    if sb.get('shot', '').startswith('see:') and tut and u * dauer > max(1.2, .5 * dauer): spec = 'medium:' + tut[0]          # und danach, wer darauf reagiert
    kind, _, who = spec.partition(':'); return kind, [w.strip() for w in who.split(',') if w.strip()]
def anker(f, st):                                                  # ruhiger Punkt am Kopf: die Kamera huepft nicht mit
    h = head(f); o = f.root.location; q = st[f]
    if q['ball'] or q['fall'] > .3 or abs(f.root.rotation_euler.y) > .6 or q['ghost']: return h
    return Vector((o.x, o.y, kopfhoehe(f, st))).lerp(h, .4)
def richtung(phi): return Vector((sin(phi), -cos(phi), 0))
def innen(p):                                                      # in Raeumen bleibt die Kamera vor den Waenden
    if INFO['indoor']: w = INFO['width'] / 2 + (1.0 if INFO['width'] < 8 else 1.6); p.x = max(-w, min(w, p.x)); p.z = min(p.z, 4.6)
    p.z = max(.12, p.z); return p
def da(f, st, b):
    """Wo die Kamera die Figur erwartet: wer hereinkommt, am Ziel, wer geht, am Start. None = nicht zu sehen"""
    k = {a for t, e, g, a, z in PLAN if g is f and b['cut'] - .1 <= t < b['cut_end']} & {'enter', 'exit'}
    if k: return ort(f, stand(b['cut_end'] - .02 if 'enter' in k else b['cut'])[0])
    return f.root.location.copy() if sichtbar(f, st) else None
def einstellung(b, st, u, phi, nah=1.0):
    """Kameraposition, Ziel, Brennweite, Schaerfepunkt, gemeinte Figuren"""
    kind, who = art_von(b, u); t = u * (b['cut_end'] - b['cut']); f = CAST.get(who[0]) if who else None; d = richtung(phi); ruck = 1 + .14 * math.exp(-t * 10)
    for g, a, ua in st['now']:                                     # Schreck: die Kamera springt heran
        if g is f and a in ('shock', 'panic', 'freeze') and kind != 'wide': ruck *= 1 - (.08 if kind == 'close' else .15) * ss(.02, .14, ua)
    o = f and da(f, st, b)
    if o and kind in ('close', 'medium', 'low', 'ots'):
        s = f.size * st[f]['m']; hp = anker(f, st) if (o - f.root.location).xy.length < .01 else Vector((o.x, o.y, kopfhoehe(f, st))); boden = st[f]['fly'] * f.size; H = max(.4, hp.z + .6 * f.hs * s - boden); mehr = .3 * H if st[f]['freeze'] is not None or st[f]['mute'] is not None or _traegt('auf', f, T_)[1] else 0
        if st[f]['ghost'] and kind != 'low': tg = Vector((o.x, o.y, .35 * s + boden)); return tg + d * 3.6 * s * ruck * nah + Vector((0, 0, .6 * s)), tg, 32, tg, [f]
        if st[f]['ball']: tg = Vector((o.x, o.y, max(.4 * s, hp.z))); return tg + d * 4.9 * s * ruck * nah + Vector((0, 0, .5 * s)), tg, 32, hp, [f]
        if st[f]['fall'] > .5: return hp + Vector((.6 * sin(phi), -4.4 * ruck * nah, 1.3)) * s, hp + Vector((-.5 * f.seite * s, 0, 0)), 30, hp, [f]
        if kind == 'ots' and len(who) > 1 and who[1] in CAST:       # ueber die Schulter von who[1] auf who[0]
            g = CAST[who[1]]; hg = anker(g, st); v = (hg - hp); v.z = 0; v = v.normalized(); q = Vector((-v.y, v.x, 0)); q = q if q.y < 0 else -q; sg = g.size * st[g]['m']
            return innen(hg + v * 2.9 * sg * ruck * nah + q * (.8 + .9 * abs(phi)) * sg + Vector((0, 0, max(.5, min(1.35, .5 + .9 * (s - sg))) * sg))), hp.lerp(hg, .3), 30, hp, [f, g]
        if kind == 'close':                                         # beim Kopf bleiben, damit das Gesicht nicht aus dem Bild rutscht
            if (o - f.root.location).xy.length < .01: g_ = f.head.matrix_world @ Vector((0, -.25, .5)); hp = Vector((lerp(hp.x, g_.x, .7), lerp(hp.y, g_.y, .7), hp.z))
            return innen(hp + d * 3.75 * s * ruck * nah * (1 - .07 * u) + Vector((0, 0, .12 * s))), hp + Vector((0, 0, -.16 * s)), 32, hp, [f]
        if kind == 'medium': tg = Vector((hp.x, hp.y, boden + .52 * H)); return innen(tg + d * (1.32 * H + min(.5, .4 * H) + mehr) * ruck * nah * (1 - .06 * u) + Vector((0, 0, .12 * H))), tg, 30, hp, [f]
        o0 = Vector((hp.x, hp.y, boden * .25)); return innen(o0 + d * (max(.75, 1.08 * H) + .75 * boden) * ruck * nah * (1 - .05 * u) + Vector((0, 0, .24 * min(2.4, H)))), Vector((hp.x, hp.y, boden + (.72 if boden < .3 else .5) * H)), 20, hp, [f]
    fs = [CAST[k] for k in who if k in CAST and da(CAST[k], st, b)] if kind == 'two' else []
    fs = fs or [f for f in CAST.values() if da(f, st, b)] or [f for f in CROWD if sichtbar(f, st)] or ALL
    hoch_ = {g for t, e, g, a, z in PLAN if a in ('cheer', 'jump', 'dance') and t < b['cut_end'] and e > b['cut'] + .2}          # wer jubelt, springt und reisst die Arme hoch: mehr Platz
    m = lambda f: f.size * st[f]['m']; quer = Vector((cos(phi), sin(phi), 0)); P_ = [(da(f, st, b) or f.root.location, (1.3 if st[f]['freeze'] is not None or f in hoch_ else 1.0) * m(f)) for f in fs]
    P_ += [(ort(f, st) + Vector((1.75 * f.seite * f.size, 0, 0)), .75 * f.size) for f in fs if st[f]['fall'] > .9 or any(g is f and a in ('slip', 'fall', 'sleep') and t < b['cut_end'] and e > b['cut'] + .2 for t, e, g, a, z in PLAN)]   # wer umkippt, braucht Platz
    Hm = max(kopfhoehe(f, st) + (.6 * f.hs + .5 * (f in hoch_)) * m(f) + ((.5 if st[f]['freeze'] is not None else 0) + (.95 if _traegt('auf', f, T_)[1] else 0)) * f.size for f in fs); lo, hi = min(p.dot(quer) - q for p, q in P_), max(p.dot(quer) + q for p, q in P_); w = hi - lo
    c = quer * (lo + hi) / 2 + d * (sum(p.dot(d) for p, _ in P_) / len(P_)); vorn = max(p.dot(d) for p, _ in P_) - c.dot(d); c.z = Hm * .47
    if kind == 'top': zc = 4.5 if INFO['indoor'] else max(9, 2.2 * Hm); return Vector((c.x + .3 * sin(phi), c.y - .35 * zc, zc * (1 - .06 * u))), Vector((c.x, c.y, 0)), 16 if INFO['indoor'] else 26, None, fs
    dist = max(min(w, 6.6) / 2 / .36, Hm * .56 / .643 * (1.45 if len(fs) == 1 else 1), 2.2) * nah * ruck * (1 - .05 * u); hoch = min(Hm * .55, 2.4) + .25; return innen(c + d * (dist + vorn + .1) + Vector((0, 0, hoch - c.z))), c, 28, None, fs
def im_bild(p, pos, tgt, lens):                                    # Bildkoordinaten, -1..1 = im Bild; None = hinter der Kamera
    z = (tgt - pos).normalized(); x = z.cross(Vector((0, 0, 1))).normalized(); y = x.cross(z); v = p - pos; t = v.dot(z)
    return (v.dot(x) / t * lens / 18 * 16 / 9, v.dot(y) / t * lens / 18) if t > .05 else None
def kugeln(f, st):
    s = f.root.scale.x; q = st[f]; M = f.hip.matrix_world; L = [(head(f), .62 * f.hs * s, 'kopf')] + [(f.head.matrix_world @ Vector((0, 0, 1.08)), .5 * f.hs * s, 'haar')] * (f.top > 1.3)
    if q['ball']: return [(head(f), .85 * f.hs * s, 'kopf')]            # mit Schirmmuetze
    if q['ghost']: return []
    if q['freeze'] is not None: return L + [(f.root.location + Vector((x * s, 0, z * s)), .85 * s, 'eis') for x in (-.6, .6) for z in (.8, 1.9, 3.0)]
    return L + [(M @ Vector((x, 0, z)), .48 * s, 'rumpf') for x in (-.3, .3) for z in (.3, .95)] + [(h.matrix_world.translation, .3 * s, 'hand') for h in f.hand] + [(f.root.location + Vector((0, 0, .6 * s)), .5 * s, 'bein')]
def verdeckt(a, c, r, b):
    v = b - a; t = max(0, min(1, (c - a).dot(v) / v.length_squared)); return t < .985 and (a + v * t - c).length < r
def bewerten(b, proben, phi, nah, vorher):
    """Je kleiner, desto besser. Gibt (Kosten, auszublendende Figuren) zurueck."""
    global T_; kost = .5 * abs(phi) ** 2 + (.35 if abs(phi) < .12 else 0) + 2.2 * (nah - 1) + (.5 if vorher is not None and abs(phi - vorher) < .2 else 0); fort = {}
    for T, u, st, K, G in proben:
        T_ = T; kind, _ = art_von(b, u); pos, tgt, lens, _, fs = einstellung(b, st, u, phi, nah)
        for f in fs:
            if f not in G: continue
            for p in G[f]:                                         # Augen und Mund muessen frei und im Bild sein
                q = im_bild(p, pos, tgt, lens); kost += (1.2 if not q or abs(q[0]) > .8 or abs(q[1]) > .95 else 0) / len(proben)
                for g, L in K.items():
                    if any(verdeckt(pos, c, r, p) for c, r, n in L if g is not f or n == 'hand'): kost += (1.0 if g is f else 1.6) / len(proben); g is f or g in fs or fort.__setitem__(g, 1)
            v = pos - f.head.matrix_world.translation; ist = math.atan2(v.x, -v.y)          # Gesicht soll zur Kamera zeigen
            if kind != 'top': kost += (3 if f is fs[0] or len(fs) == 2 and kind != 'ots' else 1) * (0 if f is not fs[0] and kind == 'ots' else 1) * max(0, abs(((ist - G[f, 'w'] + pi) % (2 * pi)) - pi) - .6) / len(proben)
        if kind in ('close', 'medium', 'low'):
            for g, L in K.items():
                if g in fs or not L: continue
                qs = [(im_bild(c, pos, tgt, lens), r / max(.1, (c - pos).length) * lens / 18, n) for c, r, n in L]; drin = [n for q, r, n in qs if q and abs(q[0]) < 1 + r * 1.7 and abs(q[1]) < 1 + r]; kopf = next((q for q, r, n in qs if n == 'kopf'), None)
                rk = qs[0][1]; ganz = kopf and abs(kopf[0]) < 1 - rk * .8 and abs(kopf[1]) < 1.05
                if drin and not ganz: fort[g] = 1; kost += .25 / len(proben)       # halbe Figuren am Rand: lieber gar nicht zeigen
    return kost, list(fort)
WAHL = {}
def waehlen():
    """Sucht fuer jede Einstellung den Blickwinkel, bei dem alle Gesichter frei sind. Gleiches Ergebnis auf jedem Rechner."""
    global T_; vor = None
    for b in BEATS:
        if os.environ.get('BEAT') and str(b['beat']) not in os.environ['BEAT'].split(','): continue
        proben = []
        for u in (.12, .3, .5, .65, .8, .95):
            T = T_ = lerp(b['cut'], b['cut_end'], u); _, st = pose(T); K = {f: kugeln(f, st) for f in ALL if sichtbar(f, st)}; G = {}
            for f in CAST.values():
                if sichtbar(f, st) and not st[f]['ghost'] and f not in CROWD:
                    M = f.head.matrix_world; G[f] = [M @ Vector((x, -.52, z)) for x, z in ((-.2, .58), (.2, .58), (0, .3))]; d = M.to_3x3() @ Vector((0, -1, 0)); G[f, 'w'] = math.atan2(d.x, -d.y)
            proben.append((T, u, st, K, G))
        r = bewegung.rnd(ST.get('id'), SI, b['beat']); vz = 1 if r > .5 else -1; L = [(vz * x, n) for x in (.42, .25, -.42, -.25, .62, -.62, 0, .8, -.8) for n in (1, 1.15)]; erg = []
        for phi, n in L: k, fort = bewerten(b, proben, phi, n, vor); erg.append((round(k, 4), len(erg), phi, n, fort))
        k, _, phi, n, fort = min(erg, key=lambda e: e[:2])
        WAHL[b['beat']] = (phi, n, fort); vor = phi; os.environ.get('LAUT') and print('KAMERA', SI, b['beat'], art_von(b), 'Winkel', phi, 'nah', n, 'Kosten', k, 'weg', [g.key for g in WAHL[b['beat']][2]], flush=True)
def shot(b, st, u):
    global T_; T_ = b['cut'] + u * max(.01, b['cut_end'] - b['cut']); CAM.data.dof.use_dof = False; RIM.data.energy = 0; kind, who = art_von(b, u); phi, nah, fort = WAHL[b['beat']]
    if kind == 'see' and who and who[0] in PROPS:
        d = PROPS[who[0]]; c = d.root.location; h = d.h; tg = Vector((c.x, c.y, h * .45))
        off = Vector(((-.45 if INFO['indoor'] else .5) * (1 if c.x >= 0 else -1) + .1 * (1 if phi > 0 else -1), -1, 0)).normalized() * (1.2 * h + (1.5 if d.lebt else 2.2)) * (1 - .2 * u)
        cam = tg + off + Vector((0, 0, .3 * h + .4)); aim(cam, tg, 22)
        for f in ALL:                                           # wer zwischen Kamera und Ding steht, wird kurz ausgeblendet
            q = f.root.location - c; t = q.dot(off) / off.length_squared
            if 0 < t < 1.1 and (q - off * t).xy.length < .9 + .5 * f.size: weg(f)
        return
    pos, tgt, lens, fokus, fs = einstellung(b, st, u, phi, nah); k = (pos - tgt).length * .004; pos += Vector((k * sin(T_ * 1.3), 0, k * sin(T_ * 1.9 + 1))); aim(pos, tgt, lens)
    for g in fort: weg(g)
    if HELL: v = Vector(tgt) - pos; FILL.location = pos + Vector((0, 0, .6)); FILL.rotation_euler = (Vector(tgt) - FILL.location).to_track_quat('-Z', 'Y').to_euler(); FILL.data.energy = HELL * v.length_squared; FILL.data.size = .5 * v.length
    if fokus and kind != 'ots': scharf(fokus, fs[0].size * st[fs[0]]['m'])
waehlen()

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
if MODE == 'test':                                                 # ohne Bilder: springt etwas, sind Gesichter verdeckt?
    alt = {}; n = 0
    for fr in range(round(S0 * 30), round(S1 * 30)):
        if fr % 7 > 1: continue                                    # immer zwei Bilder nacheinander, dann fuenf ueberspringen
        if fr % 7 == 0: alt = {}
        b, st = pose(fr / 30); wechsel = any(abs(fr / 30 - t) < .12 for t, e, f, a, z in PLAN if a in effekte.DAUER | {'big', 'small', 'shrink', 'grow', 'show', 'hide', 'slip', 'fall'}) or st['now'] and any(q['ball'] for q in list(st.values())[:-1])
        for f in CAST.values():
            if not sichtbar(f, st): alt.pop(f, None); continue
            neu = [head(f), *(h.matrix_world.translation.copy() for h in f.hand)]
            assert all(x == x and abs(x) < 99 for p in neu for x in p), ('NaN', f.key, fr)
            if f in alt and not wechsel:
                w = max((p - q).length for p, q in zip(neu, alt[f])) / f.root.scale.x
                if w > 1.0: n += 1; n < 6 and print('SPRUNG', SI, b['beat'], f.key, f'{fr / 30:.2f}s', round(w, 2), [a for a, u, z in stand(fr / 30)[1][f]])
            alt[f] = neu
    print('TEST', SI, 'Spruenge', n, flush=True)
elif MODE == 'still':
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
