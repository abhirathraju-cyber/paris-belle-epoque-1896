"""Synthesised sounds, from our earlier game Westminster 1895 (tools/audio there), kept where no recording was better: hooves on wood, wheels, tyres, the bicycle, cloth, chain, wind, a treadle sewing machine. Each function returns ('loop', x) or ('bank', [x...])."""
import numpy as np
from dsp import *

def R(name): return np.random.default_rng([1895, *name.encode()])

def _hoof(rng, surf, v):
    N = n(0.30); y = np.zeros(N); j = lambda a: rng.uniform(1 - a, 1 + a)
    for at, g in ((0.002, 1.0), (0.002 + rng.uniform(0.011, 0.019), rng.uniform(0.35, 0.55))):   # heel, then toe
        M = N - n(at)
        if surf == 'wood':      # hollow knock of end-grain deal over concrete
            h = modal([(118 * j(.08), .55, .11), (300 * j(.1), .55, .075), (520 * j(.12), .75, .06), (840 * j(.12), .42, .042), (1330 * j(.15), .16, .03), (2500 * j(.15), .05, .02)], M, .0009, rng)
            h += noise(rng, M, [(150, -6), (900, 0), (2500, -12), (7000, -34)]) * env(M, .001, .035) * .20
        elif surf == 'macadam': # iron into rolled grit: dull, short, with a scatter of stones
            h = modal([(92 * j(.08), .9, .09), (185 * j(.1), .6, .06), (390 * j(.12), .35, .035), (760 * j(.15), .12, .025)], M, .0016, rng)
            h += noise(rng, M, [(150, -8), (700, 0), (2200, -5), (6000, -16), (12000, -34)]) * env(M, .002, .075) * .30
            for _ in range(5): add(h, n(rng.uniform(.01, .09)), noise(rng, n(.008), [(900, -12), (3000, 0), (8000, -12)]) * env(n(.008), .0005, .006), rng.uniform(.02, .08))
        else:                   # granite setts: bright iron ring over a stony knock
            h = modal([(135 * j(.08), .5, .07), (430 * j(.1), .45, .045), (980 * j(.12), .42, .04), (1720 * j(.12), .34, .05), (2650 * j(.1), .22, .055), (3900 * j(.1), .11, .045), (5600 * j(.1), .04, .03)], M, .0006, rng)
            h += noise(rng, M, [(200, -10), (1500, 0), (5000, -8), (11000, -28)]) * env(M, .0008, .022) * .22
        add(y, n(at), h, g)
    return fade(norm(hp(y, 45), -4 - 1.5 * rng.random()), 0, .06)

def _wheel(name, dur, bed, impacts, modes, rattle, bedgain):
    rng = R(name); N = n(dur); y = np.zeros(N); at = 0.0
    while at < dur:
        rate, jit, depth = impacts
        g = max(.12, rng.lognormal(-.35, depth)); L = n(.16)
        h = modal([(f * rng.uniform(.94, 1.06), a, t) for f, a, t in modes], L, .0025, rng)
        h += noise(rng, L, [(100, 0), (500, -3), (2000, -14), (7000, -36)]) * env(L, .002, .03) * .22
        cadd(y, at * SR, h, min(g, 2.0)); at += max(.004, rng.normal(1 / rate, jit / rate))
    y /= np.sqrt(np.mean(y * y))
    b = cnoise(rng, N, bed) * cslow(rng, N, 5, .65, 1.25)
    z = y + bedgain * b
    for _ in range(int(rattle * dur)):   # loose ironwork, glass and floorboards
        f = rng.uniform(500, 1500); cadd(z, rng.uniform(0, N), modal([(f, .5, .05), (f * 1.9, .2, .03)], n(.08), .001, rng), rng.uniform(.2, .9))
    return ('loop', cfilter(z, [(25, -34), (45, -9), (90, -3), (280, 2), (1300, 4), (3000, 1), (8000, -14), (14000, -34)]))

def wheel_wood():    return _wheel('wheel_wood', 3.6, [(35, -4), (90, 0), (260, -6), (900, -18), (4000, -40)], (17, .45, .5), [(74, .9, .10), (152, .7, .08), (287, .45, .06), (610, .16, .04)], 3, .85)

def wheel_setts():   return _wheel('wheel_setts', 3.6, [(35, -2), (100, 0), (400, -6), (2000, -18), (6000, -36)], (27, .22, .45), [(68, .8, .10), (170, .75, .07), (415, .55, .05), (960, .30, .04), (1900, .13, .04), (2900, .06, .035)], 7, .55)

