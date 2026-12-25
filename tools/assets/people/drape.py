"""Second, fine pass of the tailoring: every garment is subdivided to about 8 mm and simulated again while the body under it moves from the
rest pose into the pose it will most often be seen in. The folds that result are carried back to the rest pose. Large ones stay in the
shape, small ones become the garment's own normal and hollow map, in one atlas for each person (atlas())."""
import os, hashlib, time
import numpy as np
import mh
from mh import BI, BONES, Mesh
import garments as g
from garments import Poly, smooth

CHARTS = []                 # one per simulated garment part: dict(uv metres, F, D detail normal, K hollow)
STEPS = 6


# ------------------------------------------------------------------ poses
def pose(kind='stand'):
    """[(G, P)] from rest to the draping pose"""
    import clips as c, motion as mo
    nrm = mo.nrm; A = c.Anim(1); H = c.H
    if kind != 'rest':
        k = kind.split('+'); mo.bend(A, (2, 0, 0))
        if 'step' in k:                                         # one knee forward, as in a slow step
            for s, z, y in (('_r', -.13, .02), ('_l', .10, .03)): t = H[BI['foot' + s]] + np.array([0, y, z]); c.leg_ik(A, s, t[None], c.rotm(c.X, .0 if s == '_r' else -.08)[None], np.array([0, .1, -1.]))
        J = A.fk()[0]; ch = J[BI['spine_01']]
        if 'folded' in k:
            for s, sg in (('_r', 1), ('_l', -1)): c.arm_ik(A, s, (ch + [sg * .06, .05, -.24])[None], nrm([-sg * .85, -.28, -.35]), nrm([0, .2, 1.]), (.9, -.7, .5))
        else:
            for s, sg, z, y in (('_r', 1, -.17, -.44), ('_l', -1, -.10, -.49)): c.arm_ik(A, s, (J[BI['upperarm' + s]] + [sg * .115, y, z])[None], nrm([-sg * .12, -.86, -.45]), nrm([-sg, 0, .1]), (.55, -.3, 1.))
        if 'ride' in k:                                         # on the saddle, hands on the bars: as ride_bicycle in motion.py, the cranks level
            A = c.Anim(1); A.P[:] = [0, 1.022, .362]; A.G[0] = c.rotm(c.X, np.radians(-6)) @ A.G[0]; mo.bend(A, (5, 0, 0), (0, 0, 0), (0, 0, 0)); mo.upright(A, 20., 22., 3.)
            for s, sg, z in (('_r', 1, -.065), ('_l', -1, .265)): c.leg_ik(A, s, np.array([[sg * .135, .29 + H[BI['foot' + s]][1] - .02, z - (H[BI['ball' + s]] - H[BI['foot' + s]])[2]]]), c.rotm(c.X, np.radians(-8.))[None], np.array([sg * .06, .5, -1.])); c.arm_ik(A, s, np.array([[sg * .236, 1.155, -.045]]), nrm([sg * .15, -.25, -.95]), nrm([0, -1, .25]), (.30, -1., .20), .1)
    G0 = np.tile(np.eye(3), (len(BONES), 1, 1)); out = []
    for i in range(STEPS + 1):
        t = i / STEPS; B = c.Anim(1); B.P = B.P * (1 - t) + A.P * t; B.G[0] = c.blend(G0, A.G[0], np.full(len(BONES), t)); out.append((B.G[0], B.fk()[0]))
    return out


def lbs(W, G, J):
    """per vertex matrix and offset"""
    H = mh.standard()['H']; M = np.einsum('vb,bij->vij', W, G); t = W @ (J - np.einsum('bij,bj->bi', G, H)); return M, t


def put(V, W, G, J): M, t = lbs(W, G, J); return np.einsum('vij,vj->vi', M, V) + t
def back(V, W, G, J): M, t = lbs(W, G, J); return np.linalg.solve(M, (V - t)[..., None])[..., 0]


