"""Neuer Look mit HyperFrames: Untertitel, Aufhaenger, Kamera.  python3 cloud/look.py <videoordner> [nur-html]
Braucht frames/, ton.wav, story.json, timing.json. Ersetzt video.mp4 nur, wenn alles geklappt hat (sonst bleibt der alte Look aus schnitt.py)."""
import html, json, math, os, re, shutil, subprocess, sys

HF = 'hyperframes@0.10.46'
SCHWACH = set('a an the to my your his her our their its of in on at for with and or but if i you he she we they it is are was were be this that so as from by no not very just than im its'.split())
FUELL = SCHWACH | set('make makes turn turns into when get gets someone something everything anyone people having saying forever too becomes become gives lose one'.split())
KNALL = ('crash', 'hit', 'glass', 'fall')
FARBEN = ['#ff9ad5', '#ffb055', '#b6ff5c', '#c9a6ff']      # Nebenfiguren; Hauptfigur und Erzaehler sind gelb


def rein(w): return re.sub(r"[^a-z0-9]", '', w.lower())
def satzende(w): return w.rstrip('"\'')[-1:] in ('.', '!', '?') and rein(w) not in ('mr', 'mrs', 'ms', 'dr')


def teilen(W):
    """Woerter eines Satzteils in Gruppen: hoechstens 3 Woerter, moeglichst nicht auf 'to', 'my', 'you' enden."""
    best = {len(W): (0, [])}
    for i in range(len(W) - 1, -1, -1):
        o = []
        for j in range(i + 1, min(i + 3, len(W)) + 1):
            g = W[i:j]; n = len(' '.join(w[0] for w in g))
            k = 1 + (1.5 if j == i + 1 and len(W) > 1 else 0) + (2 if j < len(W) and rein(g[-1][0]) in SCHWACH else 0) + max(0, n - 14)
            o.append((k + best[j][0], [g] + best[j][1]))
        best[i] = min(o, key=lambda x: x[0])
    return best[0][1]


def gruppen(beats):
    G = []
    for b in beats:
        W = [list(w) for w in b['words']]; teil = []
        for v, w in zip(W, W[1:]):                          # nach einem Punkt beginnt das naechste Wort in timing.json oft zu frueh
            lang = .12 + .06 * len(w[0])
            if satzende(v[0]) and w[2] - w[1] > lang + .25: w[1] = w[2] - lang; v[2] += .2
        for i, w in enumerate(W):
            teil.append(w)
            if i + 1 == len(W) or satzende(w[0]) or w[0][-1] == ',' or W[i + 1][1] - w[2] > .2:
                G += [(b['say'], g) for g in teilen(teil)]; teil = []
    return G


def aufhaenger(h):
    """Zwei Zeilen, moeglichst gleich lang: oben klein, unten gross."""
    W = h.split(); k = min(range(1, len(W)), key=lambda k: abs(len(' '.join(W[:k])) - len(' '.join(W[k:])))) if len(W) > 1 else 0
    return ' '.join(W[:k]), ' '.join(W[k:])


