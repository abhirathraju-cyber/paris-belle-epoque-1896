"""The rest of the 1896 wardrobe: coats, blouses, bodices with full sleeves, bell skirts, shawl, cape, hats. Same rules as wear.py."""
import numpy as np
import mh, drape as dr, garments as g
from mh import BI, BONES, Mesh
from garments import Poly, smooth
from wear import Wearer, arm_ring, collar_leaf, neck_curve, neckW, wristW, orient_out, face_out, fix, stand_collar, bandweights, gathers

E_HEAD = np.eye(len(BONES), dtype=np.float32)[BI['head']]


def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


# ---------------------------------------------------------------- coats and tunics
def extend(p, y1, rows, radius):
    """grow the lowest torso edge downwards as a welded skirt. radius(theta, t, r0) -> radius; y1 a height"""
    L = max((l for l, c in g.loops(p) if c), key=lambda l: len(l) - 400 * abs(p.V[l][:, 0].mean()) - 300 * p.V[l][:, 1].mean()); L = np.array(L); A = p.V[L]
    c = np.array([0, 0, (A[:, 2].min() + A[:, 2].max()) / 2]); d = A - c; th = np.arctan2(d[:, 0], -d[:, 2]); r0 = np.hypot(d[:, 0], d[:, 2]); n = len(L); V, W, F = [p.V], [p.W], list(p.F); o = len(p.V); prev = L; y0 = A[:, 1]; knee = mh.standard()['H'][BI['calf_l']][1]
    for k in range(1, rows + 1):
        t = k / rows; r = radius(th, t, r0); P = np.c_[np.sin(th) * r, y0 + (y1 - y0) * t, c[2] - np.cos(th) * r]; sw = g.skirt_weights(P, y0.mean() + .02, knee, 0); u = min(1, t * 1.6); V.append(P); W.append(p.W[L] * (1 - u) + sw * u); idx = o + np.arange(n)
        for i in range(n): j = (i + 1) % n; F.append((prev[j], prev[i], idx[i], idx[j]))
        prev = idx; o += n
    m = rows * n; A2 = {k: np.concatenate([v, np.full(m, -1 if k in ('ua', 'ul') else 0, v.dtype)]) for k, v in p.A.items()}; return Poly(np.concatenate(V), F, np.concatenate(W), A2)


def fallcollar(w, P, O, a, tint, mat, h, f, point=0.):
    """turned-down collar: stands h, falls f. point lengthens the front corners"""
    n = len(P); W = neckW(n, .35); d = np.minimum(a, 2 * np.pi - a); up = np.array([0, 1, 0]); e = np.exp(-((d - d.min()) / .30) ** 2); hh = h * (1 - .55 * e) + .002; ff = f * (1 + point * e) + .018 * e
    row = lambda o, u: P + O * np.broadcast_to(o, n)[:, None] + up * np.broadcast_to(u, n)[:, None]
    p = g.sheet(np.stack([row(-.003, -.010), row(-.004, hh * .8), row(-.001, hh), row(.0035, hh * .97), row(.008 + ff * .16, hh - ff * .45), row(.014 + ff * .42, hh - ff), row(.012 + ff * .40, hh - ff - .001), row(.008, hh - ff * .7)]), np.stack([W] * 8)); w.add(g.finish(face_out(p, n, 4, 6), mat, tint))


def nape(w, tint, mat, grow=.006, down=.050, out=.026, over=None, inside=False):
    """cloth across the back of the neck, from under a turned-down collar to well inside the garment: otherwise skin shows between the two. inside: the part within the collar stays where it is, or it comes out through a coat's"""
    P, O, a = neck_curve(w, 48, .002, grow, 1.5); n = len(P); up = np.array([0, 1, 0]); W = neckW(n, .35); rows = [P + O * (out * t ** 1.3 - .001) - up * (down * t - .012) for t in np.linspace(1, 0, 6)]
    p = g.sheet(np.stack(rows), np.stack([W] * 6))
    was = p.V.copy()
    if over is not None: g.clear(p, g.bvh(*g.join_solid([over])), .0035, 3)          # a standing collar: all of it outside the garment, or the two cross in a ragged line
    if inside: k = np.clip((np.repeat(np.linspace(1, 0, 6), n) - .35) / .25, 0, 1)[:, None]; p.V = was + (p.V - was) * k
    q = p.copy(); q.F = [tuple(f)[::-1] for f in q.F]
    if over is not None: q.V = q.V - p.normals() * .0025          # the inside of the cloth: in one place with the outside the two flickered
    w.add(g.finish([p, q], mat, tint))


def lining(p, top):
    """the inside of a coat's skirts: cloth is drawn from one side only, and the back shows through the front opening (back half only)"""
    q = p.keep((p.A['aw'] < .5) & (p.V[:, 1] < top) & (p.V[:, 2] > mh.standard()['H'][mh.BI['neck_01']][2] - .01)); q.V = q.V - q.normals() * .008; q.F = [tuple(f)[::-1] for f in q.F]; q.A['tint'] = q.A.get('tint', np.ones(len(q.V))) * .7; return q


def even_skirt(w, p, top, hem, rise=.05, ease=.013, flare=.012, fold=.0035, cols=128, rows=16):
    """the part of a jacket under its belt, laid out as one closed tube in place of the draped one: a hem of even length (rise: how much shorter in front), no slit, no torn corner"""
    def gf(x, sd, axis=0, mode='wrap'):
        m = int(3 * sd + 1); k = np.exp(-np.arange(-m, m + 1) ** 2 / (2 * sd * sd)); k /= k.sum(); x = np.moveaxis(x, axis, 0); q = np.concatenate([x[-m:], x, x[:m]] if mode == 'wrap' else [np.repeat(x[:1], m, 0), x, np.repeat(x[-1:], m, 0)]); return np.moveaxis(sum(k[i] * q[i:i + len(x)] for i in range(2 * m + 1)), 0, axis)
    sf = g.Surface(p.keep(p.A['aw'] < .4)); a = np.arange(cols) * 2 * np.pi / cols; D = np.c_[np.sin(a), 0 * a, -np.cos(a)]; r0 = []
    for d in D: h = sf.tree.ray_cast((d[0] * .6, top, d[2] * .6), tuple(-d), 1.); r0.append(np.hypot(h[0][0], h[0][2]) if h[0] is not None else np.nan)
    r0 = np.array(r0); r0 = np.where(np.isnan(r0), np.nanmedian(r0), r0); r0 = gf(r0, 2, mode='wrap')
    B = np.concatenate([w.trous.V, w.skin.V[(w.skin.A['aw'] < .2)] if hasattr(w.skin, 'A') and 'aw' in w.skin.A else w.trous.V[:1]]); front = smooth(-D[:, 2], -.35, .75); t = np.linspace(0, 1, rows); R = [r0]; Y = [np.full(cols, top)]
    def outline(y):
        q = B[np.abs(B[:, 1] - y) < .014][:, [0, 2]]; n = D[:, [0, 2]]; k = (q @ n.T).max(0); u = n @ n.T; return np.where(u > 1e-4, k / np.maximum(u, 1e-4), 9).min(1)
    ys = np.linspace(top, hem, 24); O = np.array([outline(y) for y in ys]); low = hem + rise * front; wave = np.cos(5 * a + .7) * .6 + np.cos(8 * a + 2.) * .4
    for k in t[1:]:
        y = top + (low - top) * k; i = np.clip((top - y) / (top - hem) * 23, 0, 22.999); j = i.astype(int); f = i - j; o = O[j, np.arange(cols)] * (1 - f) + O[j + 1, np.arange(cols)] * f
        r = np.maximum(o + ease * (.6 + .4 * k), R[-1] - .004); R.append(r); Y.append(y)
    R = np.array(R); R[1:] = gf(gf(R, 2.5, 1, mode='wrap'), 1.2, 0, mode='nearest')[1:]; R += t[:, None] ** 1.5 * (flare + fold * wave)[None]; Y = np.array(Y); G = np.stack([D[:, 0] * R, Y, D[:, 2] * R], 2)
    W = np.array([sf.near(v)[2] for v in G.reshape(-1, 3)]); s = orient_out(g.sheet(G, W.reshape(rows, cols, -1), True), (0, None, 0)); s.W = s.lap(s.W, 6, .5)
    p = g.largest(g.clip(p, np.where(p.A['aw'] < .3, p.V[:, 1] - (top - .012), .1))); s.A['x0'], s.A['y0'], s.A['z0'] = s.V.T.copy()
    for k, v in p.A.items():
        if k not in s.A: s.A[k] = np.full(len(s.V), np.median(v)).astype(v.dtype)
    n = len(p.V); return Poly(np.concatenate([p.V, s.V]), list(p.F) + [tuple(int(i) + n for i in f) for f in s.F], np.concatenate([p.W, s.W]), {k: np.concatenate([v, s.A[k].astype(v.dtype)]) for k, v in p.A.items()})


