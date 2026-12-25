"""Spoken French, made ahead of time with Piper (offline). Finds the French lines in src/life and src/game, says each in one or two voices, has a speech recogniser write down what it hears, and keeps only what was understood.
Needs its own Python with piper-tts, onnx, faster-whisper, scipy, pyworld and 'setuptools<80', and the two voices, patched for timing: python -m piper.patch_voice_with_alignment <voice>.onnx
    <venv>/bin/python tools/audio/voices.py <folder with mls-al.onnx, siwis-al.onnx> [lines|cries|index|m3]
Voices: fr_FR-mls-medium (Multilingual LibriSpeech, CC BY 4.0) and fr_FR-siwis-medium (SIWIS, CC BY 4.0). The mls voice babbles on short lines, so each line is spoken in the middle of a long sentence and cut out by the model's own timings."""
import glob, hashlib, json, os, re, subprocess, sys, tempfile, unicodedata, wave
import numpy as np
from piper import PiperVoice, SynthesisConfig
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); from slim import adts, slim
OUT = ROOT + '/public/audio/v/'; INDEX = ROOT + '/src/sound/voices.json'; VD = sys.argv[1]; SR = 22050
BIG = len(sys.argv) > 2 and sys.argv[2] == 'm3'          # the bigger map's lines: kept out of public/, asked for only by src/sound/rosiers.ts
if BIG: OUT = ROOT + '/src/sound/m3/v/'; INDEX = ROOT + '/src/sound/m3/voices.json'
OF_BIG = re.compile(r'/life/(rosiers|quays|rivoli|hose|sentry)\.ts$|/rooms/(gossip|market|dealer|barber|winebar|haggle)\.ts$')
PRE = 'Le vieux marchand se tourna vers la porte de la boutique, et il lui dit alors, '; POST = " et puis il s'en alla tranquillement par la grande rue."
# speaker numbers of mls chosen by word error on test lines, then by a natural spread of pitch; S = siwis
CAST = json.load(open(HERE + '/voices.json'))
_v = {}
def model(k):
    if k not in _v: _v[k] = PiperVoice.load(f'{VD}/{k}-al.onnx')
    return _v[k]
def tell(text, who, slow=1.0, lively=.55):
    """samples of the line alone, and [phoneme, start, end] in samples"""
    v = model('siwis' if who == 'S' else 'mls'); flat = lambda t: [p for s in v.phonemize(t) for p in s]; a = flat(PRE)
    while a[-1] in ' .!?,': a.pop()
    a += [',', ' ']; b = flat(text); ids = v.phonemes_to_ids(a + b + [' '] + flat(POST)); k0 = len(v.phonemes_to_ids(a)) - 1; k1 = len(v.phonemes_to_ids(a + b)) - 1
    x, al = v.phoneme_ids_to_audio(ids, SynthesisConfig(speaker_id=None if who == 'S' else who, length_scale=slow, noise_scale=lively, noise_w_scale=.6), include_alignments=True); al = np.cumsum(al.astype(int)); s = al[k0 - 1]; inv = {i: p for p, l in v.config.phoneme_id_map.items() for i in l}
    return x[s:al[k1 - 1]].astype(float), [(inv.get(ids[k], '_'), al[k - 1] - s, al[k] - s) for k in range(k0, k1)]
def shape(x, up=1.0, bright=0.0):
    if up != 1: x = np.interp(np.arange(0, x.size - 1, up), np.arange(x.size), x)
    F = np.fft.rfft(x); f = np.fft.rfftfreq(x.size, 1 / SR); F *= 10 ** ((np.interp(np.log2(np.maximum(f, 20)), np.log2([20, 70, 120, 900, 2500, 8000, 11025]), [-40, -14, 0, 0, bright, bright, bright - 6])) / 20); x = np.fft.irfft(F, x.size)
    e = np.sqrt(np.convolve(x * x, np.ones(441) / 441, 'same')); on = np.where(e > .04 * e.max())[0]; x = x[max(0, on[0] - 330):on[-1] + 900]; e = np.sqrt(np.convolve(x * x, np.ones(441) / 441, 'same')); x = x * .11 / np.sqrt(np.mean(x[e > .15 * e.max()] ** 2)); x = np.where(np.abs(x) < .5, x, np.sign(x) * (.5 + .2 * np.tanh((np.abs(x) - .5) / .2)))
    r = np.minimum(1, np.arange(x.size) / 130); return x * r * np.minimum(1, np.arange(x.size)[::-1] / 600)
