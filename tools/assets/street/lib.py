"""Shared modelling helpers for the street props (Blender 4.4, headless).
Blender axes: +X right, +Y front, +Z up; the exporter turns that into three.js front -Z, up +Y.
Every part is a mesh object with: material = runtime material name, colour attribute 'Color' (linear tint, A=1),
UV 'UV0' in metres (the runtime divides by the texture set's size). finish() joins, bakes occlusion and grime to alpha."""
import bpy, bmesh, math, json, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
pi, tau = math.pi, math.tau
Q = 1.0            # quality: 1 near, .5 middle, .25 far. Makers read it through seg() and bev()
def setq(q):
    global Q; Q = q
def seg(n, lo=5): return max(lo, int(round(n * Q)))
SETS = {}          # UV0 is exported in metres: the runtime divides by the set's size (materials.ts)
NOTILE = {'posters', 'signs', 'leaves', 'menu', 'paper'}     # UV0 left as given (atlas)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)
def lin(h):
    """'#rrggbb' to linear RGB"""
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def _col(c): return lin(c) if isinstance(c, str) else tuple(c)

def mesh(verts, faces, mat, tint=(1, 1, 1), uvs=None, smooth=True, name='p'):
    """uvs: per face, per corner (u, v) in metres; None = box projection at finish"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(material(mat)); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    paint(o, tint)
    if uvs is not None:
        l = me.uv_layers.new(name='UV0'); l.data.foreach_set('uv', np.array([c for f in uvs for c in f], 'f').ravel())
    return o
def paint(o, tint):
    me = o.data; a = me.color_attributes.get('Color') or me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.tile(np.array([*_col(tint), 1], 'f'), len(me.vertices))); return o
def paintfn(o, fn):
    """fn(co, rgb) -> rgb, object space"""
    a = o.data.color_attributes['Color']
    for i, v in enumerate(o.data.vertices):
        c = a.data[i].color; r = fn(v.co, (c[0], c[1], c[2])); a.data[i].color = (*r, c[3])
    return o
def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me; return o
def bev(o, w=.004, segs=2, angle=30, minq=.4):
    """rounded edges with weighted normals; skipped at low quality"""
    if Q >= minq and w > 0:
        m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = segs if Q > .7 else 1; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.use_clamp_overlap = True
        n = o.modifiers.new('n', 'WEIGHTED_NORMAL'); n.keep_sharp = True; n.weight = 60; apply_mods(o)
    else: o.data.set_sharp_from_angle(angle=math.radians(35))
    return o
def sharp(o, deg=35): o.data.set_sharp_from_angle(angle=math.radians(deg)); return o
def box(sx, sy, sz, at=(0, 0, 0), mat='iron', tint=(1, 1, 1), b=.004, segs=2, rot=None, taper=(1, 1)):
    """centred in x,y; bottom at at.z. taper scales the top"""
    x, y = sx / 2, sy / 2; X, Y = x * taper[0], y * taper[1]
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-X, -Y, sz), (X, -Y, sz), (X, Y, sz), (-X, Y, sz)]
    o = mesh(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, tint); dice(o, (sx, sy, sz) if taper == (1, 1) else (0, 0, 0)); bev(o, b, segs)
    return move(o, at, rot)
def dice(o, dims, lo=(None,)):
    """extra cuts near the ends of long boxes, so that vertex occlusion fades inside large faces"""
    if Q < .7 or max(dims) < .4: return
    bm = bmesh.new(); bm.from_mesh(o.data)
    for a, d in enumerate(dims):
        if d < .4: continue
        z0 = 0 if a == 2 else -d / 2; k = max(1, round((d - .2) / .5)); ps = [z0 + .035, z0 + .12] + [z0 + .12 + (d - .24) * i / k for i in range(1, k)] + [z0 + d - .12, z0 + d - .035]
        for p in ps: c = [0, 0, 0]; c[a] = p; n = [0, 0, 0]; n[a] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c, plane_no=n)
    bm.to_mesh(o.data); bm.free(); a = o.data.color_attributes['Color']
def move(o, at=(0, 0, 0), rot=None, scale=None):
    m = Matrix.Translation(Vector(at))
    if rot is not None: m = m @ (rot.to_4x4() if isinstance(rot, (Matrix, Quaternion)) and not isinstance(rot, Quaternion) else rot.to_matrix().to_4x4() if isinstance(rot, Quaternion) else _euler(rot))
    if scale is not None: m = m @ Matrix.Diagonal((*((scale,) * 3 if isinstance(scale, (int, float)) else scale), 1))
    o.data.transform(m)
    if m.determinant() < 0: o.data.flip_normals()
    o.data.update(); return o
def _euler(r): return Matrix.Rotation(r[2], 4, 'Z') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[0], 4, 'X')
def dup(o, at=(0, 0, 0), rot=None, scale=None):
    n = o.copy(); n.data = o.data.copy(); bpy.context.scene.collection.objects.link(n); return move(n, at, rot, scale)
def radial(parts, n, start=0, keep=True):
    """parts (list) plus n-1 copies about Z"""
    parts = parts if isinstance(parts, list) else [parts]; out = list(parts)
    for i in range(1, n): out += [dup(p, rot=(0, 0, tau * i / n)) for p in parts]
    if start: [move(p, rot=(0, 0, start)) for p in out]
    return out
def mirror(parts, axis='x'):
    s = {'x': (-1, 1, 1), 'y': (1, -1, 1)}[axis]; parts = parts if isinstance(parts, list) else [parts]
    return parts + [dup(p, scale=s) for p in parts]

def smooth_profile(p, n=4):
    """Catmull-Rom through (r, z) points; a point given as (r, z, 1) stays a sharp corner"""
    P = [(q[0], q[1]) for q in p]; S = [len(q) > 2 and q[2] for q in p]; out = [(*P[0], True)]
    n = max(1, int(round(n * min(1, Q * 1.3))))
    for i in range(len(P) - 1):
        a, b = np.array(P[i]), np.array(P[i+1]); m0 = (b - np.array(P[i-1])) / 2 if i > 0 and not S[i] else (b - a); m1 = (np.array(P[i+2]) - a) / 2 if i + 2 < len(P) and not S[i+1] else (b - a)
        if S[i] and S[i+1]: out.append((*b, True)); continue
        for k in range(1, n + 1):
            t = k / n; q = (2*t**3 - 3*t*t + 1) * a + (t**3 - 2*t*t + t) * m0 + (3*t*t - 2*t**3) * b + (t**3 - t*t) * m1; out.append((max(0, q[0]), q[1], k == n and bool(S[i+1])))
    return out
def lathe(profile, segs=32, mat='iron', tint=(1, 1, 1), at=(0, 0, 0), rot=None, smooth=None, rfn=None, deg=40, arc=tau, close=False, lo=6):
    """revolve (r, z) about Z. smooth=n subdivides with curves. rfn(angle, r, z) -> r for flutes. close joins last ring to first"""
    pr = [(q[0], q[1]) for q in (smooth_profile(profile, smooth) if smooth else profile)]
    if close: pr = pr + [pr[0]]
    N = seg(segs, lo); full = abs(arc - tau) < 1e-6; cols = N if full else N + 1; V, F, U = [], [], []; idx = []
    rm = max(p[0] for p in pr); s = [0]
    for a, b in zip(pr, pr[1:]): s.append(s[-1] + math.dist(a, b))
    for i, (r, z) in enumerate(pr):
        if close and i == len(pr) - 1: idx.append(idx[0]); continue
        if r < 1e-5: idx.append([len(V)] * (cols)); V.append((0, 0, z)); continue
        row = []
        for k in range(cols):
            a = arc * k / N; R = rfn(a, r, z) if rfn else r; row.append(len(V)); V.append((R * math.cos(a), R * math.sin(a), z))
        idx.append(row)
    per = max(1, round(tau * rm * 2)) / 2 if full else arc * rm
    for i in range(len(pr) - 1):
        A, B = idx[i], idx[i+1]
        for k in range(N):
            k2 = (k + 1) % cols; f = [A[k], A[k2], B[k2], B[k]]; u0, u1 = per * k / N, per * (k + 1) / N; uv = [(u0, s[i]), (u1, s[i]), (u1, s[i+1]), (u0, s[i+1])]
            g, h = [], []
            for x, y in zip(f, uv):
                if x not in g: g.append(x); h.append(y)
            if len(g) > 2: F.append(g); U.append(h)
    o = mesh(V, F, mat, tint, U); 
    # outward: profile going up on the right gives outward normals with this winding
    sharp(o, deg); return move(o, at, rot)
def frames(pts, closed=False):
    P = [Vector(p) for p in pts]; n = len(P); T = []
    for i in range(n):
        a = P[i-1] if (i > 0 or closed) else P[i]; b = P[(i+1) % n] if (i < n-1 or closed) else P[i]; T.append((b - a).normalized())
    u = T[0].orthogonal().normalized(); U = [u]
    for i in range(1, n):
        ax = T[i-1].cross(T[i]); u = U[-1]
        if ax.length > 1e-8: u = Quaternion(ax.normalized(), T[i-1].angle(T[i])) @ u
        U.append((u - T[i] * u.dot(T[i])).normalized())
    if closed:   # spread the twist
        ax = T[-1].cross(T[0]); u = U[-1]
        if ax.length > 1e-8: u = Quaternion(ax.normalized(), T[-1].angle(T[0])) @ u
        a = math.atan2(U[0].cross(u).dot(T[0]), U[0].dot(u))
        U = [Quaternion(T[i], -a * i / n) @ U[i] for i in range(n)]
    return P, T, U
def spline(pts, n=6, closed=False):
    """Catmull-Rom through 3D points"""
    P = [Vector(p) for p in pts]; m = len(P); out = []; n = max(2, int(round(n * min(1, Q * 1.2))))
    for i in range(m if closed else m - 1):
        a, b = P[i], P[(i+1) % m]; p0 = P[i-1] if (i or closed) else a * 2 - b; p3 = P[(i+2) % m] if (i + 2 < m or closed) else b * 2 - a
        for k in range(n):
            t = k / n; out.append(.5 * ((2*a) + (b - p0) * t + (2*p0 - 5*a + 4*b - p3) * t*t + (3*a - p0 - 3*b + p3) * t**3))
    if not closed: out.append(P[-1])
    return out
def tube(pts, r, segs=8, mat='iron', tint=(1, 1, 1), closed=False, caps=True, squash=None, up=None, lo=4):
    """r: number, list per point, or fn(t). squash=(a, b) section scale. up fixes the section's first axis"""
    P, T, U = frames(pts, closed); n = len(P); N = seg(segs, lo); V, F, UV = [], [], []; s = [0]
    for i in range(1, n + 1): s.append(s[-1] + (P[i % n] - P[i-1]).length)
    R = [(r(i / (n-1)) if callable(r) else r[i] if isinstance(r, (list, tuple)) else r) for i in range(n)]; a, b = squash or (1, 1); per = tau * max(R) * (a + b) / 2
    for i in range(n):
        u = U[i]
        if up is not None: q = Vector(up); u = (q - T[i] * q.dot(T[i])).normalized()
        w = T[i].cross(u)
        for k in range(N): t = tau * k / N; V.append(P[i] + (u * math.cos(t) * a + w * math.sin(t) * b) * R[i])
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(N): l = (k + 1) % N; F.append((i*N+k, i*N+l, j*N+l, j*N+k)); UV.append(((per*k/N, s[i]), (per*(k+1)/N, s[i]), (per*(k+1)/N, s[i+1]), (per*k/N, s[i+1])))
    if caps and not closed:
        F.append(tuple(range(N))[::-1]); UV.append([(V[k] - P[0]).to_2d()[:] for k in range(N)][::-1]); F.append(tuple((n-1)*N + k for k in range(N))); UV.append([(V[(n-1)*N+k] - P[-1]).to_2d()[:] for k in range(N)])
    return sharp(mesh(V, F, mat, tint, UV), 50)
