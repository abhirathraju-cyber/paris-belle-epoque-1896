"""Garments of 1896, built on the kit in garments.py. Each function takes the wearer (Wearer) and adds finished meshes to it."""
import numpy as np
import mh, garments as g, drape as dr
from mh import BI, BONES, Mesh
from garments import Poly, smooth

LEATHER = mh.PACKS + '/shoes01/clothes/toigo_ankle_boots_male/toigo_ankle_boots_male.mhclo'
LEATHER_F = mh.PACKS + '/shoes01/clothes/toigo_ankle_boots_female/toigo_ankle_boots_female.mhclo'


class Wearer:
    """X: base vertices in the rest pose. layers: what later clothes must stay outside of."""
    def __init__(s, X, seed=1):
        s.X = X; s.H = mh.standard()['H']; s.base = g.suit(X, 1); s.out = []; s.rng = np.random.default_rng(seed); s.skin = g.suit(X, 0); s.layers = [s.base]; s.surf = {}
        j = s.H; s.y = dict(neck=j[BI['neck_01']][1], sh=j[BI['upperarm_r']][1], waist=j[BI['spine_01']][1] + .075, hip=j[BI['thigh_r']][1], knee=j[BI['calf_r']][1], ankle=j[BI['foot_r']][1])
    def add(s, m):
        import sys
        f = sys._getframe(1); fn = None                                   # the outermost garment function names the piece
        while f:
            if f.f_code.co_filename.endswith(('wear.py', 'wardrobe.py')) and f.f_code.co_name not in ('add', '<module>'): fn = f.f_code.co_name
            f = f.f_back
        light = np.median(m.C[:, :3]) > .42; t = {'stand_collar': 'collar', 'fallcollar': 'collar', 'bow_tie': 'tie', 'watch_chain': 'chain', 'rim': 'skirt', 'gored': 'skirt'}.get(fn, fn)
        if fn == 'hat': t = 'flowers' if m.mat == 'cloth_cotton' else 'ribbon' if m.mat in ('silk', 'hair') and any(getattr(q, 'hatted', 0) for q in s.out[-1:]) else 'hat'; m.hatted = 1
        elif m.mat in ('horn', 'brass'): t = 'button'
        elif light and fn not in ('shirt', 'long_apron'): t = 'linen'
        s.out.append(g.tagged(m, t if t in g.TAGS else 'other')); return m
    def neckline(s, V, d=0.):
        """> 0 below the tilted plane on which every neck opening is cut, front lower than back"""
        return (s.y['neck'] + .026 - d + (V[:, 2] - s.H[BI['neck_01']][2]) * .55) - V[:, 1]

    def shell(s, test, ease, soften=12, gap=.003, on=None, keepw=None):
        """suit faces chosen by test(fields, V), eased outwards and smoothed so that the anatomy stops showing"""
        p = s.base.copy(); p = p.keep(test(p.A, p.V)); N = p.normals(); N = p.lap(N, 6); N /= np.linalg.norm(N, axis=1, keepdims=True); e = ease(p.A, p.V) if callable(ease) else ease
        p.V = p.V + N * np.broadcast_to(e, len(p.V))[:, None]; b = np.zeros(len(p.V)); [b.__setitem__(L[0], 1) for L in g.loops(p)]; p.V = p.lap(p.V, soften, .5, 1 - .9 * b); g.clear(p, s.tree(on), gap); return p
    def solid(s, layers): return g.bvh(*g.join_solid(layers))
    def tree(s, on=None):
        k = len(s.layers) if on is None else on
        if k not in s.surf: V, F = g.join_solid(s.layers[:k]); s.surf[k] = g.bvh(V, F)
        return s.surf[k]


def gathers(w, p, amp=.0042, n=15, u1=.42):
    """sleeve head: the fulness of the sleeve is pleated into the armhole and dies away down the arm"""
    H = w.H; N = p.normals(); d = np.zeros(len(p.V))
    for i, s in enumerate(('_r', '_l')):
        m = p.A['reg'] == 1 + i; a, b = H[BI['upperarm' + s]], H[BI['lowerarm' + s]]; ax = (b - a) / np.linalg.norm(b - a); x = np.cross(ax, [0, 0, 1.]); x /= np.linalg.norm(x); z = np.cross(x, ax); r = p.V[m] - a; th = np.arctan2(r @ z, r @ x); u = p.A['ua'][m]; ph = w.rng.uniform(0, 6, 3)
        q = np.cos(n * th + 1.6 * np.sin(2 * th + ph[0]) + 2.2 * u) * (.65 + .35 * np.sin(3 * th + ph[1])); ln = u1 * (.6 + .4 * np.sin(5 * th + ph[2])); d[m] = amp * q * (1 - smooth(u, .02, ln)) * smooth(u, -.03, .05) - .0035 * np.exp(-((u - .03) / .035) ** 2)
    p.V = p.V + N * d[:, None]; return p


