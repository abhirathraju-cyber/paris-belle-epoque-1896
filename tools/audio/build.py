"""Render every sound, encode AAC with macOS afconvert, decode it again, measure the DECODED file, write the manifest.
   python3 tools/audio/build.py [name ...]     (no names = all)"""
import sys, os, json, subprocess, hashlib, wave
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from dsp import SR, n, db
from slim import slim
import synth as S, cuts as C, music as M
from PIL import Image, ImageDraw
# name: (function, kbit/s, set, loop RMS dBFS, sample rate). first: before riding; rest: streams in after; late: when something near needs it
LO, MID = 22050, 32000
SOUNDS = {
 'hooves': (C.hooves, 40, 'first', 0, MID), 'wheel_light': (C.wheel_light, 32, 'first', -20, LO), 'wheel_heavy': (C.wheel_heavy, 24, 'first', -20, LO), 'tyre_setts': (S.tyre_setts, 32, 'first', -20, LO), 'tyre_smooth': (S.tyre_smooth, 20, 'first', -20, LO),
 'bike': (S.bike, 56, 'first', 0), 'crowd': (C.crowd, 24, 'first', -20, LO), 'wind_ear': (S.wind_ear, 16, 'first', -20, LO), 'steps': (C.steps, 40, 'first', 0, MID), 'sparrows': (C.sparrows, 28, 'first', -29, MID), 'chain': (S.chain, 24, 'first', -20, LO),
 'cafe': (C.cafe, 28, 'rest', -20, LO), 'few': (C.few, 24, 'rest', -20, LO), 'ride': (S.ride, 24, 'rest', 0, LO), 'cloth': (S.cloth, 20, 'rest', -20, LO), 'skid': (S.skid, 32, 'rest', -20, LO), 'scrape': (S.scrape, 32, 'rest', -20, LO), 'tyre_grit': (S.tyre_grit, 32, 'rest', -20, MID),
 'harness': (C.harness, 40, 'rest', 0, MID), 'snort': (C.snort, 32, 'rest', 0, MID), 'hoof_wood': (lambda: ('bank', S.hooves_wood()), 32, 'rest', 0, LO), 'splash': (C.splash, 40, 'rest', 0, MID),
 'bell_hour': (C.bell_hour, 32, 'rest', 0, LO), 'bell_half': (C.bell_half, 32, 'rest', 0, LO), 'bell_far': (C.bell_far, 32, 'rest', 0, LO), 'horn': (C.horn, 32, 'rest', 0, LO), 'air_square': (C.air_square, 20, 'rest', -20, LO), 'leaves': (S.leaves, 24, 'rest', -20, MID),
 'swifts': (C.swifts, 32, 'rest', 0, MID), 'pigeons': (C.pigeons, 32, 'rest', 0, LO), 'dog': (C.dog, 32, 'rest', 0, LO), 'cat': (C.cat, 32, 'late', 0, LO), 'door': (C.door, 32, 'rest', 0, LO), 'shopbell': (C.shopbell, 40, 'rest', 0, MID),
 'fountain': (C.fountain, 32, 'late', -20, MID), 'rain': (C.rain, 32, 'late', -20, MID), 'rain_awning': (C.rain_awning, 32, 'late', -20, LO), 'laugh': (C.laugh, 32, 'late', 0, LO), 'gasp': (C.gasp, 32, 'late', 0, LO),
 'whistle_train': (C.whistle_train, 28, 'late', 0, LO), 'chair': (C.chair, 32, 'late', 0, LO), 'table': (C.table, 48, 'late', 0, MID), 'coins': (C.coins, 48, 'late', 0, MID), 'match': (C.match, 40, 'late', 0, MID), 'broom': (C.broom, 40, 'late', 0, MID), 'paper': (C.paper, 40, 'late', 0, MID),
 'anvil': (C.anvil, 40, 'late', 0, MID), 'sewing': (S.sewing, 20, 'late', -22, LO), 'organ': (M.organ, 24, 'late', -20, LO), 'piano': (C.piano, 24, 'late', -20, LO), 'odds': (S.odds, 40, 'late', 0, MID), 'book': (C.book, 40, 'late', 0, MID),
}
ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = ROOT + '/public/audio'; ART = ROOT + '/artifacts/audio'
PAD = 0.12      # loops carry this much of their own other end on both sides, so any window of exactly `loop` seconds is seamless
GAP = 0.10      # silence between shots in a bank
LEAD = 0.02     # silence before the first shot

def wav_write(p, x, rate=SR):
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((np.clip(x, -1, 1) * 32767).round().astype('<i2').tobytes())
def wav_read(p):
    with wave.open(p, 'rb') as w: return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768

def onset(x):
    """Same rule as src/sound/bank.ts: first sample above 2 % of the file's peak."""
    return int(np.argmax(np.abs(x) > 0.02 * np.max(np.abs(x))))

