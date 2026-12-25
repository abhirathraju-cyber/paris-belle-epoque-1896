"""Sounds cut from open recordings in raw/audio (fetch.py gets them; CREDIT below names them). Same return values as synth.py."""
import glob, subprocess, tempfile, os, json
import numpy as np
from dsp import *
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.dirname(os.path.dirname(HERE)) + '/raw/audio/'
USED = {}          # sound name -> source files, for the credits
_now = [None]; _memo = {}

def src(key):
    """The recording whose file name contains `key`, mono, 44.1 kHz."""
    f = sorted(glob.glob(RAW + '*' + glob.escape(key) + '*')); assert f, key; f = f[0]; USED.setdefault(_now[0], set()).add(os.path.basename(f))
    if f not in _memo:
        t = tempfile.mktemp('.wav'); subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16@44100', '-c', '1', f, t], check=True, capture_output=True)
        import wave
        with wave.open(t) as w: _memo[f] = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768
        os.unlink(t)
    return _memo[f]
def part(key, a, b): x = src(key); return x[n(a):n(b)].copy()

def clean(x, noise_from=None, cut=2.0, floor=.12):
    """Tape hiss and hum taken down: each band is turned down where it is no louder than the recording's own quiet moments."""
    N, H = 1024, 256; w = np.hanning(N + 1)[:N]; pad = np.concatenate([np.zeros(N), x, np.zeros(N)])
    st = lambda y: np.array([np.fft.rfft(y[i:i + N] * w) for i in range(0, y.size - N, H)])
    X = st(pad); Q = np.abs(st(noise_from) if noise_from is not None else X[4:-4]); q = np.percentile(Q, 20, 0) * 1.25; q = np.convolve(q, np.ones(3) / 3, 'same')
    M = np.abs(X); g = np.clip(1 - cut * q / np.maximum(M, 1e-9), floor, 1); g = np.stack([np.convolve(g[:, k], np.ones(3) / 3, 'same') for k in range(g.shape[1])], 1)
    out = np.zeros(pad.size); s = np.zeros(pad.size)
    for i, F in enumerate(X * g): out[i * H:i * H + N] += np.fft.irfft(F, N) * w; s[i * H:i * H + N] += w * w
    return (out / np.maximum(s, 1e-3))[N:N + x.size]

def hits(x, count, length, gap=.12, lead=.006, choose='loud'):
    """The clearest single blows in x, in order of time."""
    h = n(.004); e = np.sqrt(np.convolve(x * x, np.ones(h) / h, 'same')); slow = np.concatenate([np.zeros(n(.03)), e])[:e.size]; ratio = e / (np.sqrt(np.convolve(slow ** 2, np.ones(n(.03)) / n(.03), 'same')) + 1e-4)
    score = e * np.minimum(ratio, 12); got = []; s = score.copy(); s[-n(length):] = 0; s[:n(.02)] = 0
    while len(got) < count and s.max() > 0:
        k = int(np.argmax(s)); lo = max(0, k - n(.02)); pk = e[lo:k + n(.02)].max(); on = lo + int(np.argmax(e[lo:k + n(.02)] > .25 * pk)); got.append(on); s[max(0, k - n(gap)):k + n(gap)] = 0
    return [x[max(0, a - n(lead)):a + n(length)].copy() for a in sorted(got)]
def shot(x, peak=-4, a=.002, b=.05, low=60): return fade(norm(hp(x, low), peak), a, b)

def loop(x, length, over=1.2):
    """Join the end to the beginning over `over` seconds at equal power."""
    L, O = n(length), n(over); assert x.size >= L + O, (x.size / SR, length, over); y = x[:L].copy(); t = np.linspace(0, np.pi / 2, O); y[:O] = x[:O] * np.sin(t) + x[L:L + O] * np.cos(t); return y
def even(x, sec=.8, limit=2.5):
    """Take out slow swells, circularly, so that a loop does not come round like breathing."""
    B = max(8, int(x.size / SR / .1)); w = x.size / B; e = np.array([np.mean(x[int(i * w):int((i + 1) * w)] ** 2) for i in range(B)]); k = max(1, int(sec / .1)); h = np.hanning(2 * k + 3)[1:-1]
    s = np.array([np.sum(h * e[(i + np.arange(-k, k + 1)) % B]) / h.sum() for i in range(B)]); g = np.clip(np.sqrt(e.mean() / s), 1 / limit, limit); p = np.arange(x.size) / w - .5; b = np.floor(p).astype(int); f = p - b; return x * (g[b % B] * (1 - f) + g[(b + 1) % B] * f)