# ---------------------------------------------------------------- legs and feet
def boots(w, tint=(.02, .017, .015), female=False, lift=0.):
    P, T, G, ref, k = mh.fitted(LEATHER_F if female else LEATHER, w.X); m = mh.faces_to_mesh(P, T, [f for x in G.values() for f in x]); Wt = mh.weights(); W = np.einsum('ijk,ij->ik', Wt[ref], np.clip(k, 0, 1)); W /= W.sum(1, keepdims=True); m.W = W[m.src]
    lo = m.V[:, 1].min(); H = w.H; ank = H[BI['foot_r']][1]; m.V[:, 1] -= lo * np.clip((ank - m.V[:, 1]) / (ank - lo), 0, 1); m.V[:, 1] += .002 * (1 - smooth(m.V[:, 1], .02, .06)); m.mat = 'leather'; m.uv = m.uv * 1.2; m.C[:, :3] = np.array(tint) / .8
    sole = smooth(-m.V[:, 1], -.022, -.012); m.C[:, :3] = m.C[:, :3] * (1 - sole[:, None]) + sole[:, None] * np.array([.03, .024, .018]) / .8; dust = 1 - smooth(m.V[:, 1], .0, .06); m.C[:, :3] += dust[:, None] * np.array([.035, .03, .024]); w.boot = Poly(m.V, m.F.tolist(), m.W); return w.add(m)


def trousers(w, tint, mat='cloth_wool', ease=.012, leg=.022, hem=.035, waist=.03, grow=.05, baggy=0., cut=None, dirt=.25, frames=40, taper=None, kind='stand+step'):
    """high-waisted, straight 1890s legs that break on the boot. cut: stop at this height (knickerbockers)"""
    y = w.y; top = y['waist'] + waist
    def ez(A, V):
        l = np.clip(A['ul'], 0, 2); base = ease + (leg - ease) * smooth(l, .1, .8) + (hem - leg) * smooth(l, 1.1, 2.) + .010 * np.exp(-((l - 1.) / .22) ** 2) + baggy * np.sin(np.pi * np.clip(l / 1.25, 0, 1)); return base * np.where(A['lw'] > .3, 1, .8)
    p = w.shell(lambda A, V: (V[:, 1] < top + .03) & (A['aw'] < .3) & (V[:, 1] > (cut - .03 if cut else .025)) & (V[:, 2] > -.115 - .4 * smooth(V[:, 1], .05, .3)), ez, 14)
    if not cut:                                             # straighten the shins into tubes
        for s in ('_r', '_l'):
            i = p.A['reg'] == (3 if s == '_r' else 4); k, a = w.H[BI['calf' + s]], w.H[BI['foot' + s]]; t = np.clip((k[1] - p.V[:, 1]) / (k[1] - a[1]), 0, 1); c = k[None] + (a - k)[None] * t[:, None]; d = p.V - c; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); want = (.078 + .001 * t) * (taper or 1); m = i & (t > .02)
            q = smooth(t, 0, .45)[m] * .85; p.V[m] += (d[m] / r[m][:, None]) * ((want[m] - r[m]) * q)[:, None]; p.V[m, 2] += .012 * smooth(t[m], .3, 1)
        p.V = p.lap(p.V, 4, .5); g.clear(p, w.tree(), .004)
    pin = smooth(p.V[:, 1], top - .10, top - .01); gm = np.clip(p.A['lw'] * 1.2, .15, 1)
    q = g.simulate(p, [w.skin] + ([w.boot] if hasattr(w, 'boot') else []), pin, frames, grow, stiff=14, bend=1.2 if mat != 'cloth_cotton' else .5, mass=.32, growmap=gm); q.V = q.lap(q.V, 1, .3)
    q = g.clip(q, top - q.V[:, 1]); q = g.clip(q, q.V[:, 1] - (cut if cut else .035 + .02 * smooth(-q.V[:, 2], -.03, .08)))
    lay = [w.skin] + ([w.boot] if hasattr(w, 'boot') else [])        # hung from the waist, longer than the leg, with one knee forward: they bag behind the knee and break on the boot
    q = dr.drape(w, q, kind, lambda p: np.maximum(smooth(p.V[:, 1], top - .12, top - .02), .5 * smooth(-p.V[:, 1], -(cut + .02), -cut) if cut else .35 * smooth(np.clip(p.A['ul'], 0, 2.2), 1.82, 1.94)), colliders=lay, grow=.026, growmap=lambda p: (.25 + .75 * smooth(np.clip(p.A['ul'], 0, 2), .45, .95)) * (1 - .8 * smooth(np.clip(p.A['ul'], 0, 2), 1.55, 1.85)), bend=(.7 if mat != 'cloth_velvet' else .9), mass=.32, frames=66, soft=12)
    w.layers.append(q); w.trous = q; h = [] if kind == 'ride' else g.hems(q); w.add(g.finish([q] + h, mat, tint, dirt=dirt)); return q