def baue(ST, TL):
    BE, END = TL['beats'], round(TL['end'] * 30) / 30; H, J = [], []
    haupt = {'narrator', ST.get('narrator', {}).get('held', 'max')}
    farbe = {c: FARBEN[i % len(FARBEN)] for i, c in enumerate(c for c in ST['cast'] if c not in haupt)}
    kern = [w[:max(3, len(w) - (2 if len(w) < 7 else 3))] for w in map(rein, ST['title'].split()) if w not in FUELL and len(w) > 2]
    wichtig = lambda t: t not in FUELL and any(t.startswith(k) and len(t) < len(k) + 6 for k in kern)
    bild = lambda t: math.ceil(round(t * 30, 3)) / 30       # erstes Bild ab t, so schneidet auch film.py
    # Untertitel
    G = gruppen(BE)
    for i, (who, g) in enumerate(G):
        a = max(.1, g[0][1] - .04); e = min(g[-1][2] + .22, G[i + 1][1][0][1] - .04 if i + 1 < len(G) else END - .05); e = max(e, a + .1)
        c0 = farbe.get(who, '#ffd21f'); n = max(8, len(' '.join(w[0] for w in g))); sp = []
        J.append(f'tl.fromTo("#t{i}",{{scale:.7,y:26}},{{scale:1,y:0,duration:.14,ease:"back.out(2.4)"}},{a:.3f});')
        for j, (t, s, _) in enumerate(g):
            stark = wichtig(rein(t)); c, z = ('#7fe3ff', 1.16) if stark else (c0, 1.08); w = f'"#w{i}_{j}"'
            sp.append(f'<span id="w{i}_{j}" class="w">{html.escape(t.upper())}</span>')
            J.append(f'tl.set({w},{{color:"{c}"}},{s:.3f}).fromTo({w},{{scale:{z + .14:.2f}}},{{scale:{z},duration:.1,ease:"back.out(3)",immediateRender:false}},{s:.3f});')
            if j + 1 < len(g): J.append(f'tl.set({w},{{color:"#ffffff"}},{g[j + 1][1]:.3f}).to({w},{{scale:1,duration:.06}},{g[j + 1][1]:.3f});')
        H.append(f'<div id="g{i}" class="clip g" data-start="{a:.3f}" data-duration="{e - a:.3f}" data-track-index="3"><div id="t{i}" class="t" style="font-size:{min(112, 1180 // n)}px">{" ".join(sp)}</div></div>')
    # Kamera: in jeder Einstellung langsam ran, beim letzten Satz ein Sprung, bei Krach Blitz und Wackeln
    for i, b in enumerate(BE):
        sb = ST['scenes'][b['scene']]['beats'][b['beat']]; a, e = bild(b['cut']), bild(b['cut_end']); y = 800 if i == 0 else 860
        nah = sb.get('shot', '').split(':')[0] in ('close', 'medium'); krach = i and any(x in KNALL for x in sb.get('sfx', []))
        s0, s1 = (1.05, 1.11) if krach else (1.02, 1.08)      # nie genau 1: beim Wackeln waere sonst ein schwarzer Rand zu sehen
        if i == 0:
            s0, s1 = 1.12, 1.2; J.append(f'R(0,{y},1.7,1.12,.36,"power4.out"); wackel(.2,16); blitz(.2,.4);'); a = .36
        sprung = [w[1] for v, w in zip(b['words'], b['words'][1:]) if satzende(v[0]) and nah and w[1] > a + .8 and e - w[1] > .5][-1:]
        m = bild(sprung[0] - .03) if sprung else e
        J.append(f'R({a:.4f},{y},{s0},{s1},{m - a:.4f},"none");')
        if sprung: J.append(f'R({m:.4f},{y},{s1 * 1.16:.3f},{s1 * 1.22:.3f},{e - m:.4f},"power1.out"); wackel({m:.4f},{12 if i == 0 else 5});')
        if krach: k = bild(b['t'] - .04); J.append(f'blitz({k:.4f},.55); wackel({k:.4f},16);')
    if ST.get('hook'):
        o, u = aufhaenger(ST['hook']); d = max(2.4, BE[1]['cut']) - .01
        z = lambda i, t, px, zahl: f'<div id="h{i}" class="h" style="font-size:{min(px, zahl // max(1, len(t)))}px">{html.escape(t)}</div>' if t else ''
        H.append(f'<div id="hook" class="clip" data-start="0" data-duration="{d:.3f}" data-track-index="2">{z(1, o, 118, 1180)}{z(2, u, 160, 1240)}</div>')
        J.append('tl.fromTo("#hook",{scale:1.06,rotation:2},{scale:1,rotation:-3,duration:.28,ease:"back.out(2)"},0);')
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look.html'), encoding='utf8').read()
    return t.replace('<!--TEXTE-->', '\n      '.join(H)).replace('/*ABLAUF*/', '\n      '.join(J)).replace('LAENGE', f'{END:.4f}')


def lauf(*c, **k): print('+', ' '.join(c)[:200], flush=True); subprocess.run(c, check=True, **k)


def main():
    V = os.path.abspath(sys.argv[1]); P = os.path.join(V, 'look'); os.makedirs(os.path.join(P, 'assets'), exist_ok=True)
    ST, TL = (json.load(open(os.path.join(V, n), encoding='utf8')) for n in ('story.json', 'timing.json')); n = round(TL['end'] * 30)
    open(os.path.join(P, 'index.html'), 'w', encoding='utf8', newline='\n').write(baue(ST, TL))
    if 'nur-html' in sys.argv: return
    # Farben als bt709 kennzeichnen, sonst werden sie im Browser blasser
    lauf('ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(V, 'frames', 'f_%05d.png'), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-g', '15', os.path.join(P, 'assets', 'bild.mp4'))
    shutil.copy(os.path.join(V, 'ton.wav'), os.path.join(P, 'assets', 'ton.wav'))
    neu = os.path.join(V, 'neu.mp4'); lauf('npx', '--yes', HF, 'render', '--crf', '19', '--output', neu, cwd=P)
    z = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_type,width,height,nb_read_packets', '-of', 'json', neu], check=True, capture_output=True, text=True).stdout
    s = {x['codec_type']: x for x in json.loads(z)['streams']}
    assert 'audio' in s and (s['video']['width'], s['video']['height']) == (1080, 1920) and abs(int(s['video']['nb_read_packets']) - n) <= 1, s
    os.replace(neu, os.path.join(V, 'video.mp4')); print('LOOK fertig', n, 'Bilder', os.path.getsize(os.path.join(V, 'video.mp4')))


if __name__ == '__main__': main()