def coat(w, tint, mat='cloth_wool', hem=.80, seam=None, ease=.017, sleeve=.017, cuff=1.90, flare=.02, grow=.05, bend=1.2, frames=36, neck='lapel', vb=None, vw=.07, fasten=None, cut=0., cutp=1.4, lapel=.055, collar=True,
         buttons=3, btint=(.03, .026, .022), bmat='horn', double=0., pockets=True, breast=True, arm=.0085, torso=.007, tight=0., arms=True, kind='stand', fgrow=None, fbend=None, bx=.012, collar_tint=None, dirt=0., puff=0., roll=None, crease=.16, gather=0., saddle=False, vent=0., short=0., even=None, style=None, gain=1., pad=0.):
    """Any sleeved upper garment. seam: where the skirt part begins. vb: bottom of the V opening. fasten: height below which the fronts part; cut: how far they part (metres at the hem).
    neck: lapel | stand | fall. double: half distance between two rows of buttons. puff: fullness of a blouse. tight: 1 = waisted"""
    y, H = w.y, w.H; seam = seam or y['hip'] + .055; end = roll or cuff; thr = y['neck']
    def ez(A, V):
        t = smooth(-V[:, 1], -y['sh'], -y['waist']); body = ease + (puff - tight * .010) * t + .004 * np.exp(-((V[:, 1] - y['waist'] + .02) / .05) ** 2) * (tight == 0)
        return np.where(A['aw'] > .5, sleeve * (1.05 - .25 * np.clip(A['ua'], 0, 2) / 2) * (.25 + .75 * smooth(A['ua'], .10, .55)) + puff * .5 * np.sin(np.pi * np.clip(A['ua'] / 1.95, 0, 1)), body)
    p = w.shell(lambda A, V: ((V[:, 1] > seam - .04) | (A['aw'] > .8)) & (A['lw'] < .93) & (A['ua'] < (end + .07 if arms else .30)), ez, 16, .005); p = g.largest(g.clip(p, np.where(p.A['aw'] > .5, .05, p.V[:, 1] - seam)))
    ys = np.linspace(seam, hem, 9); th0, R, _ = g.hull_radius(w.X, ys); R = np.maximum.accumulate(R, 0)
    def rad(th, t, r0):
        k = t * 8; i = int(min(7, k)); f = k - i; row = R[i] * (1 - f) + R[i + 1] * f; h = np.interp(np.mod(th, 2 * np.pi), np.r_[th0, 2 * np.pi], np.r_[row, row[0]]); q = np.maximum(h + ease + .008 + puff * (1 - .6 * t), r0 * .9); u = smooth(t, 0, .5)
        return r0 * (1 - u) + q * u + flare * t * (1 + .30 * np.cos(9 * th) * (np.cos(th) < .2))
    if seam - hem > .03: p = extend(p, hem, max(4, int((seam - hem) / .020)), rad); p.V = p.lap(p.V, 3, .4, (np.abs(p.V[:, 1] - seam) < .05).astype(float))
    g.clear(p, w.tree(), .006, 2)
    pin = np.maximum(smooth(p.V[:, 1], y['sh'] + .02, y['sh'] + .06) * (p.A['aw'] < .6), smooth(p.A['ua'], end - .08, end) * .6); gm = np.where(p.A['aw'] > .4, 1, .5 if not puff else 1.)
    p = g.simulate(p, w.layers[1:] + [w.skin], pin, frames, grow, stiff=14, bend=bend, mass=.16 if mat == 'cloth_cotton' else .3, growmap=gm); p.V = p.lap(p.V, 1, .3)
    p = g.clip(p, np.where(p.A['ua'] > .2, end - p.A['ua'], 1.)) if arms else g.clip(p, getattr(w, 'near', {}).get('armhole', .13) - p.A['ua']); fz = H[BI['neck_01']][2]; vb = vb if vb is not None else thr - .22; fasten = fasten if fasten is not None else y['waist'] - .04; hy = p.V[:, 1].min()
    hw = lambda yy: vw * np.clip((np.asarray(yy) - vb) / (thr + .02 - vb), 0, 1.25) ** .8
    p = g.clip(p, w.neckline(p.V, .004 if neck == 'lapel' else -.006)); V = p.V; front = V[:, 2] < fz + .03; f = np.full(len(V), .1)
    if neck == 'lapel': f = np.where(front & (V[:, 1] > vb - .03), np.abs(V[:, 0]) - hw(V[:, 1]) - getattr(w, 'near', {}).get('open', 0) * smooth(V[:, 1], vb + .005, vb + .04) * (1 - smooth(V[:, 1], thr - .09 + getattr(w, 'near', {}).get('up', 0), thr - .05 + getattr(w, 'near', {}).get('up', 0))) + np.where(V[:, 1] < vb, .02, 0), f)
    if cut: d = np.clip((fasten - V[:, 1]) / max(fasten - hy, .01), 0, 1); f = np.where((V[:, 2] < 0) & (V[:, 1] < fasten + .02) & (np.abs(V[:, 0]) < .3), np.minimum(f, np.abs(V[:, 0]) - cut * d ** cutp + np.where(V[:, 1] > fasten, .02, 0)), f)
    if (f < 0).any(): p = g.clip(p, f)
    p = g.largest(p); e0 = max(fasten, hy + .01) if cut else hy + .004; e1 = vb if neck == 'lapel' else thr - .035; by = np.linspace(e1 - (.050 if neck == 'fall' else .015), fasten + (.012 if cut else -.02), buttons) if buttons else []
    def hang(q):                                            # held at the yoke and collar, by its buttons and, loosely, at the cuffs and lapels
        V = q.V; f = V[:, 2] < fz + .03; k = smooth(V[:, 1], y['sh'] - .035, y['sh'] + .045) * (q.A['aw'] < .6); k = np.maximum(k, np.maximum(0, 1 - np.abs(w.neckline(V)) / .02))
        for yy in by: k = np.maximum(k, f * np.exp(-((np.abs(V[:, 0]) - max(double, .0)) / .014) ** 2 - ((V[:, 1] - yy) / .012) ** 2))
        if tight: k = np.maximum(k, .7 * tight * np.exp(-((V[:, 1] - y['waist']) / .012) ** 2) * (q.A['aw'] < .3))
        if neck == 'lapel': k = np.maximum(k, .5 * (f & (V[:, 1] > vb) & (np.abs(V[:, 0]) - hw(V[:, 1]) < .035)))
        return np.maximum(k, smooth(q.A['ua'], end - .07, end - .01) * .7) if arms else np.maximum(k, smooth(q.A['ua'], *((.02, .10) if 'armhole' not in getattr(w, 'near', {}) else (-.07, .02))))
    if vent: V = p.V; hy_ = V[:, 1].min(); d = np.clip((hy_ + vent - V[:, 1]) / vent, 0, 1); p = g.largest(g.clip(p, np.where((V[:, 2] > fz) & (V[:, 1] < hy_ + vent + .03) & (np.abs(V[:, 0]) < .2), np.abs(V[:, 0]) - .010 * d ** .7 + np.where(V[:, 1] > hy_ + vent, .02, 0), .1)))
    if short: V = p.V; r_ = smooth(-V[:, 2] / np.maximum(np.hypot(V[:, 0], V[:, 2]), 1e-6), -.02, .65); p = g.largest(g.clip(p, np.where((V[:, 1] < y['waist']) & (p.A['aw'] < .3), V[:, 1] - hy - short * r_, .1)))          # the fronts are cut short, clear of the thighs
    if saddle:                                              # below the belt the cloth goes with the breeches under it, so that no seat or thigh comes through when he sits
        from mathutils.kdtree import KDTree
        t_ = w.trous; kd = KDTree(len(t_.V)); [kd.insert(tuple(v * [1, .8, 1]), i) for i, v in enumerate(t_.V)]; kd.balance(); hit = [kd.find_n(tuple(v * [1, .8, 1]), 8) for v in p.V]; dd = np.array([[q[2] for q in h] for h in hit]); jj = np.array([[q[1] for q in h] for h in hit]); ww = 1 / (dd ** 2 + 4e-4); ww /= ww.sum(1, keepdims=True); k_ = ((1 - smooth(p.V[:, 1], y['waist'] - .06, y['waist'] + .05)) * (p.A['aw'] < .3))[:, None]; p.W = (p.W * (1 - k_) + np.einsum('ij,ijk->ik', ww, t_.W[jj]) * k_).astype(np.float32)
        for _ in range(14): p.W = p.lap(p.W, 1, .5, k_[:, 0])          # points side by side must not follow different legs, or the hem tears
    p = dr.drape(w, p, kind, hang, grow=.05 + puff * .6 if fgrow is None else fgrow, growmap=lambda q: np.where(q.A['aw'] > .4, 1., (.45 - .38 * tight) * (.15 + .85 * smooth(q.V[:, 1], seam - .06, seam + .04))), bend=(.5 + .9 * tight) if fbend is None else fbend, mass=.16 if mat == 'cloth_cotton' else .3, frames=64)
    if pad:                                                 # the shoulders of a tailored coat are padded: squarer than the man in it
        for sg in (-1, 1): d = (p.V - [sg * .162, H[BI['upperarm_r']][1] + .040, H[BI['upperarm_r']][2]]) / [.062, .050, .062]; p.V = p.V + np.exp(-(d ** 2).sum(1))[:, None] * pad * np.array([sg * .55, .84, 0])
    if even:                                                # joined to its new skirt the jacket had lost its own folds and seams: both parts get them here
        p = even_skirt(w, p, **even); q = dr.split(p, 1, 14); p.N, p.HN, p.K = q.N, q.HN, q.K
    for m in w.out:                                         # legs under the skirts of a coat are drawn in a little, or a hip pushed out would come through
        if g.TAGS[int(round(m.C[0, 4] * 255))] == 'trousers' and hem < y['hip'] + .02: N = m.normals() if m.N is None else m.N; m.V = m.V - N * (.024 * smooth(m.V[:, 1], hem - .09, hem - .01) * (1 - (short > 0) * .7 * smooth(-m.V[:, 2], -.02, .05) * (1 - smooth(m.V[:, 1], hem + short, hem + short + .06))))[:, None]
    if getattr(w, 'near', {}).get('flat'): fl = w.near['flat']; k = (p.V[:, 2] < fz) * (1 - smooth(p.V[:, 1], vb - .01, vb + .05)) * (1 - smooth(np.abs(p.V[:, 0] - bx), fl * .5, fl)); p.V[:, 2] = p.lap(p.V, 16, .5, k)[:, 2]; k = (p.V[:, 2] < fz) * smooth(p.V[:, 1], vb - .02, vb + .03) * (1 - smooth(np.abs(np.abs(p.V[:, 0]) - hw(p.V[:, 1])), .03, .06)) * (p.A['aw'] < .3) if neck == 'lapel' else 0 * k; p.V[:, 2] = p.lap(p.V, 24, .5, k)[:, 2]          # no folds across the buttoned edge
    if hasattr(w, 'near') and hasattr(w, 'skirt'): was = p.V.copy(); g.clear(p, g.bvh(*g.join_solid([w.skirt])), .012, 2); k = smooth(p.V[:, 1], y['waist'] - .06, y['waist'] - .02)[:, None]; p.V = p.V * (1 - k) + was * k
    if style == 'norfolk':                                  # the sleeve is set in: the cloth dips at the armhole seam and stands a little on the sleeve side
        q = np.where(p.A['aw'] > .15, p.A['ua'], -1); N = p.N; dip = np.exp(-((q - .085) / .022) ** 2); p.V = p.V - N * (.0028 * dip - .0022 * np.exp(-((q - .150) / .045) ** 2))[:, None]; p.K = np.clip(p.K - .42 * dip, .06, 1)
    if kind == 'ride' and arms and hasattr(w, 'near'): dr.bent(p)
    if neck == 'lapel' and hasattr(w, 'near') and 'open' in w.near:          # the edge under the lapels came out of the draping in waves, and the lapels lie on it: it goes back to its cut
        V = p.V; to = hw(V[:, 1]) + w.near['open']; rim = np.zeros(len(V), bool)
        for l, c in g.loops(p): rim[l] = True
        rim &= (V[:, 2] < fz) & (V[:, 1] > vb + .004) & (V[:, 1] < thr - .045) & (np.abs(np.abs(V[:, 0]) - to) < .024) & (p.A['aw'] < .3); dx = np.where(rim, (to - np.abs(V[:, 0])) * np.sign(V[:, 0]), 0); D = dx.copy()
        for _ in range(60): D = np.where(rim, dx, p.lap(D[:, None], 1, .5)[:, 0])
        p.V = V.copy(); p.V[:, 0] += D; print('   edge under the lapels: %d points straightened, %.1f mm at most' % (rim.sum(), 1000 * np.abs(dx).max()))
    p.STYLE, p.GAIN = style, gain
    p.KIND = 'coat' if not puff else 'bodice'; w.coat = p; w.layers.append(p); w.add(g.finish([p] + g.hems(p, *((.005, .012) if getattr(w, 'near', {}).get('flat') else (.003, .022))) + ([] if hasattr(w, 'near') else [lining(p, fasten)]), mat, tint, dirt=dirt)); sl = g.Surface(p); sf = g.Surface(p.keep(p.A['aw'] < .5)); ps, bs = [], []; T0 = np.array(tint)
    # front edge, lapels, collar
    if hasattr(w, 'near') and neck == 'lapel': w.near['front'](w, sf, ps, bx, double, e0, e1, vb, hw, thr)
    else: ps += g.panel(sf, g.rows_between([(bx - .014 + double, e1), (bx - .014 + double, e0)], [(bx + .012 + double, e1), (bx + .012 + double, e0)], 18, 2), .0004 + (.0022 if puff else 0), .0022)
    if neck == 'lapel':
        for sg in (-1, 1) if not hasattr(w, 'near') else (): ps += collar_leaf(w, sf, sg, vb, lapel, hw)
        if collar: P, O, a = neck_curve(w, 44, .004, .014, 1.02); fallcollar(w, P, O, a, collar_tint or tint, mat, .030, .036)
    elif neck == 'fall': P, O, a = neck_curve(w, 52, .004, .010, .10); fallcollar(w, P, O, a, collar_tint or tint, mat, .026, .040, point=.5)
    elif neck == 'stand': stand_collar(w, collar_tint or tint, .040, .008, .03, mat=mat)
    nk = dict(k=20) if hasattr(w, 'near') else {}
    for yy in by:
        for xx in ((-double + bx, double + bx) if double else (bx,)): a, n, k = sf.ray([xx, yy, -1], [0, 0, 1]); bs.append(g.button(a + n * .003, n, k, .0095 if bmat == 'horn' else .0085, .004 if bmat == 'horn' else .007, **nk))
    if arms and buttons and bmat == 'horn' and cuff > 1.8 and not roll:
        for s, sg in (('_r', 1), ('_l', -1)):
            for u in (1.80, 1.86):
                A, O, W, d = arm_ring(w, sl, u, s, 24); i = int(np.argmin(O[:, 0] * -sg * .8 - O[:, 2]))
                if nk: q, qn, qw = sl.ray(A[i] + O[i] * .05, -O[i]); bs.append(g.button(q + O[i] * .0015, O[i], qw, .0065, **nk)); continue          # sewn to the cloth itself
                bs.append(g.button(A[i] + O[i] * .002, O[i], wristW(1, s)[0], .0065, **nk))
    if pockets:
        py = seam - .015
        fl = (.066 + .3 * max(0, cut - .05), .138 + .15 * max(0, cut - .05), .0040, 14) if nk else (.078 + cut * .35, .165 + cut * .2, .001, 8)          # a near man's flaps stay on the front, clear of his folds
        for sg in (-1, 1): a, b = sorted((sg * fl[0], sg * fl[1])); ps += g.panel(sf, g.rows_between([(a, py), (a, py - .048)], [(b, py), (b, py - .048)], 4, fl[3]), fl[2], .0024)
        if breast: ps += g.panel(sf, g.rows_between([(-.135, vb + .085), (-.135, vb + .063)], [(-.055, vb + .078), (-.055, vb + .056)], 2, 5), .003 if nk else .0008, .002)
    fm = g.finish(ps, mat, T0 * 1.06); fm.C[:, 5] = float(hasattr(w, 'near')); [setattr(fm, 'thin', 1) for _ in (1,) if getattr(w, 'near', {}).get('flat')]; w.add(fm)          # crisp edges: the packer keeps every point of these
    if bs: w.add(g.finish(bs, bmat, btint, 1.))
    return p