# ---------------------------------------------------------------- upper body
def sleeve_test(top, cuff=1.97, low=0.): return lambda A, V: (V[:, 1] > low) & (V[:, 1] < top) & (A['lw'] < .6) & (A['ua'] < cuff)


def shirt(w, tint=(.50, .485, .45), mat='cloth_cotton', roll=None, ease=.012, sleeve=.02, grow=.16, low=None, body=True, frames=45, stripe=None, blouse=0., under=False, full=0., pleats=0.):
    """linen shirt. roll: sleeve ends at this arm parameter (1.1 = rolled above the elbow). under: a coat goes on top, so the sleeves are left out. full: metres by which a woman's sleeve of 1896 stands out more, most above the elbow. pleats: depth of the gathers of a blouse, drawn in at the neck and at the waist"""
    y = w.y; end = roll or 1.93; low = low or y['waist'] - .06; ease = .0045 if under else ease
    def ez(A, V): a = np.clip(A['ua'], 0, 2); return np.where(A['aw'] > .5, sleeve * ((.7 + .8 * np.sin(np.pi * np.clip(a / 2.05, 0, 1))) if not roll else (.25 + 1.1 * np.sin(np.pi * np.clip(a / (end + .08), 0, 1))))  + full * np.sin(np.pi * np.clip((a + .12) / (end + .16), 0, 1)) ** .8, ease + blouse * smooth(-V[:, 1], -y['sh'] + .05, -y['waist'] - .05))
    p = w.shell(lambda A, V: ((V[:, 1] > low - .03) | (A['aw'] > .8)) & (A['lw'] < .7) & (A['ua'] < end + .06), ez, 8)
    pin = np.maximum(np.maximum(smooth(p.V[:, 1], y['sh'] + .03, y['sh'] + .07) * (p.A['aw'] < .5), smooth(p.A['ua'], end - .10, end - .02)), (1 - smooth(p.V[:, 1], low, low + .05)) * (p.A['aw'] < .5))
    gm = np.where(p.A['aw'] > .4, 1, .06 if under else .45); q = g.simulate(p, [w.skin], pin, frames, grow, stiff=8, bend=.08, mass=.14, growmap=gm); q.V = q.lap(q.V, 1, .2); gathers(w, q, .003)
    q = g.clip(q, np.where(q.A['aw'] > .5, .05, q.V[:, 1] - low)); q = g.clip(q, np.where(q.A['ua'] > .2, end - q.A['ua'], 1.)); w.shirt = q; w.layers.append(q); ps = [q]
    q = g.clip(q, w.neckline(q.V))
    if not under: q = dr.drape(w, q, 'stand', lambda p: np.maximum(np.maximum(smooth(p.V[:, 1], y['sh'] + .0, y['sh'] + .05) * (p.A['aw'] < .5), .9 * smooth(p.A['ua'], end - .10, end - .02)), (1 - smooth(p.V[:, 1], low, low + .05)) * (p.A['aw'] < .5)), colliders=[w.skin], grow=.045, growmap=lambda p: np.where(p.A['aw'] > .4, 1, .4), bend=.12, mass=.12, stiff=10, soft=12)
    if pleats:                                              # the drape lets a full blouse slump into a crumpled heap on its lower edge: that strip is drawn even again, its edge held
        F_ = np.asarray(q.F); e = np.sort(np.concatenate([F_[:, [i, (i + 1) % F_.shape[1]]] for i in range(F_.shape[1])]), 1); ue, c_ = np.unique(e, axis=0, return_counts=True); edge = np.zeros(len(q.V)); edge[np.unique(ue[c_ == 1])] = 1
        k = ((1 - smooth(q.V[:, 1], y['waist'] + .05, y['waist'] + .11)) * (q.A['aw'] < .5) * (1 - edge))[:, None]
        for _ in range(250): q.V = q.V + k * (q.lap(q.V, 1, .5) - q.V)
        V = q.V; x = V[:, 0]; n = q.normals(); on = (1 - smooth(q.A['ua'], .0, .14)) * smooth(np.abs(x), .016, .030); top = 1 - smooth(-V[:, 1], -y['neck'] + .02, -y['neck'] + .17); bot = (1 - smooth(V[:, 1], y['waist'] + .04, y['waist'] + .16)) ; ph = w.rng.uniform(0, 6, 4)
        wv = np.sin(2 * np.pi * x / .030 + 1.3 * np.sin(x * 38 + ph[0]) + ph[1]) * (.75 + .25 * np.sin(x * 61 + ph[2])); d = pleats * (on * wv * top * .8 + bot * (1 - smooth(q.A['ua'], .0, .14)) * (1.0 + .55 * wv));          # at the waist only outwards, or the skirt shows through
        q.V = V + n * d[:, None]; soft = 1 + .16 * on * np.maximum(top, bot) * wv
    else: soft = 1.
    q.A['tint'] = (1 - .12 * smooth(q.A['ua'], 1.45, 1.95)) * soft; ps = [q] + g.hems(q, test=lambda c, L: c[1] > .5 and abs(c[0]) > .1); w.shirt = q; w.layers[-1] = q
    if under: q = q.keep(q.A['aw'] < .5); q = g.largest(q); w.shirt = w.layers[-1] = q; ps = [q] + g.hems(q, test=lambda c, L: c[1] > .5 and abs(c[0]) < .1)
    w.add(g.finish(ps, mat, tint)); return q


