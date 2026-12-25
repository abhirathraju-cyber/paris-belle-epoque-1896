"""Heads, hands and hats cut out of the finest scan, thinned and unwrapped by Blender; moustache, neckerchief, buttons and boots."""
import bpy, bmesh, os, numpy as np
import scan, rig
from rig import BI, BONES, sm, unit
from wrap import *


def parts(F, n):
    """label of the connected part of every face"""
    L = np.arange(n)
    while True:
        m = L[F].min(1); K = L.copy()
        for k in range(3): np.minimum.at(K, F[:, k], m)
        K = K[K]
        if (K == L).all(): return L[F[:, 0]]
        L = K


def biggest(V, F):
    l = parts(F, len(V)); u, c = np.unique(l, return_counts=True); F = F[l == u[np.argmax(c)]]; u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3), u


def face_colours(name, F, UV, lod):
    c = os.path.join(scan.WORK, f'{name}-fc{lod}.npy'); return np.load(c)


def spread(F, v, n, k=2):
    """smooth a yes/no over the mesh: majority of the neighbours, k rounds"""
    v = v.astype(float)
    for _ in range(k):
        a = np.zeros(n); b = np.zeros(n)
        for j in range(3): np.add.at(a, F[:, j], v); np.add.at(b, F[:, j], 1)
        v = (a / np.maximum(b, 1))[F].mean(1)
    return v > .5


def thin(V, F, target, dense=None, seam=None, islands=None, margin=.002):
    """decimate, mark seams, unwrap. dense(V): 0..1 where to keep more. seam(a, b): should the edge a-b be cut. islands(V, N): label of a face; labels are cut apart"""
    me = bpy.data.meshes.new('x'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('x', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if target < len(F):
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = target / len(F)
        if dense is not None:
            g = o.vertex_groups.new(name='d'); w = 1 - dense(V)
            for i, x in enumerate(w): g.add([i], float(x), 'REPLACE')
            m.vertex_group = 'd'; m.vertex_group_factor = 1.
        bpy.ops.object.modifier_apply(modifier='d')
        if len(me.polygons) > target * 1.1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = target / len(me.polygons); bpy.ops.object.modifier_apply(modifier='d')               # crusty hair stops the first one
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.ensure_lookup_table(); bm.normal_update()
    if islands is not None:
        c = np.array([f.calc_center_median()[:] for f in bm.faces]); n = np.array([f.normal[:] for f in bm.faces]); lab = islands(c, n)
        for _ in range(4):                                       # tidy the border
            new = lab.copy()
            for f in bm.faces:
                q = [lab[g.index] for e in f.edges for g in e.link_faces if g is not f]
                if len(q) and max(set(q), key=q.count) != lab[f.index] and q.count(max(set(q), key=q.count)) > 1: new[f.index] = max(set(q), key=q.count)
            lab = new
        for e in bm.edges:
            if len(e.link_faces) == 2 and lab[e.link_faces[0].index] != lab[e.link_faces[1].index]: e.seam = True
    if seam is not None:
        for e in bm.edges:
            if seam(np.array(e.verts[0].co), np.array(e.verts[1].co)): e.seam = True
    bm.to_mesh(me); bm.free(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=margin); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=margin, rotate=False) if islands is not None else None; bpy.ops.object.mode_set(mode='OBJECT')
    n = len(me.loops); uv = np.empty(n * 2); me.uv_layers.active.data.foreach_get('uv', uv); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); uv = uv.reshape(-1, 2)
    k = np.c_[vi, np.round(uv * 1e5)]; u, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); bpy.data.objects.remove(o)
    V2, U2, F2 = co[vi[first]], uv[first], inv.ravel().reshape(-1, 3); a, b = V2[F2], U2[F2]; A3 = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1).sum(); e, f = b[:, 1] - b[:, 0], b[:, 2] - b[:, 0]; A2 = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum()
    U2 = (U2 - U2.min(0)) * np.sqrt(A3 / A2); return V2, F2, U2                # uvs in metres


def border(F):
    d = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; e = np.sort(d, 1); _, inv, c = np.unique(e, axis=0, return_inverse=True, return_counts=True); return d[c[inv.ravel()] == 1]