def spectrogram(x, path, title):
    W, H = 900, 360; N = 2048; hop = max(64, x.size // W); X = np.concatenate([x, np.zeros(N)]); win = np.hanning(N)
    cols = [np.abs(np.fft.rfft(X[i:i + N] * win)) / (N / 4) for i in range(0, x.size, hop)][:W]
    S = 20 * np.log10(np.array(cols).T + 1e-7); F = np.fft.rfftfreq(N, 1 / SR); y = np.geomspace(40, 16000, H)
    G = np.array([np.interp(y, F, S[:, i]) for i in range(S.shape[1])]).T[::-1]; g = np.clip((G + 95) / 90, 0, 1)
    rgb = np.stack([np.clip(g * 2.2 - .5, 0, 1), np.clip(g * 1.6 - .45, 0, 1), np.clip(.25 + g * .9 - 1.2 * np.maximum(0, g - .6), 0, 1) * (g > 0)], -1)
    im = Image.fromarray((rgb * 255).astype('u1')).resize((W, H)); d = ImageDraw.Draw(im)
    for f in (100, 200, 500, 1000, 2000, 5000, 10000): yy = H - 1 - int(np.log(f / 40) / np.log(400) * H); d.line([(0, yy), (6, yy)], fill='white'); d.text((8, yy - 6), str(f), fill='white')
    d.text((60, 4), f'{title}  {x.size / SR:.2f}s', fill='white'); im.save(path)

def one(name):
    fn, kbps, which, rms, *low = SOUNDS[name]; rate = low[0] if low else SR; C._now[0] = name; kind, data = fn(); e = {'set': which}
    if kind == 'loop':
        x = data - np.mean(data); x = x * db(rms) / np.sqrt(np.mean(x * x)); pk = np.max(np.abs(x)); lim = db(-3)
        if pk > lim:                                  # soft knee only on the rare tallest grains
            k = .55 * lim; a = np.abs(x); x = np.where(a > k, np.sign(x) * (k + (lim - k) * np.tanh((a - k) / (lim - k))), x); x -= np.mean(x)
        p = n(PAD); y = np.concatenate([x[-p:], x, x[:p]]); e['loop'] = x.size / SR
    else:
        parts = [np.zeros(n(LEAD))]; shots = []; at = parts[0].size
        for s in data: shots.append([round(at / SR, 5), round(s.size / SR, 5)]); parts += [s, np.zeros(n(GAP))]; at += s.size + n(GAP)
        y = np.concatenate(parts); e['shots'] = shots; e['onset'] = round(onset(y) / SR, 5)
    os.makedirs(ART, exist_ok=True); os.makedirs(OUT, exist_ok=True); w, m, back = f'{ART}/{name}.wav', f'{OUT}/{name}.m4a', f'{ART}/{name}.dec.wav'
    if rate != SR:                                    # dull or distant sounds need no top octave: half the rate, by spectrum
        y = np.concatenate([y, np.zeros(-y.size % 2)]); M = int(round(y.size * rate / SR)); M += M % 2; F = np.fft.rfft(y)[:M // 2 + 1]; F[-1] = 0; y = np.fft.irfft(F, M) * M / y.size
    wav_write(w, y, rate)
    subprocess.run(['afconvert', '-f', 'm4af', '-d', f'aac@{rate}', '-c', '1', '-b', str(kbps * 1000), '-q', '127', '-s', '2', '--no-filler', w, m], check=True, capture_output=True); slim(m)
    subprocess.run(['afconvert', '-f', 'WAVE', '-d', f'LEI16@{SR}', '-c', '1', m, back], check=True, capture_output=True)
    z = wav_read(back); raw = open(m, 'rb').read(); e['bytes'] = len(raw); e['v'] = hashlib.sha1(raw).hexdigest()[:8]
    spectrogram(z, f'{ART}/{name}.png', name)
    e['from'] = sorted(C.USED.get(name, []))
    return name, e, dict(peak=20 * np.log10(np.max(np.abs(z))), rms=10 * np.log10(np.mean(z * z)), dc=float(np.mean(z)), len=z.size / SR, src=y.size / rate)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SOUNDS); mp = ROOT + '/src/sound/manifest.json'
    man = json.load(open(mp)) if sys.argv[1:] and os.path.exists(mp) else {}
    cp = ROOT + '/tools/audio/sources.json'; CR = json.load(open(cp)) if os.path.exists(cp) else {}
    with ProcessPoolExecutor(6) as ex:
        for name, e, q in ex.map(one, names):
            CR[name] = e.pop('from'); man[name] = e; print(f"{name:14s} {e['set']:5s} {e['bytes']:7d} B  peak {q['peak']:6.1f}  rms {q['rms']:6.1f}  dc {q['dc']:+.5f}  {q['len']:.3f}s (src {q['src']:.3f})")
    old = json.load(open(mp)) if os.path.exists(mp) else {}; man = {k: man[k] for k in SOUNDS if k in man} | {k: old[k] for k in ('cries', 'mutter') if k in old}   # those two come from voices.py
    json.dump(man, open(mp, 'w'), separators=(',', ':')); json.dump({k: CR[k] for k in SOUNDS if CR.get(k)}, open(cp, 'w'), indent=1)
    print('first', sum(e['bytes'] for e in man.values() if e['set'] == 'first'), 'late', sum(e['bytes'] for e in man.values() if e['set'] == 'late'), 'total', sum(e['bytes'] for e in man.values()))