def arm_ring(w, surf, u, s, n=28, extra=.0):
    """points round the sleeve at arm parameter u: positions on the cloth, outward vectors and weights"""
    H = w.H; a, b, c = H[BI['upperarm' + s]], H[BI['lowerarm' + s]], H[BI['hand' + s]]; o, d = (a + (b - a) * u, b - a) if u < 1 else (b + (c - b) * (u - 1), c - b); d = d / np.linalg.norm(d); x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); z = np.cross(x, d); P, O, W = [], [], []
    for k in range(n):
        t = 2 * np.pi * k / n; r = x * np.cos(t) + z * np.sin(t); h = surf.tree.ray_cast(tuple(o + r * .16), tuple(-r), .16); q = np.array(h[0]) if h[0] is not None else o + r * .045; P.append(q); O.append(r); W.append(surf._w(h[2], q) if h[0] is not None else surf.W[0])
    rr = np.linalg.norm(np.array(P) - o, axis=1); rr = (np.roll(rr, 1) + rr * 2 + np.roll(rr, -1)) / 4; rr = rr * .5 + rr.mean() * .5 + extra; return o + np.array(O) * rr[:, None], np.array(O), np.array(W), d


def cuffs(w, tint, mat='cloth_cotton', u0=1.80, u1=1.985, thick=.003, puff=.002, buttons=None, on=None, rmin=.036, rmax=.046, slim=0.):
    """stiff band round the wrist; slim: how much narrower it is where the sleeve lies over it"""
    sf = g.Surface(on or (w.shirt if (w.shirt.A['aw'] > .5).any() else w.base))
    for s in ('_r', '_l'):
        A, O, W, d = arm_ring(w, sf, u0, s); W = np.zeros_like(W); W[:, BI['forearm_twist' + s]] = .85; W[:, BI['lowerarm' + s]] = .15; B = np.array([A.mean(0)])[0] + d * .25 * (u1 - u0); rA = np.linalg.norm(A - A.mean(0), axis=1).mean(); r = max(min(rA, rmax), rmin); c0 = A.mean(0)
        g0 = [c0 + O * (r + puff - .002 - slim) - d * .001, c0 + O * (r + puff + thick - slim), c0 * .5 + B * .5 + O * (r + puff + thick + .0005 - slim * .5), B + O * (r + puff + thick - .001), B + O * (r + puff - .0005), B + O * (r + puff - .003) - d * .03]; p = g.sheet(np.stack(g0), np.stack([W] * 6), True, 1 if s == '_r' else 2); fix(p); w.add(g.finish(p, mat, tint))