# ------------------------------------------------------------- horses
def hooves():
    """0-9 iron shoe on granite: ten single falls from two recordings of one horse walking and trotting on stone."""
    a = clean(part('G38-10', 26, 82), cut=2.4); b = clean(part('R13-17', 3.6, 7.6), cut=2.2)
    out = hits(a, 7, .30, .25) + hits(b, 3, .28, .15)
    return ('bank', [shot(fade(x * np.exp(-np.arange(x.size) / SR / .13), 0, .08), -4, .001, .08, 70) for x in out])
def splash():
    """0-3 what a hoof or a foot adds on wet stone."""
    x = part('R13-24', 0, 12) if glob.glob(RAW + '*R13-24*') else None; rng = np.random.default_rng(5); out = []
    for i in range(4):
        N = n(.26); y = noise(rng, N, [(200, -22), (900, -10), (2500, 0), (6000, -3), (12000, -14)]) * env(N, .004, .09 + .02 * i) * .6
        for _ in range(16): L = n(rng.uniform(.006, .02)); f = rng.uniform(900, 5200); t = np.arange(L) / SR; add(y, n(rng.uniform(.005, .17)), np.sin(TAU * f * (t + 6 * t * t)) * np.hanning(L), rng.uniform(.1, .5))
        out.append(shot(y, -6, .002, .06, 180))
    return ('bank', out)
def harness():
    a = clean(part('R12-59', 0, 48)); b = clean(part('R12-62', 0, 41)); return ('bank', [shot(x, -6, .01, .15, 200) for x in hits(a, 3, .5, 1, .03) + hits(b, 3, .5, 1, .03)])
def snort():
    a = clean(src('R13-04')); return ('bank', [shot(a[n(s):n(e)], -5, .02, .15, 90) for s, e in ((.8, 1.95), (5.4, 6.6), (10.1, 11.3))])
# ------------------------------------------------------------- wheels
def wheel_light():
    x = part('R27-26', .8, 8.9); y = loop(x, 6.6, 1.0); z = loop(clean(part('R22-03', .8, 11.5)), 6.6, 1.0); r = lambda q: q / np.sqrt(np.mean(q * q)); return ('loop', even(cfilter(r(y) * .8 + r(z) * .55, [(40, -30), (80, -4), (200, 0), (2500, 0), (7000, -7), (12000, -22)])))
def wheel_heavy():
    y = loop(part('R28-01', 11, 21.5), 9, 1.2); return ('loop', even(cfilter(y, [(35, -30), (70, -5), (130, 0), (2500, 2), (7000, -6), (12000, -22)])))
# ------------------------------------------------------------- feet
def steps():
    """0-7 a leather sole on pavement, 8-13 on worn stone."""
    a = clean(part('R10-53', .3, 33)); b = clean(part('R10-50', 0, 32)); return ('bank', [shot(x * np.exp(-np.arange(x.size) / SR / .16), -6, .002, .1, 70) for x in hits(a, 8, .3, .3) + hits(b, 6, .3, .3)])
# ------------------------------------------------------------- people
def _walla(parts, length, eq):
    y = 0
    for g, key, a, b in parts: x = clean(part(key, a, b), cut=1.6, floor=.2); reps = int(np.ceil((length + 1.5) * SR / x.size)); x = np.concatenate([x] * reps) if reps > 1 else x; q = loop(x, length, 1.2); y = y + g * q / np.sqrt(np.mean(q * q))
    return ('loop', even(cfilter(y, eq), 1.0, 2))
def cafe():
    """French talk, several rooms of it laid together so that no sentence stands out."""
    return _walla([(1, 'G30-64', 8.4, 20.2), (.8, 'G30-72', 10, 26), (.7, 'G30-72', 30, 46), (.7, 'G30-68a', 5, 21), (.6, 'G30-64', 21.4, 33.2)], 13, [(60, -40), (140, -6), (250, 0), (3000, 1), (5000, -6), (10000, -24)])
def crowd():
    """People in the street."""
    return _walla([(1, 'G30-69', 8, 26), (.6, 'G30-66', 8, 26), (.7, 'G30-68a', 22, 39)], 14, [(70, -40), (160, -8), (300, 0), (2500, 0), (5000, -8), (10000, -28)])