def prism(outline, depth, mat='iron', tint=(1, 1, 1), b=.003, at=(0, 0, 0), rot=None, holes=(), segs=2):
    """polygon in XZ (x, z), counter-clockwise seen from +Y... extruded depth along Y, centred"""
    bm = bmesh.new(); es = []
    for lp in [outline, *holes]:
        vs = [bm.verts.new((p[0], -depth/2, p[1])) for p in lp]; es += [bm.edges.new((vs[i], vs[(i+1) % len(vs)])) for i in range(len(vs))]
    if holes: bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
    else: bm.faces.new(bm.verts[:])
    g = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]); bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('pr'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('pr', me); bpy.context.scene.collection.objects.link(o); me.materials.append(material(mat)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); paint(o, tint); bev(o, b, segs); return move(o, at, rot)
def moulding(profile, path, mat, tint=(1, 1, 1), closed=True, deg=35):
    """profile (out, z) swept round a horizontal path [(x, y)], mitred; path counter-clockwise, out = outwards"""
    n = len(path); V, F, U = [], [], []; m = len(profile); L = [0]
    for i in range(n): L.append(L[-1] + math.dist(path[i], path[(i+1) % n]))
    for i in range(n):
        p = Vector(path[i]); a = (p - Vector(path[i-1])).normalized() if (i or closed) else None; b = (Vector(path[(i+1) % n]) - p).normalized() if (i < n-1 or closed) else None
        a = a or b; b = b or a; na, nb = Vector((a.y, -a.x)), Vector((b.y, -b.x)); d = (na + nb).normalized(); d /= max(.2, d.dot(na))
        for o_, z in profile: V.append((p.x + d.x * o_, p.y + d.y * o_, z))
    s = [0]
    for a, b in zip(profile, profile[1:]): s.append(s[-1] + math.dist(a, b))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m - 1): F.append((i*m+k, j*m+k, j*m+k+1, i*m+k+1)); U.append(((L[i], s[k]), (L[i+1], s[k]), (L[i+1], s[k+1]), (L[i], s[k+1])))
    return sharp(mesh(V, F, mat, tint, U), deg)