def fix(p):
    """turn a sheet so that it faces away from its own middle"""
    N = p.normals(); c = p.V.mean(0)
    if ((p.V - c) * N).sum() < 0: p.F = [f[::-1] for f in p.F]
    return p


def neck_curve(w, n=48, drop=0., grow=0., open_=0.):
    """a loop round the base of the neck on the clothes' neckline plane; angle 0 at the front. open_: half angle left open at the front"""
    c0 = w.H[BI['neck_01']]; hw = mh.weights()[:13380][:, [BI['neck_01'], BI['head']]].sum(1); a = np.linspace(open_, 2 * np.pi - open_, n) if open_ else np.arange(n) * 2 * np.pi / n; P, O = [], []; t = g.bvh(w.skin.V, w.skin.F) if False else None
    V = w.X[:13380]; y0 = w.y['neck'] + .024 - drop; s = V[(np.abs(V[:, 1] - (y0 + (V[:, 2] - c0[2]) * .55)) < .012) & (hw > .2)]; cc = (s.min(0) + s.max(0)) / 2; rx, rz = np.ptp(s[:, 0]) / 2 + grow, np.ptp(s[:, 2]) / 2 + grow
    x, z = np.sin(a) * rx, -np.cos(a) * rz + cc[2]; y = y0 + (z - c0[2]) * .55; P = np.c_[x, y, z]; O = np.c_[np.sin(a) * rz, np.zeros(n), -np.cos(a) * rx]; O /= np.linalg.norm(O, axis=1, keepdims=True); return P, O, a


def wristW(n, s): W = np.zeros((n, len(BONES)), np.float32); W[:, BI['forearm_twist' + s]] = .85; W[:, BI['lowerarm' + s]] = .15; return W


def neckW(n, k=.55): W = np.zeros((n, len(BONES)), np.float32); W[:, BI['neck_01']] = k; W[:, BI['spine_03']] = 1 - k; return W


def stand_collar(w, tint=(.54, .53, .505), h=.045, grow=.005, open_=.035, wings=0., turn=0., mat='cloth_cotton', drop=0.):
    """starched linen collar. wings: turned-back points at the front; turn: height of the fold-over (0 = plain stand)"""
    if turn: open_ = .012
    P, O, a = neck_curve(w, 56, drop, grow, open_); n = len(P); W = neckW(n, .6); d = np.minimum(a, 2 * np.pi - a); t = .0016; hh = h * (1 + .10 * np.cos(a / 1.)); up = np.array([0, 1, 0]); lean = -.05
    def row(o, u): return P + O * np.broadcast_to(o, n)[:, None] + up * np.broadcast_to(u, n)[:, None]
    if turn: f = turn * (1 + .55 * np.exp(-(d / .45) ** 2)); rows = [row(-t, .0), row(-t + lean * hh, hh * .97), row(t * .4 + lean * hh, hh * 1.02), row(t * 1.6 + lean * hh * .8, hh * .985), row(.0035 + .10 * f, hh - f * .55), row(.0045 + .22 * f, hh - f), row(.002 + .2 * f, hh - f - .0006), row(.002, hh - f * .6)]
    else: rows = [row(-t, -.004), row(-t + lean * hh, hh), row(t * .5 + lean * hh, hh * 1.01), row(t + lean * hh * .5, hh * .5), row(t, -.008), row(.004, -.024)]
    p = g.sheet(np.stack(rows), np.stack([W] * len(rows))); out = [face_out(p, n, 4, 6) if turn else orient_out(p)]
    if wings:
        for s in (0, 1):
            i = 0 if s == 0 else n - 1; j = 5 if s == 0 else n - 6; tp = rows[2]; base0, base1 = tp[i], tp[j]; o = O[i]; m = base0 + o * .004 - up * wings + (base0 - base1) * .25
            q = np.array([[base0 + o * .0012, base1 + O[j] * .0012], [(base0 + m) / 2 + o * .005, (base1 * .55 + m * .45) + O[j] * .004], [m, m + (base1 - base0) * .06]]); r = g.sheet(q, np.stack([W[:2]] * 3)); r = orient_out(r); out.append(r)
    w.add(g.finish(out, mat, tint)); return p


