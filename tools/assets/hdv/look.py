"""Pictures of the model in Blender. blender -b ... --python look.py -- model.npz out_prefix WxH view[,view] [samples]"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; Z = np.load(a[0]); out = a[1]; W, HH = map(int, a[2].split('x')); views = a[3].split(','); spp = int(a[4]) if len(a) > 4 else 24
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
SET = dict(limestone=('limestone', 2.0, 1.82), limestoneAshlar=('ashlar', 4.2, 1.95), slate=('slate', 1.76, 1), zinc=('zinc', 2, 1)); FLAT = dict(window=(.02, .025, .03), glass=(.02, .02, .03), bronze=(.12, .1, .06), gilt=(.6, .4, .15), terracotta=(.35, .15, .09), flame=(1, .6, .2), lampglass=(.5, .5, .5), oak=(.2, .12, .06))
def mat(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); L = t.links.new; b.inputs['Roughness'].default_value = .12 if n in ('window', 'glass') else .85; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'C'; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; A, B, O = [i for i in mx.inputs if i.type == 'RGBA'][0], [i for i in mx.inputs if i.type == 'RGBA'][1], next(o for o in mx.outputs if o.type == 'RGBA'); L(c.outputs['Color'], A); s = SET.get(n)
    p = s and f'{R}/public/tex/{s[0]}/c.webp'
    if s and os.path.exists(p):
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(p); u = t.nodes.new('ShaderNodeUVMap'); v = t.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs['Scale'].default_value = 1 / s[1]; L(u.outputs[0], v.inputs[0]); L(v.outputs[0], i.inputs[0]); g = t.nodes.new('ShaderNodeVectorMath'); g.operation = 'SCALE'; g.inputs['Scale'].default_value = s[2]; L(i.outputs[0], g.inputs[0]); L(g.outputs[0], B)
        d = t.nodes.new('ShaderNodeMix'); d.data_type = 'RGBA'; q = [x for x in d.inputs if x.type == 'RGBA']; q[0].default_value = (.035, .033, .03, 1); L(c.outputs['Alpha'], d.inputs[0]); L(O, q[1]); L(next(o for o in d.outputs if o.type == 'RGBA'), b.inputs['Base Color'])
    else: B.default_value = (*FLAT.get(n, (.8, .8, .8)), 1); L(O, b.inputs['Base Color'])
    return m
def mesh(name, parts):
    P = np.concatenate([p['P'] for p in parts.values()]); N = np.concatenate([p['N'] for p in parts.values()]); U = np.concatenate([p['UV'] for p in parts.values()]); C = np.concatenate([p['C'] for p in parts.values()]); k = 0; I, M = [], []
    for i, p in enumerate(parts.values()): I.append(p['I'] + k); M.append(np.full(len(p['I']), i)); k += len(p['P'])
    I = np.concatenate(I); M = np.concatenate(M); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P[:, [0, 2, 1]].ravel() * np.tile([1, -1, 1], len(P))); f = I.ravel(); me.loops.add(len(f)); me.loops.foreach_set('vertex_index', f); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(len(I)) * 3); me.polygons.foreach_set('material_index', M); me.update(calc_edges=True)
    u = me.uv_layers.new(name='U'); u.data.foreach_set('uv', U[f].ravel()); c = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', C.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); me.normals_split_custom_set_from_vertices(N[:, [0, 2, 1]] * [1, -1, 1])
    for m in parts: me.materials.append(MT.setdefault(m, None) or MT.__setitem__(m, mat(m)) or MT[m])
    return me
MT = {}; T = {}
for k in Z.files:
    q = k.split('|')
    if q[0] != 'inst': T.setdefault(tuple(q[:-2]), {}).setdefault(q[-2], {})[q[-1]] = Z[k]
sc.collection.objects.link(bpy.data.objects.new('body', mesh('body', T[('body',)]))); S = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])
for k in Z.files:
    if k.startswith('inst|'):
        me = mesh(k, T[('part', k[5:])])
        for M in Z[k]: o = bpy.data.objects.new(k, me); o.matrix_world = Matrix((S @ M @ np.linalg.inv(S)).tolist()); sc.collection.objects.link(o)
g = bpy.data.meshes.new('g'); g.from_pydata([(-300, -300, -.0), (300, -300, -.0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); gm = bpy.data.materials.new('g'); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.17, .16, .15, 1); g.materials.append(gm); sc.collection.objects.link(bpy.data.objects.new('g', g))
# afternoon sun on the west front: here x = south, -y = west (towards the square)
s = bpy.data.lights.new('s', 'SUN'); s.energy = 5; s.angle = .01; s.color = (1, .93, .82); o = bpy.data.objects.new('s', s); sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((.62, -.62, .62)).to_track_quat('Z', 'Y')
w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .68, .9, 1); bg.inputs[1].default_value = .75; sc.world = w
V = dict(front=((0, 1.6, 120), (0, 21, 0), 62), square=((60, 1.7, 62), (2, 17, 0), 62), rivoli=((-108, 1.7, -60), (-60, 15, -20), 62), near=((-21, 1.7, 21), (-14, 11, 0), 60), wing=((40, 1.6, 12), (42, 9, -6), 70), quay=((130, 2, 40), (45, 16, -20), 60), top=((-120, 90, 130), (0, 14, -30), 50), tower=((-30, 1.6, 90), (-4, 38, -6), 24), pav=((64, 1.7, 34), (63, 20, -4), 62), door=((21, 1.6, 15), (21, 6, 0), 60), clock=((0, 20, 45), (0, 25, 0), 30), north=((-125, 1.7, -30), (-68, 12, -46), 62), east=((-120, 1.7, -130), (-20, 14, -80), 55), braun=((76.05, 1.36, 79.01), None, 0))
sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.render.resolution_x = W; sc.render.resolution_y = HH; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.55; sc.render.image_settings.file_format = 'JPEG'; sc.render.use_persistent_data = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
b = lambda p: Vector((p[0], -p[2], p[1]))
for v in views:
    p, q, f = V[v]; c = bpy.data.cameras.new(v); o = bpy.data.objects.new(v, c); sc.collection.objects.link(o); o.location = b(p); c.sensor_width = 36; c.clip_end = 2000
    if q: o.rotation_euler = (b(q) - b(p)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(f)
    sc.camera = o; sc.render.filepath = f'{out}{v}.jpg'; bpy.ops.render.render(write_still=True)