def sphere(r, at=(0, 0, 0), segs=16, mat='iron', tint=(1, 1, 1), scale=(1, 1, 1)):
    n = max(3, seg(segs) // 2); return move(lathe([(r * math.sin(pi * i / n) if 0 < i < n else 0, -r * math.cos(pi * i / n)) for i in range(n + 1)], segs, mat, tint, deg=180), at, None, scale)
def rect(w, h, uv=(0, 0, 1, 1), at=(0, 0, 0), rot=None, mat='signs', tint=(1, 1, 1), nx=1, nz=1):
    """card facing +Y, centred on x, bottom at z=0; uv = u0, v0, u1, v1 as glTF atlas rect (v down from the top)"""
    u0, v0, u1, v1 = uv; V, F, U = [], [], []
    for j in range(nz + 1):
        for i in range(nx + 1): V.append((w/2 - w*i/nx, 0, h*j/nz))
    P = lambda i, j: (u0 + (u1-u0)*i/nx, 1 - (v1 + (v0-v1)*j/nz))
    for j in range(nz):
        for i in range(nx): a = j*(nx+1)+i; F.append((a, a+1, a+nx+2, a+nx+1)); U.append((P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)))
    return move(mesh(V, F, mat, tint, U), at, rot)

def _boxuv(me):
    l = me.uv_layers.get('UV0')
    if l: return
    l = me.uv_layers.new(name='UV0'); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    uv = np.empty((len(me.loops), 2), 'f')
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = co[me.loops[li].vertex_index]; uv[li] = (c[1], c[2]) if a == 0 else (c[0], c[2]) if a == 1 else (c[0], c[1])
    l.data.foreach_set('uv', uv.ravel())