def orient_out(p, c=(0, None, -.03)):
    N = p.normals(); d = p.V - np.array([c[0], 0, c[2]]); d[:, 1] = 0
    if (d * N).sum() < 0: p.F = [f[::-1] for f in p.F]
    return p


def face_out(p, n, r0, r1, c=(0, -.03)):
    """for folded collars: rows r0 to r1 (n points each) are the ones that must face away from the neck"""
    i = np.arange(r0 * n, r1 * n); d = p.V[i][:, [0, 2]] - np.array(c)
    if (d * p.normals()[i][:, [0, 2]]).sum() < 0: p.F = [f[::-1] for f in p.F]
    return p


def bow_tie(w, tint=(.012, .012, .013), mat='cloth_wool', size=1., y=-.002, fwd=0.):
    P, O, a = neck_curve(w, 40, 0, .0068); W = neckW(40, .6); up = np.array([0, 1., 0]); f = .5 + .5 * np.cos(a); hb = .012 + .004 * f; p = g.sheet(np.stack([P - O * .001 + up * (.004), P + O * .0025 + up * .0045, P + O * .0035 + up * (.004 + hb)[:, None], P - O * .001 + up * (.005 + hb)[:, None]]), np.stack([W] * 4), True); w.add(g.finish(orient_out(p), mat, tint))
    c = P[0] + O[0] * (.006 + fwd) + up * (.011 + y); W1 = neckW(1, .5)[0]; out = []
    for sg in (-1, 1):
        nu, nv = 9, 7; G = np.zeros((nu, nv, 3))
        for i in range(nu):
            t = i / (nu - 1); hw = size * (.0065 + .0135 * t ** .8) * (1 - .12 * (t > .95)); 
            for j in range(nv): v = j / (nv - 1) * 2 - 1; G[i, j] = c + [sg * (.004 + size * .047 * t), v * hw - .003 * t, -.004 - .007 * np.sin(np.pi * min(1, t * 1.05)) * (1 - v * v) - .003 * np.cos(v * 5) * (1 - t) + .016 * t * t]
        q = g.sheet(G, np.broadcast_to(W1, (nu, nv, len(BONES))).copy()); N = q.normals()
        if N[:, 2].mean() > 0: q.F = [f[::-1] for f in q.F]
        bk = q.copy(); bk.V = bk.V + [0, 0, .005]; bk.F = [f[::-1] for f in bk.F]; out += [q, bk]
    k = g.lathe([(.0002, -.009), (.006, -.0085), (.0075, 0), (.006, .0085), (.0002, .009)], 12, 1.05, .8, c + [0, 0, -.004]); k.W[:] = W1; out.append(fix(k)); w.add(g.finish(out, mat, tint))