def few():
    """Three or four men talking."""
    return _walla([(1, 'G30-72', 14, 30)], 10, [(70, -40), (150, -8), (300, 0), (2500, 0), (5000, -6), (10000, -24)])
def laugh():
    a = clean(src('R15-84')); return ('bank', [shot(a[n(s):n(e)], -6, .05, .4, 120) for s, e in ((3.9, 6.6), (7.8, 10.2))])
def gasp():
    a = clean(src('R27-20')); return ('bank', [shot(a[n(s):n(e)], -6, .05, .5, 120) for s, e in ((3.5, 5.6), (27.8, 30.0))])
# ------------------------------------------------------------- animals
def sparrows(): x = clean(part('mariemoineaux', 96, 112), cut=2.2, floor=.05); return ('loop', loop(cfilter(x, [(1200, -60), (1900, -14), (2600, 0), (9000, 0), (14000, -10)]), 13, 1.2))
def swifts():
    x = clean(part('MJC031', 54, 66), cut=2.4, floor=.04); x = cfilter(x, [(2200, -70), (3200, -14), (4000, 0), (12000, 0)]); return ('bank', [shot(x[n(a):n(a + 2.6)], -6, .4, .7, 1500) for a in (1.6, 4.3, 7.4)])
def pigeons():
    a = clean(src('R01-28')); w = clean(part('R21-40b', 1, 20)); return ('bank', [shot(a[n(s):n(e)], -7, .05, .2, 150) for s, e in ((.7, 2.8), (3.4, 5.3))] + [fade(shot(w[n(12):n(13.9)], -5, .02, .6, 120) * np.linspace(1, .25, n(1.9)), 0, .3)])
def dog():
    a = clean(src('R29-56')); b = clean(src('R01-62')); return ('bank', [shot(a[n(4.8):n(6.6)], -5, .02, .2, 150), shot(a[n(3.35):n(4.1)], -5, .02, .2, 150), shot(b[n(1.0):n(3.2)], -5, .02, .2, 200)])
def cat():
    a = clean(src('G12-36')); return ('bank', [shot(a[n(s):n(e)], -7, .04, .15, 250) for s, e in ((2.8, 4.3), (6.1, 8.2), (10.1, 11.7))])
# ------------------------------------------------------------- bells, horns
def _stroke(key, a, dur, gate=True):
    x = part(key, max(0, a - .3), a + dur + .4); on = int(np.argmax(np.abs(x) > .2 * np.abs(x).max())); x = x[max(0, on - n(.004)):][:n(dur)]; return fade(norm(hp(x, 70), -3), .001, dur * .35)
def bell_hour(): return ('bank', [_stroke('TrithStLegerGrave', 20.5, 11)])
def bell_half(): return ('bank', [_stroke('TrithStLegerAigue', 15.6, 9)])
def bell_far(): return ('bank', [_stroke('TourduGuet', 9.6, 9)])
def horn():
    """Two notes on a horn: the omnibus conductor's."""
    x = clean(src('R12-46')); return ('bank', [shot(x[n(7.45):n(10.5)], -5, .02, .15, 150), shot(x[n(7.45):n(9.0)], -5, .02, .1, 150)])
def whistle_train():
    x = clean(src('G48-09'), cut=2.6); y = clean(src('G48-07'), cut=2.6); return ('bank', [shot(nfilter(q, [(200, -30), (600, -2), (1500, 0), (3000, -8), (6000, -30)]), -6, .1, .6, 200) for q in (x[n(4.9):n(10.2)], y[n(8.3):n(15.4)])])
# ------------------------------------------------------------- weather and water
def rain(): return ('loop', even(loop(cfilter(part('R22-16', 3, 27), [(60, -40), (150, -12), (400, -2), (12000, 0)]), 10, 1.5)))
def rain_awning(): return ('loop', even(loop(cfilter(part('flat roof', 2, 24), [(60, -40), (120, -8), (300, 0), (1500, 0), (4000, -7), (12000, -24)]), 8, 1.2)))
def fountain(): return ('loop', even(loop(cfilter(part('WATRFoun', 1, 22), [(60, -40), (150, -8), (400, 0), (12000, 0)]), 9, 1.2)))
def air_square():
    """Place des Vosges itself, on an autumn evening, with everything below 350 Hz (engines) taken off."""
    return ('loop', even(loop(cfilter(part('PLACEDESVOSGESFOUNTAINS', 92, 112), [(200, -60), (380, -14), (700, 0), (6000, 0), (12000, -14)]), 11, 2), .6, 3))