def plug(V, F, most):
    """close holes whose edge is shorter than most, with a fan round their middle"""
    e = border(F); nx = {}; [nx.setdefault(a, []).append(b) for a, b in e]; done = set(); add = []
    for s in list(nx):
        if s in done: continue
        loop = [s]; done.add(s); c = nx[s][0]
        while c != s and c not in done and c in nx: loop.append(c); done.add(c); c = nx[c][0]
        if c == s and len(loop) > 2 and np.linalg.norm(V[loop] - V[np.roll(loop, 1)], axis=1).sum() < most: V = np.r_[V, V[loop].mean(0)[None]]; add += [[len(V) - 1, loop[(i + 1) % len(loop)], loop[i]] for i in range(len(loop))]
    print('PLUG', len(add)); return V, np.r_[F, np.array(add, F.dtype).reshape(-1, 3)]


def comb(V, F, k, FC, where, n=10, wide=.16, dark=None):
    """scanned hair is a crust of lumps: smooth it to a soft mass, the strands are painted. k: nearest face of the scan for each vertex"""
    c = FC[k]; h = (((c[:, 0] - c[:, 2]) / (c.max(1) + 1e-4) < .30) | (c @ [.3, .6, .1] < (dark or 0))) & where(V); _, w = np.unique(np.round(V, 6), axis=0, return_inverse=True); w = w.ravel(); m = w.max() + 1; Q = np.zeros((m, 3)); Q[w] = V; H = np.zeros(m); np.maximum.at(H, w, h.astype(float)); E = w[np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]]; E = np.r_[E, E[:, ::-1]]; d = np.bincount(E[:, 0], minlength=m)[:, None] + 1e-9
    av = lambda X: np.stack([np.bincount(E[:, 0], X[E[:, 1], j], m) for j in range(X.shape[1])], 1) / d
    for _ in range(3): H = .5 * H + .5 * av(H[:, None])[:, 0]
    for _ in range(n):
        for s in (.6, -.52): Q = Q + s * H[:, None] * (av(Q) - Q)
    return Q[w]


