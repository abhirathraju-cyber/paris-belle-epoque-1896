"""The sentry: a man of the Garde républicaine, foot. Built with the tools of the people (tools/assets/people), nothing of theirs is changed.
   tools/assets/life/garde.sh  ->  raw/m3/people-garde.glb (all three levels), raw/m3/drape-garde.webp. For the bigger map only, so never in public/.
Seen in Atget, "Gardes républicains devant le Palais de Justice", 1898-1900 (Getty): stiff dark shako with a pale plate and a pompon of two balls, dark tunic with one row of bright buttons, three more on the cuff,
a pale cord round the right shoulder, broad white belt, white gloves, trousers a shade lighter than the tunic, black boots. Inferred: every colour (dark blue, grey-blue, red pompon), and that it was the same in May 1896."""
import sys, os; P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../people'); sys.path.insert(0, P)
import runpy, numpy as np, mh, glb, garments as g, wear, wardrobe as wd, outfits, near
NAVY, SILVER, BUFF, RED, STEEL, BLACK = (.020, .024, .044), (.66, .66, .68), (.56, .55, .51), (.17, .016, .014), (.62, .62, .64), (.012, .012, .013)
was = wd.hat
def hat(w, face, kind, tint, band=None, y=None, tilt=(0, 0), extra=None, **k):
    if kind != 'shako': return was(w, face, kind, tint, band=band, y=y, tilt=tilt, extra=extra, **k)
    y = y if y is not None else face.top - .060; c, sx, sz = wd.headband(face, y); s = (sx + sz) / 2; ex, ez = sx / s, sz / s; out = []; put = lambda p, m, t: out.append((p, m, t)); L = lambda pr: wd.turned(g.lathe(pr, 72, ex, ez))
    lean = lambda p: (p.V.__setitem__((slice(None), 2), p.V[:, 2] - .012 * np.clip(p.V[:, 1] / .11, 0, 1)), p.V.__setitem__((slice(None), 1), p.V[:, 1] + .012 * (p.V[:, 2] / s) * np.clip(p.V[:, 1] / .11, 0, 1)))[0] or p
    put(lean(L([(s - .003, -.010), (s + .001, -.010), (s + .0015, .02), (s - .003, .07), (s - .008, .108), (s - .010, .112), (s - .016, .110), (.05, .106), (.001, .106)])), 'cloth_wool', tint)
    put(wd.ribbon(s, ex, ez, -.004, .017, .0010), 'leather', BLACK); put(lean(wd.ribbon(s - .0068, ex, ez, .100, .012, .0010)), 'leather', BLACK); put(wd.peak(s, ex, ez, .040, -.006, .014), 'leather', BLACK); put(wd.ribbon(s, ex, ez, .010, .0035, .0030, .0018), 'brass', SILVER)
    f = np.array([0, 0, -s * ez]); n = np.array([0, .06, -1.])
    for r, h, q in ((.033, .004, .054), (.024, .008, .054)): put(g.button(f + [0, q, -.004], n, wd.E_HEAD, r, h, k=24), 'brass', STEEL)          # the plate: a disc in a wreath, too small in the picture to read
    for rr, yy in ((.0085, .117), (.0145, .136)): put(wd.turned(g.lathe([(.001, yy - rr), (rr * .7, yy - rr * .7), (rr, yy), (rr * .7, yy + rr * .7), (.001, yy + rr)], 16, centre=(0, 0, 0))), 'cloth_wool', RED); out[-1][0].V[:, 2] += f[2] + .004
    R = mh.rotm([1, 0, 0], np.radians(tilt[0])) @ mh.rotm([0, 0, 1], np.radians(tilt[1])); w.hat_frame = (R, c)
    for p, m, t in out: p.V = p.V @ R.T + c; w.add(g.finish(p, m, t, 1. if m == 'brass' else .8))
    return y
wd.hat = hat

def cord(w):          # round the right shoulder: from its top down the front of the armhole and away under the arm
    sh = w.H[mh.BI['upperarm_r']]; sf = g.Surface(w.coat.keep(w.coat.A['aw'] < .75)); pts, W = [], []
    for t in np.linspace(0, 1, 26):
        x = sh[0] * (.90 - .30 * np.sin(np.pi * t) ** .8); y = sh[1] + .075 - .215 * t; h = sf.tree.ray_cast((x, y, -.6), (0, 0, 1.), 2.)
        if h[0] is None: continue
        pts.append(np.array(h[0]) + [0, 0, -.006]); W.append(sf._w(h[2], np.array(h[0])))
    pts, W = np.array(pts), np.array(W); pts[1:-1] = (pts[:-2] + pts[1:-1] * 2 + pts[2:]) / 4; T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, [0, 0, 1.]); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(T, A); a = np.arange(8) * np.pi / 4
    G = np.stack([pts + A * np.cos(q) * .0085 + B * np.sin(q) * .0045 for q in a], 1); p = g.sheet(G, np.repeat(W[:, None], 8, 1), True)
    if ((p.V - np.repeat(pts, 8, 0)) * p.normals()).sum() < 0: p.F = [f[::-1] for f in p.F]
    w.add(g.finish(p, 'cloth_cotton', BUFF))