def bent(p, kind='ride', share=.7):
    """sleeves of somebody who hardly ever stretches his arms: where a joint bends the skin's blending turns the normals up to 70 degrees away from the cloth, black in low sun. At the elbows the normals kept are, by so much, those that come out right in the bent pose; and no hollow there is quite shut"""
    G, J = pose(kind)[-1]; W = p.W / np.maximum(p.W.sum(1, keepdims=True), 1e-6); M = lbs(W, G, J)[0]; T = Mesh(put(p.V, W, G, J), p.tris()).normals(False); T = np.linalg.solve(M, T[..., None])[..., 0]; T = p.lap(T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9), 8, .5); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    k = ((p.A['aw'] > .4) * g.smooth(p.A['ua'], .50, .72) * (1 - g.smooth(p.A['ua'], 1.30, 1.55)))[:, None]; k = p.lap(k, 4, .5); n = p.N * (1 - share * k) + T * share * k; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); h = p.HN + n - p.N; p.HN = h / np.maximum(np.linalg.norm(h, axis=1, keepdims=True), 1e-9); p.N = n; p.K = np.maximum(p.K, .50 * k[:, 0])


# ------------------------------------------------------------------ cloth
def subdivide(p, size=.009, most=2):
    for _ in range(most):
        e = p.edges(); 
        if np.median(np.linalg.norm(p.V[e[:, 0]] - p.V[e[:, 1]], axis=1)) < size * 1.35: break
        T = p.tris(); n = len(p.V); key = {(a, b): n + i for i, (a, b) in enumerate(p_edges(T))}; E = np.array(list(key)); mid = lambda X: np.concatenate([X, (X[E[:, 0]] + X[E[:, 1]]) / 2]); m = lambda a, b: key[(a, b) if a < b else (b, a)]; F = []
        for a, b, c in T.tolist(): x, y, z = m(a, b), m(b, c), m(c, a); F += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
        q = Poly(mid(p.V), F, mid(p.W), {k: mid(v) if v.dtype.kind == 'f' else np.concatenate([v, v[E[:, 0]]]) for k, v in p.A.items()}); q.V = q.lap(q.V, 1, .25); p = q
    return p


def p_edges(T): e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e.sort(1); return [tuple(x) for x in np.unique(e, axis=0).tolist()]


def sim(p, W, colliders, pin, poses, frames, grow, growmap, stiff, bend, mass, gap, damp, air, friction, press, selfc, quality):
    h = hashlib.sha1(repr(('d3', frames, grow, stiff, bend, mass, gap, damp, air, friction, press, selfc, quality, len(p.F))).encode())
    for a in [p.V, pin, growmap] + [q.V for q in colliders] + [x[:-len(mh.LOOKING)] for y in poses for x in y]: h.update(np.round(np.asarray(a, float), 4).tobytes())
    cache = mh.ROOT + '/artifacts/people/cache'; os.makedirs(cache, exist_ok=True); cf = f'{cache}/d{h.hexdigest()}.npy'
    if os.path.exists(cf): return np.load(cf)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; B = lambda V: np.c_[V[:, 0], -V[:, 2], V[:, 1]]; move = 26
    def obj(name, V, W, F):
        me = bpy.data.meshes.new(name); me.from_pydata(B(V).tolist(), [], [tuple(int(i) for i in f) for f in F]); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        if len(poses) > 1:
            o.shape_key_add(name='rest')
            for i, (G, J) in enumerate(poses[1:], 1): k = o.shape_key_add(name=str(i)); k.data.foreach_set('co', B(put(V, W, G, J)).astype(np.float32).ravel())
            me.shape_keys.use_relative = True; n = len(poses) - 1
            for i in range(1, n + 1):
                kb = me.shape_keys.key_blocks[i]
                for j in range(n + 1): kb.value = float(i == j); kb.keyframe_insert('value', frame=1 + j * move / n)
            for fc in curves(me.shape_keys.animation_data.action):
                for q in fc.keyframe_points: q.interpolation = 'LINEAR'
        return o
    for i, q in enumerate(colliders): c = obj(f'body{i}', q.V, q.W, q.F); c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = gap; c.collision.thickness_inner = .03; c.collision.cloth_friction = friction
    o = obj('cloth', p.V, W, p.F); gr = o.vertex_groups.new(name='pin'); lv = np.round(np.clip(pin, 0, 1) * 20).astype(int)
    for k in range(1, 21): 
        ix = np.nonzero(lv == k)[0].tolist()
        if ix: gr.add(ix, k / 20, 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = quality; s.mass = mass; s.air_damping = air; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .4; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = damp; s.bending_damping = .5; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.
    if grow:
        gr = o.vertex_groups.new(name='grow'); lv = np.round(np.clip(growmap, 0, 1) * 10).astype(int); [gr.add(np.nonzero(lv == k)[0].tolist(), k / 10, 'REPLACE') for k in range(1, 11) if (lv == k).any()]; s.vertex_group_shrink = 'grow'; s.shrink_min = 0; s.shrink_max = -grow
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    k = m.collision_settings; k.use_collision = True; k.distance_min = gap; k.collision_quality = 3; k.use_self_collision = selfc; k.self_distance_min = .003; t0 = time.time(); sc.frame_start = 1; sc.frame_end = frames; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); V = np.empty(len(p.V) * 3); e.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]
    if not np.isfinite(V).all(): raise RuntimeError('cloth blew up')
    print('   drape %d faces, %d frames: %.0f s' % (len(p.F), frames, time.time() - t0)); np.save(cf, V); return V


