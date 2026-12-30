"""Prueft alle Geschichten in vorrat/ gegen FORMAT.md.  python cloud/pruefen.py"""
import json, os, glob, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORTE = 'strasse park klasse flur zimmer kueche court strand laden'.split()
ZEIT = 'tag abend nacht'.split(); MOOD = 'froh frech spannung ruhig chaos'.split()
AKT = set('idle talk jump cheer panic shock sad angry point wave look_up laugh dance think eat cry scared spin nod shake grow shrink walk run fall hide show turn big small hips crossed clap brag tap shrug push hug give put carry to enter exit back away'.split()) | set('fly land sleep wake snore freeze melt ball unball baby unbaby old young mute unmute ghost unghost confetti slip wobble flap facepalm'.split())
SFX = set('pop grow shrink boing hit crash glass ding click whoosh magic error bell coin drop creak laser zap door jump fall'.split())
STIL = set('messy slab bun cap long tophat bald crown'.split()); EXTRA = set('hood glasses sash cape apron mustache crown'.split())
HOLD = {None, *'broccoli ball phone book cake icecream trophy gift wand'.split()}
ZIEL = set('to push tap hug give put point carry'.split())          # diese Aktionen duerfen ein Ziel haben: push:max
FARB = set('yellow white black red blue green pink purple orange grey brown teal gold tan darkpurple beige navy light dark'.split())
STIM = set('am_puck am_michael am_fenrir am_eric am_liam am_onyx am_echo bm_george bm_lewis af_heart af_bella af_nicole af_sarah af_sky bf_emma bf_isabella'.split())
sys.path.insert(0, os.path.join(R, 'engine')); import dinge
from lesen import teile, wort
fehler = 0
for p in sorted(glob.glob(os.path.join(R, 'vorrat', '*.json'))):
    f = []; ST = json.load(open(p, encoding='utf8')); C = ST['cast']
    for k, c in C.items():
        if c.get('voice') not in STIM: f.append(f'Stimme {k}')
        L = c['look']
        for x in ('skin', 'shirt', 'pants', 'shoes', 'hair'):
            if x in L and L[x] not in FARB and not re.fullmatch('[0-9a-f]{6}', L[x]): f.append(f'Farbe {k}.{x}={L[x]}')
        if L.get('style', 'messy') not in STIL: f.append(f'style {k}')
        if set(L.get('extras', [])) - EXTRA: f.append(f'extras {k}')
        if L.get('hold') not in HOLD: f.append(f'hold {k}')
    nb = 0; w = 0
    def wann(b, w):                                              # '@wort' muss im Satz vorkommen
        n, _, k = w.partition('#')
        if w and not re.fullmatch(r'[\d.]+', w) and [wort(x) for x in b['text'].split()].count(n) < int(k or 1): f.append(f'Wort @{w} fehlt in: {b["text"][:40]}')
    for s in ST['scenes']:
        if s['place'] not in ORTE or s['time'] not in ZEIT or s['mood'] not in MOOD: f.append(f'Ort/Zeit/mood {s["place"]}')
        for k in s['cast'] + list(s.get('pos', {})) + [k for k in s.get('size', {}) if k != 'crowd']:
            if k not in C: f.append(f'unbekannt {k}')
        f += [f'props unbekannt: {n}' for n in s.get('props', []) if n not in dinge.DINGE]
        hemd = [C[k]['look'].get('shirt') for k in s['cast'] if k in C]
        if len(set(hemd)) < len(hemd): f.append(f'gleiche Hemdfarbe in einer Szene: {hemd}')
        zu = ' '.join(n for n, _ in dinge.finden(s, C)); zu and print('     ', s['place'], '->', zu)
        for b in s['beats']:
            nb += 1; w += len(b['text'].split())
            if b.get('say', 'narrator') != 'narrator' and b['say'] not in s['cast']: f.append(f'Sprecher nicht in Szene: {b["say"]}')
            sh = b.get('shot', 'wide'); typ, _, wer = sh.partition(':')
            if typ not in ('wide', 'two', 'medium', 'close', 'low', 'top', 'see', 'ots'): f.append(f'shot {sh}')
            if typ == 'see' and wer not in dinge.DINGE: f.append(f'see-Ding unbekannt: {wer}')
            for k in (filter(None, wer.split(',')) if typ != 'see' else ()):
                if k not in s['cast']: f.append(f'shot-Figur nicht in Szene: {sh}')
            if len(b['text'].split()) > 22: f.append(f'Satz zu lang: {b["text"][:30]}')
            for key in ('act', 'then'):
                for k, a in b.get(key, {}).items():
                    if k != 'crowd' and k not in s['cast']: f.append(f'{key}-Figur nicht in Szene: {k}')
                    for n, z, t in teile(a):
                        if n not in AKT or z and (n not in ZIEL or z not in s['cast'] or z == k): f.append(f'Aktion {n}:{z}')
                        wann(b, t)
            for key in ('hand', 'auf'):
                for k, a in b.get(key, {}).items():
                    if k not in s['cast']: f.append(f'{key}-Figur nicht in Szene: {k}')
                    for tok in a.split():
                        n, _, t = tok.partition('@'); wann(b, t)
                        if n and n not in dinge.DINGE and n not in HOLD: f.append(f'{key}-Ding unbekannt: {n}')
            if set(b.get('sfx', [])) - SFX: f.append(f'sfx {b["sfx"]}')
    if not (3 <= len(ST['scenes']) <= 5): f.append(f'{len(ST["scenes"])} Szenen')
    if not (16 <= nb <= 30): f.append(f'{nb} Beats')
    b0 = ST['scenes'][0]['beats'][0]
    if len(b0['text'].split()) > 12: f.append('erster Satz laenger als 12 Woerter')
    if not (b0.get('act') or b0.get('then') or ST['scenes'][0].get('start')): f.append('erstes Bild ohne sichtbaren Gag')
    if not ST.get('hook') or len(ST['hook']) > 26: f.append('hook fehlt oder zu lang')
    if re.search('would you survive in a world', json.dumps(ST), re.I): f.append('Schluss-Floskel statt Pointe')
    for sc in ST['scenes']:
        for k, a in sc.get('start', {}).items():
            if k not in sc['cast'] + ['crowd'] or set(a.split()) - AKT: f.append(f'start {k}:{a}')
    if ST['narrator'].get('held') != 'max' or any('max' not in sc['cast'] for sc in ST['scenes']): f.append('Max fehlt')
    if not (165 <= w <= 260): f.append(f'{w} Woerter')
    print(('OK   ' if not f else 'FEHL ') + os.path.basename(p), nb, 'Beats', w, 'Woerter', '; '.join(f))
    fehler += len(f)
sys.exit(1 if fehler else 0)