def _tyre(name, pts, grit, dur=3.0, joints=0):
    rng = R(name); N = n(dur); y = cnoise(rng, N, pts) * cslow(rng, N, 9, .75, 1.2)
    for _ in range(int(grit * dur)):
        L = n(.010); cadd(y, rng.uniform(0, N), noise(rng, L, [(500, -10), (2200, 0), (6000, -8), (12000, -26)]) * env(L, .0006, .008), rng.exponential(1.3))
    for i in range(joints):
        L = n(.07); cadd(y, (i + rng.uniform(-.12, .12)) * N / joints, modal([(95, 1, .05), (190, .6, .035), (430, .25, .02)], L, .003, rng), rng.uniform(1.6, 3.2))
    return ('loop', cfilter(y, [(30, -30), (60, 0), (9000, 0), (15000, -20)]))

def tyre_smooth():
    """Wood blocks: a soft low rumble, all below a few hundred hertz. The rhythm of the courses is added by distance in the engine."""
    return _tyre('tyre_smooth', [(45, -5), (85, 0), (190, -2), (380, -8), (750, -19), (1600, -33), (6000, -56)], 0)

def tyre_grit():
    """Macadam: dry grit under rubber, no body to speak of."""
    return _tyre('tyre_grit', [(60, -32), (220, -21), (700, -10), (1900, -2), (3600, 0), (6500, -5), (11000, -17), (15000, -36)], 260)

def tyre_setts():
    """Granite setts: every stone shakes the frame, and the lamp and mudguard answer. Rate 1 = 6 m/s."""
    rng = R('tyre_setts'); N = n(3.0); y = .22 * cnoise(rng, N, [(60, -22), (170, -9), (500, 0), (1500, -7), (6000, -28)]); J = 108
    for i in range(J):
        L = n(.06); g = min(2.2, rng.lognormal(-.25, .55)); at = (i + rng.uniform(-.2, .2)) * N / J
        cadd(y, at, modal([(122, .38, .045), (268, .7, .035), (610, .95, .026), (1180, .62, .02)], L, .0018, rng), g)
        if rng.random() < .5: cadd(y, at + rng.uniform(0, 200), modal([(1730 * rng.uniform(.97, 1.03), .5, .028), (2640, .28, .02), (4100, .1, .014)], L, .0008, rng), g * rng.uniform(.2, .7))
    return ('loop', y)

def bike():
    """0 bell, 1-4 drivetrain ticks, 5-6 kerb thuds, 7 light knock."""
    rng = R('bike'); out = []
    N = n(1.35); y = np.zeros(N)
    for at, g in ((.002, 1.0), (.105, .62)):     # thumb lever out, spring back: two strikes on one steel dome
        add(y, n(at), modal([(2093 * 1.012, .9, .95), (2093 * 1.012 + 5.5, .55, .85), (5190, .42, .42), (5214, .25, .4), (8870, .12, .18), (12400, .03, .08)], N - n(at), .0007, rng), g)
        L = n(.03); add(y, n(at) - 40, noise(rng, L, [(600, -8), (2500, 0), (9000, -14)]) * env(L, .001, .012), .16 * g)
    out.append(fade(norm(y, -5), 0, .3))
    for _ in range(4):
        N = n(.05); y = modal([(rng.uniform(1500, 1900), .5, .014), (rng.uniform(2900, 3600), .3, .010), (420, .3, .02)], N, .0008, rng) + noise(rng, N, [(500, -8), (2400, 0), (7000, -14)]) * env(N, .0008, .012) * .35
        out.append(fade(norm(y, -9), 0, .015))
    for f in (64, 78):
        N = n(.38); y = modal([(f, 1, .16), (f * 2.1, .5, .09), (f * 4.7, .18, .045)], N, .002, rng) + noise(rng, N, [(60, 0), (400, -4), (1500, -16), (6000, -36)]) * env(N, .002, .09) * .5
        for _ in range(4): add(y, n(rng.uniform(.012, .12)), modal([(rng.uniform(900, 2600), 1, .03)], n(.05), .0008, rng), rng.uniform(.03, .10))
        out.append(fade(norm(hp(y, 35), -3), 0, .08))
    N = n(.2); y = modal([(140, .8, .06), (330, .5, .04), (870, .2, .025)], N, .0015, rng) + noise(rng, N, [(150, 0), (900, -6), (5000, -28)]) * env(N, .001, .03) * .3
    out.append(fade(norm(hp(y, 40), -5), 0, .05)); return ('bank', out)

def skid():
    rng = R('skid'); N = n(1.6); y = cnoise(rng, N, [(120, -14), (450, -4), (1000, 0), (2200, -6), (6000, -20), (12000, -40)])
    stick = cslow(rng, N, 38, .25, 1.0); return ('loop', y * stick)