# ------------------------------------------------------------- things
def door():
    """0 open, 1 shut, 2 a heavier one open, 3 shut."""
    a = clean(src('Light wooden door open')); b = clean(src('Wooden door opens and closes_')); return ('bank', [shot(a[n(.1):n(1.1)], -7, .01, .2), shot(a[n(2.45):n(3.4)], -4, .01, .25), shot(b[n(.3):n(1.7)], -7, .01, .3), shot(b[n(3.3):n(4.6)], -4, .01, .3)])
def shopbell(): x = clean(src('R04-62')); return ('bank', [shot(x[n(3.55):n(5.9)], -6, .01, .8, 200), shot(x[n(8.8):n(11.0)], -6, .01, .8, 200)])
def chair(): x = clean(src('R30-08')); return ('bank', [shot(x[n(s):n(e)], -7, .03, .12, 120) for s, e in ((6.85, 7.5), (8.55, 9.4), (15.3, 16.2))])
def table():
    """0-2 a glass set down, 3-5 glasses touch, 6-8 cup and saucer, 9-10 pouring."""
    a = clean(src('R28-32')); c = clean(src('R19-11')); p = clean(src('R30-23')); down = [a[n(s - .02):n(s + .45)] for s in (12.9, 19.5, 11.05)]; clink = [nfilter(q, [(600, -40), (1500, -8), (2500, 0), (14000, 0)]) for q in hits(cfilter(a[n(20.9):n(34)], [(1500, -40), (2500, 0)]), 3, .4, .7)]
    return ('bank', [shot(q, -5, .003, .15, 90) for q in down] + [shot(q, -7, .002, .2, 600) for q in clink] + [shot(q, -6, .003, .15, 120) for q in hits(c[n(5):n(14)], 3, .35, .5)] + [shot(nfilter(p[n(s):n(e)], [(250, -40), (450, 0), (12000, 0)]), -8, .05, .25, 300) for s, e in ((6.1, 7.8), (9.7, 11.4))])
def coins():
    """0-3 a coin or two put down, 4-5 a handful swept up."""
    a = clean(src('R17-58')); b = clean(src('R15-81')); d = clean(src('R27-31')); return ('bank', [shot(x, -6, .002, .12, 200) for x in hits(b[n(.2):n(3.5)], 3, .35, .4)] + [shot(a[n(3.4):n(4.1)], -6, .01, .15, 200)] + [shot(d[n(1.6):n(2.9)], -7, .05, .3, 200), shot(d[n(2.8):n(4.1)], -7, .05, .3, 200)])
def match(): x = clean(src('R16-13')); return ('bank', [shot(x[n(s):n(s + 1.15)], -6, .01, .5, 200) for s in (1.95, 5.9, 8.65)])
def broom(): x = clean(src('R18-41')); return ('bank', [shot(x[n(s):n(s + .75)], -8, .08, .25, 300) for s in (6.45, 8.1, 8.95, 10.6)])
def paper(): x = clean(part('R17-42', 4.2, 7.6)); return ('bank', [shot(x[n(.1):n(1.2)], -8, .03, .3, 300), shot(x[n(1.6):n(2.9)], -8, .03, .3, 300), shot(clean(src('R15-04'))[n(.8):n(1.7)], -6, .02, .2, 250)])
def anvil():
    """0-4 a smith at the anvil, 5-9 a hammer on nails."""
    a = clean(part('SchmiedNageln', 4.6, 7.6), cut=1.5); b = clean(part('R28-41', 26.6, 35.5)); return ('bank', [shot(x, -5, .001, .15, 120) for x in hits(a, 5, .27, .2)] + [shot(x, -5, .001, .1, 120) for x in hits(b, 5, .3, .3)])
def piano():
    """Chopin, Prelude in A major, op. 28 no. 7 (1839), then a wait, heard through an upstairs window. The file goes on into no. 8, which is left out."""
    x = src('Prelude Op. 28 no. 7'); a = int(np.argmax(np.abs(x) > .01)); q = x[n(26):n(38)]; h = n(.05); e = np.array([np.mean(q[i:i + 4 * h] ** 2) for i in range(0, q.size - 4 * h, h)]); end = n(26) + int(np.argmin(e)) * h + 2 * h
    x = fade(x[max(0, a - n(.05)):end], .01, .5); return ('loop', cfilter(np.concatenate([x, np.zeros(n(8))]), PIANO))
