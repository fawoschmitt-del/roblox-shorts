"""Liest die Aktionen einer Geschichte: 'point:max@you wave@1.2' -> [(Aktion, Ziel, Startzeit)]. Fuer film.py, schnitt.py und cloud/pruefen.py."""
import re
def wort(x): return re.sub(r"[^a-z0-9]", '', x.lower())
def teile(al):
    """'point:max@you wave' -> [('point', 'max', 'you'), ('wave', '', '')]"""
    out = []
    for tok in str(al).split(): a, _, w = tok.partition('@'); a, _, z = a.partition(':'); out.append((a, z, w))
    return out
def zeit(b, wann, t0):
    """'@eat' = beim Wort eat, '@now#2' = beim zweiten now, '@1.2' = Sekunden nach Beginn. Ohne Angabe: t0"""
    if not wann: return t0
    if re.fullmatch(r'[\d.]+', wann): return t0 + float(wann)
    w, _, n = wann.partition('#'); n = int(n or 1)
    for x, a, e in b['words']:
        if wort(x) == w:
            n -= 1
            if not n: return a - .06
    return t0
def lesen(b, al, t0): return [(a, z, zeit(b, w, t0)) for a, z, w in teile(al)]