def act(x, how):
    """a reading voice made to shout, or made a child's: pitch, liveliness, throat and brightness changed (WORLD)"""
    import pyworld; f0, t = pyworld.harvest(x, SR, f0_floor=65, f0_ceil=500, frame_period=5); sp = pyworld.cheaptrick(x, f0, t, SR); ap = pyworld.d4c(x, f0, t, SR); on = f0 > 0
    if on.sum() < 8: return x
    mid = np.exp(np.log(f0[on]).mean()); n = sp.shape[1]; f = np.linspace(0, SR / 2, n); child = 'child' in how; loud = 'shout' in how
    to = 305 * (1.12 if loud else 1) if child else mid * 2 ** ((4.5 if mid < 150 else 3) / 12); f0 = np.where(on, to * (np.maximum(f0, 50) / mid) ** (1.35 if loud else 1.2), 0)
    if child: k = 1.17; sp = np.stack([np.interp(f / k, f, q) for q in sp]); ap = np.stack([np.interp(f / k, f, q) for q in ap])
    if loud: sp = sp * 10 ** (np.interp(np.log2(np.maximum(f, 50)), np.log2([50, 350, 900, 1800, 3800, 7000, 11025]), [-7, -4, 1, 6, 7, 3, 0]) / 10); e = np.sqrt(sp.sum(1)); g = (e / e.max() + 1e-4) ** -.25; sp = sp * (g * g)[:, None] * (e > .02 * e.max())[:, None] + 1e-12
    return pyworld.synthesize(f0, np.ascontiguousarray(sp), np.ascontiguousarray(ap), SR, 5.0 * (1.04 if loud else 1))