def curves(act):
    if hasattr(act, 'fcurves') and len(act.fcurves): return list(act.fcurves)
    return [f for l in act.layers for s in l.strips for b in s.channelbags for f in b.fcurves]


def drape(w, p, kind, pin, colliders=None, size=.009, frames=60, grow=.03, growmap=None, stiff=16., bend=.35, mass=.3, gap=.003, damp=4., air=1., friction=6., press=0., selfc=False, quality=5, keep=3, soft=14, tris=2, after=None):
    """p: a finished cut (before hems). pin(poly) -> 0..1. Returns the fine garment with p.N smooth normals, p.HN true normals, p.K hollows"""
    fine = getattr(w, 'near', None) if 'ang' not in p.A else None; size = fine['size'] if fine else size; keep = fine['keep'] if fine else keep          # near.py asks for finer cloth and lays its own folds
    p.A = dict(p.A); V0 = p.V
    if 'su' not in p.A: S = p.lap(p.V, 6, .5); p.A.update(x0=S[:, 0], y0=S[:, 1], z0=S[:, 2])
    p = subdivide(p, size, tris); reg = p.A.get('reg'); poses = pose(kind) if kind != 'rest' else [pose('rest')[-1]]; W = p.W / np.maximum(p.W.sum(1, keepdims=True), 1e-6); cs = colliders if colliders is not None else w.layers[1:] + [w.skin]; cs = [q.keep(q.A['ua'] < 1.7) if q is w.skin else q for q in cs]          # hands would push a coat through the trousers
    g.clear(p, w.solid(cs), gap * 1.2, 1); V = sim(p, W, cs, np.asarray(pin(p), float), poses, frames, grow, np.ones(len(p.V)) if growmap is None else growmap(p), stiff, bend, mass, gap, damp, air, friction, press, selfc, quality)
    H = back(V, W, *poses[-1]) if len(poses) > 1 else V
    q = p.copy(); q.V = H; q.V = q.lap(H, 1, .25)
    if 'ride' in kind and 'ua' in q.A:
        q.V = q.lap(q.V, 3, .5); L_ = [l for l, c in g.loops(q) if c and q.A['ua'][l].mean() > 1.7 and len(l) > 12]; k_ = smooth(q.A['ua'], 1.40, 1.70)
        for l in L_:
            for _ in range(40): q.V[l] = (np.roll(q.V[l], 1, 0) + 2 * q.V[l] + np.roll(q.V[l], -1, 0)) / 4
            k_[l] = 0
        q.V = q.lap(q.V, 26, .5, k_)          # carried back from the saddle the sleeves were crushed at the wrist
    elif 'ride' in kind: q.V = q.lap(q.V, 24, .5)          # breeches: broad folds only, small ones read as lumps from behind
    if fine: fine['crease'](w, q)
    if after: after(q)
    return split(q, keep, soft)


