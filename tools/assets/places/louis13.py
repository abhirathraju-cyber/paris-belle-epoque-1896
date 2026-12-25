"""Louis XIII on his horse (Dupaty and Cortot, set up 1829), Place des Vosges: white marble, Roman dress, laurel over long hair, right arm held out, reins in the left hand, cloak over the left arm and the croup, a tree trunk under the horse's belly. Pose and dress from photographs of the statue (docs/VOSGES.md); nothing of them is in the model.
Horse: horse.mjs. Body: king.py. Cloak and tunic: cloth let fall on them here; the rest is built from simple bodies, and all is fused like one block.
blender -b --factory-startup --python louis13.py -- raw/places/horse.obj raw/places/king.obj raw/places/louis13.glb"""
import bpy, bmesh, sys, math, random, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
src, man, out = sys.argv[sys.argv.index('--') + 1:][:3]; random.seed(4); import time; t00 = time.time(); say = lambda *a: print('%4.0f s' % (time.time() - t00), *a, flush=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
V = lambda p: Vector((p[0], -p[2], p[1]))            # game axes (x right, y up, -z front) to Blender
G = lambda v: (v[0], v[2], -v[1])                    # and back
K = json.load(open(man + '.json')); J = {k: Vector(v) for k, v in K['joints'].items()}; parts = []; TAU = math.tau; col = bpy.context.collection
def only(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def apply(o, kind, **k):
    only(o); m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')
def mesh(verts, faces, name='t'): m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces); o = bpy.data.objects.new(name, m); col.objects.link(o); return o
def ball(p, r, s=(1, 1, 1), rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1, location=(0, 0, 0)); o = bpy.context.object
    o.data.transform(Matrix.Translation(V(p)) @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((r * s[0], r * s[2], r * s[1], 1))); parts.append(o); return o
def limb(pts, seg=10, sub=5):
    """tube through points (x, y, z, radius), smooth between them"""
    q = []; n = len(pts); c = lambda i, k: pts[min(max(i, 0), n - 1)][k]
    for i in range(n - 1):
        for s in range(sub): t = s / sub; q.append([.5 * (2 * c(i, k) + (c(i + 1, k) - c(i - 1, k)) * t + (2 * c(i - 1, k) - 5 * c(i, k) + 4 * c(i + 1, k) - c(i + 2, k)) * t * t + (3 * c(i, k) - c(i - 1, k) - 3 * c(i + 1, k) + c(i + 2, k)) * t ** 3) for k in range(4)])
    q.append(list(pts[-1])); verts = []; faces = []; pu = None
    for i, p in enumerate(q):
        d = (V(q[min(len(q) - 1, i + 1)]) - V(q[max(0, i - 1)])).normalized(); u = d.orthogonal().normalized() if pu is None else (pu - d * pu.dot(d)).normalized(); w = d.cross(u); pu = u
        for k in range(seg): g = k / seg * TAU; verts.append(V(p) + (u * math.cos(g) + w * math.sin(g)) * max(p[3], .003))
    for i in range(len(q) - 1):
        for k in range(seg): a = i * seg + k; b = i * seg + (k + 1) % seg; faces.append((a, b, b + seg, a + seg))
    faces += [tuple(range(seg))[::-1], tuple(range(len(verts) - seg, len(verts)))]; o = mesh(verts, faces); parts.append(o); return o
def tree(o): return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])

# ---- the horse: our lean cab horse made into a sculptor's: smooth, full, thick in the neck
bpy.ops.wm.obj_import(filepath=src, forward_axis='NEGATIVE_Z', up_axis='Y'); L = list(bpy.context.selected_objects)
for o in L: o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); horse = bpy.context.object
def full(co):
    x, y, z = G(co); k = max(0, min(1, (-.35 - z) / .25)) * max(0, min(1, (y - 1.05) / .2)) * max(0, min(1, (z + 1.2) / .15)); leg = max(0, min(1, (.8 - y) / .2)); s = -1 if x < 0 else 1
    return V((x * (1 + .28 * k) + (s * .012 * leg if abs(x) > .02 else 0), y, z))