def vest(w, tint, mat='cloth_wool', back=None, neck=.20, buttons=6, btint=(.03, .028, .026), points=.03, ease=.010, bottom=None, double=False, lapel=False, chain=False, vw=.066):
    """waistcoat: V neck closing neck metres below the throat, armholes cut clear of the shoulder, two points in front"""
    y = w.y; low = bottom or y['waist'] - .075; p = w.shell(lambda A, V: (V[:, 1] > low - .10) & (A['lw'] < .97) & (A['ua'] < .35), lambda A, V: ease + .004 * smooth(-V[:, 1], -y['waist'] - .1, -y['waist'] + .05), 10, .004)
    H = w.H; V = p.V; thr = w.y['neck'] + .0; vb = thr - neck; hw = lambda yy: vw * np.clip((yy - vb) / (thr + .03 - vb), 0, 1.3) ** .85
    front = V[:, 2] < H[BI['neck_01']][2] + .02
    fn = np.where(front, np.abs(V[:, 0]) - hw(V[:, 1]), 1); q = g.clip(p, np.where(V[:, 1] > vb - .05, fn + (V[:, 1] < vb) * .02, .05))
    q = g.clip(q, w.neckline(q.V, -.010) + .0); sx = abs(H[BI['upperarm_r']][0]) - .034; V = q.V; ty = (V[:, 1] - H[BI['upperarm_r']][1] + .050) / .118; arm = np.hypot((np.abs(V[:, 0]) - sx - .052 + .010 * np.clip(-ty, -1, 1) * (V[:, 2] < 0)) / (.078 - .016 * np.clip(ty, 0, 1)), ty) - 1; q = g.clip(q, np.where(np.abs(V[:, 0]) > .09, arm * .08, .1)); aw = q.lap(q.A['aw'], 6); q = g.clip(q, np.where(np.abs(q.V[:, 0]) < sx - .03, .05, (.55 - aw) * .1))
    q = g.largest(q); V = q.V; edge = low - points * np.exp(-((np.abs(V[:, 0]) - .045) / .04) ** 2) * (V[:, 2] < 0) + .0; cutaway = .55 * np.clip(.045 - np.abs(V[:, 0]), 0, 1) * (V[:, 2] < 0); q = g.clip(q, V[:, 1] - edge - cutaway)
    big = max(range(1), key=lambda i: 0); q.V = q.lap(q.V, 1, .15); g.clear(q, w.tree(), .0045, 2); w.layers.append(q); w.vest = q; h = g.hems(q, .0028); w.add(g.finish([q] + h, mat, tint)); sf = g.Surface(q); x0 = .012; ps = []
    # overlap edge, buttons, welted pockets
    e = g.rows_between([(x0 - .011, vb + .004), (x0 - .011, low - points * .4)], [(x0 + .013, vb + .012), (x0 + .013, low - points * .75)], 16, 2); ps += g.panel(sf, e, .0006, .0018)
    for sg in (-1, 1): ps += g.panel(sf, g.rows_between([(sg * .055 - .035, y['waist'] + .055 + (0 if sg > 0 else -.006)), (sg * .055 - .035, y['waist'] + .037 + (0 if sg > 0 else -.006))], [(sg * .055 + .035, y['waist'] + .055 + (-.006 if sg > 0 else 0)), (sg * .055 + .035, y['waist'] + .037 + (-.006 if sg > 0 else 0))], 2, 5), .0008, .0016)
    if lapel: 
        for sg in (-1, 1): ps += collar_leaf(w, sf, sg, vb, .025, hw)
    w.add(g.finish(ps, mat, np.array(tint) * 1.08)); bs = []
    for i in range(buttons):
        yy = vb - .012 - (vb - low - .012) * i / (buttons - 1) * .93
        for xx in ((-.035, .045) if double else (x0,)): a, n, k = sf.ray([xx, yy, -1], [0, 0, 1]); bs.append(g.button(a + n * .003, n, k, .0075))
    w.add(g.finish(bs, 'horn', btint, 1.)); 
    if chain: watch_chain(w, sf, vb, low)
    return q


def watch_chain(w, sf, vb, low, tint=(.55, .38, .12)):
    a = np.array([.012, vb - (vb - low) * .45]); b = np.array([-.075, w.y['waist'] + .05]); t = np.linspace(0, 1, 30); xy = a + (b - a) * t[:, None]; xy[:, 1] -= .032 * np.sin(np.pi * t); P, N, W = zip(*[sf.ray([x, y, -1], [0, 0, 1]) for x, y in xy]); P, N, W = np.array(P), np.array(N), np.array(W); P += N * .005; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); s = np.cross(N, d)
    ph = np.arange(30) % 2; r = .0016; G = np.stack([P + (s * np.cos(k)) * (r * (.7 + .6 * ph))[:, None] + (N * np.sin(k)) * (r * (1.3 - .6 * ph))[:, None] for k in np.arange(6) * np.pi / 3], 1); p = g.sheet(G, np.repeat(W[:, None], 6, 1), True); N2 = p.normals(); c = np.repeat(P, 6, 0)
    if ((p.V - c) * N2).sum() < 0: p.F = [f[::-1] for f in p.F]
    w.add(g.finish(p, 'brass', tint, 1.))


def collar_leaf(w, sf, sg, vb, width, hw, top=None, notch=True, off=.0015):
    """one lapel lying along the edge of a V opening, rolled at the fold"""
    top = top or w.y['neck'] - .012; n = 14; ys = np.linspace(vb, top, n + 1); A = [(sg * (hw(np.array([v]))[0] + .001), v) for v in ys]; pr = np.sin(np.pi * np.clip((ys - vb) / (top - vb), 0, 1) ** .75) ** .8; B = [(x + sg * (.004 + width * k), v - .012 * k) for (x, v), k in zip(A, pr)]
    XY = np.stack([np.stack([np.array(a) * (1 - u) + np.array(b) * u for u in np.linspace(0, 1, 7)]) for a, b in zip(A[::-1], B[::-1])])
    if sg < 0: XY = XY[:, ::-1]; roll = lambda i, j: .005 * np.exp(-((1 - j) / .3) ** 2) + .001
    else: roll = lambda i, j: .005 * np.exp(-(j / .3) ** 2) + .001
    return g.panel(sf, XY, off, .002, roll=roll)


