"""Mehr Schul-Einrichtung fuer 'klasse' und 'flur' (laeuft nach dem Grundraum in orte.build)."""
from lib import *

BUNT = ['ff5a5a', 'ffb21e', 'ffe14a', '4fd36b', '3fa7ff', '9b6bff', 'ff7ac8']
def b(i): return mat('sch' + BUNT[i % 7], BUNT[i % 7], .6)
HOLZ, METALL, PAPIER = mat('holzS', 'b77b45', .6), mat('metS', '8c96a8', .35), mat('papier', 'fbfaf3', .8)

def stuhl(x, y, i, ranzen=True):
    box('sitz', (.55, .5, .06), (x, y, .55), b(i + 3), None, .02)
    box('lehne', (.55, .06, .5), (x, y - .25, .88), b(i + 3), None, .02)
    [box('sb', (.04, .04, .55), (x + a * .24, y + c * .2, .27), METALL, None, 0) for a in (-1, 1) for c in (-1, 1)]
    if not ranzen: return
    box('ranzen', (.38, .2, .45), (x + .05, y - .36, .62), b(i), None, .08)              # Rucksack an der Lehne
    box('tasche', (.28, .06, .18), (x + .05, y - .47, .52), b(i + 1), None, .03)

def buecher(x, y, z, n, i, rot=0):
    for k in range(n): box('bu', (.42, .3, .07), (x, y, z + .04 + k * .075), b(i + k), None, .01, (0, 0, rot + k * .25))

def poster(x, y, rotz, w, h, i, txt):
    box('po', (w, .03, h), (x, y, 0), b(i), None, 0, (0, 0, rotz)).location.z = 2.6
    text('pt', txt, .32, (x - sin(rotz) * .03, y - cos(rotz) * .03, 2.6), WHITE, rot=(pi / 2, 0, rotz))