horse.data.remesh_voxel_size = .014; only(horse); bpy.ops.object.voxel_remesh()
for v in horse.data.vertices: v.co = full(v.co)
g = horse.vertex_groups.new(name='body')
for v in horse.data.vertices: x, y, z = G(v.co); g.add([v.index], max(.05, min(1, (y - .75) / .25)) * (1 if z > -1 else .12), 'REPLACE')     # ribs and facets go, joints and face stay
apply(horse, 'SMOOTH', factor=.5, iterations=45, vertex_group='body'); apply(horse, 'DISPLACE', strength=.03, mid_level=0, vertex_group='body'); apply(horse, 'DISPLACE', strength=.007, mid_level=0)
bv = tree(horse); parts.append(horse)
low = min((G(v.co) for v in horse.data.vertices if G(v.co)[2] < -1.02 and G(v.co)[1] > 1.0), key=lambda p: p[1]); say('horse; muzzle', low)
def top(z, x=0): h = bv.ray_cast(V((x, 3, z)), V((0, -1, 0)))[0]; return G(h)[1] if h else None
def strap(co, no, keep, r=.012, wide=.0):
    """a band round the horse where a plane cuts it"""
    b = bmesh.new(); b.from_mesh(horse.data); bmesh.ops.delete(b, geom=[v for v in b.verts if not keep(*G(v.co))], context='VERTS'); c = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=V(co), plane_no=V(no), clear_inner=True, clear_outer=True)['geom_cut']
    es = [e for e in c if isinstance(e, bmesh.types.BMEdge)]; m = bpy.data.meshes.new('s'); vs = {}; E = []
    for e in es: E.append([vs.setdefault(v, len(vs)) for v in e.verts])
    m.from_pydata([v.co.copy() for v in vs], E, []); b.free(); o = bpy.data.objects.new('s', m); col.objects.link(o); only(o); bpy.ops.object.convert(target='CURVE'); o = bpy.context.object; o.data.bevel_depth = r; o.data.bevel_resolution = 2; bpy.ops.object.convert(target='MESH'); parts.append(bpy.context.object)

# ---- the king
bpy.ops.wm.obj_import(filepath=man, forward_axis='NEGATIVE_Z', up_axis='Y'); king = bpy.context.selected_objects[0]; king.data.transform(king.matrix_world); king.matrix_world = Matrix.Identity(4); apply(king, 'SUBSURF', levels=1, render_levels=1); parts.append(king)
for s in 'lr': p, r = K['eyes'][s]; ball(p, r * .8)
el, er = (Vector(K['eyes'][s][0]) for s in 'lr'); side = (er - el).normalized(); up = Vector((0, 1, 0)); fwd = up.cross(side).normalized(); C = (el + er) / 2 - fwd * .085 + up * .015      # middle of the head
if fwd.z > 0: fwd = -fwd
C = (el + er) / 2 - fwd * .085 + up * .012; head = lambda a, h, r: C + (fwd * math.cos(a) + side * math.sin(a)) * r + up * h

# ---- cloth, let fall on them
def cloth(c, inner, outer, rings, seg, frames, thick, pin=0, rip=.02, waves=16, mass=.35, bend=.6):
    """a sheet with a hole; inner, outer: functions of the angle (0 front, quarter turn = his right) giving radii"""
    verts = []; faces = []
    for i in range(rings + 1):
        t = i / rings
        for k in range(seg): a = k / seg * TAU; r = inner(a) * (1 - t) + outer(a) * t; verts.append(V((c[0] + math.sin(a) * r, c[1] + rip * t * math.sin(a * waves + math.sin(a * 3) * 1.4), c[2] - math.cos(a) * r)))
    for i in range(rings):
        for k in range(seg): p, q = i * seg + k, i * seg + (k + 1) % seg; faces.append((p, q, q + seg, p + seg))
    o = mesh(verts, faces, 'cloth'); m = o.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = 5; s.mass = mass; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 4; s.bending_stiffness = bend; s.air_damping = 2
    q = m.collision_settings; q.collision_quality = 2; q.distance_min = .012; q.use_self_collision = False
    if pin: g = o.vertex_groups.new(name='pin'); g.add(list(range(seg * pin)), 1, 'REPLACE'); s.vertex_group_mass = 'pin'
    m.point_cache.frame_end = frames; S = bpy.context.scene; S.frame_end = frames
    for f in range(1, frames + 1): S.frame_set(f)
    only(o); bpy.ops.object.modifier_apply(modifier='c'); apply(o, 'SUBSURF', levels=1, render_levels=1); apply(o, 'SOLIDIFY', thickness=thick, offset=0); parts.append(o); return o
