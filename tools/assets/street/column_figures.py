"""Figures for the July Column: the Génie de la Liberté (after Dumont) and the four youths of the capital.
Bodies: Blender Studio human base meshes v1.4.1 (CC0), unpacked to raw/street/column/hbm/hbm.blend, posed here. Everything else is modelled.
Figure frame: r = its right (+X), f = front (+Y), u = up."""
import bpy, sys, os; sys.path.insert(0, os.path.dirname(__file__)); import lib; from lib import *
HBM = ROOT + '/raw/street/column/hbm/hbm.blend'
# rest joints, metres, figure frame: left side given, right mirrored
J = dict(pelvis=(0, -.01, .93), waist=(0, 0, 1.07), chest=(0, -.02, 1.22), neck=(0, -.035, 1.42), head=(0, -.005, 1.5), top=(0, 0, 1.68),
         cla=(-.03, -.02, 1.37), sho=(-.175, -.02, 1.335), elb=(-.297, .0, 1.10), wri=(-.383, .062, .885), knu=(-.412, .105, .80), fi2=(-.425, .128, .765), tip=(-.436, .15, .725),
         hip=(-.095, -.02, .885), kne=(-.145, -.03, .49), ank=(-.19, -.06, .09), toe=(-.225, .06, .025))
BONES = [('pelvis', None, 'pelvis', 'waist'), ('waist', 'pelvis', 'waist', 'chest'), ('chest', 'waist', 'chest', 'neck'), ('neck', 'chest', 'neck', 'head'), ('head', 'neck', 'head', 'top')]
for s in 'LR': BONES += [('cla.'+s, 'chest', 'cla', 'sho'), ('uar.'+s, 'cla.'+s, 'sho', 'elb'), ('far.'+s, 'uar.'+s, 'elb', 'wri'), ('han.'+s, 'far.'+s, 'wri', 'knu'), ('fi1.'+s, 'han.'+s, 'knu', 'fi2'), ('fi2.'+s, 'fi1.'+s, 'fi2', 'tip'),
                         ('thi.'+s, 'pelvis', 'hip', 'kne'), ('shi.'+s, 'thi.'+s, 'kne', 'ank'), ('foo.'+s, 'shi.'+s, 'ank', 'toe')]
