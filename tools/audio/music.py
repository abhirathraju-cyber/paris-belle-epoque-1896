"""Barrel organ. The instrument is synthesised; the tunes are Verdi's "La donna e mobile" (1851) and the old song "Malbrough s'en va-t-en guerre" (18th century)."""
import numpy as np
from dsp import *
def organ():
    rng = np.random.default_rng(1896); notes = []; at = 0.0
    def bars(tune, chords, e, per, waltz):
        nonlocal at
        for mel, (b, c, d) in zip(tune, chords):
            for k, m, L in mel: notes.append((at + k * e, m, L * e * .93, .9, .22))
            for k in ((0,) if waltz else (0, 3)):
                notes.append((at + k * e, b, e * 1.2, .8, 0)); [notes.append((at + (k + j) * e, m, e * .55, .27, 0)) for j in (1, 2) for m in (c, d)]
            at += per * e
    C, G7, F = (48, 64, 67), (43, 62, 65), (41, 60, 65); p = lambda a, b, c: [(0, a, 1), (1, b, 1), (2, c, 1)]; q = lambda a, b, c: [(0, a, 1.5), (1.5, b, .5), (2, c, 1)]
    A = [p(76, 76, 76), q(79, 77, 74), p(74, 74, 74), q(77, 76, 72), p(76, 74, 72), [(0, 71, 2), (2, 69, 1)], p(74, 72, 69), [(0, 69, 1.5), (1.5, 67, 1.3)]]
    B = A[:4] + [p(76, 74, 72), [(0, 71, 2), (2, 69, 1)], p(67, 69, 71), [(0, 72, 2.6)]]; H = [C, G7, G7, C, C, F, G7, C]
    bars(A + B, H + H, .225, 3, True); at += .5
    M = [[(0, 76, 2), (2, 76, 1), (3, 76, 1), (4, 74, 1), (5, 76, 1)], [(0, 77, 3), (3, 76, 2), (5, 76, 1)], [(0, 74, 2), (2, 74, 1), (3, 74, 1), (4, 72, 1), (5, 74, 1)], [(0, 76, 3), (3, 72, 2), (5, 76, 1)]]
    N2 = [M[0], [(0, 77, 3), (3, 81, 2), (5, 81, 1)], [(0, 79, 1), (1, 79, 1), (2, 79, 1), (3, 77, 2), (5, 74, 1)], [(0, 72, 4), (5, 76, 1)]]
    J = [C, F, G7, C, C, F, G7, C]; notes.append((at, 76, .16, .9, .22)); at += .18; bars(M + N2 + M + N2, J + J, .175, 6, False); at += 1.6
    N = n(at); y = np.zeros(N); air = cnoise(rng, N, [(200, -20), (1500, 0), (6000, -14)]) * .012
    for t0, m, L, g, reed in notes:
        f = 440 * 2 ** ((m - 69) / 12) * 2 ** (np.sin(m * 7.7) * 7 / 1200); K = n(L + .05); t = np.arange(K) / SR; ph = TAU * f * np.cumsum(1 + .0035 * np.sin(TAU * 5.8 * (t + t0))) / SR; s = np.sin(ph) + .30 * np.sin(3 * ph) + .10 * np.sin(5 * ph) + reed * sum(np.sin(j * ph + j) / j ** .8 for j in range(1, 9) if j * f < 7000)
        s += .22 * noise(rng, K, [(f, -10), (f * 2.4, 0), (7000, -16)]) * np.exp(-t / .018); cadd(y, (t0 + rng.normal(0, .006)) * SR, s * np.minimum(1, t / .016) * np.minimum(1, (t[-1] - t) / .045), g)
    wob = 1 + .10 * np.sin(TAU * 1.6 * np.arange(N) / SR); return ('loop', cfilter(y / np.max(np.abs(y)) * wob + air, [(60, -20), (110, -2), (400, 0), (3000, 0), (6000, -8), (9500, -30)]))