def solid(o, faces):
    q = o.copy(); q.data = o.data.copy(); col.objects.link(q); apply(q, 'DECIMATE', ratio=min(1, faces / len(o.data.polygons) / 2)); q.modifiers.new('hit', 'COLLISION'); q.collision.thickness_outer = .014; q.collision.cloth_friction = 18; stands.append(q)
stands = []; solid(horse, 5000); solid(king, 9000); say('king')
W = J['spine_01']; ring = lambda a: .185
cloth((W.x, W.y + .1, W.z - .01), lambda a: .15 + .05 * abs(math.sin(a)), lambda a: .43, 12, 110, 30, .022, pin=1, rip=.02, waves=22)                     # the skirt of the tunic
limb([(W.x + math.sin(i / 16 * TAU) * .2, W.y + .1 + .01 * math.cos(i / 16 * TAU), W.z - .012 - math.cos(i / 16 * TAU) * .155, .02) for i in range(17)])        # belt
solid(parts[-2], 3000); say('tunic')
N = J['neck_01']; mix = lambda a, f, r, b, l: (lambda c, s: (f if c > 0 else b) * c * c + (r if s > 0 else l) * s * s)(math.cos(a), math.sin(a))
cloth((N.x, N.y + .08, N.z + .0), lambda a: .115, lambda a: mix(a, .56, .46, 1.12, .92), 36, 170, 60, .02, rip=.03, waves=19)
for q in stands: bpy.data.objects.remove(q)
say('cloak')

# ---- hair to the shoulders, moustache, laurel
for i in range(46):
    a = .62 + (i % 23) / 22 * (TAU - 1.24); o = i // 23; h0 = .085 - o * .05 + random.random() * .015; r0 = .075 + o * .03; L = .25 + random.random() * .05; ph = random.random() * TAU; pts = []
    for k in range(9): t = k / 8; w = .014 * min(1, t * 3); q = head(a + math.sin(ph + t * 9) * .1, h0 - t * L, r0 + .035 * math.sin(min(1, t * 2.2) * 1.57) + w * math.cos(ph + t * 11)); pts.append((*q, .021 * (1 - t * .55)))
    limb(pts, 8, 3)
for i in range(16): a = i / 16 * TAU + .1; ball(head(a, .085, .055), .05, (1, .6, 1))
for s in (1, -1):
    for i in range(3): a = s * (.12 + i * .22); limb([(*head(a * .5, .125, .06), .018), (*head(a, .1, .102), .017), (*head(a * 1.35, .055, .108), .008)], 8, 3)      # locks on the brow
    m = head(0, -.064, .106); limb([(*(m + side * s * .003), .007), (*(m + side * s * .02 - up * .001 - fwd * .003), .007), (*(m + side * s * .034 + up * .005 - fwd * .014), .002)], 6, 3)
