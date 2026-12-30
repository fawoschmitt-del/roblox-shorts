"""Ton, Musik, Untertitel, Video.  blender -b --factory-startup -P schnitt.py -- <videoordner> [ton]"""
import bpy, aud, numpy as np, wave, os, sys, json, glob, zlib, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine')); from lesen import lesen
A = sys.argv[sys.argv.index('--') + 1:]; V = os.path.abspath(A[0])
ST = json.load(open(os.path.join(V, 'story.json'), encoding='utf8')); TL = json.load(open(os.path.join(V, 'timing.json')))
SR, FPS = 44100, 30; END = round(TL['end'] * FPS); N = int(SR * END / FPS); BE = TL['beats']
_M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'medien')
if not os.path.isdir(_M): _M = os.path.expanduser('~/Tools/medien')
GD = os.path.join(_M, 'geraeusche'); MD = os.path.join(_M, 'musik')
sfx, mus = np.zeros(N), np.zeros(N); _c = {}; RNG = np.random.default_rng(1)
def add(sig, t, g=1, to=None):
    to = sfx if to is None else to; i = max(0, int(t * SR)); n = min(len(sig), N - i)
    if n > 0: to[i:i + n] += sig[:n] * g
def lade(p, norm=True):
    if p not in _c:
        x = np.asarray(aud.Sound(p).rechannel(1).resample(SR, True).data(), float)[:, 0]; _c[p] = x / (np.abs(x).max() + 1e-9) if norm else x
    return _c[p]
def S_(name, k=0):
    fs = sorted(glob.glob(os.path.join(GD, '**', name + '*.ogg'), recursive=True)); return lade(fs[k % len(fs)]) if fs else np.zeros(10)
def tt(d): return np.arange(int(SR * d)) / SR
def noise(d, lo, hi):
    n = int(SR * d); x = np.fft.rfft(RNG.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); x *= np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 2)); y = np.fft.irfft(x, n); return y / np.abs(y).max()
def whoosh(t, d=.35, g=.08): add(noise(d, 400, 4000) * np.sin(np.pi * tt(d) / d) ** 2, t - d / 2, g)
FX = dict(pop=('pluck', .12), grow=('powerUp', .1), big=('powerUp', .1), shrink=('phaserDown', .1), small=('zapThreeToneDown', .1), boing=('phaseJump', .1),
          jump=('phaseJump', .07), hit=('impactPunch_medium', .25), fall=('impactSoft_heavy', .25), crash=('impactPunch_heavy', .3), glass=('impactGlass_medium', .15),
          ding=('confirmation', .13), click=('click', .08), magic=('phaserUp', .09), error=('error', .1), bell=('impactBell_heavy', .12), coin=('handleCoins', .15),
          drop=('drop', .1), creak=('creak', .12), laser=('laser', .08), zap=('zap', .08), door=('doorOpen', .15), spin=('phaserUp', .06))
def fx(name, t, k=0):
    if name == 'whoosh': whoosh(t); return
    if name in FX: n, g = FX[name]; add(S_(n, k), t, g)
VON_SELBST = dict(push=('hit', .3), slip=('fall', .45), melt=('glass', .1), enter=('schritte', 0), exit=('schritte', 0), to=('schritte', 0))   # Aktion -> Geraeusch, Verzoegerung
k = 0
for b in BE:
    sb = ST['scenes'][b['scene']]['beats'][b['beat']]
    for name in sb.get('sfx', []): fx(name, b['t'] - .05, k); k += 1
    laut = set(sb.get('sfx', []))
    for acts, t0 in ((sb.get('act', {}), b['t'] - .05), (sb.get('then', {}), b['t'] + b['d'] + .05)):
        done = set()
        for al in acts.values():
            for a, z, t in lesen(b, al, t0):
                n, dt = VON_SELBST.get(a, (a, 0))
                if n == 'schritte': [add(S_('footstep', k + q), t + .06 + q * .2, .1) for q in range(4)]
                elif n in FX and (a, t) not in done and not laut & {a, n}: fx(n, t + dt, k); k += 1; done.add((a, t))
    for al in sb.get('auf', {}).values():                    # etwas faellt auf den Kopf
        for tok in al.split(): fx('drop', lesen(b, 'x@' + tok.partition('@')[2], b['t'])[0][2] + .2, k)
    if b['beat'] == 0 and b['scene'] > 0: whoosh(b['cut'])
