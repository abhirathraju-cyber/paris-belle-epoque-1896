"""Recordings for the bigger map only (?m3): written to src/sound/m3, which the public build leaves out as long as only rosiers.ts asks for them.
   python3 -B tools/audio/m3.py"""
import os, json, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build as B, cuts as C
from cuts import src, part, clean, shot, loop, even, hits
from dsp import n, cfilter
def kids():
    """0-3 a playground heard from behind the houses (Aix-les-Bains), 4-9 single calls and talk after school (Strasbourg)"""
    far = [shot(clean(part('EcoleLafin', a, b), cut=1.3, floor=.3), -8, .9, 1.4, 260) for a, b in ((42, 49), (58, 65.5), (98.6, 106), (145.5, 153))]
    near = [shot(clean(part('SchoolYardNeufeld', a, b), cut=1.7), -7, .12, .5, 260) for a, b in ((1.7, 5.3), (13.2, 15.6), (16.2, 18.9), (27.4, 31.1), (50.2, 53.9), (55.3, 58.6))]
    return 'bank', far + near
def canary():
    """a caged canary at a window in Lisbon; the street under it is filtered out"""
    x = src('24012501'); return 'bank', [shot(clean(x[n(a):n(b)], cut=2.2, floor=.05), -7, .06, .3, 1700) for a, b in ((2.3, 8.6), (17.4, 23.2), (22.8, 28), (75, 83), (96, 101.5), (101.5, 108.4))]
def cut(key, l, peak=-7, a=.01, b=.12, low=120, cut=1.8, floor=.06, eq=None):
    """single pieces of one recording, cleaned with the noise of the whole of it"""
    x = clean(src(key), cut=cut, floor=floor); x = cfilter(x, eq) if eq else x; return [shot(x[n(s):n(e)], peak, a, b, low) for s, e in l]