for i in range(30):
    a = (i // 2) / 15 * 2.75 * (1 if i % 2 else -1); q = head(a, .098 + .012 * (i // 2 % 2), .108); d = V(-fwd * math.sin(a) + side * math.cos(a)); d = d * (-1 if i % 2 else 1) + V((0, .35, 0)); ball(q, .034, (.36, .42, 1.1), d.to_track_quat('-Y', 'Z').to_matrix().to_4x4())

# ---- sandals
for s in 'lr':
    f, b, e = J['foot_' + s], J['ball_' + s], Vector(K['ends']['ball_' + s]); d = (b - f).normalized(); lo = min(G(v.co)[1] for v in king.data.vertices if (Vector(G(v.co)) - b).length < .1)
    c = J['calf_' + s]; u = (c - f).normalized(); p = f + u * .1; x = u.cross(Vector((0, 0, 1))).normalized(); z = u.cross(x)
    for h, r, w in ((.1, .063, .017), (.125, .066, .012)): q = f + u * h; limb([(*(q + (x * math.cos(i / 12 * TAU) + z * math.sin(i / 12 * TAU)) * r + Vector((0, 0, .012))), w) for i in range(13)], 8, 3)
    n = d.cross(Vector((1, 0, 0))).normalized(); n = n if n.y < 0 else -n; h = max((Vector(G(v.co)) - b).dot(n) for v in king.data.vertices if (Vector(G(v.co)) - b).length < .09)
    limb([(*(f - d * .07 + n * (h - .0)), .035), (*(f + d * .06 + n * (h + .004)), .038), (*(b + n * (h + .004)), .045), (*(b + d * .085 + n * (h + .0)), .034)])

# ---- saddle cloth, straps, bridle, reins
b = bmesh.new(); b.from_mesh(horse.data); inside = lambda x, y, z: -.3 < z < .36 and y > 1.08
bmesh.ops.delete(b, geom=[v for v in b.verts if not (-.36 < G(v.co)[2] < .42 and G(v.co)[1] > .98)], context='VERTS')
for co, no in (((0, 0, -.29), (0, 0, -1)), ((0, 0, .36), (0, 0, 1)), ((0, 1.09, 0), (0, -1, 0))): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=V(co), plane_no=V(no), clear_outer=True)
m = bpy.data.meshes.new('pad'); b.to_mesh(m); b.free(); o = bpy.data.objects.new('pad', m); col.objects.link(o); apply(o, 'DISPLACE', strength=.014, mid_level=0); apply(o, 'SOLIDIFY', thickness=.024, offset=0); parts.append(o)
for z in (-.27, .34): strap((0, 0, z), (0, 0, 1), lambda x, y, zz: y > 1.09, .026)
strap((0, 0, -.12), (0, 0, 1), lambda x, y, z: y < 1.12 and y > .7, .02)
P = [Vector(v) for v in (json.load(open(src + '.json'))['head'],)][0]; M = Vector(low); ax = (M - P).normalized(); print('poll', P, 'muzzle', M)
near = lambda x, y, z: z < -.98 and y > .95
strap(P + ax * .36, ax, near, .011); strap(P + ax * .13, ax, near, .011)            # noseband and browband
strap(P + ax * .06 + Vector((0, 0, .02)), (ax + Vector((0, .0, -.9))).normalized(), near, .010)      # headstall
bit = P + ax * .4; hand = (J['hand_l'] + J['middle_02_l']) / 2
def out_of(p, r):
    q = V(p); c, n, i, d = bv.find_nearest(q)
    return Vector(G(c + n * r)) if (q - c).dot(n) < r else p
for s in (1, -1):
    h = bv.ray_cast(V((s * .5, bit.y, bit.z)), V((-s, 0, 0)))[0]; a = Vector(G(h)) if h else bit + Vector((s * .06, 0, 0)); ball(a, .024, (.6, 1, 1)); pts = []
    for i in range(27): t = i / 26; q = a.lerp(Vector((s * .13, 1.63, -.62)), min(1, t * 1.55)) if t < .645 else Vector((s * .13, 1.63, -.62)).lerp(hand, (t - .645) / .355); q = q - Vector((0, .05 * math.sin(t * 3.14), 0)); pts.append((*out_of(q, .012), .013))
    limb(pts, 8, 2)

# ---- mane, forelock, tail
for i in range(34):
    t = i / 33; z = -1.17 + t * .72; y = top(z); s = 1 if i % 2 else -1
    if y is None: continue
    w = random.random(); l = .19 + .07 * w; limb([(s * .008, y - .03, z, .03), (s * .03, y + .045, z + .02, .027), (s * .085, y + .02, z + .06, .023), (s * (.125 + .02 * w), y - l * .5, z + .07, .02), (s * (.135 + .03 * w), y - l * .8, z + .11, .013), (s * (.125 + .02 * w), y - l, z + .15, .004)], 8, 4)
for i in range(5): s = (i - 2) / 2; q = P + Vector((s * .03, .06, 0)); limb([(q.x, q.y, q.z + .03, .024), (q.x + s * .02, q.y + .03, q.z - .06, .022), (q.x + s * .03, q.y - .06, q.z - .12, .018), (q.x + s * .02, q.y - .17, q.z - .1 + .01 * i, .005)], 8, 4)
tz = max(G(v.co)[2] for v in horse.data.vertices if 1.2 < G(v.co)[1] < 1.4); T0 = Vector((0, 1.42, .74)); way = [T0, T0 + Vector((0, .06, .12)), T0 + Vector((0, -.05, .26)), T0 + Vector((0, -.3, .3)), T0 + Vector((0, -.58, .25)), T0 + Vector((.01, -.86, .3))]; fat = [.03, .05, .075, .09, .075, .02]
limb([(*p, r * .8) for p, r in zip(way, fat)])
for i in range(17):
    a = i / 17 * TAU * 2.0; ph = random.random() * 6; e = random.random() * .14; limb([(p.x + math.cos(a + k * .35) * r * .85, p.y + (e if k == 5 else 0), p.z + math.sin(a + k * .35) * r * .85 + .016 * math.sin(ph + k * 2), (.02, .026, .031, .031, .026, .004)[k]) for k, (p, r) in enumerate(zip(way, fat))], 8, 6)