for t in [.02] + [w[1] - .02 for v_, w in zip(BE[0]['words'], BE[0]['words'][1:]) if v_[0][-1] in '.!?'][-1:]: add(S_('impactPunch_heavy'), t, .45)   # Schlag zum Aufhaenger und zum Kamerasprung (cloud/look.py)
# ---------------------------------------------------------------- Musik nach Stimmung
MOODS = json.load(open(os.path.join(MD, 'stimmung.json'), encoding='utf-8-sig')); R = random.Random(zlib.crc32(str(ST.get('id')).encode()))
parts = []
for si, sc in enumerate(ST['scenes']):
    m = sc.get('mood', 'froh'); a, b = TL['scenes'][si]
    if parts and parts[-1][0] == m: parts[-1][2] = b
    else: parts.append([m, a, b])
used = []
def pick(m):
    c = [n for n, q in MOODS.items() if q == m and n not in used] or [n for n, q in MOODS.items() if n not in used] or list(MOODS)
    n = R.choice(sorted(c)); used.append(n); return n
for m, a, b in parts:
    nm = pick(m); x = lade(os.path.join(MD, nm + '.mp3'), False); xf = .6; st = R.choice((0, 0, 8, 16)) if len(x) > SR * (b - a + 25) else 0
    i0 = int(st * SR); n = min(int((b - a + xf) * SR), len(x) - i0); y = x[i0:i0 + n].copy()
    y /= np.sqrt((y ** 2).mean()) + 1e-9; y *= 10 ** (-30 / 20); q = int(xf * SR); y[:q] *= np.linspace(0, 1, q); y[-q:] *= np.linspace(1, 0, q); add(y, max(0, a - xf / 2), 1, mus)
