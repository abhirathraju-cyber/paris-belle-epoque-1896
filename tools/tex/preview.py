"""Renders sets on lit surfaces in Blender (Eevee) and makes contact sheets in artifacts/tex.
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python tools/tex/preview.py -- out.jpg set[:g|w|b|s] ...
  g ground at eye height in low sun, w wall raked by sun, b ball, s street-width ground seen far (repeats); default from the KIND table"""
import bpy, sys, json, math, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); T = ROOT + '/public/tex'; META = json.load(open(T + '/sets.json')); TMP = ROOT + '/raw/tex/prev'; os.makedirs(TMP, exist_ok=True)
KIND = {k: 'g' for k in 'setts woodblock asphalt slabs gravel straw grass granite dung'.split()}; KIND.update({k: 'w' for k in 'ashlar limestone plaster brickRed brickSlim zinc zincPlain slate tile bark paintedWood oak'.split()})
TINT = {'paintedWood': (.05, .13, .09), 'iron': (.05, .055, .05), 'wool': (.05, .06, .1), 'leather': (.22, .1, .05), 'canvas': (1, .95, .85)}
a = sys.argv[sys.argv.index('--') + 1:]; out, items = a[0], a[1:]
S = bpy.context.scene; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
S.render.engine = 'BLENDER_EEVEE_NEXT'; S.eevee.taa_render_samples = 24; S.eevee.use_raytracing = False; S.render.resolution_x, S.render.resolution_y = 640, 440; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = -.4
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 90
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; bg = next(n for n in W.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .72, 1, 1); bg.inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(sun); sun.data.energy = 5.5; sun.data.color = (1, .87, .7); sun.data.angle = .009
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N('ShaderNodeOutputMaterial'); p = N('ShaderNodeBsdfPrincipled'); L(p.outputs[0], o.inputs[0])
    def img(f, cs): t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{T}/{name}/{f}.webp'); t.image.colorspace_settings.name = cs; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
    c, n, r = img('c', 'sRGB'), img('n', 'Non-Color'), img('r', 'Non-Color'); s = N('ShaderNodeSeparateColor'); L(r.outputs[0], s.inputs[0]); L(s.outputs[1], p.inputs['Roughness'])
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(c.outputs[0], x.inputs[6]); k = N('ShaderNodeMapRange'); k.inputs[3].default_value = .35; L(s.outputs[0], k.inputs[0]); L(k.outputs[0], x.inputs[7]); tc = TINT.get(name); out_ = x.outputs[2]
    if tc:      # tint only where alpha says paint
        y = N('ShaderNodeMix'); y.data_type = 'RGBA'; y.blend_type = 'MULTIPLY'; L(out_, y.inputs[6]); y.inputs[7].default_value = (*tc, 1); y.inputs[0].default_value = 1
        if name in ('paintedWood', 'iron'): L(c.outputs[1], y.inputs[0])
        out_ = y.outputs[2]
    if name in ('straw', 'litter', 'cane'): L(c.outputs[1], p.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    L(out_, p.inputs['Base Color'])
    b = N('ShaderNodeNormalMap'); b.inputs[0].default_value = 1; L(n.outputs[0], b.inputs[1]); L(b.outputs[0], p.inputs['Normal']); p.inputs['Metallic'].default_value = META[name].get('metal', 0); return m
def mesh(verts, faces, uvs):
    me = bpy.data.meshes.new('m'); me.from_pydata(verts, [], faces); u = me.uv_layers.new(); 
    for i, l in enumerate(me.loops): u.data[i].uv = uvs[l.vertex_index]
    o = bpy.data.objects.new('m', me); S.collection.objects.link(o); return o
def aim(o, frm, to): o.location = frm; import mathutils; o.rotation_euler = (mathutils.Vector(to) - mathutils.Vector(frm)).to_track_quat('-Z', 'Y').to_euler()
files = []; base = mat('setts')
for it in items:
    name, _, k = it.partition(':'); k = k or KIND.get(name, 'b'); z = META[name]['size']; zv = META[name].get('sizeV', z); m = mat(name)
    if name in ('straw', 'litter') and k == 'g': u = mesh([(-6, -1, -.004), (6, -1, -.004), (6, 24, -.004), (-6, 24, -.004)], [(0, 1, 2, 3)], [(-6 / 3.2, 0), (6 / 3.2, 0), (6 / 3.2, 25 / 3.2), (-6 / 3.2, 25 / 3.2)]); u.data.materials.append(base)
    else: u = None
    if k in 'gs':
        q = 12 if k == 's' else 6; o = mesh([(-q, -1, 0), (q, -1, 0), (q, 24, 0), (-q, 24, 0)], [(0, 1, 2, 3)], [(-q / z, -1 / z), (q / z, -1 / z), (q / z, 24 / z), (-q / z, 24 / z)])
        aim(cam, (0, 0, 1.55 if k == 'g' else 5), (0, 2.6, 0) if k == 'g' else (0, 9, 0)); cam.data.lens = 28 if k == 'g' else 24; aim(sun, (-4, 5, 2.4), (0, 0, 0))
    elif k == 'w':
        o = mesh([(-4, 0, 0), (4, 0, 0), (4, 0, 6), (-4, 0, 6)], [(0, 1, 2, 3)], [(0, 0), (8 / z, 0), (8 / z, 6 / zv), (0, 6 / zv)]); d = 2.6 if z <= 1.5 else 4.6; aim(cam, (-1.2, -d, 1.6), (0.3, 0, 1.75)); cam.data.lens = 30; aim(sun, (-4, -1.7, 3.2), (0, 0, 0))
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=min(.5, z * .5)); o = bpy.context.object; bpy.ops.object.shade_smooth(); R = min(.5, z * .5)
        for l in o.data.uv_layers.active.data: l.uv = (l.uv[0] * 2 * round(math.pi * R / z * 1.0 + .49), l.uv[1] * max(1, round(math.pi * R / z + .3)))
        aim(cam, (0, -R * 3.4, R * .5), (0, 0, 0)); cam.data.lens = 50; aim(sun, (-3, -2.5, 2.5), (0, 0, 0))
    o.data.materials.append(m); S.render.filepath = f'{TMP}/{name}_{k}.jpg'; bpy.ops.render.render(write_still=True); files.append(S.render.filepath); bpy.data.objects.remove(o)
    if u: bpy.data.objects.remove(u)
json.dump([out, files], open(TMP + '/list_' + os.path.basename(out) + '.json', 'w'))
