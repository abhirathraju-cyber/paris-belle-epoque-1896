"""contact sheet of the parts: Blender -b --factory-startup -t 4 --python look_parts.py -- <dir> <out.png> <ext> names..."""
import bpy, sys, numpy as np, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; d, out, ext, names = a[0], a[1], a[2], a[3:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; m = bpy.data.materials.new('s'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.36, .35, .32, 1); b.inputs['Roughness'].default_value = .9; x = 0
for n in names:
    r = open(f'{d}/{n}.{ext}', 'rb').read(); nv, nt, _ = np.frombuffer(r, 'u4', 3); P = np.frombuffer(r, 'f4', nv * 3, 12).reshape(-1, 3); N = np.frombuffer(r, 'f4', nv * 3, 12 + nv * 12).reshape(-1, 3); I = np.frombuffer(r, 'u4', nt * 3, 12 + nv * 24).reshape(-1, 3); w = P[:, 0].max() - P[:, 0].min(); h = P[:, 1].max() - P[:, 1].min(); k = 2.6 / max(h, w * .9); Q = P * k
    x -= Q[:, 0].min(); me = bpy.data.meshes.new(n); me.from_pydata(np.stack([Q[:, 0] + x, -Q[:, 2], Q[:, 1]], 1).tolist(), [], I.tolist()); me.normals_split_custom_set_from_vertices(np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).tolist()); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); x += Q[:, 0].max() + .25
s = bpy.data.lights.new('s', 'SUN'); s.energy = 4; s.angle = .01; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-42)); sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; sc.world = w
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = x + .2; o = bpy.data.objects.new('c', c); o.location = (x / 2 - .1, -20, 1.32); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x = 2000; sc.render.resolution_y = int(2000 * 3 / (x + .2)); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