def fbm(p, s, oct=4): return .5 + .5 * noise.fractal(Vector(p) * s, 1.0, 2.0, oct) / 1.6
def finish(name, parts, ao=.35, grime=.35, ground=True, rays=40, low=.25, var=.08, nscale=3, wear=0, scale_uv=True):
    """join; alpha = occlusion x grime (streaks, more dirt low down). ao = search distance in m. var = tint variation. wear lightens open convex edges"""
    parts = [p for p in _flat(parts) if p]
    for p in parts:
        _boxuv(p.data)
        if scale_uv:
            m = p.data.materials[0].name; s = SETS.get(m, 1)
            if m not in NOTILE and s != 1:
                l = p.data.uv_layers['UV0'].data; a = np.empty(len(l) * 2, 'f'); l.foreach_get('uv', a); l.foreach_set('uv', a / s)
    o = join(parts, name); me = o.data; n = len(me.vertices); co = np.empty(n * 3, 'f'); no = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); co = co.reshape(-1, 3); no = no.reshape(-1, 3)
    c = np.empty(n * 4, 'f'); att = me.color_attributes['Color']; att.data.foreach_get('color', c); c = c.reshape(-1, 4)
    occ = occlusion(me, co, no, ao, rays, ground) if ao else np.ones(n)
    for i in range(n):
        p = co[i]; g = fbm(p, nscale); st = fbm((p[0] * 9, p[1] * 9, p[2] * .8), 1); d = 1 - grime * (.55 * g + .45 * st) * (1 + (1.2 * math.exp(-max(0, p[2]) / low) if low else 0))
        c[i, 3] *= max(.04, min(1, occ[i])) * max(.1, d); v = 1 + var * round((fbm(p + 7.3, nscale * 1.7) - .5) * 6) / 3; c[i, :3] *= v
        if wear and occ[i] > .97: c[i, :3] = c[i, :3] * (1 - wear * g) + np.array([.35, .33, .3]) * wear * g
    c[:, 3] = np.round(c[:, 3] * 24) / 24      # coarse steps pack much better
    if Q < .7: c[:, 3] = 1 - (1 - c[:, 3]) * .7
    att.data.foreach_set('color', np.clip(c, 0, 1).astype('f').ravel()); return o      # above 1 wraps in the exporter