def calm(R, k=3, lim=.007):
    """radii that stand out from their neighbourhood (rays that slipped past an edge) are taken out"""
    P = np.pad(R, ((k, k), (0, 0)), mode='edge'); P = np.concatenate([P[:, -k - 1:-1], P, P[:, 1:k + 1]], 1); st = np.stack([P[a:a + R.shape[0], b:b + R.shape[1]] for a in range(2 * k + 1) for b in range(2 * k + 1)]); n = np.isnan(st).sum(0); st = np.sort(st, 0); c = st.shape[0] - n; med = np.take_along_axis(st, np.maximum(c // 2, 0)[None], 0)[0]
    out = R.copy(); out[(np.abs(R - med) > lim) | (c < st.shape[0] * .45)] = np.nan; return out


def noise1(x, seed, n=5, f=1.):
    r = np.random.default_rng(seed); return sum(np.sin(x * f * (k + 1) * r.uniform(.7, 1.3) + r.uniform(0, 6.28)) / (k + 1) for k in range(n))


def kerchief(S, c, level, open_dir=(0, 0, -1), th=(.011, .024), n=181, m=33, seed=3, tails=.10, lift=0., knot=None):
    """a cotton square rolled and tied round the neck. level(z): height of the ring. Returns sheets of (V, F, uv)"""
    az = np.linspace(0, 2 * np.pi, n); d = np.stack([np.sin(az), 0 * az, np.cos(az)], 1); R = []
    for i in range(n):
        o = np.array([c[0], 0, c[1]]); r = .07
        for _ in range(3): p = o + d[i] * r; p[1] = level(p[2]); h = [t for t, k in S.hits(np.array([c[0], p[1], c[1]]), d[i], .13)]; r = max(h) if h else r
        R.append(r)
    R = np.array(R); R[-1] = R[0]
    for _ in range(25): E = np.r_[R[-3:-1], R, R[1:3]]; R = np.convolve(E, [.1, .2, .4, .2, .1], 'valid')
    ring = np.array([c[0], 0, c[1]]) + d * (R + .006)[:, None]; ring[:, 1] = [level(z) + lift for z in ring[:, 2]]; ps = np.linspace(0, 2 * np.pi, m); a, b = th; sheets = []
    front = np.exp(-((az - np.pi) / .55) ** 2); bb = b * (1 - .45 * front); aa = a * (1 + .15 * front); u = az[:, None]; v = ps[None]
    fold = .0032 * np.abs(np.sin(v * 2.5 + 1.6 * np.sin(u * 1.) + .5 * noise1(u, seed, 4, 2.)))**.6 + .0016 * noise1(v * 3 + u * 5, seed + 1, 3) * .5 + .0012 * noise1(u * 9 + v, seed + 2, 3)
    rad = np.cos(v) * (aa[:, None] + fold); ver = np.sin(v) * (bb[:, None] + fold); lean = -.25 * ver; P = ring[:, None] + d[:, None] * (rad + lean + aa[:, None] * .5)[..., None] + np.array([0, 1., 0]) * ver[..., None]; P[-1] = P[0]; P[:, -1] = P[:, 0]
    core = ring + d * (aa * .5)[:, None]
    def out_of(q, f, k): mid = np.repeat(core[::k], len(range(0, m, k)), 0); a_ = q[f]; nn = np.cross(a_[:, 1] - a_[:, 0], a_[:, 2] - a_[:, 0]); return f if (nn * (a_.mean(1) - mid[f[:, 0]])).sum() > 0 else f[:, ::-1]
    sheets.append((P, out_of, (u * .085, v * .022)))
    if knot is not None: sheets = []
    k0 = np.array(knot) if knot is not None else P[n // 2, 0] + np.array([0, -.004, .002])                                                                                # knot: a creased lump
    A, B = np.meshgrid(np.linspace(0, 2 * np.pi, 41), np.linspace(.05, np.pi - .05, 25), indexing='ij'); q = np.stack([np.sin(B) * np.cos(A), np.cos(B), np.sin(B) * np.sin(A)], -1); g = 1 + .16 * np.abs(np.sin(2.5 * q[..., 0] + 5 * q[..., 1] + 1)) + .10 * np.sin(9 * q[..., 0] - 4 * q[..., 1]); Q = k0 + q * g[..., None] * np.array([.0165, .0145, .0125]); Q[-1] = Q[0]; sheets.append((Q, lambda q, f, k: facing(q, f, True), (A * .015, B * .015)))
    for sg, ln, sw in ((1, tails, .20), (-1, tails * .82, -.42)):                                                             # two tails, pleated at the knot, opening downwards
        s = np.linspace(0, 1, 41)[:, None]; w = np.linspace(-1, 1, 31)[None]; hw_ = .006 + .030 * s ** .8 * (1 - .55 * sm(s, .75, 1.)); x = w * hw_ + sg * .012 * s + np.sin(sw) * ln * s; y = -ln * s * np.cos(sw) - .012 * s * np.abs(w) * sg * w; z = -.004 - .0045 * np.cos(w * 7 + sg + 1.5 * s) * (1 - .55 * s) - .003 * noise1(w * 4 + s * 3, seed + 5 + sg, 3) * s; T = k0 + np.stack(np.broadcast_arrays(x, y - .006, z), -1)
        for i in range(T.shape[0]):                                                                                         # lie on the chest
            for j in range(T.shape[1]):
                h = S.t.ray_cast((T[i, j, 0], T[i, j, 1], -.5), (0, 0, 1.), 1.)
                if h[0] is not None: T[i, j, 2] = min(T[i, j, 2] * (1 - s[i, 0]) + (h[0][2] - .007 + z[i, j] * .8) * s[i, 0], h[0][2] - .004)
        sheets.append((T, lambda q, f, k: facing(q, f), (w * hw_, s * ln)))
    return coarse(sheets)


def coarse(sheets):
    """every second line of each sheet of (points as a grid, closed or inside line, uv grid): the game's mesh; and all of them, for the normal map"""
    lo, hi = [], []
    for G, how, U in sheets:
        U = np.stack(np.broadcast_arrays(*U), -1)
        for out, k in ((hi, 1), (lo, 2)): g, u = G[::k, ::k], U[::k, ::k]; V = g.reshape(-1, 3); f = quads(*g.shape[:2]); out.append((V, how(V, f, k), u.reshape(-1, 2)))
    return join_sheets(lo), join_sheets(hi)


def facing(V, F, closed=False):
    """turn a sheet to the front (-Z), or a closed lump outwards"""
    a = V[F]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); s = (n * (a.mean(1) - V.mean(0))).sum() if closed else -n[:, 2].sum(); return F if s > 0 else F[:, ::-1]


def join_sheets(sh, gap=.01):
    V, F, U = [], [], []; o = 0; x = 0
    for v, f, u in sh: u = u - u.min(0); V.append(v); F.append(f + o); U.append(u + [x, 0]); o += len(v); x += u[:, 0].max() + gap
    return np.concatenate(V), np.concatenate(F), np.concatenate(U)


def moustache(S, c, half=.040, top=.0085, drop=.014, thick=.0085, seed=2, n=321, m=23):
    """a full moustache laid on the lip as a relief, like the scanned hair. c: point on the face at the middle of the upper lip, just under the nose"""
    u = np.linspace(-1, 1, n); r = np.random.default_rng(seed); G = np.zeros((n, m, 3)); H = np.zeros((n, m)); lock = noise1(u * 9, seed, 6, 1.) * .5
    up = top * (1 - .15 * np.abs(u)) - .016 * np.abs(u) ** 2.2; lo = -.0065 - drop * np.abs(u) ** 1.5 + .0012 * r.normal(size=n) + .0014 * np.sin(u * 60 + 2 * np.sin(u * 13)) + .003 * np.exp(-(u / .07) ** 2)
    for i in range(n):
        for j in range(m):
            t = j / (m - 1); x = c[0] + u[i] * half * (1 + .10 * t); y = c[1] + up[i] * (1 - t) + lo[i] * t; h = S.t.ray_cast((x, y, -.5), (0, 0, 1.), 1.); z = h[0][2] if h[0] is not None else c[2]; G[i, j] = x, y, z
    for _ in range(6): G[1:-1, 1:-1, 2] = .5 * G[1:-1, 1:-1, 2] + .125 * (G[:-2, 1:-1, 2] + G[2:, 1:-1, 2] + G[1:-1, :-2, 2] + G[1:-1, 2:, 2])
    t = np.linspace(0, 1, m)[None]; prof = np.sin(np.pi * np.clip(t * .80 + .02, 0, 1)) ** .7 * (1 - .75 * np.abs(u[:, None]) ** 2.5) * (1 - .35 * np.exp(-(u[:, None] / .06) ** 2)); st = np.sin(u[:, None] * 95 + 9 * t * np.sign(u[:, None]) + 3 * lock[:, None]); G[..., 2] -= thick * prof + .0006 * st * prof - .0012 * (t < .01) ; G[:, 0, 2] += .002
    G[:, -1, 2] += .0015; return coarse([(G, lambda q, f, k: facing(q, f), (u[:, None] * half, t * .028))])


def buttons(S, xy, r=.0085, h=.0032, n=16):
    """turned horn buttons sewn on where rays from the front meet the cloth"""
    out = []
    for x, y in xy:
        p = S.t.ray_cast((x, y, -.6), (0, 0, 1.), 1.); c = np.array(p[0]); nn = np.array(p[1]); nn = nn if nn[2] < 0 else -nn; e = unit(np.cross(nn, [0, 1., 0])); f = np.cross(nn, e); a = np.linspace(0, 2 * np.pi, n); pr = [(r * .8, -.001), (r, h * .4), (r * .97, h * .85), (r * .80, h), (r * .72, h * .72), (.0001, h * .66)]
        G = np.stack([c + (e * np.cos(a)[:, None] + f * np.sin(a)[:, None]) * q + nn * z for q, z in pr], 1); out.append((G.reshape(-1, 3), facing(G.reshape(-1, 3), quads(n, len(pr))), np.stack([np.stack([np.cos(a) * (q + .004 * (k == 0)), np.sin(a) * (q + .004 * (k == 0))], 1) for k, (q, z) in enumerate(pr)], 1).reshape(-1, 2)))
    return out


def boots(pose, who='near-workman', grow=1.):
    """our own boots, already on the rig, taken into the scan's pose"""
    g, b = rig.glb(os.path.join(scan.ROOT, 'artifacts/people/raw', who + '.glb')); out = []
    for p in g['meshes'][0]['primitives']:
        if g['materials'][p['material']]['name'].split('@')[0] != 'leather': continue
        a = p['attributes']; V = rig.acc(g, b, a['POSITION']).astype(float); F = rig.acc(g, b, p['indices']).reshape(-1, 3).astype(int); U = rig.acc(g, b, a['TEXCOORD_0']).astype(float); W4 = rig.acc(g, b, a['WEIGHTS_0']).astype(float); I = rig.acc(g, b, a['JOINTS_0']).astype(int); C = rig.acc(g, b, a['COLOR_0']).astype(float)
        i = (V[F][:, :, 1] < .15).all(1); u, F = np.unique(F[i], return_inverse=True); F = F.reshape(-1, 3); V, U, W4, I, C = V[u], U[u], W4[u], I[u], C[u]
        W = np.zeros((len(V), len(BONES))); np.add.at(W, (np.arange(len(V))[:, None], I), W4); W /= W.sum(1, keepdims=True)
        for s, q in ((1, '_r'), (-1, '_l')): i = V[:, 0] * s > 0; c = rig.CANON[BI['foot' + q]] * [1, 0, 1]; sh = 1 - .22 * sm(V[i][:, 1], .06, .11); V[i] = c + (V[i] - c) * np.stack([grow * sh, sh * 0 + 1, grow * sh], 1)
        out.append((rig.skinned(pose.A, V, W), F, U, W, C, V))
    return out