def belt(w, on, y, tint, h=.036, mat='leather', buckle=(.5, .36, .14), lift=0., at=0., loops=(), lip=0.):
    # lip: how far its upper edge runs on into the cloth, so that nobody looks down behind the band
    sf = g.Surface(on.keep(on.A['aw'] < .5)); a = np.arange(56) * 2 * np.pi / 56; P, O, W = [], [], []
    for t in a: d = np.array([np.sin(t), 0, -np.cos(t)]); h_ = sf.tree.ray_cast((d[0] * .6, y, d[2] * .6), tuple(-d), 1.); P.append(np.array(h_[0])); O.append(d); W.append(sf._w(h_[2], P[-1]))
    P, O, W = np.array(P), np.array(O), np.array(W); r = np.hypot(P[:, 0], P[:, 2]); r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1) + r) / 3) + .002 + lift; P = np.c_[O[:, 0] * r, P[:, 1], O[:, 2] * r]; u = np.array([0, 1., 0]) * h / 2
    w.add(g.finish(orient_out(g.sheet(np.stack([P + u - O * (.003 + lift + lip), P + O * .0035 + u, P + O * .0045, P + O * .0035 - u, P - u - O * (.003 + lift)]), np.stack([W] * 5), True), (0, None, 0)), mat, tint))
    if buckle:
        i = int(round(np.mod(at, 2 * np.pi) / (2 * np.pi) * 56)) % 56; ca, sa = np.cos(at), np.sin(at); turn = lambda v: np.array([v[0] * ca - v[2] * sa, v[1], v[0] * sa + v[2] * ca])
        c = P[i] + O[i] * (.006 + (at != 0) * .003); k = np.arange(4) * np.pi / 2 + np.pi / 4; Q = [turn(np.array([np.cos(t) * rr * 1.25, np.sin(t) * rr, zz])) + c for rr, zz in ((.017, 0), (.0275, 0), (.0275, -.004), (.017, -.004), (.017, 0)) for t in k]; w.add(g.finish(fix(g.sheet(np.array(Q).reshape(5, 4, 3), np.broadcast_to(W[i], (5, 4, len(BONES))).copy(), True)), 'brass', buckle, 1.))
    for t0 in loops:                                        # the keepers it runs through, sewn to the coat above and below
        i = int(round(np.mod(t0, 2 * np.pi) / (2 * np.pi) * 56)) % 56; o = O[i]; s = np.array([o[2], 0, -o[0]]); e = (h / 2 + .011) / (h / 2); prof = [(e, -.001 - lift), (e * .93, .0035), (.55, .0085), (-.55, .0085), (-e * .93, .0035), (-e, -.001 - lift)]
        Q = np.array([[P[i] + s * x + np.array([0, b * h / 2, 0]) + o * z for x, z in ((-.0075, 0 if j in (0, 5) else z_ - .003), (-.006, z_), (.006, z_), (.0075, 0 if j in (0, 5) else z_ - .003))] for j, (b, z_) in enumerate(prof)]); w.add(g.finish(orient_out(g.sheet(Q, np.broadcast_to(W[i], (6, 4, len(BONES))).copy(), False), (0, None, 0)), mat, np.asarray(tint) * 1.04))