def jt(n, s): p = Vector(J[n]); return Vector((-p.x, p.y, p.z)) if s == 'R' else p
def body(pose, level=1, scale=(1, 1, 1), twist={}, ratio=None, legs=1.0, headscale=1.0, slim=1.0):
    """pose: bone -> direction (r, f, u); others follow their parent. Returns (object, posed joint heads/tails in metres)"""
    with bpy.data.libraries.load(HBM) as (a, b): b.objects = ['GEO-body_male_realistic']
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); o.parent = None; o.matrix_world = Matrix(); bpy.context.view_layer.update(); o.modifiers[0].levels = level; apply_mods(o)
    for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
    for l in list(o.data.color_attributes): o.data.color_attributes.remove(l)
    o.data.materials.clear(); o.data.transform(Matrix.Rotation(pi, 4, 'Z')); o.data.update()
    ad = bpy.data.armatures.new('a'); A = bpy.data.objects.new('a', ad); bpy.context.scene.collection.objects.link(A); bpy.context.view_layer.objects.active = A
    bpy.ops.object.mode_set(mode='EDIT'); 
    for n, p, h, t in BONES:
        e = ad.edit_bones.new(n); s = n[-1]; e.head = jt(h, s) * 10; e.tail = jt(t, s) * 10; e.parent = ad.edit_bones[p] if p else None
    o.data.transform(Matrix.Scale(10, 4)); o.data.update()     # heat weighting fails on small meshes
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); A.select_set(True); bpy.context.view_layer.objects.active = A
    bpy.ops.object.parent_set(type='ARMATURE_AUTO'); n = len(o.data.vertices); W = {b[0]: np.zeros(n) for b in BONES}; names = [g.name for g in o.vertex_groups]
    for v in o.data.vertices:
        for g in v.groups: W[names[g.group]][v.index] = g.weight
    co = np.empty(n * 3, 'f'); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3) / 10
    for s in 'LR':     # crisp finger rows
        hd = np.array(jt('knu', s)); ax = np.array(jt('tip', s)) - np.array(jt('wri', s)); ax /= np.linalg.norm(ax); t = (co - hd) @ ax; f = W['han.'+s] + W['fi1.'+s] + W['fi2.'+s]
        a = np.clip((t + .008) / .016, 0, 1); b2 = np.clip((t - .033) / .016, 0, 1); W['han.'+s], W['fi1.'+s], W['fi2.'+s] = f * (1 - a), f * a * (1 - b2), f * a * b2
    T = sum(W.values()); assert (T > 0).mean() > .99, 'weights failed'; T[T == 0] = 1
    M = {}; H = {}; D = np.zeros((n, 3)); G = np.array(scale)
    for nme, p, h, t in BONES:
        s = nme[-1]; h0, t0 = jt(h, s), jt(t, s); R = M[p][0] if p else Quaternion(); d = R @ (t0 - h0)
        if nme in pose: g = Vector(pose[nme]).normalized(); R = d.normalized().rotation_difference(g) @ R
        if nme in twist: R = Quaternion((R @ (t0 - h0)).normalized(), math.radians(twist[nme])) @ R
        k = legs if nme[:3] in ('thi', 'shi') else 1.0
        hp = M[p][0] @ ((h0 - M[p][1]) * 1.0) * 1 + M[p][2] if p else h0.copy()
        if p and p[:3] in ('thi', 'shi') and legs != 1: hp = M[p][2] + (M[p][0] @ (h0 - M[p][1])) * legs
        M[nme] = (R, h0, hp); H[nme] = (hp, hp + (R @ (t0 - h0)) * k, R)
        Rm = np.array(R.to_matrix()); L = (co - np.array(h0)); ks = headscale if nme == 'head' else 1
        if k != 1: ax = np.array((t0 - h0).normalized()); L = L + np.outer(L @ ax, ax) * (k - 1)
        if slim != 1 and nme[:3] in ('wai', 'che', 'pel', 'uar', 'far', 'thi', 'shi', 'cla'):
            ax = np.array((t0 - h0).normalized()); al = np.outer(L @ ax, ax); L = al + (L - al) * slim
        D += (W[nme] / T)[:, None] * ((L * ks) @ Rm.T + np.array(hp))
    # soften the creases that linear blending leaves at bent joints
    ed = np.array([e.vertices[:] for e in o.data.edges]); mix = np.clip((1 - np.max(np.stack([w / T for w in W.values()]), 0)) * 2.2, 0, 1)[:, None]
    for s in 'LR': mix[(W['han.'+s] + W['fi1.'+s] + W['fi2.'+s]) / T > .5] = 0
    mix[(W['head'] / T) > .3] = 0; deg = np.bincount(ed.ravel(), minlength=n)[:, None]
    for _ in range(10):
        S = np.zeros_like(D); np.add.at(S, ed[:, 0], D[ed[:, 1]]); np.add.at(S, ed[:, 1], D[ed[:, 0]]); D = D * (1 - .5 * mix) + S / deg * .5 * mix
    o.modifiers.clear(); o.parent = None; o.vertex_groups.clear(); bpy.data.objects.remove(A)
    o.data.vertices.foreach_set('co', D.astype('f').ravel()); o.data.update()
    if ratio: decimate(o, ratio)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o, H
def dress(o, mat, tint): o.data.materials.clear(); o.data.materials.append(material(mat)); return paint(o, tint)