# ---- tree trunk and ground
limb([(0, -.02, .02, .235), (.0, .12, .02, .19), (.01, .4, .0, .165), (-.01, .72, .0, .16), (0, 1.0, 0, .175)], 26)
for i in range(22): a = i / 22 * TAU + random.random() * .1; r = 1 + .06 * random.random(); limb([(math.cos(a + .1 * math.sin(k * 1.7 + i)) * q * r, y, .01 + math.sin(a + .1 * math.sin(k * 1.7 + i)) * q * r, .02) for k, (y, q) in enumerate(((0, .235), (.12, .19), (.4, .165), (.72, .16), (1, .17)))], 6, 3)
limb([(.1, .5, -.05, .06), (.19, .58, -.09, .05), (.21, .6, -.1, .045)])
bpy.ops.mesh.primitive_cube_add(size=1); g = bpy.context.object; g.data.transform(Matrix.Translation(V((0, -.045, .02))) @ Matrix.Diagonal((.86, 2.32, .13, 1))); parts.append(g)

# ---- one block
say('parts', len(parts))
def fuse(list_, vox, it):
    bpy.ops.object.select_all(action='DESELECT')
    for o in list_: o.select_set(True)
    bpy.context.view_layer.objects.active = list_[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o = bpy.context.object; o.data.remesh_voxel_size = vox; o.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh(); apply(o, 'SMOOTH', factor=.5, iterations=it); return o
full_ = fuse(parts, .0075, 2); full_.data.transform(Matrix.Scale(1.32, 4)); say('faces', len(full_.data.polygons)); mat = bpy.data.materials.new('limestone')
coarse = full_.copy(); coarse.data = full_.data.copy(); col.objects.link(coarse); apply(coarse, 'DECIMATE', ratio=.08); bv = tree(coarse); bpy.data.objects.remove(coarse); dirs = []
for i in range(40): y = 1 - (i + .5) / 40 * 2; a = i * 2.39996; r = math.sqrt(1 - y * y); dirs.append(Vector((math.cos(a) * r, math.sin(a) * r, y)))
made = []
for name, want in (('louis13', 46000), ('louis13_L1', 9000), ('louis13_L2', 1500)):
    q = full_.copy(); q.data = full_.data.copy(); col.objects.link(q); q.vertex_groups.clear(); g = q.vertex_groups.new(name='fine')      # the king's head and hands keep more triangles
    for v in q.data.vertices: x, y, z = (c / 1.32 for c in G(v.co)); g.add([v.index], 1 if y > 2.2 and z > -.45 else .45 if y > 1.45 and z > -.6 else .15, 'REPLACE')
    apply(q, 'DECIMATE', ratio=want / (len(q.data.polygons) * 2), vertex_group='fine', invert_vertex_group=True, vertex_group_factor=.6); q.data.materials.clear(); q.data.materials.append(mat); only(q); bpy.ops.object.shade_smooth()
    c = q.data.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); q.data.uv_layers.new(name='UVMap')
    for v in q.data.vertices:
        ups = 0; n = 0
        for e in dirs:
            k = e.dot(v.normal)
            if k <= .05: continue
            w = k * (1.25 + e.z); n += w; ups += 0 if bv.ray_cast(v.co + v.normal * .022, e, 1.2)[0] else w
        ao = ups / max(n, 1e-6); streak = .9 + .1 * math.sin(v.co.x * 31 + math.sin(v.co.y * 23) * 2); t = (.6 + .4 * ao) * streak; c.data[v.index].color = (t, t * .985, t * .95, .12 + .85 * ao)
    for l in q.data.loops: p = q.data.vertices[l.vertex_index].co; q.data.uv_layers[0].data[l.index].uv = (p.y * .8 + p.x * .8, p.z * .8)
    say(name, len(q.data.polygons)); made.append((q, name))
bpy.data.objects.remove(full_); bpy.ops.object.select_all(action='DESELECT')
for q, name in made: q.name = name; q.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True, export_texcoords=True)