print('MUSIK', ' | '.join(f'{m}:{n}' for (m, a, b), n in zip(parts, used)))
# ---------------------------------------------------------------- Mischung
v = np.load(os.path.join(V, 'stimme.npy')).astype(float)[:N]; v = np.pad(v, (0, N - len(v))); v = np.tanh(v * 2.0) / 1.25
kk = int(.12 * SR); e = np.convolve(np.abs(v), np.ones(kk) / kk, 'same'); duck = 1 - .5 * np.clip(e / .08, 0, 1)
mix = v + sfx * (1 - .25 * np.clip(e / .08, 0, 1)) + mus * duck; m = int(.25 * SR); mix[-m:] *= np.linspace(1, 0, m); mix = np.tanh(mix * .95); mix *= .93 / np.abs(mix).max()
r_ = lambda x, s: 20 * np.log10(np.sqrt((x[s] ** 2).mean()) + 1e-9); sp = e > .05
print('PEGEL Stimme %.1f dB, darunter %.1f dB, gesamt %.1f dB' % (r_(v, sp), r_(mus * duck + sfx, sp), r_(mix, slice(None))))
o = wave.open(os.path.join(V, 'ton.wav'), 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
credit = sorted(set(used))
with open(os.path.join(V, 'beschreibung.txt'), 'w', encoding='utf8') as fh:
    fh.write(ST['title'] + '\n\n' + ST.get('description', '') + '\n\n' + ' '.join(ST.get('hashtags', [])) + '\n\n')
    fh.write('Music: ' + ', '.join(f'"{n}"' for n in credit) + ' by Kevin MacLeod (incompetech.com)\nLicensed under Creative Commons: By Attribution 4.0 License\nhttp://creativecommons.org/licenses/by/4.0/\n')
if 'ton' in A: sys.exit()
# ---------------------------------------------------------------- Video + Untertitel
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; r = S.render
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, 100, FPS; S.frame_start, S.frame_end = 1, END; S.view_settings.view_transform = 'Standard'
se = S.sequence_editor_create(); st = se.strips if hasattr(se, 'strips') else se.sequences
fr = sorted(os.listdir(os.path.join(V, 'frames'))); assert fr == [f'f_{i:05d}.png' for i in range(END)], ('Bilder fehlen', len(fr), END)
im = st.new_image('bild', os.path.join(V, 'frames', fr[0]), 1, 1)
for f in fr[1:]: im.elements.append(f)
im.frame_final_duration = END; st.new_sound('ton', os.path.join(V, 'ton.wav'), 2, 1); font = bpy.data.fonts.load(next(p for p in [os.environ.get('FONT', ''), 'C:/Windows/Fonts/ariblk.ttf', *glob.glob('/usr/share/fonts/**/Roboto-Black.ttf', recursive=True), *glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf', recursive=True)] if p and os.path.exists(p)))
NAMED = dict(yellow='ffd23e', white='ffffff', black='9aa0b0', red='ff5560', blue='5aa0ff', green='55e07a', pink='ff7ac0', purple='b98cff', orange='ffa040', grey='c8ccd6',
             brown='d9a066', teal='3fe0d6', gold='ffd23e', tan='ffd0a0', darkpurple='b98cff', beige='f0d090', navy='7aa0ff')
def ccol(who):
    if who not in ST['cast']: return (1, 1, 1, 1)
    h = ST['cast'][who]['look'].get('shirt', 'yellow'); h = NAMED.get(h, h if len(h) == 6 else 'ffd23e'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    m = max(c); c = [min(1, x / max(m, .01) * .95 + .12) for x in c]; return (*c, 1)
ws = [(w, a, b_, be['say']) for be in BE for (w, a, b_) in be['words']]
for j, (txt, a, b_, who) in enumerate(ws):
    f0 = round(a * FPS) + 1; nxt = ws[j + 1][1] if j + 1 < len(ws) else TL['end']; f1 = round(min(b_ + .15, nxt) * FPS) + 1; f1 = max(f1, f0 + 2)
    if j + 1 < len(ws): f1 = min(f1, round(nxt * FPS) + 1)
    if f1 <= f0: continue
    kw = dict(name=f'w{j}', type='TEXT', channel=3, frame_start=f0)
    try: t = st.new_effect(length=f1 - f0, **kw)
    except TypeError: t = st.new_effect(frame_end=f1, **kw)
    t.text = txt.upper() if who != 'narrator' else txt; t.font = font; t.font_size = 104 if len(txt) < 11 else 86; t.color = ccol(who); t.location = (.5, .27)
    t.use_outline = True; t.outline_color = (0, 0, 0, 1); t.outline_width = .09; t.use_shadow = False
    for k_, v_ in (('anchor_x', 'CENTER'), ('anchor_y', 'CENTER'), ('alignment_x', 'CENTER')):
        if hasattr(t, k_): setattr(t, k_, v_)
if ST.get('hook'):                                       # Aufhaenger oben im Bild, solange der erste Satz laeuft
    f1 = round(max(2.4, BE[1]['cut']) * FPS) + 1; kw = dict(name='hook', type='TEXT', channel=4, frame_start=1)
    try: t = st.new_effect(length=f1 - 1, **kw)
    except TypeError: t = st.new_effect(frame_end=f1, **kw)
    h = ST['hook']; t.text = h; t.font = font; t.font_size = 92 if len(h) < 17 else 76 if len(h) < 21 else 62; t.color = (.08, .08, .1, 1); t.location = (.5, .845)
    t.use_box = True; t.box_color = (1, .84, .12, 1); t.box_margin = .022; t.use_outline = False; t.use_shadow = False
    if hasattr(t, 'box_roundness'): t.box_roundness = .35
    for k_, v_ in (('anchor_x', 'CENTER'), ('anchor_y', 'CENTER'), ('alignment_x', 'CENTER')):
        if hasattr(t, k_): setattr(t, k_, v_)
r.image_settings.media_type = 'VIDEO'; r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.audio_codec = 'AAC'; r.ffmpeg.audio_bitrate = 192; r.use_file_extension = False; out = r.filepath = os.path.join(V, 'video.mp4'); bpy.ops.render.render(animation=True)
mc = bpy.data.movieclips.load(out); print('VIDEO', os.path.getsize(out), mc.frame_duration, tuple(mc.size))
r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'PNG'; r.resolution_percentage = 25; os.makedirs(os.path.join(V, 'check'), exist_ok=True)
for s_ in list(st): st.remove(s_)
st.new_movie('v', out, 1, 1)
for i, b in enumerate(BE):
    for q in (.2, .8):
        S.frame_set(round((b['cut'] + q * (b['cut_end'] - b['cut'])) * FPS) + 1); r.filepath = os.path.join(V, 'check', f'{i:02d}_{int(q*100)}.png'); bpy.ops.render.render(write_still=True)
print('FERTIG')