def blade(L, w, n=8, m=4, bend=0, cup=.16, tipk=2.2, thick=.012, lean=0):
    """feather lying along +X, breadth +-Y, face +Z; vane bends out of plane by `bend`"""
    n = max(3, int(n * min(1, lib.Q + .15))); m = m if lib.Q > .6 else 2; V, F = [], []
    for side in (1, -1):
        for i in range(n + 1):
            t = 1 - (1 - i / n) ** 1.35; q = max(0, (t - .62) / .38); wd = w * min(1, t * 4 + .4) * max(.10, math.sqrt(max(0, 1 - q ** tipk)))
            for j in range(m + 1):
                y = 2 * j / m - 1; z = bend * t * t + side * thick * .5 * (1 - .75 * abs(y)) * (1 - .6 * t) - cup * w * y * y + (thick * .9 if side > 0 and m > 2 and j == m // 2 else 0)
                V.append((t * L, (y + lean * (1 - y * y) * 0) * wd * (.62 if y > 0 else 1.0), z))
    k = (n + 1) * (m + 1)
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j; F.append((a, a + m + 1, a + m + 2, a + 1)); F.append((k + a, k + a + 1, k + a + m + 2, k + a + m + 1))
    for i in range(n): a = i * (m + 1); F.append((a, k + a, k + a + m + 1, a + m + 1)); b = a + m; F.append((b, b + m + 1, k + b + m + 1, k + b))
    a = n * (m + 1); F += [(a + j, k + a + j, k + a + j + 1, a + j + 1) for j in range(m)]; F += [(j, j + 1, k + j + 1, k + j) for j in range(m)]
    o = mesh(V, F, 'gilt'); return o
def wing(sgn, root, tip, mat='gilt'):
    """sgn +1: its right. Plane through root and tip, hanging down and back"""
    root, tip = Vector(root), Vector(tip); S = tip - root; L = S.length; s = S / L; c = Vector((0, -.35, 1)); c = (c - s * c.dot(s)).normalized(); n = s.cross(c) * sgn   # n looks to the front
    if n.y < 0: n = -n
    P = []; rnd = random.Random(5)
    def pt(a, b, off=0): return root + s * (a * L) + c * (b * L) + n * (off + .10 * L * math.sin(min(1, a) * pi) * 1.0)
    lead = spline([pt(0, -.05), pt(.12, .05), pt(.27, .125), pt(.40, .12), pt(.52, .085)], 8); m = len(lead)
    def put(base, ang, ln, w, off, bend=0, thick=.014, k=2.2):
        a = math.radians(ang); d = s * math.cos(a) + c * math.sin(a); e = n.cross(d); f = blade(ln, w, bend=bend, thick=thick, tipk=k); M = Matrix((d, e, n)).transposed().to_4x4(); M.translation = Vector(base) + n * off; f.data.transform(M)
        if M.determinant() < 0: f.data.flip_normals()
        P.append(f)
    at = lambda t: lead[min(m - 1, max(0, int(round(t * (m - 1)))))]
    np_ = 9
    for i in range(np_):                         # primaries, fanned from the hand
        t = i / (np_ - 1); put(at(1 - .32 * t), 3 - 62 * t ** 1.05, L * (.60 - .25 * t ** .8), L * (.046 + .016 * t), -.010 * i, bend=-.06 * L, thick=.02, k=2.6)
    ns = 8
    for i in range(ns):                          # secondaries
        t = i / (ns - 1); put(at(.66 - .62 * t), -62 - 34 * t, L * (.36 - .10 * t), L * .062, -.10 - .006 * i, bend=-.03 * L, thick=.018)
    rows = [(10, .23, .056, .045), (11, .155, .050, .075), (12, .10, .044, .10), (12, .065, .036, .118)]
    for r, (cnt, ln, w, off) in enumerate(rows):
        cnt = max(5, int(cnt * (1 if lib.Q > .6 else .6)))
        for i in range(cnt):
            t = (i + .5 * (r % 2)) / (cnt - 1); q = max(0, 1 - t); ang = -98 + 74 * q ** 1.6 + rnd.uniform(-3, 3)
            put(at(min(1, q)), ang, L * ln * (.8 + .45 * q), L * w * (1 if lib.Q > .6 else 1.5), off - .09 * t * 0 , bend=-.02 * L)
            if r < 3: put(at(min(1, q)), ang, L * ln * (.8 + .45 * q), L * w * (1 if lib.Q > .6 else 1.5), -off - .06, bend=.02 * L)
    P.append(tube([p + n * 0 for p in lead], [L * (.040 - .018 * i / (m - 1)) for i in range(m)], 10, mat, squash=(1, 1.5)))
    w = join([dress(p, mat, (.92, .92, .92)) for p in P], 'wing')
    if lib.Q > .7: decimate(w, .32); w.data.polygons.foreach_set('use_smooth', [True] * len(w.data.polygons)); sharp(w, 75)
    return [w]
def hair(top, R, sc, mat='gilt'):
    """wavy locks combed from the crown to the nape. top = head joint, R = head rotation"""
    P = []; rnd = random.Random(3); C = Vector((0, -.012, .098))     # skull centre from the head joint
    rx, ry, rz = .083, .107, .112
    cap = sphere(1, segs=24, mat=mat, scale=(rx * .99, ry * .99, rz * .99)); cap.data.transform(Matrix.Translation(C))
    # cut the face out of the cap by pushing those vertices inwards
    for v in cap.data.vertices:
        if v.co.y > .05 and v.co.z < C.z + .062: v.co.y -= .10
        if v.co.z < C.z - .06: v.co.z = C.z - .06; v.co.x *= .8; v.co.y *= .8
    P.append(cap); N = 46 if lib.Q > .7 else 26 if lib.Q > .35 else 14; tiers = 3 if lib.Q > .35 else 1
    for tier in range(tiers):
        for i in range(N // (1 if tier < 2 else 1)):
            a = tau * (i + .33 * tier) / N; fr = max(0, math.sin(a))                   # a: 90 deg = brow
            end = 1.02 + .88 * (1 - fr) ** .8 if fr < .93 else 1.0
            end = min(end, 1.90 - .10 * tier); st = .08 + .42 * tier / tiers + rnd.uniform(-.05, .05); pts = []; n = 11 if lib.Q > .4 else 5; ph = rnd.uniform(0, tau); amp = rnd.uniform(.13, .22); lift = 1.05 + .035 * tier
            for k in range(n + 1):
                t = k / n; th = st + (end - st) * t; aa = a + amp * math.sin(ph + 9.5 * t) * (.3 + t) / max(.35, math.sin(min(th, 1.57))); bulge = lift + .075 * math.sin(ph + 9.5 * t + 1.5) * min(1, th) + .26 * max(0, th - 1.05) * (1 - .5 * fr)
                q = Vector((rx * math.sin(th) * math.cos(aa), ry * math.sin(th) * math.sin(aa), rz * math.cos(th))) * bulge
                if th > 1.57: q.z -= .02 * (th - 1.57); q.x *= 1.0; q.y -= .012 * (1 - fr) * (th - 1.57) * 3
                pts.append(C + q)
            w = rnd.uniform(.011, .017) * (46 / N) ** .8; P.append(tube(pts, lambda t, w=w: w * (.55 + .75 * math.sin(pi * min(1, t * 1.02 + .02)) ** .6) * (1 - .75 * max(0, t - .8) / .2), 5, mat, squash=(1, .75), lo=4))
    for p in P: p.data.transform(Matrix.Translation(top) @ R.to_matrix().to_4x4()); p.data.update(); dress(p, mat, (.92, .92, .92))
    return P
def chain(pts, r=.03, w=.0075, mat='gilt'):
    """links along a path; alternate links turned a quarter"""
    P = []; L = r * 1.55; path = [Vector(p) for p in pts]; dist = [0]
    for a, b in zip(path, path[1:]): dist.append(dist[-1] + (b - a).length)
    def at(d):
        for i in range(len(path) - 1):
            if d <= dist[i+1]: t = (d - dist[i]) / (dist[i+1] - dist[i]); return path[i].lerp(path[i+1], t), (path[i+1] - path[i]).normalized()
        return path[-1], (path[-1] - path[-2]).normalized()
    n = int(dist[-1] / L)
    for i in range(n):
        p, d = at((i + .5) * L); u = d.orthogonal().normalized(); u = Quaternion(d, (pi / 2) * (i % 2) + .4) @ u; ring = []
        for k in range(12): a = tau * k / 12; ring.append(p + d * math.cos(a) * r + u * math.sin(a) * r * .62)
        P.append(tube(ring, w, 6, mat, closed=True))
    return P
def star(at, r, mat='gilt'):
    V = [(0, r * .16, 0), (0, -r * .16, 0)]; 
    for k in range(12): a = pi / 2 + tau * k / 12; q = r if k % 2 == 0 else r * .27; V.append((q * math.cos(a), 0, q * math.sin(a)))
    F = [(0, 2 + (k + 1) % 12, 2 + k) for k in range(12)] + [(1, 2 + k, 2 + (k + 1) % 12) for k in range(12)]
    o = mesh(V, F, mat); sharp(o, 10); return move(o, at)
def flame(at, h, r, mat='gilt'):
    P = [lathe([(0, 0), (r, 0), (r * 1.25, h * .12), (r * 1.15, h * .3), (r * .7, h * .5), (0, h * .62)], 14, mat, smooth=3)]
    for k in range(7):
        a = tau * k / 7; w = 1 if k % 2 else .7; P.append(tube(spline([(r*.7*math.cos(a), r*.7*math.sin(a), h*.08), (r*1.15*math.cos(a+.3), r*1.15*math.sin(a+.3), h*.32), (r*.8*math.cos(a+.8) - .25*r, r*.8*math.sin(a+.8), h*.62), (r*.9*math.cos(a+1.0) - 1.1*r*w, r*.3*math.sin(a+1.2), h*(.80 + .22*w))], 5), lambda t: r * .42 * (1 - t) ** .7 + .002, 7, mat))
    return [move(p, at) for p in P]
def softuv(me):
    if me.uv_layers.get('UV0'): me.uv_layers.remove(me.uv_layers['UV0'])
    l = me.uv_layers.new(name='UV0'); c = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); k = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', k)
    l.data.foreach_set('uv', np.stack([c[:, 0] + .45 * c[:, 1], c[:, 2] + .55 * c[:, 1]], 1)[k].astype('f').ravel())
SC = 2.13
def genie(name, ratio):
    pose = {'pelvis': (-.14, .30, 1), 'waist': (-.20, .24, 1), 'chest': (-.12, .02, 1), 'neck': (-.02, .16, 1), 'head': (.02, .0, 1),
            'cla.R': (.95, .1, .32), 'uar.R': (.82, .36, .50), 'far.R': (.12, .42, .95), 'han.R': (-.25, .55, .75), 'fi1.R': (-.95, .25, -.05), 'fi2.R': (.2, -.9, -.25),
            'cla.L': (-.95, .05, .12), 'uar.L': (-1, .10, .02), 'far.L': (-.55, .42, .92), 'han.L': (-.1, .45, .9), 'fi1.L': (.45, .9, -.1), 'fi2.L': (.55, -.7, -.5),
            'thi.L': (.05, .20, -1), 'shi.L': (.12, -.24, -1), 'foo.L': (-.05, .66, -.72), 'thi.R': (.30, -.52, -1), 'shi.R': (-.10, -1, -.34), 'foo.R': (.12, -.62, -.78)}
    o, H = body(pose, 1, ratio=ratio, legs=1.07, headscale=.98, slim=.9)
    dress(o, 'gilt', (.92, .92, .92)); P = [o]
    # slimmer than the base mesh: a youth, not a boxer. Applied in the figure frame about each joint line
    hp, tp, R = H['head']; P += hair(hp + R @ Vector((0, 0, 0)), R, 1)
    eye = [sphere(.0150, hp + R @ Vector((x, .096, .088)), 10, 'gilt') for x in (-.033, .033)]; P += eye
    # torch through the right fist
    w0, w1, _ = H['fi1.R']; f0, f1, _ = H['fi2.R']; c = (w0 + w1 + f1) / 3; ax = Vector((-.12, .16, 1)).normalized(); q = Vector((0, 0, 1)).rotation_difference(ax)
    T = [lathe([(0, -.155), (.010, -.153), (.0135, -.13), (.0215, .15), (.027, .155), (.0285, .165), (.0285, .185), (.023, .19), (0, .19)], 16, 'gilt', smooth=None)] + flame((0, 0, .185), .15, .024)
    for p in T: p.data.transform(Matrix.Translation(c) @ q.to_matrix().to_4x4()); P.append(p)
    # broken chain across the left fist
    g0, g1, _ = H['fi1.L']; h0, h1, _ = H['fi2.L']; c = (g0 + g1 + h1) / 3; P += chain([c + Vector(v) for v in ((.17, .03, -.03), (.10, .02, .012), (.03, .0, .012), (0, 0, 0))], .021, .0052) + chain([c + Vector(v) for v in ((0, 0, 0), (-.035, .0, .0), (-.05, -.02, -.05), (-.045, -.03, -.17))], .021, .0052)
    P.append(tube([(c + Vector((.17, .03, -.03))), c + Vector((.19, .035, -.015)), c + Vector((.205, .03, .015))], .0052, 6, 'gilt'))
    P.append(lathe([(.030, -.012), (.034, -.012), (.034, .012), (.030, .012)], 14, 'gilt', close=True)); wr = H['far.L'][1]; dr = (H['far.L'][1] - H['far.L'][0]).normalized(); P[-1].data.transform(Matrix.Translation(wr - dr * .012) @ Vector((0, 0, 1)).rotation_difference(dr).to_matrix().to_4x4())
    P.append(star(hp + R @ Vector((0, .055, .315)), .062)); P.append(tube([hp + R @ Vector((0, .05, .19)), hp + R @ Vector((0, .055, .30))], .0045, 6, 'gilt'))
    ch = H['chest']; back = ch[0].lerp(ch[1], .62)
    for s in (1, -1): P += wing(s, back + ch[2] @ Vector((s * .055, -.105, .0)), back + ch[2] @ Vector((s * .56, -.56, .40)))
    toe = H['foo.L'][1]; hl = H['shi.L'][1]
    P.append(tube([hl + Vector((0, -.035, -.045)), Vector((hl.x, hl.y - .03, toe.z - .06))], .022, 8, 'gilt', squash=(1, .6)))       # the prop under the heel
    for p in P: p.data.transform(Matrix.Scale(SC, 4) @ Matrix.Translation(-Vector((toe.x * .7 + hl.x * .3, toe.y * .55 + hl.y * .45, toe.z - .012)))); p.data.update()
    for p in P: softuv(p.data)
    return finish(name, P, ao=.5, grime=.10, ground=False, rays=28, low=0, var=0, nscale=1.5)
def putto(ratio):
    """a youth of the capital, legs apart, arms down holding the garland. About 1.3 m"""
    pose = {'pelvis': (0, .0, 1), 'waist': (.05, .1, 1), 'chest': (.05, .08, 1), 'neck': (0, .25, 1), 'head': (.05, .2, 1), 'uar.R': (.75, .1, -.7), 'far.R': (.55, .2, -.8), 'uar.L': (-.75, .1, -.7), 'far.L': (-.55, .2, -.8), 'thi.R': (.34, .12, -1), 'shi.R': (.22, -.05, -1), 'thi.L': (-.30, .14, -1), 'shi.L': (-.24, -.05, -1)}
    o, H = body(pose, 0, ratio=ratio, legs=.92, headscale=1.18); P = [o]
    hp, tp, R = H['head']; q = lib.Q; lib.Q = .2; P += hair(hp, R, 1.18); lib.Q = q
    return P, H
if __name__ == '__main__':
    reset(); q = float(sys.argv[-1]) if sys.argv[-1].replace('.', '').isdigit() else 1; setq(q)
    if 'putto' in sys.argv:
        P, H = putto(.4); [dress(p, 'bronze', (.92, .92, .92)) for p in P]; o = finish('putto', P)
    else: o = genie('genie', .3)
    print('NODE', o.name, tris(o), [round(v, 2) for v in o.dimensions]); export('artifacts/street/column_%s.glb' % o.name, [o])
