"""Preview renders of a GLB with stand-in materials (Cycles, daylight).
blender -b --factory-startup --python look.py -- in.glb out.jpg [--nodes a,b] [--az 30] [--el 12] [--dist auto|m] [--at x,y,z] [--size 900x900] [--fov 40] [--spp 64] [--night] [--grid 0.8] [--noground]
Nodes named *_L1.. are hidden unless asked for. --grid spreads the nodes in a row, that many metres apart. az 0 looks at the front (+Y in Blender, -Z in three)."""
import bpy, sys, math, os, argparse
from mathutils import Vector
import numpy as np
sys.path.insert(0, os.path.dirname(__file__)); from lib import ROOT, lin
a = argparse.ArgumentParser(); a.add_argument('glb', nargs='+'); a.add_argument('out')
for k, d in dict(nodes='', az=30., el=12., dist=0., at='', size='900x900', fov=40., spp=64, grid=0., sun='-50,48').items(): a.add_argument('--' + k, default=d, type=type(d))
for k in ('night', 'noground', 'clay'): a.add_argument('--' + k, action='store_true')
A = a.parse_args(sys.argv[sys.argv.index('--') + 1:]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
for g in A.glb: bpy.ops.import_scene.gltf(filepath=os.path.abspath(g))
want = [n for n in A.nodes.split(',') if n]; obs = []
for o in list(S.objects):
    if o.type != 'MESH' or (want and o.name not in want) or (not want and o.name[-3:-1] == '_L'): bpy.data.objects.remove(o); continue
    obs.append(o)
if want: obs.sort(key=lambda o: want.index(o.name))
if A.grid:
    for i, o in enumerate(obs): o.location.x -= (i - (len(obs) - 1) / 2) * A.grid
# name: colour, roughness, metal, bump strength, noise scale
P = dict(iron=(.6,.55,0,.15,60), castiron=(.6,.55,0,.15,60), paintedWood=(.75,.5,0,.2,40), wood=((.32,.17,.08),.5,0,.3,30), bronze=((.13,.16,.12),.5,.6,.3,8), gilt=((.9,.6,.2),.28,1,.1,20), brass=((.75,.5,.2),.3,1,.05,30), zinc=((.42,.44,.46),.45,.8,.1,10), marble=((.75,.73,.7),.3,0,.02,6), limestone=((.42,.38,.31),.85,0,.4,12), granite=((.3,.29,.29),.75,0,.4,60), glass=(1,.03,0,0,1), cloth=(.8,.9,0,.3,200), leather=(.5,.45,0,.3,60), china=((.85,.84,.8),.12,0,0,1), enamel=(.9,.15,0,.02,10), paper=(.9,.8,0,.1,30), leaf=(.8,.5,0,0,1), bark=((.35,.31,.24),.9,0,.6,14), rattan=((.55,.38,.18),.55,0,.3,90), liquid=(1,.02,0,0,1), mirror=((.9,.9,.9),.03,1,0,1), velvet=(.7,.9,0,.2,90), soil=((.12,.09,.06),.95,0,.8,20))
SET = {k: k for k in 'bronze gilt marble iron paintedWood oak canvas cane wicker straw leather limestone granite zinc bark plaster'.split()}; SET.update(varnish='paintedWood', brass='gilt', soil='gravel', velvet='wool', cloth='cotton')
P.update(varnish=(.75,.22,0,.05,30), oak=((.32,.2,.1),.5,0,.2,30), canvas=(.75,.9,0,.2,300), nickel=((.8,.79,.76),.18,1,0,1), steel=((.5,.5,.5),.3,1,0,1), veg=(1,.5,0,.1,60), slate=((.2,.2,.22),.5,0,.1,30), cream=(.9,.7,0,0,1), ash=(1,.95,0,.3,200), cane=((.55,.38,.18),.55,0,.3,90), straw=((.6,.45,.2),.7,0,.3,90), wicker=((.4,.27,.13),.6,0,.3,90), lampglass=(1,.05,0,0,1), enamel=(.95,.12,0,0,1))
import json; SZ = json.load(open(os.path.join(ROOT, 'public/tex/sets.json')))
ATL = dict(posters='posters.webp', signs='signs.webp', leaves='leaves.webp')
def setup(m):
    n = m.name.split('.')[0]; m.use_nodes = True; T = m.node_tree; T.nodes.clear(); L = T.links.new; N = T.nodes.new
    out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Color'
    if A.clay: b.inputs['Base Color'].default_value = (.5,.5,.5,1); return
    if n in ('flame', 'mantle'):
        b.inputs['Emission Color'].default_value = (1,.62,.25,1); b.inputs['Emission Strength'].default_value = 30 if A.night else 3; return
    f = os.path.join(ROOT, 'public/tex', ATL.get(n, '?')); c, r, me, bu, sc = P.get(n, (.6,.6,0,.1,20)); mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; L(vc.outputs[0], mul.inputs[6])
    if os.path.exists(f):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); uv = N('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; fl = N('ShaderNodeMapping'); fl.inputs['Scale'].default_value = (1, -1, 1); fl.inputs['Location'].default_value = (0, 1, 0); L(uv.outputs[0], fl.inputs[0]); L(fl.outputs[0], t.inputs[0]); L(t.outputs[0], mul.inputs[7]); L(mul.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
        if n in ('leaves',):
            L(t.outputs[1], b.inputs['Alpha']); tr = N('ShaderNodeBsdfTranslucent'); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; L(mul.outputs[2], tr.inputs[0]); mt = N('ShaderNodeMixShader'); tp = N('ShaderNodeBsdfTransparent'); g = N('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; L(t.outputs[1], g.inputs[0]); L(g.outputs[0], mt.inputs[0]); L(tp.outputs[0], mt.inputs[1]); b2 = b; T.links.remove(b.inputs['Alpha'].links[0]); L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], mt.inputs[2]); L(mt.outputs[0], out.inputs[0])
        if n == 'signs': mt = N('ShaderNodeMixShader'); tp = N('ShaderNodeBsdfTransparent'); L(t.outputs[1], mt.inputs[0]); L(tp.outputs[0], mt.inputs[1]); L(b.outputs[0], mt.inputs[2]); L(mt.outputs[0], out.inputs[0])
        return
    mul.inputs[7].default_value = (c, c, c, 1) if isinstance(c, (int, float)) else (*c, 1)
    st = SET.get(n)
    if st:
        k = SZ[st]['size']; uv = N('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; mp = N('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs[3].default_value = 1 / k; L(uv.outputs[0], mp.inputs[0]); im = {}
        for q in 'cn': im[q] = N('ShaderNodeTexImage'); im[q].image = bpy.data.images.load(os.path.join(ROOT, 'public/tex', st, q + '.webp')); L(mp.outputs[0], im[q].inputs[0])
        im['n'].image.colorspace_settings.name = 'Non-Color'; nm = N('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; L(im['n'].outputs[0], nm.inputs[1]); L(im['c'].outputs[0], mul.inputs[7]); bu = 0
        if n == 'brass': hs = N('ShaderNodeMix'); hs.data_type = 'RGBA'; hs.blend_type = 'MULTIPLY'; hs.inputs[0].default_value = 1; hs.inputs[7].default_value = (.8,.68,.45,1); L(im['c'].outputs[0], hs.inputs[6]); L(hs.outputs[2], mul.inputs[7])
        L(nm.outputs[0], b.inputs['Normal'])
    no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = sc; no.inputs['Detail'].default_value = 6; tc = N('ShaderNodeTexCoord'); L(tc.outputs['Object'], no.inputs[0])
    d = N('ShaderNodeMix'); d.data_type = 'RGBA'; d.inputs[7].default_value = (0,0,0,1)   # grime from alpha
    mr = N('ShaderNodeMapRange'); L(vc.outputs[1], mr.inputs[0]); mr.inputs[1].default_value = .15; mr.inputs[2].default_value = .95; mr.inputs[3].default_value = .8; mr.inputs[4].default_value = 0; L(mr.outputs[0], d.inputs[0]); L(mul.outputs[2], d.inputs[6]); d.inputs[7].default_value = (.03,.026,.02,1)
    L(d.outputs[2], b.inputs['Base Color']); b.inputs['Metallic'].default_value = me
    rr = N('ShaderNodeMapRange'); L(no.outputs[0], rr.inputs[0]); rr.inputs[1].default_value = .3; rr.inputs[2].default_value = .7; rr.inputs[3].default_value = max(0, r - .08); rr.inputs[4].default_value = min(1, r + .12); L(rr.outputs[0], b.inputs['Roughness'])
    if bu: bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bu; bp.inputs['Distance'].default_value = .002; L(no.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    if n in ('glass', 'liquid', 'lampglass'):
        b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.45 if n != 'liquid' else 1.33; b.inputs['Roughness'].default_value = .02
        for l in list(b.inputs['Roughness'].links): T.links.remove(l)
        for l in list(b.inputs['Base Color'].links): T.links.remove(l)
        L(vc.outputs[0], b.inputs['Base Color'])
for m in bpy.data.materials: setup(m)
bpy.context.view_layer.update(); W = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]; lo = Vector([min(v[i] for v in W) for i in range(3)]); hi = Vector([max(v[i] for v in W) for i in range(3)]); mid = (lo + hi) / 2; rad = (hi - lo).length / 2
if A.at: x, y, z = map(float, A.at.split(',')); mid = Vector((x, y, z))
w, h = map(int, A.size.split('x')); cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co; cam.sensor_fit = 'VERTICAL' if h >= w else 'HORIZONTAL'
cam.sensor_fit = 'AUTO'; cam.angle = math.radians(A.fov); cam.clip_start = .01; cam.clip_end = 2000
az, el = math.radians(A.az), math.radians(A.el); d = A.dist or rad / math.sin(cam.angle / 2) * .92 * max(1, 1); v = Vector((math.sin(-az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); co.location = mid + v * d; co.location.z = max(co.location.z, .03) if not A.noground else co.location.z
co.rotation_euler = (mid - co.location).to_track_quat('-Z', 'Y').to_euler()
if not A.noground:
    me = bpy.data.meshes.new('g'); me.from_pydata([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)], [], [(0,1,2,3)]); g = bpy.data.objects.new('g', me); S.collection.objects.link(g); m = bpy.data.materials.new('ground'); m.use_nodes = True; m.node_tree.nodes.get('Principled BSDF' ) and None
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Base Color'].default_value = (.17,.165,.155,1); n.inputs['Roughness'].default_value = .85
    me.materials.append(m)
wd = bpy.data.worlds.new('w'); S.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
if A.night: bg.inputs[0].default_value = (.01,.015,.03,1); bg.inputs[1].default_value = 1
else:
    sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'; saz, sel = map(float, A.sun.split(',')); sk.sun_elevation = math.radians(sel); sk.sun_rotation = math.radians(180 - saz); sk.sun_disc = False; nt.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .22
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; l.angle = .01; l.color = (1,.93,.82); lo_ = bpy.data.objects.new('s', l); S.collection.objects.link(lo_); sa = math.radians(saz) ; sv = Vector((math.sin(-sa) * math.cos(math.radians(sel)), math.cos(sa) * math.cos(math.radians(sel)), math.sin(math.radians(sel)))); lo_.rotation_euler = (-sv).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = A.spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 10; S.cycles.transparent_max_bounces = 24
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(x, 'use', x.type == 'METAL') for x in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print('CPU', e)
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [] else S.view_settings.look; S.view_settings.exposure = .3
S.render.resolution_x, S.render.resolution_y = w, h; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 90; S.render.filepath = os.path.abspath(A.out); bpy.ops.render.render(write_still=True); print('RENDER', A.out, [o.name for o in obs])