# ---------------------------------------------------------------- women
def gigot(w, tint, mat='cloth_wool', size=.125, elbow=.92, grow=.10, frames=70, kind='stand'):
    """leg-of-mutton sleeve of 1895-96: a great soft puff to the elbow, tight below it"""
    w.sleeves = []
    for reg, (s, sg) in enumerate((('_r', 1), ('_l', -1)), 1):
        a, b, c = (w.H[BI[j + s]] for j in ('upperarm', 'lowerarm', 'hand')); nu, nv = 96, 88; G, U = np.zeros((nu + 1, nv, 3)), np.zeros((nu + 1, nv))
        for i in range(nu + 1):
            u = -.20 + 2.16 * i / nu; o = a + (b - a) * u if u < 1 else b + (c - b) * (u - 1); t = np.clip((u + .06) / (elbow + .06), 0, 1); d = (b - a) if u < .8 else (c - b) if u > 1.2 else (b - a) * (1.2 - u) / .4 + (c - b) * (u - .8) / .4; d = unit(d); x = unit(np.cross(d, [0, 0, 1.])); z = np.cross(x, d)
            pf = np.sin(np.pi * t ** .62) ** .9 if t < 1 else 0; r = np.interp(u, [-.2, .0, .3, elbow, 1.2, 1.96], [.016, .068, .060, .054, .047, .034]) + size * pf
            for j in range(nv):
                q = 2 * np.pi * j / nv; e = x * np.cos(q) + z * np.sin(q); rr = r * (1 + .05 * pf * np.sin(11 * q + 2) + .04 * pf * np.sin(7 * q + u * 5)); G[i, j] = o + e * rr * (.72 if e @ np.array([sg, 0, 0]) < 0 else 1) + np.array([sg, .55, 0]) * size * .42 * pf; U[i, j] = u
        W = np.zeros((nu + 1, nv, len(BONES)), np.float32); k = smooth(U, -.05, .30); el = smooth(U, .80, 1.2); tw = smooth(U, 1.3, 1.9)
        W[..., BI['clavicle' + s]] = (1 - k) * .7; W[..., BI['spine_03']] = (1 - k) * .3; W[..., BI['upperarm' + s]] = k * (1 - el); W[..., BI['lowerarm' + s]] = k * el * (1 - tw); W[..., BI['forearm_twist' + s]] = k * el * tw
        p = g.sheet(G, W, True, reg); u = U.ravel(); cc = np.repeat(G.mean(1), nv, 0)
        if ((p.V - cc) * p.normals()).sum() < 0: p.F = [f[::-1] for f in p.F]
        ang = np.tile(np.arange(nv) * 2 * np.pi / nv, nu + 1); p.A.update(aw=np.ones(len(p.V)), ua=u, su=np.sin(ang), cu=np.cos(ang), uk=np.full(len(p.V), .085), vv=np.maximum(u, -.2) * .27)
        p = dr.drape(w, p, kind, lambda q: np.maximum(1 - smooth(q.A['ua'], -.10, -.02), .8 * smooth(q.A['ua'], elbow + .12, elbow + .3)), colliders=[w.skin] + w.layers[2:], grow=grow, growmap=lambda q: 1 - .8 * smooth(q.A['ua'], .85, 1.15), stiff=14, bend=1.3, mass=.10, press=4., frames=frames, tris=0, soft=16)
        if 'sew' in getattr(w, 'near', {}): p = w.near['sew'](w, p, s, sg)
        w.add(g.finish([p] + w.__dict__.pop('cords', []) + g.hems(p, .002, .014, test=lambda c_, L_: c_[1] < b[1]), mat, tint)); w.sleeves.append(p)
    w.layers += w.sleeves


def rim(w, p, y, tint, mat, h=.030, t=.006):
    """waistband round the top edge of a skirt"""
    L = max((l for l, c in g.loops(p)), key=lambda l: p.V[l][:, 1].mean()); A = p.V[L]; O = A - A.mean(0); O[:, 1] = 0; O /= np.linalg.norm(O, axis=1, keepdims=True); up = np.array([0, 1., 0]); W = p.W[L]
    r = [A - O * .004 + up * h * .8, A + O * t * .6 + up * h * .82, A + O * t + up * h * .4, A + O * t - up * h * .15, A + O * .001 - up * h * .25]; w.add(g.finish(orient_out(g.sheet(np.stack(r), np.stack([W] * 5), True), (0, None, 0)), mat, tint))


def sash(w, on, y, tint, h=.105):
    """the workman's belt of flannel, metres long, wound several times round the waist: three turns that lie a little askew, the end tucked in at the side"""
    for k, (dy, hh, lift) in enumerate(((-h * .30, h * .42, .003), (h * .02, h * .46, .007), (h * .30, h * .42, .004))): belt(w, on, y + dy, np.array(tint) * (1., .94, 1.05)[k], h=hh, mat='cloth_cotton', buckle=None, lift=lift, lip=.012)
    w.out[-3:] = [g.tagged(m, 'belt') for m in w.out[-3:]]


