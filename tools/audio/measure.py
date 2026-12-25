"""Judges the recordings made by artifacts/play/sound.js: loudness (BS.1770), true peak, balance of the bands, and whether hoof sounds start when hooves land. python tools/audio/measure.py [names]"""
import glob, json, os, sys, wave
import numpy as np
from scipy.signal import lfilter, resample_poly, butter, sosfilt
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/artifacts/audio/rec/'
def kweight(x, sr):
    f0, G, Q = 1681.974450955533, 3.999843853973347, .7071752369554196; K = np.tan(np.pi * f0 / sr); V = 10 ** (G / 20); B = V ** .4996667741545416; a = 1 + K / Q + K * K; x = lfilter([(V + B * K / Q + K * K) / a, 2 * (K * K - V) / a, (V - B * K / Q + K * K) / a], [1, 2 * (K * K - 1) / a, (1 - K / Q + K * K) / a], x)
    f0, Q = 38.13547087602444, .5003270373238773; K = np.tan(np.pi * f0 / sr); a = 1 + K / Q + K * K; return lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a, (1 - K / Q + K * K) / a], x)
def lufs(x, sr):
    y = np.stack([kweight(c, sr) for c in x]); b = int(.4 * sr); p = np.array([np.sum(np.mean(y[:, i:i + b] ** 2, 1)) for i in range(0, y.shape[1] - b, b // 4)]) + 1e-12; L = -.691 + 10 * np.log10(p); g = p[L > -70]
    if not g.size: return -70, L
    r = -.691 + 10 * np.log10(g.mean()) - 10; g = g[-.691 + 10 * np.log10(g) > r]; return -.691 + 10 * np.log10(g.mean()), L
for f in sorted(glob.glob(R + '*.wav')):
    n = os.path.basename(f)[:-4]
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    with wave.open(f) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).T / 32768
    if x.shape[1] < sr: continue
    I, L = lufs(x, sr); tp = 20 * np.log10(max(np.abs(resample_poly(c, 4, 1)).max() for c in x) + 1e-9); P = np.abs(np.fft.rfft(x.mean(0))) ** 2; fr = np.fft.rfftfreq(x.shape[1], 1 / sr); T = P.sum(); bands = ' '.join('%s %.0f' % (nm, 10 * np.log10(P[(fr >= a) & (fr < b)].sum() / T + 1e-9)) for nm, a, b in (('<150', 20, 150), ('150-600', 150, 600), ('600-2.5k', 600, 2500), ('2.5-6k', 2500, 6000), ('>6k', 6000, 20000)))
    j = json.load(open(f[:-4] + '.json')); print('%-9s %.1fs LUFS %.1f (short %.0f to %.0f) peak %.1f | %s | %s voices %s, cars %s, %.2f ms' % (n, x.shape[1] / sr, I, np.percentile(L, 5), np.percentile(L, 98), tp, bands, j['kind'], j['most'], len(j['cars']), j['ms'] or 0))
    # hooves: a strike in the sound against the moment the clip puts the foot down
    H = [q for q in j['log'] or [] if q.get('name') in ('hooves', 'hoof_wood') and q['gain'] > .15]
    if len(H) > 6:
        m = sosfilt(butter(4, [900, 4000], 'band', fs=sr, output='sos'), x.mean(0)); e = np.sqrt(np.convolve(m * m, np.ones(int(.004 * sr)) / int(.004 * sr), 'same')); d = []
        for q in sorted(H, key=lambda q: q['d'])[:60]:
            k = int((q['t'] - j['t0']) * sr)
            if k < 3000 or k > e.size - 5000: continue
            s = e[k - int(.03 * sr):k + int(.06 * sr)]; s2 = np.diff(s); on = np.argmax(s2) / sr * 1000 - 30; d.append(on)
        if d: print('          hooves: %d booked, sound rises %.0f ms after the foot (middle half %.0f to %.0f)' % (len(H), np.median(d), *np.percentile(d, [25, 75])))