def gloves(p):          # the skin of the hands once more, a little thicker, in white cotton
    k = [i for i, b in enumerate(mh.BONES) if b.split('_')[0] in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky')]; m = p['skin']; on = m.W[:, k].sum(1) > .35; q = m.sub(on[m.F].all(1)); n = q.normals(); q.V = q.V + n * .0016; q.N = None; q.mat = 'cloth_cotton'
    q.uv = np.c_[q.V[:, 1], q.V[:, 2] + q.V[:, 0] * .5] / g.SET; q.C = np.c_[np.tile(np.array(BUFF) / .8, (len(q.V), 1)), np.ones(len(q.V)), np.full(len(q.V), g.TAGS.index('cuffs') / 255)]; q.C = np.c_[q.C, np.zeros((len(q.V), max(0, p['wear'].out[0].C.shape[1] - 5)))]; print('gloves', len(q.F)); p['wear'].out.append(q); return p

def garde():
    def dress(w, X):
        y = w.y; wear.boots(w); wear.trousers(w, (.052, .060, .088)); wear.shirt(w, under=True)
        wd.coat(w, NAVY, hem=y['hip'] - .11, seam=y['hip'] + .05, ease=.016, tight=.9, neck='stand', buttons=8, bmat='brass', btint=SILVER, fasten=y['waist'] - .03, pockets=False, breast=False, flare=.016, gather=.0004, cuff=1.955); wear.cuffs(w, NAVY, 'cloth_wool', u0=1.74, u1=1.972, thick=.002, puff=.001, on=g.Surface(w.coat), rmin=.030, rmax=.0405)
        wd.belt(w, w.coat, y['waist'] - .005, BUFF, h=.052, buckle=SILVER); cord(w)
    return gloves(near.figure('policeman', {**mh.macro(1, 34, .60, .50), **outfits.face(arms__l_upperarm_shoulder_muscle_decr=.4)}, {}, (.35, True, 1959, .3), dict(age=.35, seed=1959, fat=.3, bone=0., hair=((.050, .030, .018), (.10, .062, .036), .30), fine=.65, beard=0, moustache=.62, droop=.6, sweep=1.5, brow=.2, burns=12), dict(rng=211), dress,
        dict(kind='shako', tint=(.011, .012, .018), y=None), scan=near.SKINS['near-policeman'], eyes=1, scale=1.02, height=1.79, clips=['stand_cane', 'idle_a', 'walk_man']))
outfits.CAST['near-garde'] = garde
def ligne():
    """A soldier of the line: madder red trousers and a red cap with a dark blue band (cap of 1884, trousers since 1829: Musée de l'Armée, sheets for schools), dark blue tunic with one row of brass buttons, black belt.
    That men of the line lay in the barracks of the Place de la République: the 44th in 1892 (docs/SOURCES.md). Inferred: that it was still the line in 1896, the cut of the tunic, the red patches on the collar."""
    BLUE, MADDER, BRASS = (.0125, .0145, .024), (.118, .0185, .0145), (.62, .44, .16)
    def dress(w, X):
        y = w.y; wear.boots(w); wear.trousers(w, MADDER, ease=.017, leg=.030); wear.shirt(w, under=True)
        wd.coat(w, BLUE, hem=y['hip'] - .10, seam=y['hip'] + .05, ease=.019, tight=.8, neck='stand', buttons=7, bmat='brass', btint=BRASS, fasten=y['waist'] - .03, pockets=False, breast=False, flare=.016, gather=.0004, cuff=1.955); wear.cuffs(w, MADDER, 'cloth_wool', u0=1.86, u1=1.972, thick=.002, puff=.001, on=g.Surface(w.coat), rmin=.030, rmax=.0405)
        wd.belt(w, w.coat, y['waist'] - .005, BLACK, h=.050, buckle=BRASS)
    return near.figure('policeman', {**mh.macro(1, 22, .52, .50), **outfits.face(arms__l_upperarm_shoulder_muscle_decr=.4)}, {}, (.2, True, 2203, .3), dict(age=.2, seed=2203, fat=.25, bone=0., hair=((.070, .042, .024), (.14, .085, .046), .30), fine=.65, beard=0, moustache=.35, droop=.3, sweep=1.1, brow=.2, burns=10), dict(rng=223), dress,
        dict(kind='kepi', tint=MADDER, band=BLUE, y=None), scan=near.SKINS['near-policeman'], eyes=1, scale=1.0, height=1.69, clips=['stand_cane', 'idle_a', 'walk_man'])
outfits.CAST['near-ligne'] = ligne
write = glb.write; glb.write = lambda *a, **k: write(*a, **{**k, 'name': '../../../raw/m3/drape-' + sys.argv[-1].split('-')[-1]})          # the folds lie outside public/, too
runpy.run_path(os.path.join(P, 'build.py'), run_name='__main__')
