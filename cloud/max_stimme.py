"""Stimme der Hauptperson (Max) mit Chatterbox, geprueft mit Whisper.  python cloud/max_stimme.py <videoordner>
Schreibt <videoordner>/max/<szene>_<beat>.wav und max/ok.json (Wortzeiten). Ohne ok.json nimmt stimmen.py die alte Stimme."""
import sys, os, re, json, wave, time, difflib
import numpy as np, torch
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel

HOCH, RUHIG = 1.2, 1.15                                  # Auswahl des Users: "3b ruhiger"
VERSUCHE, GUT, MINDEST = 5, .95, .7
V = os.path.abspath(sys.argv[1]); ST = json.load(open(os.path.join(V, 'story.json'), encoding='utf8'))
O = os.path.join(V, 'max'); os.makedirs(O, exist_ok=True)
tts = ChatterboxTTS.from_pretrained(device='cpu'); ohr = WhisperModel('base.en', device='cpu', compute_type='int8'); sr = tts.sr


def norm(w): return re.sub("[^a-z0-9]", '', w.lower())
def syl(w): return max(1, len(re.findall('[aeiouy]+', w.lower())))


def strecken(x, f):                                      # WSOLA: laenger, gleiche Tonhoehe
    N = int(.04 * sr) // 2 * 2; H = N // 2; K = int(.012 * sr); win = np.hanning(N + 1)[:N]
    n = int(len(x) * f / H) - 2; X = np.concatenate([np.zeros(K), x, np.zeros(2 * N + 2 * K)]); y = np.zeros(n * H + N); g = y.copy(); p = K
    for i in range(n):
        if i:
            z = X[p + H:p + H + N]; c = int(i * H / f) + K; reg = X[c - K:c + K + N]
            k = np.correlate(reg, z, 'valid'); e = np.sqrt(np.convolve(reg ** 2, np.ones(N), 'valid') + 1e-6); p = c - K + int(np.argmax(k / e))
        y[i * H:i * H + N] += X[p:p + N] * win; g[i * H:i * H + N] += win
    return y / np.maximum(g, .3)


def hoeren(a):
    b = np.interp(np.arange(0, len(a) - 1, sr / 16000), np.arange(len(a)), a).astype(np.float32)
    seg, _ = ohr.transcribe(b, language='en', word_timestamps=True, condition_on_previous_text=False)
    return [(w.word.strip(), w.start, w.end) for s in seg for w in (s.words or []) if norm(w.word)]


def wortzeiten(ws, geh, dauer):                          # gehoerte Zeiten uebernehmen, Luecken nach Silben fuellen
    t = [None] * len(ws)
    for a, b, n in difflib.SequenceMatcher(None, [norm(w) for w in ws], [norm(g[0]) for g in geh], autojunk=False).get_matching_blocks():
        for j in range(n): t[a + j] = [geh[b + j][1], geh[b + j][2]]
    i = 0
    while i < len(ws):
        if t[i]: i += 1; continue
        j = i
        while j < len(ws) and not t[j]: j += 1
        s = t[i - 1][1] if i else 0; e = t[j][0] if j < len(ws) else dauer; e = max(e, s + .05 * (j - i))
        g = np.cumsum([0] + [syl(w) + .35 for w in ws[i:j]]); g = s + g / g[-1] * (e - s)
        for k in range(i, j): t[k] = [float(g[k - i]), float(g[k - i + 1])]
        i = j
    return t


held = ST['narrator']['held']; zeiten = {}; t0 = time.time()
for si, sc in enumerate(ST['scenes']):
    for bi, b in enumerate(sc['beats']):
        if b.get('say', 'narrator') not in ('narrator', held): continue
        text = b['text']; ws = text.split(); ziel = ' '.join(filter(None, map(norm, ws))); best = None
        for n in range(VERSUCHE):
            torch.manual_seed(1000 * n + 100 * si + bi)
            a = tts.generate(text, exaggeration=.6, cfg_weight=.4).cpu().numpy()[0].astype(float)
            on = np.where(np.abs(a) > .012)[0]
            if not len(on): continue
            a = a[max(0, on[0] - 400):on[-1] + 1000]; geh = hoeren(a)
            p = difflib.SequenceMatcher(None, ziel, ' '.join(norm(g[0]) for g in geh), autojunk=False).ratio()
            if len(a) / sr > 1.5 + .75 * len(ws): p -= .3    # viel zu lang = haengt oder brabbelt
            if geh and norm(geh[-1][0]) != norm(ws[-1]): p -= .15     # am Ende etwas dazu oder weg
            if best is None or p > best[0]: best = (p, a, geh)
            if p >= GUT: break
        p, a, geh = best or (0, None, None)
        print(f'MAX {si}.{bi} {p:.2f} Versuche {n + 1} | {text} | {" ".join(g[0] for g in geh or [])}', flush=True)
        if p < MINDEST: sys.exit('MAX-STIMME nicht gut genug, es bleibt bei der alten Stimme')
        if p >= .95: a = a[:int((geh[-1][2] + .25) * sr)]     # Geraeusche nach dem letzten Wort weg
        t = wortzeiten(ws, geh, len(a) / sr)
        y = strecken(a, HOCH * RUHIG); y = np.interp(np.arange(0, len(y) - 1, HOCH), np.arange(len(y)), y); y *= .9 / (np.abs(y).max() + 1e-9)
        with wave.open(os.path.join(O, f'{si}_{bi}.wav'), 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((y * 32000).astype('<i2').tobytes())
        zeiten[f'{si}_{bi}'] = [[round(float(s) * RUHIG, 3), round(float(e) * RUHIG, 3)] for s, e in t]
json.dump(zeiten, open(os.path.join(O, 'ok.json'), 'w'))
print(f'MAX-STIMME fertig: {len(zeiten)} Saetze in {time.time() - t0:.0f} s')