def split(q, keep=3, soft=14):
    """fold sizes: the shape keeps the large ones, the map gets the rest"""
    H = q.V; HN = Mesh(H, q.tris()).normals(False); S = q.lap(H, soft, .5); N = Mesh(S, q.tris()).normals(False); r = q.copy(); r.V = q.lap(H, keep, .5); r.N = N
    k = g.smooth((N * HN).sum(1), .10, .60)[:, None]; HN = q.lap(HN * k + N * (1 - k), 1, .4); r.HN = HN / np.maximum(np.linalg.norm(HN, axis=1, keepdims=True), 1e-9)   # where cloth is crushed on itself the map stays calm
    calm = k[:, 0]; k = np.zeros(len(H))
    for n, a in ((4, .0012), (soft * 2, .006)): k += np.clip(((q.lap(H, n, .5) - H) * N).sum(1) / a, -1, 1.6)
    r.K = np.clip(.62 - .26 * k * calm, .08, 1); return r


# ------------------------------------------------------------------ atlas
SEAMS = dict(gored=[-2.62, -1.75, -1.02, -.36, .36, 1.02, 1.75, 2.62], skirt=[-2.75, -1.95, -1.15, -.42, .42, 1.15, 1.95, 2.75], coat=[-2.35, -1.55, 1.55, 2.35, 3.1], bodice=[-2.5, -1.7, -.62, .62, 1.7, 2.5], leg=[-1.6, 1.6], sleeve=[-2.6])      # where a tailor joins the pieces, radians round the body, 0 in front


def chart(p, m, src, uvm, region=0):
    """called by finish(): remembers the detail of one part and writes its place into the mesh"""
    F = m.F; T = np.zeros((len(m.V), 3)); a, b, c = m.V[F[:, 0]], m.V[F[:, 1]], m.V[F[:, 2]]; u = uvm[F]; e1, e2 = b - a, c - a; d1, d2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); t = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]; bt = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det[:, None]; ar = np.linalg.norm(np.cross(e1, e2), axis=1, keepdims=True); BT = np.zeros_like(T)
    for k in range(3): np.add.at(T, F[:, k], t / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9) * ar); np.add.at(BT, F[:, k], bt / np.maximum(np.linalg.norm(bt, axis=1, keepdims=True), 1e-9) * ar)
    N = p.N[src]; ort = lambda X: (lambda Y: Y / np.maximum(np.linalg.norm(Y, axis=1, keepdims=True), 1e-9))(X - N * (X * N).sum(1, keepdims=True)); T, BT = ort(T), ort(BT); HN = p.HN[src]; gain = getattr(p, 'GAIN', 1.)
    D = np.stack([(HN * T).sum(1), (HN * BT).sum(1), np.maximum((HN * N).sum(1), .15)], 1) * [gain, gain, 1]; lo = uvm.min(0); CHARTS.append(dict(uv=uvm - lo, F=F, D=D, K=np.clip(.62 + (p.K[src] - .62) * gain, .05, 1), style=getattr(p, 'STYLE', None) if region == 0 else None, R=float(np.mean(p.A['uk'])) if 'su' in p.A else .16, u0=uvm[:, 0].min(), kind=getattr(p, 'KIND', None), size=np.ptp(uvm, axis=0), lines=lines(p, uvm, region), hem=uvm[:, 1].max() - lo[1])); return uvm - lo, len(CHARTS) - 1


