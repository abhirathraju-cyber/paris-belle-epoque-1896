"""Small synthesis kit. Loops live in a CIRCULAR domain: noise is made from random-phase spectra and
every grain wraps round the end, so there is no seam to hide."""
import numpy as np
SR = 44100
TAU = 2 * np.pi

def n(sec): return int(round(sec * SR))
def db(x): return 10 ** (x / 20)

def interp_gain(freqs, pts):
    """pts: [(Hz, dB)...] -> linear gain on freqs, interpolated on log frequency."""
    f = np.log2(np.maximum(freqs, 1.0)); x = np.log2([p[0] for p in pts]); y = [p[1] for p in pts]
    return 10 ** (np.interp(f, x, y) / 20)

def cnoise(rng, N, pts):
    """Circular noise with the given spectrum (dB per bin), unit RMS."""
    F = np.fft.rfftfreq(N, 1 / SR)
    X = (rng.standard_normal(F.size) + 1j * rng.standard_normal(F.size)) * interp_gain(F, pts)
    X[0] = 0; X[F < 18] = 0
    x = np.fft.irfft(X, N); return x / np.sqrt(np.mean(x * x))

def cslow(rng, N, rate, lo=0.0, hi=1.0, power=1.0):
    """Smooth circular random control signal lo..hi, with changes at about `rate` Hz."""
    F = np.fft.rfftfreq(N, 1 / SR)
    X = (rng.standard_normal(F.size) + 1j * rng.standard_normal(F.size)) * np.exp(-(F / rate) ** 2); X[0] = 0
    x = np.fft.irfft(X, N); x = (x - x.min()) / (x.max() - x.min()); return lo + (hi - lo) * x ** power

def cfilter(x, pts):
    F = np.fft.rfftfreq(x.size, 1 / SR); G = interp_gain(F, pts); G[F < 18] = 0
    return np.fft.irfft(np.fft.rfft(x) * G, x.size)

def cconv(x, h):
    N = x.size; H = np.zeros(N); np.add.at(H, np.arange(h.size) % N, h)
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(H), N)

def cadd(buf, at, g, gain=1.0):
    np.add.at(buf, (int(round(at)) + np.arange(g.size)) % buf.size, g * gain)

def add(buf, at, g, gain=1.0):
    a = int(round(at)); m = min(g.size, buf.size - a)
    if m > 0: buf[a:a + m] += g[:m] * gain

def nfilter(x, pts, pad=4096):
    return cfilter(np.concatenate([x, np.zeros(pad)]), pts)[:x.size]

def noise(rng, N, pts): return cnoise(rng, max(N, 4096), pts)[:N]

def modal(modes, N, attack=0.0008, rng=None):
    """modes: [(Hz, amp, t60)]."""
    t = np.arange(N) / SR; y = np.zeros(N)
    for f, a, t60 in modes:
        if f < SR * 0.45:
            y += a * np.exp(-6.91 * t / t60) * np.sin(TAU * f * t + (rng.uniform(0, TAU) if rng is not None else 0))
    return y * (1 - np.exp(-t / attack))

def env(N, attack, t60, hold=0.0):
    t = np.arange(N) / SR
    e = np.minimum(1, t / attack) ** 1.5 if attack > 0 else np.ones(N)
    return e * np.exp(-6.91 * np.maximum(0, t - attack - hold) / t60)

def fade(x, a=0.0, b=0.02):
    x = x.copy(); na, nb = n(a), n(b)
    if na: x[:na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    if nb: x[-nb:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(nb) + 1) / nb)
    return x

def hp(x, f=30):
    """Gentle zero-phase high pass; also removes DC."""
    M = x.size + 8192; F = np.fft.rfftfreq(M, 1 / SR)
    G = 1 / np.sqrt(1 + (f / np.maximum(F, 1e-3)) ** 6); G[0] = 0
    return np.fft.irfft(np.fft.rfft(x, M) * G, M)[:x.size]

def smear(rng, sec, t60, pts):
    """Diffuse outdoor smear used only to push crowds and calls away from the ear."""
    N = n(sec); h = noise(rng, N, pts) * np.exp(-6.91 * np.arange(N) / SR / t60)
    h[0] += 6.0; return h / np.sqrt(np.sum(h * h))

def voiced(rng, N, f0, formA, formB, breath=0.04):
    """One syllable: harmonics of a moving f0 under formants gliding A -> B. f0 is an array of N Hz."""
    ph = TAU * np.cumsum(f0) / SR; mix = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, N)); y = np.zeros(N)
    F = [(a * (1 - mix) + b * mix) for a, b in zip(formA, formB)]
    bw = (90, 110, 170); amp = (1.0, 0.5, 0.22)
    for k in range(1, int(3600 / np.mean(f0)) + 1):
        fk = k * f0; g = sum(A / (1 + ((fk - Fi) / B) ** 2) for Fi, B, A in zip(F, bw, amp)) + 0.01
        y += g / k ** 0.55 * np.sin(k * ph + 0.7 * k * k)
    if breath: y += breath * noise(rng, N, [(200, -20), (1500, 0), (4000, -6), (9000, -30)])
    return y

def norm(x, peak_db=-3.0): return x * db(peak_db) / np.max(np.abs(x))