def scrape():
    rng = R('scrape'); N = n(1.6); y = cnoise(rng, N, [(150, -8), (600, 0), (1800, -3), (5000, -12), (12000, -34)]) * cslow(rng, N, 24, .1, 1, 1.6)
    for _ in range(26): f = rng.uniform(700, 2600); cadd(y, rng.uniform(0, N), modal([(f, 1, .03), (f * 1.6, .4, .02)], n(.05), .001, rng), rng.uniform(.3, 1))
    return ('loop', y)

def leaves():
    rng = R('leaves'); N = n(8.0); y = cnoise(rng, N, [(200, -30), (700, -14), (2000, -3), (4200, 0), (8000, -7), (14000, -22)]) * cslow(rng, N, .5, .15, 1.1, 1.4) * cslow(rng, N, 11, .7, 1.1); return ('loop', y)

def wind_ear():
    rng = R('wind_ear'); N = n(4.0); y = cnoise(rng, N, [(35, -18), (80, -6), (200, 0), (450, -5), (900, -13), (1800, -25), (6000, -46)]) * cslow(rng, N, 6, .5, 1.25); return ('loop', y)

def cloth():
    """Coat tails and trouser legs in the wind: soft flaps, never quite even, over a little rustle."""
    rng = R('cloth'); N = n(3.0); y = .10 * cnoise(rng, N, [(200, -16), (900, -2), (2400, 0), (6000, -12), (12000, -34)]); at = 0.0
    while at < 2.94:
        L = n(rng.uniform(.045, .085)); u = np.linspace(0, 1, L)
        s = noise(rng, L, [(110, -8), (330, 0), (1100, -4), (3000, -11), (9000, -34)]) * np.sin(np.pi * u ** .6) ** 2
        cadd(y, at * SR, s, rng.uniform(.35, 1)); at += rng.uniform(.055, .125)
    return ('loop', y * cslow(rng, N, 2.2, .5, 1.15))

def chain():
    """Block chain taking the load: a purr, not separate ticks, so it cannot be taken for a freewheel. Rate 1 = 1.83 turns a second."""
    rng = R('chain'); N = n(2.0); t = np.arange(N) / SR
    y = cnoise(rng, N, [(180, -14), (500, -5), (1300, 0), (2600, -3), (5000, -13), (10000, -34)])
    return ('loop', y * (1 + .38 * np.sin(TAU * 48 * t) + .14 * np.sin(TAU * 24 * t)) * cslow(rng, N, 9, .8, 1.15))

def ride():
    """0-3 pedal strokes, 4-5 saddle leather, 6-7 breath, 8-11 the soft thud of a course of wood blocks."""
    rng = R('ride'); out = []
    for _ in range(4):
        N = n(.30); u = np.linspace(0, 1, N); j = rng.uniform(.93, 1.07)
        y = noise(rng, N, [(200, -12), (650 * j, 0), (1700 * j, -3), (3600, -14), (9000, -38)]) * np.sin(np.pi * u ** .62) ** 2 * .8
        add(y, n(.05), modal([(104 * j, 1, .10), (228 * j, .55, .07), (415 * j, .2, .04)], n(.24), .009, rng), .9)
        out.append(fade(norm(hp(y, 60), -6), .004, .07))
    for k in range(2):                       # sprung leather easing as the weight leaves it
        N = n(.34); t = np.arange(N) / SR; f = (74, 96)[k] * (1 + .5 * t / .34 + .10 * np.sin(TAU * 6 * t)); ph = np.cumsum(f) / SR
        y = np.maximum(0, np.sin(TAU * ph)) ** 9 * noise(rng, N, [(200, -8), (520, 0), (1200, -5), (3200, -22), (9000, -44)]) * np.sin(np.pi * t / t[-1]) ** 1.4
        add(y, n(.05), modal([(410, 1, .10), (655, .5, .07)], n(.2), .004, rng), .25); out.append(fade(norm(hp(y, 110), -7), .004, .08))
    for k in range(2):                       # one breath, out through the mouth
        N = n(.42); u = np.linspace(0, 1, N)
        y = noise(rng, N, [(200, -22), (520, -5), (1150, 0), (2300, -7), (3400, -9), (6500, -20), (12000, -40)]) * np.minimum(1, u / (.10 + .06 * k)) * (1 - u) ** 1.5
        out.append(fade(norm(hp(y, 150), -8), .01, .12))
    for _ in range(4):
        N = n(.13); j = rng.uniform(.9, 1.1)
        y = modal([(86 * j, 1, .075), (168 * j, .7, .055), (305 * j, .3, .035)], N, .004, rng) + noise(rng, N, [(70, 0), (300, -6), (1100, -22), (5000, -50)]) * env(N, .004, .05) * .3
        out.append(fade(norm(hp(y, 40), -6), .001, .04))
    return ('bank', out)