def skirt(w, tint, mat='cloth_wool', hem=.045, front=.34, back=.62, side=.45, grow=.0, frames=84, pleats=1., band=None, trim=None, gather=0., dirt=.30):
    """bell skirt of 1896: smooth over the hips in front, godets behind, just clear of the ground. front/back/side: hem radius"""
    top = w.y['waist'] + .012; cols, rows = 240, 84; hr = lambda a: front * np.clip(np.cos(a), 0, 1) ** 2 + back * np.clip(-np.cos(a), 0, 1) ** 2 + side * np.sin(a) ** 2; th, R, _ = g.hull_radius(w.X, np.linspace(top, hem, rows + 1)); hip = np.maximum.accumulate(R, 0)[rows // 3]
    fl = lambda t, a: np.maximum(hr(a) - np.interp(np.mod(a, 2 * np.pi), np.r_[th, 2 * np.pi], np.r_[hip, hip[0]]), .02) * smooth(t, .02, 1.25) * 1.30
    wv = lambda t, a: pleats * smooth(t, .10, 1.) * (.034 * (.5 - .5 * np.cos(a)) ** 1.5 * np.cos(11 * a + .4 * np.sin(2 * a)) + .010 * np.sin(a) ** 2 * np.cos(9 * a + .7)) + gather * smooth(t, 0, .08) * (1 - .5 * t) * np.cos(34 * a)
    p = g.ring_cloth(w.X, top, hem, rows, 0, 2 * np.pi, cols, lambda t, a: .009 + .012 * smooth(t, 0, .2), fl, wv); g.clear(p, g.bvh(*g.join_solid([w.base])), .006, 1)
    # petticoats: a smooth bell that the skirt falls on
    pr = lambda a: front * .95 * np.clip(np.cos(a), 0, 1) ** 2 + back * .64 * np.clip(-np.cos(a), 0, 1) ** 2 + side * .80 * np.sin(a) ** 2
    pet = g.ring_cloth(w.X, top - .01, hem + .06, 26, 0, 2 * np.pi, 72, lambda t, a: .003, lambda t, a: np.maximum(pr(a) - np.interp(np.mod(a, 2 * np.pi), np.r_[th, 2 * np.pi], np.r_[hip, hip[0]]), .01) * smooth(t, .05, 1.2) * 1.3)
    a_ = p.A['ang']; p.A.update(su=np.sin(a_), cu=np.cos(a_), uk=np.full(len(a_), .24), vv=p.A['t'] * (top - hem))
    p = dr.drape(w, p, 'rest', lambda q: 1 - smooth(q.A['t'], 0., .025), colliders=[pet], frames=frames, grow=grow, stiff=26, bend=4., mass=.35, damp=3, friction=2, tris=0, keep=3, soft=22, air=1.2)
    p.KIND = 'skirt'; bandweights(w, p, top, .10); w.skirt = p; w.layers.append(p); T = np.array(tint)
    for y0, y1 in trim or []: b = p.copy(); b.V += b.normals() * .0024; b = g.clip(b, b.V[:, 1] - y0); b = g.clip(b, y1 - b.V[:, 1]); w.add(g.finish([b] + g.hems(b, .0025, .003), mat, T * .45))
    w.add(g.finish([p] + g.hems(p, .003, .05, test=lambda c, l: c[1] < .5), mat, tint, dirt=dirt)); rim(w, p, top, T if band is None else band, mat); return p


def gored(w, tint, mat='cloth_wool', hem=.035, front=.27, side=.33, back=.40, frames=46, trim=None, dirt=.12, dust=.85, crease=1.):
    """walking skirt of 1896, cut in gores: flat over the front and hips, falling straight to the hem, all the fullness in a few deep pleats behind (reference/crowds-clothing/1895-devant-un-grand-magasin-ph113)"""
    top = w.y['waist'] + .012; cols, rows = 264, 96; c_, s_ = lambda a: np.clip(np.cos(a), 0, 1) ** 2, lambda a: np.clip(-np.cos(a), 0, 1) ** 2; hr = lambda a: front * c_(a) + back * s_(a) + side * np.sin(a) ** 2
    th, R, _ = g.hull_radius(w.X, np.linspace(top, hem, rows + 1)); hip = np.maximum.accumulate(R, 0)[rows // 4]; hip = sum(np.roll(hip, k) * np.exp(-(k / 2.5) ** 2) for k in range(-6, 7)) / sum(np.exp(-(k / 2.5) ** 2) for k in range(-6, 7)); hp = lambda a: np.interp(np.mod(a, 2 * np.pi), np.r_[th, 2 * np.pi], np.r_[hip, hip[0]])
    fall = lambda t: np.clip((t - .10) / .90, 0, 1) ** 1.04                                                    # a straight side, not a bell
    fl = lambda t, a: np.maximum(hr(a) - hp(a), .015) * fall(t); behind = lambda a: smooth(-np.cos(a), .52, .86)
    def wv(t, a):
        b = np.mod(a, 2 * np.pi) - np.pi; flute = 1.9 * np.abs(np.cos(7.4 * b + .18 * np.sin(3 * b))) ** .8 - 1.15          # round ridges, narrow valleys
        return behind(a) * flute * (.008 + .048 * smooth(t, 0, 1.0)) + .009 * smooth(t, .35, 1.) * (1 - behind(a)) * np.cos(6 * a + .5) * np.sin(a) ** 2
    p = g.ring_cloth(w.X, top, hem, rows, 0, 2 * np.pi, cols, lambda t, a: .008 + .010 * smooth(t, 0, .2), fl, wv); g.clear(p, g.bvh(*g.join_solid([w.base])), .006, 1)
    pet = g.ring_cloth(w.X, top - .01, hem + .05, 60, 0, 2 * np.pi, 240, lambda t, a: .003, lambda t, a: np.maximum(.93 * front * c_(a) + .70 * back * s_(a) + .90 * side * np.sin(a) ** 2 - hp(a), .008) * fall(t))
    a_ = p.A['ang']; p.A.update(su=np.sin(a_), cu=np.cos(a_), uk=np.full(len(a_), .20), vv=p.A['t'] * (top - hem)); r = np.random.default_rng(1896)
    def worn(q):
        """creases of a day's wear: across the lap and the seat where it was sat on, and short breaks above the hem"""
        a, v = np.arctan2(q.A['su'], q.A['cu']), q.A['vv']; H = top - hem; N = q.normals(); h = np.zeros(len(q.V))
        for k in range(46):
            seat = k < 20; a0 = r.uniform(-.8, .8) if seat and k % 2 else np.pi + r.uniform(-.9, .9) if seat else r.uniform(-np.pi, np.pi); v0 = r.uniform(.14, .42) if seat else H - r.uniform(.03, .26); tl = r.uniform(-.5, .5) if seat else r.uniform(.7, 1.9) * r.choice([-1, 1])
            x = np.angle(np.exp(1j * (a - a0))) * np.interp(v, [0, H], [.17, .33]); y = v - v0; u = x * np.cos(tl) + y * np.sin(tl); d = -x * np.sin(tl) + y * np.cos(tl) + r.uniform(-2, 2) * u * u; h += r.uniform(.5, 1.) * (.0034 if seat else .0044) * np.exp(-(d / r.uniform(.007, .012)) ** 2) * np.exp(-(u / r.uniform(.035, .085)) ** 2)
        q.V = q.V + N * (crease * h)[:, None]
    p = dr.drape(w, p, 'rest', lambda q: 1 - smooth(q.A['t'], 0., .025), size=.0075, colliders=[pet], frames=frames, grow=.0, stiff=30, bend=7., mass=.35, damp=4, friction=3, tris=0, keep=2, soft=22, air=1.2, after=worn)
    p.KIND = 'gored'; bandweights(w, p, top, .10); w.skirt = p; w.layers.append(p); T = np.array(tint)
    for y0, y1 in trim or []: b = p.copy(); b.V += b.normals() * .0020; b = g.clip(b, b.V[:, 1] - y0); b = g.clip(b, y1 - b.V[:, 1]); w.add(g.finish([b] + g.hems(b, .002, .003), mat, T * .6))
    m = g.finish([p] + g.hems(p, .003, .05, test=lambda c, l: c[1] < .5), mat, tint, dirt=dirt); g.dusty(m, dust); w.add(m); rim(w, p, top, T, mat); return p


def bodice(w, tint, mat='cloth_wool', ease=.008, low=None, plait=(-.026, 0, .026), torso=.003, blouse=0., lace=None, collar=True, under=None):
    """boned bodice to the waist, without sleeves: gigot() sets them in"""
    y = w.y; low = low or y['waist'] - .012; p = w.shell(lambda A, V: (V[:, 1] > low - .04) & (A['ua'] < .42) & (A['lw'] < .9), lambda A, V: ease + blouse * np.exp(-((V[:, 1] - y['waist'] - .09) / .06) ** 2) * (V[:, 2] < .02), 22, .004)
    p = g.clip(p, p.V[:, 1] - (low - .02 * np.exp(-(p.V[:, 0] / .05) ** 2) * (p.V[:, 2] < 0))); p = g.largest(g.clip(p, w.neckline(p.V, -.006)))
    if under is None: p = dr.drape(w, p, 'rest', lambda q: np.maximum(np.maximum(smooth(q.V[:, 1], y['sh'] + .0, y['sh'] + .05), smooth(q.A['ua'], .10, .22)), 1 - smooth(q.V[:, 1], low, low + .03)), colliders=[w.skin], grow=.025, growmap=lambda q: smooth(q.V[:, 1], y['waist'] - .02, y['waist'] + .06) * .6 + .4, bend=.6, mass=.2, frames=44)
    if under is None and 'armhole' in getattr(w, 'near', {}): p = g.largest(g.clip(p, w.near['armhole'] - p.A['ua'])); w.coat = p          # the sleeve is sewn to this edge
    w.bodice = p; w.layers.append(p)
    if under is not None: p.A['tint'] = np.where((p.V[:, 2] > 0) | (np.abs(p.V[:, 0]) > getattr(w, 'near', {}).get('plastron', .085)) | (p.V[:, 1] < y['waist'] + .06), under, 1.)      # below a jacket only the front shows
    w.add(g.finish([p] + g.hems(p, .002, .01), mat, tint)); sf = g.Surface(p); ps = []; low = low if under is None else y['waist'] + .10
    for x in plait or []: k = .5 if abs(x) > .01 else 1; h = .006 + .002 * k; ps += g.panel(sf, g.rows_between([(x * 1.5 - h, y['neck'] - .02 - abs(x) * .35), (x * .55 - h * .7, low + .004)], [(x * 1.5 + h, y['neck'] - .02 - abs(x) * .35), (x * .55 + h * .7, low + .004)], 18, 2), .0006, .002 * k + .001)
    if ps: w.add(g.finish(ps, mat, np.array(tint) * 1.04))
    if collar: stand_collar(w, lace or tint, .052, .004, .010, mat=mat if lace is None else 'cloth_cotton')
    return p


def shawl(w, tint, mat='cloth_knit', low=1.02, front=1.08, frames=45, grow=.05):
    """a square folded to a triangle over the shoulders, crossed on the breast, with a fringe"""
    y = w.y; p = w.shell(lambda A, V: (V[:, 1] > .92) & (A['ua'] < .95) & (A['lw'] < .3), lambda A, V: .028 + .02 * smooth(-V[:, 1], -1.4, -1.1), 34, .014); pin = smooth(p.V[:, 1], y['sh'] + .02, y['sh'] + .05); p = g.simulate(p, w.layers[-2:], pin, frames, grow, stiff=8, bend=.6, mass=.35, gap=.004); p.V = p.lap(p.V, 2, .4)
    V = p.V; edge = np.where(V[:, 2] > 0, low + .05 - .16 * np.clip(1 - np.abs(V[:, 0]) / .22, 0, 1), front - .10 * np.clip(np.abs(V[:, 0]) / .2, 0, 1) ** 1.5); p = g.clip(p, V[:, 1] - edge); p = g.clip(p, w.neckline(p.V, .012)); V = p.V
    p = g.largest(g.clip(p, np.where((V[:, 2] < 0) & (V[:, 1] > y['neck'] - .16), np.abs(V[:, 0]) - .055 * np.clip((V[:, 1] - y['neck'] + .16) / .15, 0, 1.2), .1))); g.folds(p, w.rng, 0, 0, .008); p.A['tint'] = g.creases(p, .25, .004); w.layers.append(p); w.add(g.finish([p] + g.hems(p, .005, .02), mat, tint, free=True)); sf = g.Surface(p)
    w.add(g.finish(g.panel(sf, g.rows_between([(.075, y['neck'] - .05), (-.05, front + .02)], [(.115, y['neck'] - .06), (-.005, front - .005)], 14, 3), .003, .005), mat, np.array(tint) * 1.04)); N = p.normals(); Vv, F, U, Wv, Cc, M = [], [], [], [], [], []
    for L, c in g.loops(p):
        if p.V[L][:, 1].mean() > y['sh'] - .05 or len(L) < 30: continue
        for i, j in zip(L, L[1:]):
            k = len(Vv); dn = np.array([0, -.055, 0]); Vv += [p.V[i], p.V[j], p.V[i] + dn + N[i] * .004, p.V[j] + dn + N[j] * .004]; q = w.rng.integers(0, 6) / 6 * .8 / 4 + .5; U += [(q + .012, .10), (q + .075, .10), (q + .012, .40), (q + .075, .40)]; M += [N[i], N[j]] * 2; Wv += [p.W[i], p.W[j]] * 2; F += [(k, k + 2, k + 1), (k + 1, k + 2, k + 3)]; Cc += [np.r_[np.array(tint) / .6, 1]] * 4
    if F: w.add(Mesh(np.array(Vv), np.array(F), np.array(U), np.array(Wv), np.array(Cc), 'hair', np.array(M)))
    return p


def cape(w, tint, mat='cloth_wool', hem=1.02, frames=45):
    """short cape hanging open in front, with a turned-down collar"""
    y, H = w.y, w.H; rows, cols = 30, 92; a = np.linspace(.16, 2 * np.pi - .16, cols + 1); P, O, _ = neck_curve(w, cols + 1, .010, .016, .16); G = [P]; sh = abs(H[BI['upperarm_r']][0]) + .085
    for i in range(1, rows + 1):
        t = i / rows; k = np.sin(np.pi / 2 * min(1, t / .30)); wv = 1 + .05 * t * np.cos(11 * a) + .03 * t * np.cos(7 * a + 1); rx, rz = .07 + (sh + .055 * t - .07) * k + .025 * t, .075 + (.15 + .06 * t - .075) * k + .02 * t; G.append(np.c_[np.sin(a) * rx * wv, P[:, 1] - (P[:, 1] - hem) * t ** 1.25, -.01 - np.cos(a) * rz * wv])
    G = np.stack(G); W = np.zeros((rows + 1, cols + 1, len(BONES)), np.float32); s = np.sin(a); k = np.linspace(0, 1, rows + 1)[:, None]; ar = np.clip(np.abs(s), 0, 1) ** 2 * smooth(k, .1, .6) * .55
    W[..., BI['spine_03']] = (1 - ar) * (1 - .3 * k); W[..., BI['spine_02']] = (1 - ar) * .3 * k; W[..., BI['upperarm_r']] = ar * (s > 0); W[..., BI['upperarm_l']] = ar * (s <= 0); p = orient_out(g.sheet(G, W)); g.clear(p, w.tree(), .010, 2)
    p = g.simulate(p, w.layers[-1:], (1 - smooth(np.repeat(k, cols + 1, 1).ravel(), 0, .07)), frames, .01, stiff=16, bend=3., mass=.4, damp=5, gap=.005); p.V = p.lap(p.V, 1, .3); p.A['tint'] = g.creases(p, .2, .004); w.layers.append(p); w.add(g.finish([p] + g.hems(p, .003, .012), mat, tint, free=True)); P, O, a = neck_curve(w, 48, .002, .018, .16); fallcollar(w, P, O, a, tint, mat, .030, .058, point=.2); return p


# ---------------------------------------------------------------- legs
def stockings(w, tint, top, mat='cloth_knit'):
    """knitted stockings from the boot to above the knee"""
    p = w.shell(lambda A, V: (V[:, 1] < top + .05) & (V[:, 1] > .13), .004, 3, .002); g.folds(p, w.rng, 0, .0012, wl=.03); p = g.clip(p, top + .03 - p.V[:, 1]); w.layers.append(p); w.add(g.finish(p, mat, tint, uvscale=2.)); return p


def garter(w, y, tint, mat, h=.030, t=.007, top=.016):
    """buckled band under the knee of knickerbockers"""
    for reg, s in ((3, '_r'), (4, '_l')):
        W0 = mh.weights()[:13380, BI['calf' + s]]; B = w.X[:13380]; B = B[(np.abs(B[:, 1] - y) < .012) & (W0 > .3)]; c = (B.min(0) + B.max(0)) / 2; r = np.ptp(B, axis=0) / 2; a = np.arange(28) * 2 * np.pi / 28; W = np.zeros((28, len(BONES)), np.float32); W[:, BI['calf' + s]] = 1
        ring = lambda o, yy: np.c_[c[0] + np.sin(a) * (r[0] + o), np.full(28, yy), c[2] - np.cos(a) * (r[2] + o)]; p = g.sheet(np.stack([ring(top, y + h * .8), ring(.010 + t, y + h * .5), ring(.007 + t, y - h * .35), ring(.005 + t, y - h * .5), ring(.003, y - h * .5)]), np.stack([W] * 5), True, reg); w.add(g.finish(orient_out(p, (c[0], None, c[2])), mat, tint))


# ---------------------------------------------------------------- hats
def headband(face, y):
    """ellipse of the head with its hair at height y: centre and half axes"""
    V = face.m.V[(np.abs(face.m.V[:, 1] - y) < .010) & (face.p[:, 0] < 1700)]; a, b = V.min(0), V.max(0); c = (a + b) / 2; return np.array([0, y, c[2]]), (b[0] - a[0]) / 2 + .007, (b[2] - a[2]) / 2 + .006


def turned(p):
    """lathe wound outwards"""
    T = p.tris(); X = p.V[T]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); top = X[:, :, 1].mean(1) > np.percentile(p.V[:, 1], 85)
    if n[top][:, 1].sum() < 0: p.F = [f[::-1] for f in p.F]
    return p


def peak(s, ex, ez, out, y, dip):
    """cap peak: a crescent of leather or cloth under the front"""
    nu, nv = 5, 17; G = []
    for lay in (0, 1):
        for i in (range(nu) if lay == 0 else range(nu - 1, -1, -1)):
            t = i / (nu - 1); a = (np.arange(nv) / (nv - 1) * 2 - 1) * 1.12; e = out * np.cos(np.clip(a / 1.12, -.999, .999) * np.pi / 2) ** .75 * t; G.append(np.c_[np.sin(a) * (s + e * .55) * ex, y - dip * t * t * (1 + .4 * np.cos(a)) - lay * .0028 - .012 * (1 - np.cos(a)) * t, -np.cos(a) * (s + .001) * ez - e])
    G = np.array(G); W = np.zeros(G.shape[:2] + (len(BONES),), np.float32); W[..., BI['head']] = 1; p = g.sheet(G, W)
    if p.normals()[nv * 2:nv * 3][:, 1].mean() < 0: p.F = [f[::-1] for f in p.F]
    return p


def ribbon(s, ex, ez, y0, h, off, bump=.0022):
    p = g.lathe([(s + off - .001, y0 - .001), (s + off + bump, y0), (s + off + bump * .8, y0 + h), (s + off - .003, y0 + h + .001)], 44, ex, ez)
    if ((p.V * [1, 0, 1]) * p.normals()).sum() < 0: p.F = [f[::-1] for f in p.F]
    return p


def round_off(pr, k=3):
    """more points on a turned profile, on a curve through the given ones"""
    P = np.array(pr, float); Q = np.r_[P[:1], P, P[-1:]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(k) / k: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in out] + [tuple(P[-1])]


def hat(w, face, kind, tint, band=None, y=None, tilt=(0, 0), extra=None, cloth='cloth_wool', brim=.100):
    """tilt: pitch (back +) and roll in degrees about the band. Returns the band height, above which hair must be kept flat"""
    y = y if y is not None else face.top - .072; c, sx, sz = headband(face, y); s = (sx + sz) / 2; ex, ez = sx / s, sz / s; parts = []; put = lambda p, mat, t: parts.append((p, mat, t)); fine = isinstance(extra, dict) and extra.get('fine'); L = lambda pr, seg=40, bend=None: turned(g.lathe(round_off(pr) if fine else pr, 84 if fine else seg, ex, ez, bend=bend))
    curl = lambda a, b: (lambda x, z, r: np.clip(np.hypot(x / ex, z / ez) / s - 1, 0, 1) * (a * np.sqrt(x * x + .06 * s * s) - b * np.abs(z)) / s)
    if kind == 'top':
        put(L([(s - .004, -.004), (s - .001, .001), (s + .044, .004), (s + .0485, .006), (s + .0485, .0085), (s + .044, .008), (s + .003, .005), (s + .001, .012), (s - .002, .045), (s - .0045, .085), (s - .001, .118), (s + .003, .138), (s + .002, .1415), (s - .004, .1425), (.05, .1425), (.001, .1425)], 48, curl(.045, .022)), 'silk', tint); put(ribbon(s, ex, ez, .006, .040, .0008), 'cloth_wool', band or (.012, .012, .013))
    elif kind == 'bowler':
        put(L([(s - .004, -.004), (s, .001), (s + .040, .004), (s + .044, .0065), (s + .043, .009), (s + .038, .008), (s + .003, .005), (s + .002, .014), (s + .002, .040), (s - .001, .062), (s - .010, .084), (s - .028, .102), (s - .052, .113), (.02, .1175), (.001, .118)], 48, curl(.050, .026)), 'cloth_wool', tint); put(ribbon(s, ex, ez, .007, .030, .0022), 'silk', band or (.012, .012, .013))
    elif kind == 'coachman':                                                        # white or black glazed top hat of the cab companies, low and wide
        put(L([(s - .004, -.004), (s, .001), (s + .044, .003), (s + .048, .005), (s + .0475, .008), (s + .042, .0075), (s + .003, .005), (s + .001, .012), (s - .004, .060), (s - .004, .095), (s + .002, .112), (s - .003, .1155), (.05, .116), (.001, .116)], 48, curl(.035, .018)), 'leather', tint); put(ribbon(s, ex, ez, .006, .030, .0008), 'silk', band or (.02, .02, .022))
    elif kind == 'cap':
        q = L([(s - .003, -.012), (s + .002, -.013), (s + .003, .012), (s + .010, .018), (s + .026, .030), (s + .029, .040), (s + .020, .052), (s - .010, .062), (.05, .068), (.012, .069), (.001, .0695)], 40, lambda x, z, r: .018 * z / s * smooth(np.hypot(x, z), 0, s) + .003 * np.sin(8 * np.arctan2(x, z)) * (r > s + .008)); q.V[:, 2] += .008 * smooth(q.V[:, 1], .012, .04); put(q, cloth, tint)
        put(turned(g.lathe([(.007, .0665), (.0072, .0700), (.004, .0725), (.0004, .0730)], 12)), cloth, tint); put(peak(s, ex, ez, .046, -.010, .012), 'leather' if extra == 'glazed' else cloth, np.array((.014, .013, .013)) if extra == 'glazed' else np.array(tint) * .9)
    elif kind == 'kepi':
        q = L([(s - .003, -.010), (s + .001, -.010), (s + .0015, .030), (s - .002, .062), (s - .006, .088), (s - .008, .091), (.05, .0895), (.001, .0895)], 40); k = np.clip(q.V[:, 1] / .09, 0, 1); q.V[:, 1] += .014 * (q.V[:, 2] / s) * k; q.V[:, 2] -= .010 * k; put(q, 'cloth_wool', tint); put(ribbon(s, ex, ez, .000, .0245, .0008), 'cloth_wool', band or np.array(tint) * .8); put(peak(s, ex, ez, .038, -.004, .013), 'leather', (.012, .012, .013)); put(ribbon(s, ex, ez, .031, .0035, .0026, .0018), 'brass', (.62, .62, .64)); put(g.button(np.array([0, .056, -s * ez - .0085]), np.array([0, .1, -1.]), E_HEAD, .011, .003), 'brass', (.62, .62, .64))
    elif kind == 'beret':
        q = L([(s - .004, -.008), (s + .001, -.009), (s + .002, .006), (s + .022, .016), (s + .030, .026), (s + .022, .038), (s - .015, .046), (.03, .050), (.001, .051)], 40); q.V += np.array([.5, -.25, 0]) * (smooth(q.V[:, 1], .01, .04) * .02)[:, None]; put(q, 'cloth_wool', tint)
    elif kind == 'boater':
        put(L([(s - .006, -.003), (s, .001), (s + .052, .001), (s + .0535, .003), (s + .052, .005), (s + .002, .0055), (s + .001, .010), (s + .001, .070), (s - .003, .073), (.05, .074), (.001, .074)], 48), 'straw', tint); put(ribbon(s, ex, ez, .006, .036, .0010), 'silk', band or (.012, .012, .014))
    elif kind in ('felt', 'straw'):                                                            # soft wide-brimmed felt, dented crown
        e = (.022 if brim <= .1 else brim - .078) if kind == 'straw' else 0; low_ = .74 if brim > .1 else 1.          # a child's: wider and lower
        put(L([(r_, y_ * (low_ if y_ > .02 else 1)) for r_, y_ in [(s - .004, -.004), (s, .001), (s + .050 + e, .000), (s + .058 + e, .002), (s + .0575 + e, .0045), (s + .048 + e, .0045), (s + .003, .005), (s + .001, .014), (s - .004, .055), (s - .012, .085), (s - .026, .100), *(((.03, .106), (.001, .107)) if e else ((.03, .092), (.001, .088)))]], 48, lambda x, z, r: (.004 * np.sin(3 * np.arctan2(x, z) + 1) - .008) * np.clip(np.hypot(x / ex, z / ez) / s - 1, 0, 1) if e else .020 * np.clip(np.hypot(x / ex, z / ez) / s - 1, 0, 1) * np.sin(2 * np.arctan2(x, -z) + .9) - .010 * (np.abs(x) < .02) * (np.hypot(x, z) < s * .8)), 'straw' if e else 'cloth_wool', tint); put(ribbon(s, ex, ez, .006, .024, .0010), 'cloth_wool', band or np.array(tint) * .5)
    elif kind == 'lady':                                                            # 1896: set high on the hair, brim rolled up at one side and behind, dipped over the brow, the height made by the trimming
        cr = (extra or {}).get('crown', .072)
        def wave(x, z, r):
            e = np.clip(np.hypot(x / ex, z / ez) / s - 1, 0, 1.2); a = np.arctan2(x, -z); up = np.exp(-((np.angle(np.exp(1j * (a + 1.75)))) / .85) ** 2)      # the left side stands up
            return e * (.085 * up + .030 * np.exp(-((np.angle(np.exp(1j * (a - 2.7)))) / .7) ** 2) - .020 * np.exp(-((a - .25) / .8) ** 2) + .007 * np.sin(5 * a + 1)) - .010 * e * e * (1 - up)
        put(L([(s - .010, -.004), (s - .004, .000), (s + brim * .5, .001), (s + brim - .004, .002), (s + brim, .0035), (s + brim, .0065), (s + brim - .004, .0075), (s + brim * .5, .0065), (s + .002, .0055), (s - .010, .010), (s - .013, cr * .45), (s - .016, cr * .85), (s - .021, cr * .97), (s - .030, cr), (s * .55, cr - .003), (s * .25, cr - .001), (.001, cr)], 60, wave), 'straw', tint)
        for k, (yy, off) in enumerate(((.007, -.0115), (.019, -.0105), (.031, -.012))): put(ribbon(s, ex, ez, yy, .0125, off, .0042), 'silk', np.array(band or (.04, .03, .08)) * (1, .86, 1.1)[k])      # silk drawn round the crown in folds
        trimming(w, put, s, ex, ez, extra or {})
    R = mh.rotm([1, 0, 0], np.radians(tilt[0])) @ mh.rotm([0, 0, 1], np.radians(tilt[1]))
    w.hat_frame = (R, c)
    for p, mat, t in parts:
        if isinstance(p, Mesh): p.V = p.V @ R.T + c; p.N = p.N @ R.T; w.add(p); continue
        p.V = p.V @ R.T + c; m = g.finish(p, mat, t, 1. if mat == 'brass' else .8)
        if mat == 'straw': q = (m.V - c) @ R; m.uv[:, 1] = (np.hypot(q[:, 0], q[:, 2]) - q[:, 1]) / g.SET      # the plait is sewn in rings
        w.add(m)
    return y


def plume(w, root, d, n, length, col, droop=1.):
    """an ostrich feather: a curved shaft with two rows of soft barbs that hang from it"""
    r = w.rng; d, n = unit(d), unit(n); V, F, U, M, C = [], [], [], [], []; P = np.array(root, float); st = length / 26; N = 26; sd = unit(np.cross(d, n))
    for i in range(N):
        t = i / (N - 1); d = unit(d + (np.array([0, -1.9, 0]) * t * t - n * .25 * t) * droop / N * 2.6); P = P + d * st; n = unit(n - d * (n @ d)); sd = np.cross(d, n); w_ = .034 * np.sin(np.pi * min(1, .22 + .70 * t)) ** .7 + .006
        for sg in (-1, 1):
            for q in range(2):
                a = unit(sd * sg + d * (.75 + .5 * t) + r.normal(0, .16, 3) + n * (.35 - .5 * q)); X = P + r.normal(0, .001, 3); k = len(V); ln = w_ * r.uniform(.8, 1.2); x = X; wd = d * .0068
                for j in range(4):
                    f = j / 3; V += [x - wd * (1 - .3 * f), x + wd * (1 - .3 * f)]; U += [((r.integers(0, 2) * 0 + .5 - .46) / 4, .5 * f), ((.5 + .46) / 4, .5 * f)]; nn = unit(n + a * .4 * f); M += [nn, nn]; C += [np.r_[np.array(col) * (.62 + .55 * f) / .6, 1]] * 2; a = unit(a + np.array([0, -.42, 0]) - n * .22); x = x + a * ln / 3
                for j in range(3): e = k + 2 * j; F += [(e, e + 1, e + 2), (e + 1, e + 3, e + 2)]
    return Mesh(np.array(V), np.array(F), np.array(U), np.repeat(E_HEAD[None], len(V), 0), np.array(C), 'hair', np.array(M))


def rose(c, up, R, r):
    """a silk rose: three turns of cupped petals round a bud"""
    up = unit(up); x = unit(np.cross(up, [.3, .2, 1.])); z = np.cross(x, up); out = []
    for ring, (n, rad, lift, open_) in enumerate(((3, .34, .95, .15), (5, .66, .70, .55), (6, 1., .30, 1.05))):
        for k in range(n):
            a = 2 * np.pi * (k + .5 * ring) / n + r.normal(0, .12); o = np.cos(a) * x + np.sin(a) * z; t = np.cross(up, o); G = []
            for v in (0., .5, 1.):
                h = R * lift * v ** .8 * (1.05 if ring < 2 else .9); q = R * rad * (.35 + .65 * v ** (1. / (.6 + open_))) ; wd = R * (.30 + .42 * v - .22 * v * v) * (1. if ring else .8) * 1.25; curl = R * .16 * open_ * (v == 1)
                G.append([c + o * (q - abs(u) * R * .16 * v) + up * (h - curl + r.normal(0, .03) * R) + t * u * wd for u in (-1, 0, 1)])
            out.append(g.sheet(np.array(G), np.broadcast_to(E_HEAD, (3, 3, len(BONES))).copy()))
    return out


def trimming(w, put, s, ex, ez, o):
    """an upstanding bow, ostrich tips, roses and leaves, piled at the left front and running round to the back"""
    r = w.rng; col = o.get('ribbon', (.30, .05, .09)); fl = o.get('flowers', [(.45, .25, .27), (.50, .45, .35)]); at = lambda a, k, y: np.array([np.sin(a) * s * ex * k, y, -np.cos(a) * s * ez * k])
    for a, h, ln, tl, wd_ in ((-.50, .11, .100, .15, 1.), (-.95, .12, .115, -.25, 1.1), (-.10, .07, .080, .5, .9), (-1.35, .085, .085, -.6, 1.), (-.72, .060, .062, .0, .8)):      # loops of stiff ribbon, each a rounded bow
        c = at(a, .93, .030); d = unit([np.sin(a) * .55, h / .08, -np.cos(a) * .55 + tl]); t = unit(np.cross(d, [np.cos(a), 0, np.sin(a)])); b = np.cross(d, t); G = []
        for q in np.linspace(0, 2 * np.pi, 15): e = (1 - np.cos(q)) / 2; pt = c + d * ln * e + t * np.sin(q) * (.013 + .010 * e); wd = b * (.006 + .017 * e) * wd_; G.append([pt - wd, pt - wd * .55 + t * .0025, pt - wd * .1 - t * .001, pt + wd * .45 + t * .0025, pt + wd])
        p = g.sheet(np.array(G), np.broadcast_to(E_HEAD, (15, 5, len(BONES))).copy()); q = p.copy(); q.V = q.V - p.normals() * .0007; q.F = [f[::-1] for f in q.F]; k = r.uniform(.85, 1.15); put(p, 'silk', np.array(col) * k); put(q, 'silk', np.array(col) * k)
    for a, yy, dv, ln in o.get('plumes', ((-.85, .055, (.35, .95, .25), .17), (-1.25, .050, (.10, .85, .65), .16))): put(plume(w, at(a, .9, yy), np.array(dv), at(a, 1., 0) + [0, .02, 0], ln, o.get('feather', col)), 'hair', None)
    n = o.get('n', 6)
    for i in range(n):
        a = .15 + 2.5 * i / max(1, n - 1) + r.normal(0, .08); R = .0185 * r.uniform(.8, 1.2); k = np.array(fl[i % len(fl)]) * r.uniform(.75, 1.15)
        for j, p in enumerate(rose(at(a, 1.03 + .06 * r.random(), .020 + .010 * r.random()), unit([np.sin(a) * .9, 1., -np.cos(a) * .9]) + r.normal(0, .2, 3), R, r)): q = p.copy(); q.V = q.V - p.normals() * .0004; q.F = [f[::-1] for f in q.F]; put(p, 'cloth_cotton', k * (.72 if j < 3 else .9 if j < 8 else 1.08)); put(q, 'cloth_cotton', k * .8)
    for i in range(int(n * 2.2)):
        a = .0 + 2.8 * i / max(1, n * 2.2); c = at(a, 1.06, .012); d = unit([np.sin(a) + r.normal(0, .5), .45 * r.random(), -np.cos(a) + r.normal(0, .5)]); sd = unit(np.cross(d, [0, 1, 0])) * .0095; ln = r.uniform(.026, .040); up = np.array([0, .003, 0])
        p = g.sheet(np.array([[c, c, c], [c + d * ln * .35 - sd * .9 + up, c + d * ln * .35, c + d * ln * .35 + sd * .9 + up], [c + d * ln * .7 - sd * .7 + up * 1.5, c + d * ln * .7 + up, c + d * ln * .7 + sd * .7 + up * 1.5], [c + d * ln] * 3]), np.broadcast_to(E_HEAD, (4, 3, len(BONES))).copy())
        if p.normals()[4][1] < 0: p.F = [f[::-1] for f in p.F]
        put(p, 'cloth_cotton', np.array((.055, .075, .035)) * r.uniform(.7, 1.3))
