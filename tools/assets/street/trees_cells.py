"""Renders the leaf atlas cells (sprays of modelled leaves, seen square on): colour, normal, alpha.
tools/assets/street/run.sh trees_cells.py [cell,...]   -> raw/street/trees/cell_<name>_{c,n}.png
CELLS is the single source of cell layout, also read by trees.py and trees_pack.py (text between the markers)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *
CELLS = dict(cleaf=(512, 512, .40, -.06), candle=(512, 512, .30, 0))
R = os.path.join(ROOT, 'raw/street/trees')
def imat(name, face, mode):
    """mode c: colour x soft occlusion, n: normal"""
    m = bpy.data.materials.new(name + face + mode); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new
    o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); mix = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); L(mix.outputs[0], o.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(e.outputs[0], mix.inputs[2])
    def tex(f, cs):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{R}/t_{name}_{f}.png', check_existing=True); t.image.colorspace_settings.name = cs; return t
    u = tex('u', 'sRGB'); d = tex('d', 'sRGB'); L(u.outputs[1], mix.inputs[0]); geo = N('ShaderNodeNewGeometry')
    if mode == 'c':
        ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .12; ao.samples = 8; mr = N('ShaderNodeMapRange'); L(ao.outputs[1], mr.inputs[0]); mr.inputs[3].default_value = .5; mr.inputs[4].default_value = 1.05
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(geo.outputs['Backfacing'], mx.inputs[0]); L(u.outputs[0], mx.inputs[6]); L(d.outputs[0], mx.inputs[7]); vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Color'
        m1 = N('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs[0].default_value = 1; L(mx.outputs[2], m1.inputs[6]); L(vc.outputs[0], m1.inputs[7]); L(m1.outputs[2], e.inputs[0]); L(mr.outputs[0], e.inputs[1])
    else:
        h = tex('h', 'Non-Color'); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .004; L(h.outputs[0], b.inputs['Height']); nrm(T, b.outputs[0], e.inputs[0])
    return m
def nrm(T, src, dst):
    N = T.nodes.new; L = T.links.new; v = N('ShaderNodeVectorTransform'); v.vector_type = 'NORMAL'; v.convert_from = 'WORLD'; v.convert_to = 'CAMERA'; L(src, v.inputs[0]); a = N('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = (.5, .5, -.5); a.inputs[2].default_value = (.5, .5, .5); L(v.outputs[0], a.inputs[0]); L(a.outputs[0], dst)
def solid(name, mode):
    m = bpy.data.materials.new(name + mode); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); T.links.new(e.outputs[0], o.inputs[0])
    if mode == 'c': vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Color'; T.links.new(vc.outputs[0], e.inputs[0])
    else: g = N('ShaderNodeNewGeometry'); nrm(T, g.outputs['Normal'], e.inputs[0])
    return m
OB = []   # (object, base material name)
rnd = random.Random(1)
def blade(kind, size, M, fold=.25, droop=.35, tint=1):
    """one leaf blade; texture square of side `size`; base at origin, tip +Y, face +Z; folded on the midrib, tip drooping"""
    n = 14; V, F, U = [], [], []; ph = rnd.random() * 6; w = rnd.uniform(.02, .05)
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = i / n - .5, j / n - .09; r = math.hypot(x, y); z = abs(x) * fold - droop * (max(0, y) ** 2) * .6 - droop * x * x * 1.1 + w * math.sin(9 * x + ph) * math.sin(7 * y + ph) * r; V.append(M @ Vector((x * size, y * size, z * size)))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1)); U.append(((i/n, j/n), ((i+1)/n, j/n), ((i+1)/n, (j+1)/n), (i/n, (j+1)/n)))
    t = rnd.uniform(.86, 1.14) * tint; o = mesh(V, F, 'x', (t * rnd.uniform(.92, 1.12), t, t * rnd.uniform(.85, 1.1)), U); OB.append((o, kind)); return o
def stick(pts, r0, r1, col): o = tube(pts, lambda t: r0 + (r1 - r0) * t, 7, 'x', col); OB.append((o, 'stick'))
def stem(pts, r0, r1):
    P = spline(pts, 10); stick(P, r0, r1, '#6b5a40'); return lambda y: min(P, key=lambda p: abs(p.y - y)).copy()
def basis(d, up):
    y = d.normalized(); x = y.cross(up).normalized(); z = x.cross(y); return Matrix((x, y, z)).transposed().to_4x4()
def planeleaf(p, d, size, pet, under=False, spread=.45):
    d = d.normalized(); e = p + d * pet + Vector((0, 0, rnd.uniform(-.01, .03))); stick(spline([p, (p + e) / 2 + Vector((0, 0, .008)), e], 4), .0016, .0011, '#8a8a4a')
    up = Vector((rnd.gauss(0, spread), rnd.gauss(0, spread), -1 if under else 1)); dd = (d + Vector((rnd.gauss(0, .25), rnd.gauss(0, .25), rnd.gauss(-.1, .2)))).normalized(); blade(rnd.choice(['pa', 'pb', 'pc']), size, Matrix.Translation(e) @ basis(dd, up), rnd.uniform(.05, .35), rnd.uniform(.1, .6))
def planeshoot(a, b, n, size=.17, under=False, th=.0025, tip=True, sag=.03):
    a, b = Vector(a), Vector(b); d = b - a; q = Vector((-d.y, d.x, 0)).normalized(); P = spline([a, a.lerp(b, .5) + q * rnd.uniform(-1, 1) * d.length * .06 + Vector((0, 0, sag)), b], 6); stick(P, th, .0014, '#6b5a3a')
    for i in range(n):
        t = .12 + .88 * (i + rnd.uniform(0, .5)) / n; p = P[min(len(P) - 1, int(t * (len(P) - 1)))]; s = 1 if i % 2 else -1; an = rnd.uniform(.5, 1.15) * s; dr = d.normalized() * math.cos(an) + q * math.sin(an); planeleaf(p, dr, size * rnd.uniform(.7, 1.1) * (1 - .35 * t * (rnd.random() < .5)), rnd.uniform(.03, .055), under)
    if tip: planeleaf(P[-1], d, size * rnd.uniform(.55, .9), .025, under)
def chestleaf(p, d, L, pet, under=False):
    d = d.normalized(); e = p + d * pet + Vector((0, 0, rnd.uniform(0, .03))); stick(spline([p, (p + e) / 2 + Vector((0, 0, .015)), e], 4), .0026, .002, '#6f8038')
    n = rnd.choice([5, 7, 7]); B = basis(d + Vector((0, 0, rnd.uniform(-.25, .15))), Vector((rnd.gauss(0, .3), rnd.gauss(0, .3), -1 if under else 1))); B = Matrix.Translation(e) @ B
    for i in range(n):
        k = i - (n - 1) / 2; an = -k * (.66 if n == 7 else .74) + rnd.gauss(0, .05); s = L * (1 - .055 * abs(k) ** 1.6) * rnd.uniform(.94, 1.06); blade('ca', s, B @ Matrix.Rotation(an, 4, 'Z') @ Matrix.Rotation(-.18 - .1 * rnd.random(), 4, 'X') @ Matrix.Translation((0, .06 * s, 0)), .35, rnd.uniform(.3, .8), rnd.uniform(.95, 1.05))
def candle(p, d, L, k=1.):
    d = d.normalized(); stick([p, p + d * L], .003, .0012, '#7a8242'); q = d.orthogonal().normalized(); w = d.cross(q)
    for i in range(int(230 * k)):
        t = rnd.random() ** .8; a = rnd.random() * tau; r = .034 * (1 - t) ** .7 + .006; r *= rnd.uniform(.3, 1); c = rnd.choice(['#b5a888', '#a8946c', '#86683f', '#6f5231', '#66743a', '#c2b8a0', '#8f6b48', '#74823f']); o = sphere(rnd.uniform(.002, .0042), p + d * (L * (.12 + .88 * t)) + (q * math.cos(a) + w * math.sin(a)) * r, 8, 'x', c, (1, rnd.uniform(.6, 1.3), 1)); OB.append((o, 'stick'))
def build(name):
    V = Vector
    if name in ('p1', 'p2', 'p3', 'p4'):
        c = dict(p1=(4, .17), p2=(3, .185), p3=(6, .145), p4=(4, .165))[name]; planeshoot((0, .0, 0), (.02 * rnd.uniform(-1, 1), .25, .01), c[0], c[1], name == 'p4')
    elif name == 'c1': [chestleaf(V((0, .06 + .015 * i, .01 * i)), V((math.sin(a), math.cos(a), 0)), L, pt) for i, (a, L, pt) in enumerate([(-1.0, .15, .09), (.95, .145, .085), (.02, .165, .15)])]; stick([V((0, 0, 0)), V((0, .09, .03))], .005, .004, '#6b5a40')
    elif name == 'cleaf': chestleaf(V((0, 0, 0)), V((0, 1, 0)), .17, .012)
    elif name == 'candle': candle(V((0, .004, 0)), V((0, 1, 0)), .235)
    elif name == 'balls':
        stick(spline([(0, .35, 0), (.004, .2, 0), (-.004, .05, 0)], 6), .0012, .001, '#8a7a4a')
        for y, r in ((.19, .0125), (.045, .0145)):
            o = sphere(r, (0, y, 0), 20, 'x', '#7f8440'); OB.append((o, 'stick'))
            for k in range(150): v = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); s = V((0, y, 0)) + v * r; stick([s, s + v * .0035], .0009, .0003, rnd.choice(['#8f8a4a', '#74602f', '#a39a58']))
    elif name == 'pmed':
        at = stem([(0, 0, 0), (.02, .25, .02), (-.01, .5, 0)], .005, .002)
        for y, a, l, n in ((.09, -1.1, .22, 3), (.13, 1.1, .22, 3), (.21, -.8, .24, 4), (.27, .8, .23, 4), (.36, -.7, .19, 3), (.41, .65, .17, 3), (.48, .05, .12, 3)): planeshoot(at(y), (math.sin(a) * l, y + math.cos(a) * l, rnd.uniform(-.05, .06)), n, .165, rnd.random() < .15)
    elif name == 'pmass':
        at = stem([(0, 0, 0), (.04, .4, .02), (-.02, .9, 0)], .011, .003)
        for i in range(20):
            y = .10 + .8 * i / 19; a = (-1 if i % 2 else 1) * rnd.uniform(.35, 1.35) * (1 - .35 * i / 19); l = rnd.uniform(.2, .5) * (1.1 - .4 * i / 19); planeshoot(at(y), (math.sin(a) * l, y + math.cos(a) * l * .8, rnd.uniform(-.15, .15)), 4, .165, rnd.random() < .15)
    elif name == 'cmass':
        at = stem([(0, 0, 0), (-.04, .4, .02), (.02, .8, 0)], .013, .005)
        for i in range(27):
            y = .16 + .62 * i / 26; a = (-1 if i % 2 else 1) * rnd.uniform(.2, 1.45) * (1 - .4 * i / 26); l = rnd.uniform(.05, .34) * (1.1 - .4 * i / 26); q = V((math.sin(a) * l, y + math.cos(a) * l * .7, rnd.uniform(-.12, .12))); stick([at(y), q], .005, .003, '#6b5a40'); chestleaf(q, V((math.sin(a), math.cos(a), 0)), rnd.uniform(.14, .19), rnd.uniform(.06, .13), rnd.random() < .12)
def cam(w, h, px, py):
    S = bpy.context.scene; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = w; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.location = (0, h / 2, 5); S.render.resolution_x, S.render.resolution_y = px, py
def setrender(mode, spp=24):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = spp; S.cycles.use_denoising = False; S.cycles.transparent_max_bounces = 64; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard' if mode == 'c' else 'Raw'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '8'; S.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    if not S.world: S.world = bpy.data.worlds.new('w')
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(x, 'use', x.type == 'METAL') for x in p.devices]; S.cycles.device = 'GPU'
    except Exception as e: print('CPU', e)
if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--') + 1:]; only = only[0].split(',') if only else list(CELLS)
    for name in only:
        reset(); OB.clear(); rnd.seed(name + '7'); random.seed(name); w, h, m, y0 = CELLS[name]; build(name); cam(m, m, w * 2, h * 2); bpy.context.scene.camera.location.y += y0
        for mode in 'c':
            setrender(mode); mats = {k: (solid(k, mode) if k == 'stick' else imat(k, '', mode)) for k in {b for _, b in OB}}
            for o, b in OB: o.data.materials[0] = mats[b]
            bpy.context.scene.render.filepath = f'{R}/cell_{name}_{mode}.png'; bpy.ops.render.render(write_still=True)
        print('RENDER', name, len(OB))