def sewing():
    """A treadle machine upstairs: seams of different lengths with the cloth turned between them."""
    rng = R('sewing'); N = n(6.0); y = np.zeros(N)
    for a, L in ((.1, 1.7), (2.35, .8), (3.6, 1.9)):
        t = a; st = 0
        while t < a + L:
            u = (t - a) / L; rate = 13.5 * min(1, .35 + u * 5, .3 + (1 - u) * 5); g = rng.uniform(.8, 1)
            cadd(y, t * SR, modal([(330, .7, .03), (890, .5, .022), (2100, .25, .014)], n(.05), .0012, rng), g)
            cadd(y, (t + .45 / rate) * SR, modal([(540, .4, .02), (1500, .35, .016), (3300, .12, .01)], n(.04), .001, rng), g * .7)
            if st % 5 == 0: cadd(y, t * SR, modal([(120, 1, .09), (247, .5, .06)], n(.14), .012, rng), .8)     # the treadle board
            t += 1 / rate; st += 1
        M = n(L); u = np.linspace(0, 1, M); cadd(y, a * SR, noise(rng, M, [(120, -4), (300, 0), (900, -6), (3000, -20), (8000, -40)]) * np.minimum(1, np.minimum(u * 6, (1 - u) * 6)), .035)
    return ('loop', y)


def hooves_wood():
    """0-4 iron on end-grain wood block."""
    rng = R('hooves'); return [_hoof(rng, 'wood', i) for i in range(5)]

def odds():
    """0-1 whip, 2 smoke breathed out, 3-4 bread torn, 5 gas lamp pop, 6 iron shutter up, 7 down, 8-9 a bicycle leant on a wall, 10 policeman's whistle."""
    rng = R('odds'); out = []
    for k in range(2):
        N = n(.4); y = np.zeros(N); L = n(.16); u = np.linspace(0, 1, L); add(y, 0, noise(rng, L, [(300, -20), (1200, -4), (3000, 0), (8000, -8)]) * u ** 3, .25); add(y, n(.16), noise(rng, n(.05), [(400, -8), (2000, 0), (9000, -2)]) * env(n(.05), .0003, .018), 1); out.append(fade(norm(hp(y, 200), -4), .01, .1))
    N = n(1.1); u = np.linspace(0, 1, N); out.append(fade(norm(noise(rng, N, [(250, -22), (700, -5), (1500, 0), (3500, -8), (8000, -24)]) * np.minimum(1, u / .2) * (1 - u) ** 1.4, -10), .05, .3))
    for k in range(2):
        N = n(.55); y = np.zeros(N); at = .01
        while at < .42: L = n(rng.uniform(.004, .016)); add(y, n(at), noise(rng, L, [(300, -10), (1200, 0), (3500, -3), (9000, -14)]) * env(L, .0006, .01), rng.lognormal(-1, .8)); at += rng.exponential(.011)
        out.append(fade(norm(hp(y, 200), -9), .005, .08))
    N = n(.5); y = modal([(85, 1, .09), (170, .4, .05)], N, .004, rng) + noise(rng, N, [(80, -4), (400, 0), (2500, -14), (8000, -26)]) * env(N, .006, .12) * .8; out.append(fade(norm(hp(y, 40), -7), 0, .1))
    for k in range(2):
        N = n(1.7); y = np.zeros(N); K = 24
        for i in range(K):
            v = i / K; at = 1.45 * (v ** (.8 if k else 1.15)); add(y, n(at), modal([(rng.uniform(280, 420), .7, .07), (rng.uniform(900, 1500), .6, .09), (rng.uniform(2300, 3600), .3, .05)], n(.14), .0008, rng), rng.uniform(.4, 1))
        y += cnoise(rng, N, [(200, -12), (900, 0), (3000, -4), (8000, -20)]) * .18 * np.minimum(1, np.linspace(0, 8, N)); add(y, n(1.48), modal([(110, 1.4, .16), (340, .9, .12), (1150, .5, .1)], n(.2), .001, rng), 2.2 if k else 1.1); out.append(fade(norm(hp(y, 80), -5), .01, .15))
    for k in range(2):
        N = n(.5); y = modal([(210, .5, .06), (640, .6, .09), (1530, .4, .12), (2480, .25, .1)], N, .0007, rng); add(y, n(.09 + .03 * k), modal([(690, .5, .07), (1710, .4, .1)], n(.3), .0007, rng), .5); out.append(fade(norm(hp(y, 90), -8), 0, .1))
    N = n(1.0); t = np.arange(N) / SR; tr = .5 + .5 * np.sin(TAU * 34 * t); f = 2650 + 70 * tr; ph = TAU * np.cumsum(f) / SR; y = (np.sin(ph) + .2 * np.sin(2 * ph)) * (.35 + .65 * tr) + .15 * noise(rng, N, [(1500, -12), (2700, 0), (6000, -12)]); out.append(fade(norm(y * np.minimum(1, t / .03), -8), .01, .12))
    return ('bank', out)