def save(x, path, kbps=16, rate=16000):
    if rate != SR: from scipy.signal import resample_poly; x = resample_poly(x, rate // 50, SR // 50)
    w = tempfile.mktemp('.wav')
    with wave.open(w, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes((np.clip(x, -.98, .98) * 32767).astype('<i2').tobytes())
    subprocess.run(['afconvert', '-f', 'm4af', '-d', f'aac@{rate}', '-c', '1', '-b', str(kbps * 1000), '-q', '127', '-s', '2', '--no-filler', w, path], check=True, capture_output=True); os.unlink(w); slim(path)
plain = lambda t: re.sub(r'[^a-z ]', '', unicodedata.normalize('NFD', t.lower().replace('’', ' ').replace("'", ' ').replace('-', ' ').replace('œ', 'oe')).encode('ascii', 'ignore').decode()).split()
def wer(a, b):
    a, b = ''.join(plain(a)), ''.join(plain(b)); d = np.arange(len(b) + 1)        # by letters: homophones cost little
    for i, x in enumerate(a):
        p = d.copy(); d[0] = i + 1
        for j, y in enumerate(b): d[j + 1] = min(p[j + 1] + 1, d[j] + 1, p[j] + (x != y))
    return d[-1] / max(1, len(a))
_w = []
def heard(x):
    from faster_whisper import WhisperModel; from scipy.signal import resample_poly
    if not _w: _w.append(WhisperModel('small', device='cpu', cpu_threads=int(os.environ.get('OMP_NUM_THREADS', 4)), compute_type='int8', download_root=VD + '/../whisper'))
    q = np.concatenate([np.zeros(4000), x, np.zeros(8000)]); s, _ = _w[0].transcribe(resample_poly(q, 320, 441).astype(np.float32), language='fr', beam_size=1, condition_on_previous_text=False, temperature=0, max_new_tokens=60); return ' '.join(z.text for z in s).replace('40', 'quarante').strip()
norm = lambda s: re.sub(r'\s+', ' ', s.replace('’', "'")).strip()
FR = set("le la les un une des du de et est vous nous je tu il elle mon ma mes votre vos monsieur madame mademoiselle bonjour bonsoir merci pas que qui dans pour sur avec au aux ce cette ça oui non encore bien si voilà garçon attention eh oh ah plus sous c'est l'on on y à va allez alors mais donc deux trois".split()); EN = set("the a of you your my is are it to and with in that this good day sir have what for on he i we no not they will just as settle another over look one".split())
def french(s):
    if '${' in s or '/' in s or len(s) < 4 or len(s) > 95 or re.search(r'\w[!?]|\d', s) or not re.search(r'[.!?…]$', s.strip()): return False
    w = re.findall(r"[a-zà-ÿœ']+", norm(s).lower()); f = sum(q in FR or bool(re.search('[éèàùçêôîûœ]', q)) or "'" in q[:3] and q[0] in 'lcdjnmqst' for q in w); e = sum(q in EN for q in w); return f > e
# who says what, where the code alone does not tell: the rest of these files is men's
HERS = re.compile("laitière|roses|bouquet|Fleuriss|(?<!pas le )pain !|soupe|relevez-vous donc|chapeaux de Madame|à droite, Théodore|Tu le tiens|Mais non ! Par là|pas de Joséphine|Marche moins vite|poireaux|ta balance|face de carême|manger dimanche|Petit brigand|Marcel|Reculer \\?|Mamaaan|en colère|Te voilà|lâcher la jupe|Mes draps|Rue Saint-Paul|agate|Aboule|Tricheur|Raté, grand|Merci ! Merci à tous|omnibus")
KIDS = re.compile("Une bicyclette ! Maman|faire un tour|Plus vite, monsieur|tu l'as touché|jusqu'au roi|dernier arrivé|ma casquette|voir le canal|agate|Aboule|Tricheur|Raté, grand|en colère|ricochets|Menteur")
SOFT = re.compile("journée|Bonjour|bonjour|À demain|Bonne|quand même|petit oiseau|Vive|Belles figures|petite chanson|avec les paroles|bottines de ma|Beau temps|ma petite dame|m'en parlez|s'il vous plaît|qu'on danse|Merci|Henriette|à la patronne|Quarante|Méline|Belle machine")
def style(t, role): return ('child ' if role == 'child' else '') + ('shout' if t.endswith('!') and not SOFT.search(t) else '')
def lines():
    out = {}
    for f in sorted(glob.glob(ROOT + '/src/life/*.ts') + glob.glob(ROOT + '/src/game/**/*.ts', recursive=True)):
        if os.path.basename(f) in ('paper.ts', 'labels.ts', 'prices.ts') or 'temple' in f or bool(OF_BIG.search(f)) != BIG: continue          # print, not speech
        # an apostrophe in a remark would shift every quotation mark after it
        s = open(f).read(); s = re.sub(r'/\*.*?\*/', '', s, flags=re.S) if BIG else s; base = os.path.basename(f); cafe = os.path.basename(f) in ('cafe.ts', 'waiter.ts')
        for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`([^`]*)`", s):
            t = (m[1] or m[2] or m[3] or '').replace("\\'", "'")
            if not french(t): continue
            t = norm(t); r = out.setdefault(t, set()); mine = s[:m.start()].rstrip().endswith('fr:')
            r |= {'man'} if BIG and base in ('sentry.ts', 'hose.ts', 'barber.ts', 'winebar.ts') else {'player'} if mine and '/game/' in f else {'waiter'} if cafe else {'man'} if base in ('traffic.ts', 'law.ts') else {'woman'} if base == 'scenes.ts' and HERS.search(t) else {'man'} if base == 'scenes.ts' or base == 'trades.ts' and not HERS.search(t) else {'man', 'woman'}
    if not BIG: [out.setdefault(norm(t), set()).update(r) for t, r in CAST['also'].items()]
    else: spoken = json.load(open(ROOT + '/src/sound/voices.json'))['lines']; out = {t: r for t, r in out.items() if t not in spoken}
    for t in out:
        if KIDS.search(t): out[t] = {'child'}
    return out
def pick(l, text): return l[int(hashlib.md5(text.encode()).hexdigest(), 16) % len(l)]
def render(job):
    """best of a few tries, or nothing"""
    text, role = job; cast = CAST['woman' if role == 'child' else role]; first = cast.index(pick(cast, text)); how = style(text, role); best = None; say = CAST['say'].get(text, text)
    for k in range(6):
        who = cast[(first + k // 2) % len(cast)]; x, _ = tell(say, who, CAST['slow'].get(str(who), 1) * (.95 if 'shout' in how else 1), .5 if k else .65); plain_ = 'shout' in how and k > 3
        x = shape(act(x, how.replace('shout', '') if plain_ else how) if how.strip() and not (plain_ and 'child' not in how) else x, 1, 3 if 'shout' in how else 0); h = heard(x); e = wer(say, h)
        if best is None or e < best[0] - (.1 if plain_ else 0): best = (e, x, h, who)
        if e < .12: break
    return best
def index(m): json.dump(m, open(INDEX, 'w'), ensure_ascii=False, separators=(',', ':'))
def name(t, r): h = style(t, r).strip(); return hashlib.md5((r + t + h).encode()).hexdigest()[:8]
def make_lines():
    m = json.load(open(INDEX)) if os.path.exists(INDEX) else {'v': '1', 'lines': {}}; want = lines(); os.makedirs(OUT, exist_ok=True); bad = []; keep = {}
    jobs = [(t, r) for t in sorted(want) for r in sorted(want[t])]
    for t in want: keep[t] = {r: i for r, i in m['lines'].get(t, {}).items() if r in want[t] and i == name(t, r) and os.path.exists(OUT + i + '.aac')}
    old = m['lines']; m['lines'] = {t: {r: i for r, i in old.get(t, {}).items() if os.path.exists(OUT + i + '.aac')} for t in want}; k, n = map(int, os.environ.get('SHARD', '0/1').split('/')); have = lambda j: os.path.exists(OUT + name(*j) + '.aac')
    for j in jobs:
        if have(j): m['lines'][j[0]][j[1]] = name(*j)
    part = [j for j in jobs if not have(j) and not (os.environ.get('NEW') and j[1] in m['lines'][j[0]])][k::n]; print(len(part), 'to do', flush=True)
    for t, r in part:
        e, x, h, who = render((t, r)); ok = e <= .3; i = name(t, r); print('%s %.2f %s | %s | %s %s %.1fs' % ('ok ' if ok else 'BAD', e, t, h, r, who, x.size / SR), flush=True)
        if ok: save(x, OUT + i + '.m4a'); adts(OUT + i + '.m4a'); os.unlink(OUT + i + '.m4a'); m['lines'][t][r] = i; n > 1 or index(m)
        else: bad.append(t)
    if n > 1: return print('shard done; not understood:', bad)
    for t, q in m['lines'].items(): [q.pop(r) for r in list(q) if r not in want[t]]
    used = {i for q in m['lines'].values() for i in q.values()}; [os.unlink(f) for f in glob.glob(OUT + '*.aac') if os.path.basename(f)[:-4] not in used]; m['lines'] = {t: q for t, q in m['lines'].items() if q}; index(m); print(len(m['lines']), 'lines', len(used), 'files', sum(os.path.getsize(f) for f in glob.glob(OUT + '*.aac')), 'bytes; not understood:', bad)
# ---- street cries, sung: the melodies are ours, in the manner of the cries written down by Kastner (1857)
def sing(text, who, notes, base, hold, last):
    """notes: semitones above base, one to a vowel; hold: how much longer vowels are than in speech; last: the final vowel, seconds"""
    import pyworld; x, ph = tell(text, who, 1.05, .45); f0, t = pyworld.harvest(x, SR, f0_floor=65, f0_ceil=450, frame_period=5); sp = pyworld.cheaptrick(x, f0, t, SR); ap = pyworld.d4c(x, f0, t, SR); V = set('aeiouyøœəɛɔɑɜɐ'); fr = SR * .005
    vow = [(s, e) for p, s, e in ph if p in V and e - s > 300]; notes = (notes + [notes[-1]] * 40)[:len(vow)]; src = []; pitch = []; pos = 0; cur = notes[0]
    def run(a, b, long, note):
        n = max(1, int(round((b - a) / fr * long))); src.extend(np.linspace(a / fr, b / fr, n, endpoint=False)); pitch.extend([note] * n)
    for k, (s, e) in enumerate(vow): run(pos, s, 1.0, notes[k]); run(s, e, max(hold, last * SR / (e - s)) if k == len(vow) - 1 else hold, notes[k]); pos = e
    run(pos, x.size, 1.0, notes[-1]); i = np.clip(np.array(src).astype(int), 0, len(f0) - 1); p = np.array(pitch, float); k = np.hanning(17); p = np.convolve(np.pad(p, 8, 'edge'), k / k.sum(), 'valid'); tt = np.arange(p.size) * .005
    v = np.convolve((f0 > 0).astype(float), np.ones(5) / 5, 'same')[i] > .3; f = base * 2 ** ((p + .22 * np.sin(2 * np.pi * 5.3 * tt) * np.minimum(1, tt / .5)) / 12) * v
    y = pyworld.synthesize(f, np.ascontiguousarray(sp[i]), np.ascontiguousarray(ap[i]), SR, 5); return shape(y, 1, 5)
def bank(name, shots, kbps):
    gap = np.zeros(int(.12 * SR)); at = .12; x = [gap]; s = []
    for y in shots: s.append([round(at, 4), round(y.size / SR, 4)]); x += [y, gap]; at += y.size / SR + .12
    x = np.concatenate(x); path = f'{ROOT}/public/audio/{name}.m4a'; save(x, path, kbps, SR); pk = np.abs(x).max(); on = int(np.argmax(np.abs(x) > .02 * pk)) / SR; mp = ROOT + '/src/sound/manifest.json'; m = json.load(open(mp)); m[name] = dict(set='late' if name == 'cries' else 'rest', bytes=os.path.getsize(path), v=hashlib.md5(open(path, 'rb').read()).hexdigest()[:8], shots=s, onset=round(on, 4)); json.dump(m, open(mp, 'w'), separators=(',', ':')); print(name, m[name]['bytes'], [q[1] for q in s])
def make_cries():
    C = CAST['cries']; out = []
    for c in C:
        best = None
        for k in range(1 if c.get('call') else 6):
            y = sing(c['say'], c['who'], c['notes'], c['base'], c['hold'] * (1 - .08 * (k // 2)), c['last']); h = heard(y); e = wer(c['say'], h)
            if best is None or e < best[0]: best = (e, y, h)
            if e < .15: break
        print('%.2f %.1fs %s | %s' % (best[0], best[1].size / SR, c['say'], best[2]), flush=True); out.append(best[1])
    bank('cries', out, 24)
    mut = []
    for t, who in CAST['mutter']:
        x = shape(tell(t, who)[0]); F = np.fft.rfft(x); f = np.fft.rfftfreq(x.size, 1 / SR); F *= 10 ** (np.interp(np.log2(np.maximum(f, 20)), np.log2([20, 100, 380, 800, 1600, 4000]), [-30, 0, 0, -13, -30, -55]) / 20); mut.append(shape(np.fft.irfft(F, x.size)))
    r = np.random.default_rng(4); y = np.zeros(int(.75 * SR))
    for at, g in ((.01, 1), (.33, .7)):                      # a cough: two bursts of breath through an open throat
        n = int(.24 * SR); b = r.normal(size=n); F = np.fft.rfft(b); f = np.fft.rfftfreq(n, 1 / SR); F *= 10 ** (np.interp(f, [0, 200, 550, 1300, 2600, 5000, 11025], [-30, -8, 0, -3, -8, -22, -40]) / 20); b = np.fft.irfft(F, n); tt = np.arange(n) / SR; b = b / b.std() * (.7 * np.exp(-tt / .05) + .3 * np.exp(-tt / .12)) * np.minimum(1, tt / .004) * (1 + .6 * np.sign(np.sin(2 * np.pi * 150 * tt * (1 - tt)))); y[int(at * SR):int(at * SR) + n] += g * b
    mut.append(shape(y)); bank('mutter', mut, 20)
if __name__ == '__main__':
    what = sys.argv[2] if len(sys.argv) > 2 else 'lines'
    if what == 'index': print(json.dumps({t: sorted(r) for t, r in lines().items()}, ensure_ascii=False, indent=0))
    elif what == 'cries': make_cries()
    else: make_lines()