_dirs = None
def occlusion(me, co, no, dist, rays, ground):
    global _dirs
    rs = np.random.RandomState(1); d = rs.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    tree = BVHTree.FromPolygons([Vector(v) for v in co], [p.vertices[:] for p in me.polygons if me.materials[p.material_index].name.split('.')[0] not in ('signs', 'glass', 'lampglass', 'flame', 'liquid')]); out = np.empty(len(co)); cache = {}
    for i in range(len(co)):
        k = (round(co[i][0], 4), round(co[i][1], 4), round(co[i][2], 4), round(no[i][0], 1), round(no[i][1], 1), round(no[i][2], 1))
        if k in cache: out[i] = cache[k]; continue
        n = Vector(no[i]); p = Vector(co[i]) + n * min(.002, dist * .01); s = 0; w = 0
        for q in d:
            v = Vector(q); c = v.dot(n)
            if c < 0: v, c = -v, -c
            w += c; h = tree.ray_cast(p, v, dist); hd = h[3]
            if ground and v.z < -1e-4:
                t = -p.z / v.z
                if 0 <= t < dist and (hd is None or t < hd): hd = t
            s += c * (1 if hd is None else (hd / dist) ** .7 * .8)
        out[i] = cache[k] = (s / w) if w else 1
    return out
def _flat(x):
    for p in x:
        if isinstance(p, (list, tuple)): yield from _flat(p)
        else: yield p
def join(parts, name):
    parts = list(_flat(parts)); bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]; o.name = name; o.data.name = name; return o
def lods(name, fn, qs=(1, .5, .25), **kw):
    """fn() -> object from finish(name, ...). Rebuilt at each quality as name, name_L1, name_L2"""
    out = []
    for i, q in enumerate(qs):
        setq(q); random.seed(name); n = name if i == 0 else f'{name}_L{i}'; o = fn(n, **kw); out.append(o); print('NODE', n, 'tris', tris(o), 'dims', [round(x, 3) for x in o.dimensions], 'mats', [m.name for m in o.data.materials])
    setq(1); return out
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def decimate(o, ratio):
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; return apply_mods(o)
def export(path, objs=None, normals=True):
    bpy.ops.object.select_all(action='DESELECT')
    for o in (list(_flat(objs)) if objs else bpy.context.scene.collection.objects):
        o.select_set(True)
        for l in list(o.data.color_attributes):
            if l.name != 'Color': o.data.color_attributes.remove(l)
        o.data.color_attributes.active_color = o.data.color_attributes['Color']; o.data.color_attributes.render_color_index = 0
        o.data.uv_layers.active_index = 0; o.data.uv_layers['UV0'].active_render = True
    p = path if os.path.isabs(path) else os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_tangents=False, export_animations=False, export_image_format='NONE')
    from flipv import flip; flip(p, ('signs', 'posters'))
    print('EXPORT', p, os.path.getsize(p) // 1024, 'kB')

_AT = {}
def atlas(sheet, name):
    """-> (u0, v0, u1, v1), width m, height m of an atlas entry in public/tex/<sheet>.json"""
    if sheet not in _AT: j = json.load(open(os.path.join(ROOT, f'public/tex/{sheet}.json'))); _AT[sheet] = j[sheet]
    e = _AT[sheet][name]; return (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']), e['wm'], e['hm']
def card(sheet, name, at=(0, 0, 0), rot=None, w=None, tint=(1, 1, 1), nx=1, nz=1):
    """atlas entry at its real size (or width w) as a card facing +Y"""
    uv, W, H = atlas(sheet, name); k = (w or W) / W; return rect(W * k, H * k, uv, at, rot, sheet, tint, nx, nz)
def disc(r, z, mat, tint=(1, 1, 1), segs=32, rings=3, up=True):
    """flat round face with inner rings and planar UV"""
    o = lathe([(0, z)] + [(r * (i + 1) / rings, z) for i in range(rings)][::1], segs, mat, tint, deg=180); o.data.uv_layers.remove(o.data.uv_layers[0])
    if up == (o.data.polygons[0].normal.z < 0): o.data.flip_normals()
    return o
def bend(o, fn):
    for v in o.data.vertices: v.co = fn(v.co)
    o.data.update(); return o
def pack(src, dst):
    os.system(f'node "{ROOT}/tools/pack-glb.mjs" "{ROOT}/{src}" "{ROOT}/{dst}" --pos 13 --nrm 8 --uv 10 --quiet'); print('EXPORT', dst, os.path.getsize(os.path.join(ROOT, dst)) // 1024, 'kB packed')