PIANO = [(40, -30), (90, -3), (250, 0), (2500, 0), (5000, -8), (9000, -30)]
def book():
    """For the player's own things: 0 something found (a pencil stroke, one small bell), 1 notebook opened, 2 shut, 3-5 a page turned, 6 air rising, 7 air falling, 8 shutter of a wooden plate camera, 9 plate holder pushed home. Pages are recorded, the rest is made."""
    import dsp as D
    rng = np.random.default_rng(1896); x = clean(src('R17-54'), cut=1.8, floor=.05); page = lambda a, b, p=-9: shot(x[n(a):n(b)], p, .02, .15, 250); out = []
    def put(y, at, g, k=1): i = n(at); m = min(g.size, y.size - i); y[i:i + m] += g[:m] * k
    wood = lambda f, N, k=1: D.modal([(f, 1, .05), (f * 2.3, .6, .035), (f * 4.1, .35, .025), (f * 7.3, .2, .015)], N, .0006, rng) * k
    y = np.zeros(n(.95)); L = n(.085); u = np.linspace(0, 1, L); put(y, .01, D.noise(rng, L, [(700, -24), (2200, -4), (4200, 0), (9000, -12)]) * np.sin(np.pi * u) ** .7 * (1 + .4 * np.sin(2 * np.pi * 160 * u)), .16); put(y, .13, D.modal([(1760, 1, .42), (3530, .32, .24), (5290, .12, .13)], n(.8), .002, rng), .5); out.append(shot(y, -10, .002, .25, 300))
    y = np.zeros(n(.7)); put(y, .02, D.noise(rng, n(.16), [(200, -16), (700, 0), (2500, -8), (7000, -22)]) * np.hanning(n(.16)), .5); p = page(4.15, 4.6); put(y, .14, p, .9); put(y, .1, wood(170, n(.12)), .10); out.append(shot(y, -9, .01, .15, 110))
    y = np.zeros(n(.5)); p = page(2.5, 2.75); put(y, 0, p, .6); put(y, .17, D.noise(rng, n(.1), [(90, -6), (260, 0), (1200, -8), (5000, -24)]) * np.exp(-np.linspace(0, 7, n(.1))), .9); put(y, .17, wood(135, n(.15)), .35); out.append(shot(y, -8, .005, .15, 80))
    out += [page(4.85, 5.45), page(5.55, 5.95), page(9.3, 9.95)]
    for up in (1, 0):
        N = n(1.5); t = np.linspace(0, 1, N); y = np.zeros(N); e = np.sin(np.pi * t ** (.75 if up else 1.3)) ** 1.6; q = t if up else 1 - t
        for k, f in enumerate((260, 420, 680, 1100, 1780)): y += D.noise(rng, N, [(f / 2.2, -40), (f, 0), (f * 2.2, -40)]) * np.exp(-((q * 4 - k) / 1.1) ** 2)
        out.append(shot(y * e, -15, .1, .3, 120))
    y = np.zeros(n(.42)); put(y, .01, wood(420, n(.12)), .8); put(y, .012, D.noise(rng, n(.02), [(800, -10), (3000, 0), (9000, -8)]) * np.exp(-np.linspace(0, 6, n(.02))), .5); put(y, .02, D.noise(rng, n(.08), [(500, -20), (1600, 0), (4200, -8)]) * np.hanning(n(.08)), .22); put(y, .095, wood(310, n(.16)), 1); put(y, .2, wood(520, n(.1)), .14); out.append(shot(y, -8, .001, .1, 120))
    y = np.zeros(n(.75)); L = n(.42); u = np.linspace(0, 1, L); put(y, .02, D.noise(rng, L, [(250, -20), (900, 0), (2600, -5), (7000, -22)]) * u ** .5 * (1 - .5 * u) * (1 + .35 * D.noise(rng, L, [(8, 0), (30, -6), (80, -40)]) / 3), .4); put(y, .44, wood(240, n(.2)), 1); out.append(shot(y, -9, .03, .12, 110)); return ('bank', out)