def klasse(R):
    for x in (-4.6, 4.6):                                       # Schuelertische: Stuehle, Buecher, Stifte
        for k, y in enumerate((1.0, 3.2)):
            i = int(x > 0) * 2 + k
            stuhl(x - .35, y - .75, i); buecher(x + .3, y + .1, 1.0, 2 + i % 2, i)
            box('stift', (.32, .03, .03), (x - .4, y + .15, 1.02), b(i + 4), None, 0, (0, 0, .4))
            box('heft', (.5, .36, .02), (x - .3, y - .1, 1.01), PAPIER, None, 0, (0, 0, -.15))
    box('lpult', (1.8, .8, .9), (2.4, 4.1, .45), HOLZ, None, .04)    # Lehrerpult mit Apfel, Globus, Stapel
    ball('apfel', .1, (2.0, 4.0, 1.0), mat('apfel', 'e8302a', .35)); box('stiel', (.02, .02, .06), (2.0, 4.0, 1.12), HOLZ, None, 0)
    zyl = lambda n, r, h, l, m: cone(n, r, r, h, l, m, None, 16)
    zyl('gfuss', .12, .05, (2.85, 4.1, .93), METALL); zyl('gstab', .02, .25, (2.85, 4.1, 1.06), METALL)
    ball('globus', .2, (2.85, 4.1, 1.33), mat('meer', '3a8fe0', .3)); ball('land', .12, (2.8, 3.97, 1.4), mat('land', '5fc24a', .6), scale=(1, .5, .8))
    buecher(2.3, 4.25, .9, 3, 2, .2)
    for j, c in enumerate('ABCDEFGH'):                          # Alphabet-Leiste ueber der Tafel
        box('abc', (.62, .04, .62), (-2.8 + j * .8, 4.86, 4.35), b(j), None, .03); text('al', c, .4, (-2.92 + j * .8, 4.82, 4.22), WHITE)
    box('regal', (1.6, .45, 2.2), (-5.9, 4.6, 1.1), HOLZ, None, .02)   # Buecherregal hinten links
    for e in range(3):
        box('brett', (1.5, .4, .04), (-5.9, 4.5, .35 + e * .7), mat('holzD', '8a5a33', .6), None, 0)
        for k in range(8): box('rb', (.14, .3, .42 + .1 * ((k + e) % 3)), (-6.5 + k * .17, 4.5, .58 + e * .7 + .05 * ((k + e) % 3)), b(k + e * 3), None, .01)
    box('kork', (1.8, .06, 1.2), (5.2, 4.88, 2.5), mat('kork', 'c99a62', .9), None, .02)   # Pinnwand mit Zetteln
    for k in range(5): box('zettel', (.38, .02, .42), (4.6 + (k % 3) * .6, 4.84, 2.75 - (k // 3) * .55), b(k + 2) if k % 2 else PAPIER, None, 0, (0, (k - 2) * .1, 0))
    box('zg1', (.04, .03, .25), (4.6, 4.82, 4.15), BLACK, None, 0); box('zg2', (.2, .03, .04), (4.68, 4.82, 4.1), BLACK, None, 0)   # Uhrzeiger
    poster(-6.88, 3.6, -pi / 2, 1.3, 1.6, 4, 'READ!'); poster(6.88, 3.6, pi / 2, 1.3, 1.6, 0, 'WOW')
    cone('topf', .25, .2, .45, (6.2, 4.3, .22), mat('topf', 'c8643a', .7), None, 10)   # Pflanze in der Ecke
    for k in range(5): ball('bl', .28, (6.2 + .15 * sin(k * 1.3), 4.3 + .15 * cos(k * 1.3), .75 + k * .12), mat('blatt', '3fae4a', .7), low=True)
    cone('eimer', .22, .18, .5, (-6.3, 3.2, .25), mat('muell', '3d8a4a', .5), None, 12)
    for x in (-3, 3):                                           # Deckenlampen
        for y in (-2, 2): box('dl', (2.2, .5, .06), (x, y, 5.1), mat('lampe', 'fffbe8', .5, 3), None, .01)

def flur(R):
    for j in range(-3, 5):                                      # Wimpel-Banner unter der Decke
        if j % 2: continue
        box('ban', (3.2, .04, .7), (0, j * 5 + 2.5, 4.9), b(j + 7), None, .02); text('bt', ['GO TEAM!', 'READ MORE', 'BE KIND', 'TEAM SPIRIT'][(j // 2) % 4], .32, (-1.2, j * 5 + 2.47, 4.8), WHITE)
    box('exit', (.9, .08, .3), (0, 21.75, 3.75), mat('exitg', '19b34a', .4, 2), None, .02); text('ex', 'EXIT', .22, (-.3, 21.7, 3.67), WHITE)
    for sx in (-1, 1):
        for j in (-6, 2, 10, 17):                               # Plakate auf den Spinden
            box('pl', (.03, .55, .7), (sx * 3.93, j * .84 + .3, 2.0), b(j + sx), None, 0)
            box('pp', (.035, .35, .2), (sx * 3.92, j * .84 + .3, 2.05), PAPIER, None, 0)
    box('vitrine', (.6, 2.0, 1.9), (-3.6, 18.5, 1.3), mat('glasV', 'cfeeff', .05, .3), None, .02)   # Pokalvitrine
    box('vsockel', (.62, 2.02, .4), (-3.6, 18.5, .2), HOLZ, None, .02)
    for k in range(3):
        box('pok', (.18, .18, .3), (-3.6, 17.9 + k * .6, 1.0), mat('gold', 'ffcc33', .25), None, .04); ball('pk', .14, (-3.6, 17.9 + k * .6, 1.25), mat('gold', ''))
    box('brunnen', (.5, .45, .35), (3.7, 6.0, 1.0), METALL, None, .05); box('bfuss', (.2, .2, .85), (3.75, 6.0, .42), METALL, None, 0)   # Trinkbrunnen
    cone('loescher', .12, .12, .55, (3.75, 13.0, 1.0), mat('rot', 'e8302a', .35), None, 12)
    box('bank', (.5, 2.4, .1), (-3.6, 9.0, .5), HOLZ, None, .03); [box('bb', (.4, .08, .5), (-3.6, 9.0 + a * 1.0, .25), METALL, None, 0) for a in (-1, 1)]
    cone('eimerF', .22, .18, .5, (3.6, -1.5, .25), mat('muell', '3d8a4a', .5), None, 12)
    box('warn', (.04, .5, .7), (3.2, -3, .35), mat('gelb', 'ffd21e', .5), None, .02, (0, .25, .3)); text('wt', 'WET', .16, (3.17, -3.2, .4), BLACK, rot=(pi / 2, 0, -pi / 2))
