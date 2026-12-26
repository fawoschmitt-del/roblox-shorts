"""Stimmen + Zeitplan.  python -I stimmen.py <videoordner>
Schreibt: timing.json, stimme.npy (44.1 kHz mono), stimme.wav"""
import sys, os, re, json, wave
D = os.path.dirname(os.path.abspath(__file__)); KD = os.environ.get('KOKORO_DIR') or os.path.expanduser('~/Tools/kokoro')
if os.path.isdir(os.path.join(KD, 'lib')): sys.path.insert(0, os.path.join(KD, 'lib'))
import numpy as np
from kokoro_onnx import Kokoro

V = os.path.abspath(sys.argv[1]); ST = json.load(open(os.path.join(V, 'story.json'), encoding='utf8'))
SR, FPS = 44100, 30
k = Kokoro(os.path.join(KD, 'kokoro-v1.0.onnx'), os.path.join(KD, 'voices-v1.0.bin'))

def voice_of(who):
    if who in ('narrator', ST.get('narrator', {}).get('held')): n = ST.get('narrator', {}); return n.get('voice', 'am_puck'), n.get('speed', 1.15), n.get('pitch', 1.0)
    c = ST['cast'][who]; return c.get('voice', 'af_bella'), c.get('speed', 1.1), c.get('pitch', 1.0)

CACHE = {}
def synth(text, who):
    if (text, who) not in CACHE: CACHE[text, who] = _synth(text, who)
    return CACHE[text, who]
def _synth(text, who):
    v, sp, p = voice_of(who)
    a, sr = k.create(text, voice=v, speed=sp, lang='en-us'); a = np.asarray(a, float)
    n = int(len(a) * SR / sr / p)                       # pitch>1: hoeher und schneller
    a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
    e = np.convolve(np.abs(a), np.ones(441) / 441, 'same'); on = np.where(e > .012)[0]
    if len(on): a = a[max(0, on[0] - 600):min(len(a), on[-1] + 1800)]
    return a

def syl(w):
    w = re.sub('[^a-z]', '', w.lower()); return max(1, len(re.findall('[aeiouy]+', w)) - (1 if w.endswith('e') and len(w) > 3 else 0))

def phrases(text):                                       # an Satzzeichen teilen
    parts = re.findall(r'[^,.!?;:]+[,.!?;:]*', text); return [p.strip() for p in parts if p.strip(' .,!?')] or [text]

MX = os.path.join(V, 'max'); MAX = json.load(open(os.path.join(MX, 'ok.json'))) if os.path.exists(os.path.join(MX, 'ok.json')) else {}   # Chatterbox-Stimme (cloud/max_stimme.py)
print('HELDENSTIMME', 'Chatterbox' if MAX else 'Kokoro')

def fertig(key):
    with wave.open(os.path.join(MX, key + '.wav')) as w: sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768
    return np.interp(np.arange(0, len(a) - 1, sr / SR), np.arange(len(a)), a)

MINDEST = 64.0                                          # TikTok zahlt erst ab 1 Minute: kuerzere Videos bekommen etwas laengere Pausen
extra = 0
for _lauf in range(2):
    voice = np.zeros(SR * 400); beats = []; scenes = []; t = .25
    for si, sc in enumerate(ST['scenes']):
        s0 = t
        for bi, b in enumerate(sc['beats']):
            who = b.get('say', 'narrator'); words = []; clip = []; pos = 0
            key = f'{si}_{bi}'
            if key in MAX:
                a = fertig(key); gap = 0; clip = [a]
                words = [[w, round(t + x, 3), round(t + y, 3)] for w, (x, y) in zip(b['text'].split(), MAX[key])]
            for ph in ([] if key in MAX else phrases(b['text'])):
                a = synth(ph, who); ws = ph.split(); wt = np.array([syl(w) + .35 for w in ws]); edges = np.concatenate([[0], np.cumsum(wt) / wt.sum()])
                dur = len(a) / SR; act = dur - .06
                for i, w in enumerate(ws): words.append([w, round(t + pos + edges[i] * act, 3), round(t + pos + edges[i + 1] * act, 3)])
                clip.append(a); pos += dur
                gap = .12 if ph.endswith(',') else .28 if ph[-1:] in '.!?;:' else .05
                clip.append(np.zeros(int(gap * SR))); pos += gap
            a = np.concatenate(clip)[:-int(gap * SR) or None]; d = len(a) / SR
            laut = np.abs(a) > .02 * np.abs(a).max()                # gleiche Lautheit fuer alle Stimmen, weicher Begrenzer statt Spitzen-Norm
            a = a * (.14 / (np.sqrt((a[laut] ** 2).mean()) + 1e-9)); a = np.tanh(a / .85) * .85; i0 = int(t * SR); voice[i0:i0 + len(a)] += a
            env = [float(np.sqrt((a[int(j * SR / FPS):int((j + 1) * SR / FPS)] ** 2).mean() + 1e-12)) if int(j * SR / FPS) < len(a) else 0.0 for j in range(int(d * FPS) + 1)]
            mx = np.percentile(env, 90) + 1e-9; env = [round(min(1, x / mx), 3) for x in env]
            hold = b.get('hold', 0) + (.85 if b.get('then') else 0)
            beats.append(dict(scene=si, beat=bi, say=who, t=round(t, 3), d=round(d, 3), end=round(t + d + hold, 3), words=words, env=env))
            t += d + hold + .3 + extra
        t += .5; scenes.append([round(s0 if si else 0, 3), round(t, 3)])
    if t + 1.2 >= MINDEST: break
    extra = (MINDEST + .3 - t - 1.2) / len(beats)
END = round(t + 1.2, 3); scenes[-1][1] = END
for i in range(len(beats) - 1):                         # Beat-Bereich = bis zum naechsten Beat
    beats[i]['until'] = beats[i + 1]['t'] - (.1 if beats[i + 1]['scene'] != beats[i]['scene'] else .07)
beats[-1]['until'] = END
for i, b in enumerate(beats):                            # Schnitte: Bild wechselt kurz vor dem Satz
    b['cut'] = round(scenes[b['scene']][0] if b['beat'] == 0 else b['t'] - .07, 3)
for i, b in enumerate(beats): b['cut_end'] = round(beats[i + 1]['cut'] if i + 1 < len(beats) else END, 3)
voice = voice[:int(END * SR)]
json.dump(dict(end=END, scenes=scenes, beats=beats), open(os.path.join(V, 'timing.json'), 'w'), indent=0)
np.save(os.path.join(V, 'stimme.npy'), voice.astype(np.float32))
o = wave.open(os.path.join(V, 'stimme.wav'), 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
if END < 61: sys.exit(f'VIDEO ZU KURZ: {END} s, die Geschichte braucht mehr Text')
print('STIMMEN', len(beats), 'Beats', END, 's', ' | '.join(f'{b["say"]}:{b["d"]:.1f}' for b in beats))