def lines(p, uvm, region):
    """places of the seams across a chart, in its own metres"""
    kind = getattr(p, 'KIND', None); R = float(np.mean(p.A['uk'])) if 'su' in p.A else {0: .16, 1: .062, 2: .062, 3: .085, 4: .085}[region]; k = 'leg' if region in (3, 4) else 'sleeve' if region in (1, 2) else kind
    return [t * R - uvm[:, 0].min() for t in SEAMS.get(k, [])]


def atlas(ms, path, N=1024, pad=4):
    """pack the charts in shelves, rasterise them, write them (make.sh turns the array into webp) and turn columns 6..8 of C (u, v in metres, chart) into atlas uv"""
    used = sorted({int(round(c)) for m in ms if m.C.shape[1] > 8 for c in np.unique(m.C[:, 8]) if c >= 0}, key=lambda i: -CHARTS[i]['size'][1]); im = np.zeros((N, N, 4)); im[..., 2] = 1; im[..., 3] = 0; K = np.full((N, N), .62)
    def place(s):
        x = y = 12; row = 0; pos = {}
        for i in used:
            a, b = np.ceil(CHARTS[i]['size'] * s).astype(int) + 2 * pad
            if x + a > N: x, y, row = 0, y + row, 0
            if a > N or y + b > N: return None
            pos[i] = (x + pad, y + pad); x += a; row = max(row, b)
        return pos
    s = 4000.
    while s > 50 and place(s) is None: s *= .985
    if not used: return 0
    pos = place(s); cover = np.zeros((N, N), bool)
    for i in used:
        c = CHARTS[i]; P = c['uv'] * s + pos[i]; X = np.c_[c['D'], c['K']]
        for f in c['F']:
            q = P[f]; x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int); gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); a, b, d = q; de = (b[1] - d[1]) * (a[0] - d[0]) + (d[0] - b[0]) * (a[1] - d[1])
            if abs(de) < 1e-9: continue
            gx, gy = gx.ravel(), gy.ravel(); w0 = ((b[1] - d[1]) * (gx + .5 - d[0]) + (d[0] - b[0]) * (gy + .5 - d[1])) / de; w1 = ((d[1] - a[1]) * (gx + .5 - d[0]) + (a[0] - d[0]) * (gy + .5 - d[1])) / de; w2 = 1 - w0 - w1; ok = (w0 >= -.02) & (w1 >= -.02) & (w2 >= -.02) & (gx >= 0) & (gy >= 0) & (gx < N) & (gy < N)
            if ok.any(): v = np.c_[w0, w1, w2][ok] @ X[f]; im[gy[ok], gx[ok], :3] = v[:, :3]; K[gy[ok], gx[ok]] = v[:, 3]; cover[gy[ok], gx[ok]] = True
    for i in used:                                              # seams, a groove between two pressed edges, and the stitching of the hem
        c = CHARTS[i]; ox, oy = pos[i]; w, h = c['size'] * s; y0, y1, x0, x1 = oy, min(N, int(oy + h) + 1), ox, min(N, int(ox + w) + 1); gx = np.arange(x0, x1) + .5 - ox
        for u in c['lines']:
            d = gx - u * s
            if d.min() > -2 or d.max() < 2: continue
            im[y0:y1, x0:x1, 0] += (.34 * np.sign(d) * np.exp(-((np.abs(d) - 1.1) / .8) ** 2))[None]; K[y0:y1, x0:x1] -= (.30 * np.exp(-(d / .85) ** 2) - .07 * np.exp(-((np.abs(d) - 2.6) / 1.) ** 2))[None]
        if c.get('style') == 'norfolk':                         # a cyclist's jacket: a stitched box pleat down each side of the back, a slit below the belt
            mm = s / 1000; r = np.random.default_rng(7); yy = np.arange(y0, y1) + .5 - oy; wob = np.interp(yy, np.linspace(0, yy[-1], 14), r.uniform(-1, 1, 14))[:, None]
            for sg in (-1, 1):
                d = ((gx - (sg * 2.70 * c['R'] - c['u0']) * s) / mm)[None] + 1.2 * wob
                if d.min() > -2 or d.max() < 2: continue
                e = np.abs(d) - 19; im[y0:y1, x0:x1, 0] += np.sign(d) * (.95 * np.exp(-((e - .4) / 1.9) ** 2) - .20 * np.exp(-((e + 5.5) / 1.) ** 2) + .20 * np.exp(-((e + 7.5) / 1.) ** 2)); K[y0:y1, x0:x1] -= .55 * np.exp(-((e - 2.6) / 2.2) ** 2) - .12 * np.exp(-((e + 1.8) / 1.3) ** 2) + .16 * np.exp(-((e + 6.5) / .9) ** 2)
        if c['kind'] == 'gored':                                # lapped seams of a tailored skirt: wider, stitched beside the edge, a little puckered; rows of stitching above the hem
            r = np.random.default_rng(5); mm = s / 1000; yy = np.arange(y0, y1) + .5 - oy; pk = np.interp(yy, np.arange(0, yy[-1] + 9 * mm, 9 * mm), r.uniform(-1, 1, len(np.arange(0, yy[-1] + 9 * mm, 9 * mm))))
            for u in c['lines']:
                d = (gx - u * s) / mm
                if d.min() > -2 or d.max() < 2: continue
                im[y0:y1, x0:x1, 0] += .42 * np.exp(-(d / 3.) ** 2)[None]; im[y0:y1, x0:x1, 1] += .22 * pk[:, None] * np.exp(-(d / 11.) ** 2)[None]; K[y0:y1, x0:x1] -= (.26 * np.exp(-((d + 1.5) / 2.2) ** 2) + .10 * np.exp(-((d - 6.5) / 1.) ** 2))[None]
            for k in (.045, .052, .100):
                d = (yy - (c['hem'] - k) * s) / mm; im[y0:y1, x0:x1, 1] += (.20 * np.sign(d) * np.exp(-((np.abs(d) - 1.6) / 1.4) ** 2))[:, None]; K[y0:y1, x0:x1] -= (.14 * np.exp(-(d / 1.3) ** 2))[:, None]
        gy = np.arange(y0, y1) + .5 - oy; d = gy - (c['hem'] - .024) * s; im[y0:y1, x0:x1, 1] += (.30 * np.sign(d) * np.exp(-((np.abs(d) - 1.) / .8) ** 2))[:, None]; K[y0:y1, x0:x1] -= (.22 * np.exp(-(d / .8) ** 2))[:, None]
    full = cover.copy(); X = np.dstack([im[..., :3], K])
    for _ in range(pad + 2):                                    # spread the edges so that no seam shows
        near = [(np.roll(full, d, ax), np.roll(X, d, ax)) for ax in (0, 1) for d in (1, -1)]; c = sum(m.astype(float) for m, _ in near); v = sum(m[..., None] * x for m, x in near); new = ~full & (c > 0); X[new] = (v / np.maximum(c, 1)[..., None])[new]; full |= new
    im, K = X[..., :3], X[..., 3]
    n = im[..., :3]; n = n / np.linalg.norm(n, axis=2, keepdims=True); o = np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, K]); o[:10, :10] = [.5, .5, .62]
    np.save(path, (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8))
    for m in ms:
        if m.C.shape[1] < 9: m.C = np.c_[m.C, np.zeros((len(m.V), 9 - m.C.shape[1]))]; m.C[:, 8] = -1
        c = np.round(m.C[:, 8]).astype(int); uv = np.full((len(c), 2), 5. / N)
        for i in used: k = c == i; uv[k] = (m.C[k, 6:8] * s + pos[i]) / N
        m.C[:, 6:8] = uv
    print('   atlas %d charts, %.1f mm a texel, %.0f%% full' % (len(used), 1000 / s, cover.mean() * 100)); return s