def beat(x, secs):
    """a length for the loop that holds a whole number of the engine's strokes"""
    e = np.abs(x); h = 441; e = e[:e.size // h * h].reshape(-1, h).mean(1); e -= e.mean(); r = [float((e[:-k] * e[k:]).mean() / (e[:-k].std() * e[k:].std())) for k in range(1, int(secs * 100) + 1)]; a = int(secs * 82); k = a + int(np.argmax(r[a:])); print('   strokes meet at', (k + 1) / 100, 's, likeness', round(r[k], 2)); return (k + 1) / 100
# ---- the workshops of the Rue Vieille-du-Temple and the Rue des Francs-Bourgeois
def hens(): return 'bank', cut('R05-05', [(.1, 1.3), (2.2, 5.3), (6.2, 7.9), (12.6, 14.4), (15.8, 19.1)], -8, .02, .2, 260)
def saw(): return 'bank', cut('R23-26', [(.02, .92), (1.1, 2.0), (2.05, 3.1)], -9, .05, .15, 200, 1.3, .2)
def file(): return 'bank', cut('R16-32', [(6.0, 7.6), (8.6, 10.6), (26.4, 27.9), (31.0, 33.0), (50.0, 51.6)], -9, .04, .15, 500)
def chisel(): return 'bank', [shot(h, -6, .002, .1, 90) for h in hits(clean(src('Chiseling')), 8, .36, .3)]
def press(): x = part('Old printing', 12, 36); return 'loop', even(loop(cfilter(clean(x, cut=1.2, floor=.3), [(50, -30), (110, -4), (250, 0), (4000, -3), (9000, -14)]), beat(x, 13), 1.2), 1, 3)
def billiard(): return 'bank', cut('Billiards', [(3.75, 4.5), (18.7, 19.5), (25.0, 26.2), (33.4, 34.1), (37.1, 38.2), (41.2, 42.4)], -7, .004, .2, 200)
def chime(): return 'bank', [shot(clean(src('Table clock'))[n(7.5):n(8.55)], -8, .003, .3, 300)]
def tick(): x = part('R28-23', 4, 40); return 'loop', loop(cfilter(clean(x, cut=1.6, floor=.1), [(150, -40), (400, -6), (900, 0), (9000, -6)]), beat(x, 8), .06)
def bottles(): return 'bank', cut('R28-32', [(2.6, 3.4), (5.9, 7.0), (7.4, 9.6), (17.9, 19.0), (22.0, 25.8), (31.4, 32.2)], -8, .01, .15, 300)
# ---- the quays and the Rue de Rivoli (docs/SOUND-M3.md); src/sound/seine.ts plays them
def lap(): return 'loop', even(loop(cfilter(part('G54-31', 4, 24), [(90, -40), (180, -8), (350, 0), (5000, -4), (9000, -20)]), 16, 1.6), 1.2, 1.7)
def river(): return 'loop', even(loop(cfilter(part('G53-21', 4, 32), [(110, -50), (190, -8), (260, 0), (500, -3), (900, -18), (2000, -40)]), 13, 2))
def hull(): return 'bank', cut('Boat creaking', [(1.65, 2.35), (2.5, 3.5), (3.4, 5.9), (6.3, 8.4)], -7, .01, .3, 90) + cut('R28-03', [(1.9, 3.6), (17.2, 19.4), (27.8, 29.2), (30.8, 32.6)], -9, .15, .4, 90)
def ropes(): return 'bank', cut('amarrepenichequais', [(28.7, 29.7), (53.6, 57.2), (64.3, 67.9), (166.2, 170), (171, 174.2)], -9, .05, .3, 480, 2.2, .04)
def beetle(): return 'bank', [shot(h, -5, .002, .1, 80) for h in hits(clean(src('R27-44')), 8, .3, .25)]
def scrub(): return 'bank', cut('R18-29', [(7.1, 8.9), (9.1, 10.8), (11.4, 13.2), (16.7, 18.5)], -9, .06, .2, 250, 1.2, .2)
def steamer(): x = part('G22-24', 4, 20); return 'loop', loop(cfilter(x, [(40, -30), (70, -3), (400, 0), (3000, -5), (8000, -18)]), beat(x, 8), .5)
def tug(): x = part('G23-04', 17.5, 25.3); return 'loop', loop(cfilter(clean(x, cut=1.2, floor=.15), [(35, -30), (60, 0), (2000, 0), (6000, -10)]), beat(x, 6), .35)
def whistle(): return 'bank', cut('R20-36', [(32.7, 35.4), (36.1, 37.2), (37.4, 38.4), (38.4, 39.6)], -7, .02, .3, 90)
def shipbell(): return 'bank', cut('G20-17', [(27.2, 30.6), (23.5, 25.6)], -8, .003, .5, 200)
def shovel(): return 'bank', cut('R08-57', [(.5, 1.9), (3, 4.3), (5.5, 6.8), (7.9, 9.2), (12.9, 14.2), (22.6, 23.9)], -8, .02, .2, 120)
def cask(): return 'bank', cut('Wooden barrel', [(1.25, 2.3), (6.95, 7.9), (18.35, 19.2), (22.55, 23.4), (26.85, 27.6), (30.8, 31.6)], -6, .003, .15, 50)
def ox(): return 'bank', cut('G12-16', [(8.45, 9.95), (12.45, 13.7), (13.85, 15.2)], -8, .08, .3, 70, 1.5, .1)
def bar():
    """a wine bar: 0-2 a cork drawn, 3-4 wine run into a jug (recorded); 5-6 a cloth on zinc, 7-10 a card slapped on a table (made here: the recorded card game has talk in it)"""
    import dsp as D; rng = np.random.default_rng(32); out = cut('R30-41', [(5.55, 6.3), (7.0, 7.7), (8.72, 9.5)], -8, .01, .2, 120) + cut('R29-25', [(14.75, 17.75), (30.4, 33.5)], -11, .12, .35, 200, 1.2, .2, [(150, -20), (300, -2), (1500, 0), (4000, -8), (9000, -22)])
    for k in range(2):
        y = np.zeros(n(1.5)); at = .02
        for i in range(3):
            L = n(rng.uniform(.3, .42)); u = np.linspace(0, 1, L); g = D.noise(rng, L, [(200, -26), (700, -6), (1900 + 300 * (i % 2), 0), (5000, -10), (10000, -26)]) * np.sin(np.pi * u) ** .8 * (.8 + .2 * np.sin(2 * np.pi * 23 * u)); i0 = n(at); m = min(L, y.size - i0); y[i0:i0 + m] += g[:m] * rng.uniform(.7, 1); at += L / D.SR + .04
        out.append(shot(y, -12, .02, .15, 160))
    for k in range(4):
        N = n(.35); y = D.modal([(f * rng.uniform(.94, 1.06), a, t) for f, a, t in ((145, 1, .09), (290, .6, .06), (610, .3, .04))], N, .001, rng) * .8; L = n(.03); y[:L] += D.noise(rng, L, [(500, -14), (1800, 0), (5000, -4), (11000, -14)]) * np.exp(-np.linspace(0, 6, L)) * .7; out.append(shot(y, -8, .0005, .1, 80))
    return 'bank', out
def barber():
    """a barber's: 0-1 razor on the strop, 2-3 brush in the bowl (recorded scrubbing, softened), 4-6 one stroke of the razor on a cheek, 7-9 three or four snips, 10-11 a towel wrung out (recorded drops). Strop, razor and scissors are made here: no free recording found"""
    import dsp as D; rng = np.random.default_rng(56); out = []
    def put(y, at, g, k=1): i = n(at); m = min(g.size, y.size - i); y[i:i + m] += g[:m] * k
    for k in range(2):
        y = np.zeros(n(2.2)); at = .03
        for i in range(5):
            L = n(rng.uniform(.27, .32)); u = np.linspace(0, 1, L); f = 1.18 if i % 2 else 1; put(y, at, D.noise(rng, L, [(180, -14), (600 * f, 0), (2300 * f, -5), (5200, -12), (11000, -30)]) * u ** .6 * (1 - u ** 8) * (.7 + .3 * u), rng.uniform(.4, .52)); put(y, at + L / D.SR - .01, D.modal([(190 * f, 1, .05), (420, .5, .03)], n(.09), .001, rng), .55); at += L / D.SR + rng.uniform(.07, .11)
        out.append(shot(y, -9, .01, .1, 120))
    out += [q * .8 for q in cut('R18-29', [(7.1, 8.95), (11.4, 13.2)], -8, .08, .25, 250, 1.4, .1, [(200, -14), (500, 0), (1800, -2), (3500, -12), (8000, -34)])]
    for k in range(3):
        L = n(rng.uniform(.65, .85)); u = np.linspace(0, 1, L); g = D.noise(rng, L, [(900, -30), (2400, -8), (4300 + 500 * k, 0), (8000, -6), (13000, -24)]); hairs = np.zeros(L)
        for i in rng.integers(0, L - 200, 130): hairs[i:i + 130] += np.exp(-np.linspace(0, 6, 130)) * rng.uniform(.3, 1)
        out.append(shot(g * (.25 + hairs) * np.sin(np.pi * u ** .8) ** .6, -12, .03, .12, 600))
    for k in range(3):
        m = 3 + k % 2; y = np.zeros(n(.32 * m + .2)); at = .02
        for i in range(m):
            L = n(.075); u = np.linspace(0, 1, L); put(y, at, D.noise(rng, L, [(1500, -26), (3600, -4), (7000, 0), (12000, -10)]) * u ** 1.5, .22); f = rng.uniform(.96, 1.05); put(y, at + .073, D.modal([(3150 * f, 1, .035), (5230 * f, .7, .028), (7900 * f, .4, .02), (1240, .3, .02)], n(.08), .0003, rng), .5); at += rng.uniform(.24, .32)
        out.append(shot(y, -10, .003, .08, 500))
    d = clean(src('G53-16'), cut=1.6, floor=.08); drops = [d[n(a):n(a + .45)] for a in (3.93, 5.3, 12.62, 14.0, 21.05, 22.38)]
    for k in range(2):
        y = np.zeros(n(2.0)); L = n(.7); put(y, .02, D.noise(rng, L, [(200, -20), (700, 0), (2200, -6), (6000, -24)]) * np.hanning(L), .05)
        for i in range(34): at = .15 + 1.4 * rng.random() ** 1.5; q = drops[rng.integers(6)]; r = rng.uniform(.8, 1.5); q = np.interp(np.arange(0, q.size - 1, r), np.arange(q.size), q); put(y, at, q / (np.abs(q).max() + 1e-9), rng.uniform(.12, .45) * (1 - .45 * at / 1.6))
        out.append(shot(y, -9, .03, .3, 180))
    return 'bank', out
def kettle(): return 'loop', even(loop(cfilter(part('G39-25', 6, 26), [(120, -34), (300, -6), (700, 0), (1800, -5), (4000, -14), (9000, -30)]), 12, 1.5), 1, 2)
def steam(): return 'loop', even(loop(cfilter(part('G39-23', 22.5, 36), [(150, -30), (500, -6), (1200, 0), (5000, -3), (10000, -14)]), 9, 1.5), 1, 2)
def chain(): return 'bank', cut('R26-19', [(7.8, 10.9), (12.3, 14.1), (17.2, 19.4), (24.6, 27.2), (34.0, 36.4)], -9, .03, .3, 200, 1.3, .15)
def hose(): return 'loop', even(loop(cfilter(part('R29-21', 9, 30), [(180, -34), (500, -8), (1500, 0), (6000, 0), (11000, -8)]), 14, 1.5), 1, 2)
def clap(): return 'bank', cut('R02-14', [(1.55, 3.75), (3.85, 6.4), (7.35, 9.6), (10.2, 12.3)], -8, .01, .35, 200, 1.5, .1)
def wrap(): return 'bank', cut('R04-33', [(.15, 1.3), (1.7, 2.7), (3.5, 4.7), (4.9, 6.1)], -9, .05, .2, 300, 1.2, .2)
def bighall(): return 'loop', even(loop(cfilter(part('Large hotel lobby', .8, 21.5), [(90, -40), (180, -8), (300, 0), (1400, 0), (2600, -10), (5000, -26)]), 18, 2), 1.2, 2)
LOOPS = 'press tick lap river steamer tug bighall kettle steam hose'.split()
B.SOUNDS = {k: (f, r, 'm3', (-26 if k == 'tick' else -20) if k in LOOPS else 0, B.LO if k in ('river', 'bighall', 'tug', 'steamer') else B.MID) for k, f, r in [('kids', kids, 36), ('canary', canary, 40), ('hens', hens, 36), ('saw', saw, 36), ('file', file, 36), ('chisel', chisel, 36), ('press', press, 32), ('billiard', billiard, 36), ('chime', chime, 36), ('tick', tick, 32), ('bottles', bottles, 40),
    ('lap', lap, 40), ('river', river, 24), ('hull', hull, 36), ('ropes', ropes, 36), ('beetle', beetle, 36), ('scrub', scrub, 36), ('steamer', steamer, 32), ('tug', tug, 32), ('whistle', whistle, 36), ('shipbell', shipbell, 40), ('shovel', shovel, 36), ('cask', cask, 36), ('wrap', wrap, 36), ('ox', ox, 32), ('bar', bar, 40), ('barber', barber, 40), ('kettle', kettle, 32), ('steam', steam, 40), ('chain', chain, 40), ('hose', hose, 44), ('clap', clap, 36), ('bighall', bighall, 32)]}; B.OUT = B.ROOT + '/src/sound/m3'
if __name__ == '__main__':
    sp = HERE + '/sources-m3.json'; load = lambda p: json.load(open(p)) if os.path.exists(p) else {}; man = load(B.OUT + '/clips.json'); used = load(sp)
    for k in sys.argv[1:] or B.SOUNDS: _, e, q = B.one(k); used[k] = e.pop('from'); man[k] = e; print(k, e['bytes'], {a: round(float(b), 2) for a, b in q.items()}, e.get('shots', e.get('loop')))
    json.dump(man, open(B.OUT + '/clips.json', 'w'), separators=(',', ':')); json.dump(used, open(sp, 'w'), indent=1)