# ---------------------------------------------------------------- aprons and skirts
def bandweights(w, q, top, depth=.13):
    """a waistband moves with the clothes it is tied over; lower down the skirt bones take over"""
    sf = g.Surface(w.layers); k = smooth(-q.V[:, 1], -top, -(top - depth))
    for i in np.nonzero(k < 1)[0]: q.W[i] = q.W[i] * k[i] + sf.near(q.V[i])[2] * (1 - k[i])


def long_apron(w, tint=(.51, .50, .47), mat='cloth_cotton', top=None, hem=.24, wrap=2.02, band=True, frames=60, fold=True):
    """the café waiter's apron, from the waist to the shins, wrapped well round the hips"""
    top = top or w.y['waist'] + .018; th = 2 * wrap
    p = g.ring_cloth(w.X, top, hem, 46, -wrap, wrap, 78, lambda t, a: .014 + .016 * smooth(t, 0, .2), lambda t, a: .035 * t + .012 * t * np.cos(a), lambda t, a: smooth(t, .1, .9) * (.008 * np.sin(a * 3.1 + 1.3) + .004 * np.sin(a * 5.3 + .4)))
    tr = g.bvh(*g.join_solid(w.layers)); g.clear(p, tr, .006, 1); pin = 1 - smooth(p.A['t'], .0, .03); q = g.simulate(p, w.layers + ([w.boot] if hasattr(w, 'boot') else []), pin, frames, .012, stiff=10, bend=.8, mass=.2, damp=4, friction=4); q.V = q.lap(q.V, 1, .3); q = dr.drape(w, q, 'stand+step', lambda p: 1 - smooth(p.A['t'], .0, .03), colliders=w.layers[1:] + [w.skin] + ([w.boot] if hasattr(w, 'boot') else []), grow=.0, bend=4., mass=.22, frames=70, size=.011, keep=3, soft=18); w.apron = q
    for m in w.out:                                         # as under a coat: the legs keep clear of the cloth in front of them
        if g.TAGS[int(round(m.C[0, 4] * 255))] == 'trousers': N = m.normals() if m.N is None else m.N; m.V = m.V - N * (.017 * smooth(m.V[:, 1], hem + .10, hem + .25))[:, None]
        if g.TAGS[int(round(m.C[0, 4] * 255))] == 'skirt': N = m.normals() if m.N is None else m.N; m.V = m.V - N * (.012 * smooth(m.V[:, 1], hem - .05, hem + .03) * smooth(top + .01 - m.V[:, 1], 0, .03))[:, None]
        if g.TAGS[int(round(m.C[0, 4] * 255))] in ('shirt', 'skirt', 'bodice'):          # nothing bulges through the band. Straight towards the axis and over 4 cm: along the normals the gathers of a blouse were turned inside out
            N = m.V * [1, 0, 1]; N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; m.V = m.V - N * (.013 * smooth(m.V[:, 1], top - .13, top - .07) * smooth(top + .04 - m.V[:, 1], 0, .04) * (np.abs(m.V[:, 0]) < .26))[:, None]
    bandweights(w, q, top); q.A['tint'] = g.grime(q, hem, hem + .42, .30)
    n = q.normals(); 
    for L, _ in g.loops(q): pass
    back = [Poly(q.V - n * .0016, [f[::-1] for f in q.F], q.W, q.A)]; ps = [q] + g.hems(q, .0014, .02); w.add(g.finish(ps, mat, tint, dirt=.12)); bk = back[0].keep(back[0].V[:, 1] < w.y['knee'] + .1) if False else None
    e = q.V[:79]; W = q.W[:79]; c = e.mean(0); O = e - c; O[:, 1] = 0; O /= np.linalg.norm(O, axis=1, keepdims=True); up = np.array([0, 1., 0])
    if band: r = [e - O * .004 + up * .028, e + O * .0055 + up * .029, e + O * .0095 + up * .014, e + O * .0085 - up * .006, e + O * .0015 - up * .0075]; w.add(g.finish(orient_out(g.sheet(np.stack(r), np.stack([W] * 5)), (0, None, 0)), mat, tint))
    return q
