"""Builds and looks at the inside of Saint-Paul-Saint-Louis.   blender -b ... --python build.py -- [look|bake] [samples] [size] [views]
look: pictures only, raw/m4/paul_*.png. bake: raw/m4/paul/paul_raw.glb, light_{day,gas}.npy, raw.npz, places.json; then tools/assets/temple/{light,slim}.py raw/m4/paul paul, and tools/pack-glb.mjs"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NAME = os.environ.get('CHURCH', 'paul')      # another church on the same tools: its module in ../NAME/NAME.py
if NAME == 'paul': from fit import *
else: sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', NAME)); import importlib; globals().update({k: v for k, v in vars(importlib.import_module(NAME)).items() if not k.startswith('__')})
import things, time
ARG = sys.argv[sys.argv.index('--') + 1:]; N = int(ARG[1]) if len(ARG) > 1 else 24; SZ = int(ARG[2]) if len(ARG) > 2 else 800; ONLY = ARG[3].split(',') if len(ARG) > 3 else None
MODE = ARG[0]; OUT = os.path.join(ROOT, 'raw/m4/' + NAME if MODE == 'bake' else 'raw/m4'); os.makedirs(OUT, exist_ok=True); T0 = time.time(); log = lambda *a: print('NODE', round(time.time() - T0), *a, flush=True)
flat_ = lambda x: list(lib._flat(x))
reset(); S = bpy.context.scene
def wrapped(l):
    """coordinates in metres for the stuffs; old church wood and brass are browner than new"""
    for o in l:
        if o.get('done'): continue
        lib._boxuv(o.data); k = {'oakwork': (.40, .50, .62), 'strawwork': (.72, .72, .70), 'brass': (.62, .68, .80)}.get(o.data.materials[0].name if o.data.materials else '')
        if k: c = o.data.color_attributes['Color'].data; a = np.empty(len(c) * 4, 'f'); c.foreach_get('color', a); a = a.reshape(-1, 4); a[:, :3] *= k; c.foreach_set('color', a.ravel())
    return l
room = join(wrapped(flat_(great())), 'room'); log('room', tris(room))
C_ = sys.modules['church']; C_.wrapped, C_.join_ = wrapped, join
P = flat_(carved()); log('carved'); P += flat_(organ_()); log('organ'); P += flat_(furnish()); log('furniture'); P += flat_(leading())
parts = [[]]; n_ = 0       # in pieces: Cycles can light no more than a million corners at once
for o in wrapped(P):
    if n_ + len(o.data.loops) > 900000: parts.append([]); n_ = 0
    parts[-1].append(o); n_ += len(o.data.loops)
works = [join(l, f'work_{i}' if i else 'work') for i, l in enumerate(parts)]; log('work', [tris(o) for o in works]); G = glass(); panes_ = {k: join(flat_(v), 'pane_' + k) for k, v in G.items()}
kept = {room, *works, *panes_.values()}
for o in list(S.collection.objects):
    if o not in kept: bpy.data.objects.remove(o)
S.render.engine = 'CYCLES'; S.cycles.samples = N; S.cycles.max_bounces = 10; S.cycles.diffuse_bounces = 9; S.cycles.sample_clamp_indirect = .6; S.cycles.use_denoising = MODE == 'look'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print('no gpu', e)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = 0
for m in bpy.data.materials:
    if m.name == 'pane': continue
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Color'; d = t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(c.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0])
def glow(name, col, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; t.links.new(e.outputs[0], o.inputs[0]); return m
for k, o in panes_.items():
    sunny = k.endswith(globals().get('SUN_SIDE', '_e')) or k in ('drum', 'apse') and NAME == 'paul'; o.data.materials.clear(); o.data.materials.append(glow('day_' + k, (1, .95, .86) if sunny else (.88, .95, 1), 1.6 if sunny else 1.0)); o.visible_shadow = False
lamps = []
for x, y, z, k in things.FLAMES:
    l = bpy.data.lights.new('l', 'POINT'); l.color = (1, .52, .20); l.energy = 2.6; l.shadow_soft_size = .015; o = bpy.data.objects.new('l', l); o.location = (x, y, z + .025); S.collection.objects.link(o); lamps.append(o)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; S.render.resolution_x = S.render.resolution_y = SZ; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = 1.1
V = {'hole': ((0, 2.5, 1.8), (-7, -4.6, 11), 60), 'corner': ((0, 0, 1.8), (5, 5, 18), 45), 'nave': ((0, Y0 + 2.6, 1.65), (0, 6, 6.0), 88), 'dome': ((0, -3.4, 1.6), (0, 1.0, 16), 100), 'back': ((0, 2.5, 1.8), (0, Y0, 6.0), 88), 'side': ((-2.6, Y0 + 7, 1.65), (9, -8, 3.6), 85), 'altar': ((0, -2, 1.7), (0, 13, 5), 75), 'trans': ((-3, -3.5, 1.7), (9, 1.5, 5.2), 85)}
V = globals().get('VIEWS', V)
for k, (a, b, f) in V.items():
    if MODE == 'bake' or ONLY and k not in ONLY: continue
    cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(f); S.render.filepath = f'{OUT}/{NAME}_{k}.png'; bpy.ops.render.render(write_still=True); log('look', k)
def show(day):
    for o in panes_.values(): o.hide_render = not day
    for o in lamps: o.hide_render = day
if MODE == 'bake':
    json.dump({'gas': [], 'candles': things.FLAMES, 'windows': {k: [round(float(q), 3) for q in np.concatenate([np.array(o.bound_box).min(0), np.array(o.bound_box).max(0)])] for k, o in panes_.items()}}, open(OUT + '/places.json', 'w'))
    # a grid of tiny boxes that catch the light from six sides: what falls on people and on things that move
    X0, Y0_, NX, NY = globals().get('GRID', (-10.0, -23.0, 21, 38)); HZ = (.35, 1.15, 1.95); up_from = globals().get('STEP_Y', A); V, F = [], []
    for h in HZ:
        for j in range(NY):
            for i in range(NX):
                c = Vector((X0 + i, Y0_ + j, h + (.34 if Y0_ + j > up_from else 0)))
                for ax in range(3):
                    for sg in (1, -1): n = Vector([sg * (k == ax) for k in range(3)]); u = Vector([float(k == (ax + 1) % 3) for k in range(3)]); w = n.cross(u); b = len(V); V += [c + n * .02 + u * a_ * .02 + w * b_ * .02 for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F.append((b, b + 1, b + 2, b + 3))
    grid = mesh(V, F, 'grid', (.5, .5, .5), [((0, 0), (1, 0), (1, 1), (0, 1))] * len(F), smooth=False)
    m = bpy.data.materials['grid']; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); t.links.new(t.nodes.new('ShaderNodeBsdfDiffuse').outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for k in ('visible_diffuse', 'visible_shadow', 'visible_glossy', 'visible_camera', 'visible_transmission'): setattr(grid, k, False)
    # second unwrap of the great surfaces for their light pictures
    bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room; l = room.data.uv_layers.new(name='UV1'); room.data.uv_layers.active = l; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=2.5 / SZ, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); log('unwrapped')
    for m in room.data.materials: q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.name = 'bake'; m.node_tree.nodes.active = q; q.select = True
    bk = S.render.bake; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 6
    def one(o):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    raw = {}
    for day in (True, False):
        show(day); k = 'day' if day else 'gas'; im = bpy.data.images.new(k, SZ, SZ, float_buffer=True, alpha=False)
        for m in room.data.materials: m.node_tree.nodes['bake'].image = im
        S.cycles.samples = N; one(room); bk.target = 'IMAGE_TEXTURES'; bpy.ops.object.bake(type='DIFFUSE'); a_ = np.empty(SZ * SZ * 4, 'f'); im.pixels.foreach_get(a_); np.save(f'{OUT}/light_{k}.npy', a_.reshape(SZ, SZ, 4)[::-1, :, :3].astype('f2')); log('light on walls', k)
        for o, nm in (*((w_, w_.name) for w_ in works), (grid, 'grid')):
            at = o.data.color_attributes.new('_COAT' + k.upper(), 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; S.cycles.samples = N if nm == 'grid' else N // 2; one(o); bk.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE'); a_ = np.empty(len(o.data.vertices) * 4, 'f'); at.data.foreach_get('color', a_); a_ = a_.reshape(-1, 4)[:, :3]; 
            if nm != 'grid':      # a corner far brighter than all its neighbours is grain, not light
                E = np.empty(len(o.data.edges) * 2, 'i'); o.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); l_ = a_.sum(1); m_ = np.zeros(len(l_), 'f'); np.maximum.at(m_, E[:, 0], l_[E[:, 1]]); np.maximum.at(m_, E[:, 1], l_[E[:, 0]]); s_ = np.zeros(len(l_), 'f'); c_ = np.zeros(len(l_), 'f'); [(np.add.at(s_, E[:, p], l_[E[:, 1 - p]]), np.add.at(c_, E[:, p], 1)) for p in (0, 1)]; m_ = np.minimum(m_, 1.8 * s_ / np.maximum(c_, 1)); a_ = a_ * np.minimum(1, np.maximum(m_, 1e-5) / np.maximum(l_, 1e-5))[:, None]
                q_ = np.concatenate([E, E[:, ::-1]]); q_ = q_[np.argsort(l_[q_[:, 1]], kind='stable')]; best = np.arange(len(l_)); best[q_[:, 0]] = q_[:, 1]; hid = l_ < .22 * l_[best]; a_[hid] = a_[best[hid]] * .6      # corners sunk into a wall take light from their brightest neighbour, or a black rim shows
            raw[nm, k] = a_; log('light on', nm, k, a_.mean(0), np.percentile(a_, 99))
    np.savez(f'{OUT}/raw.npz', gridday=raw['grid', 'day'], gridgas=raw['grid', 'gas'], dims=np.array([X0, Y0_, NX, NY, *HZ]))
    # store as roots of the share of a fixed top level
    for k in ('day', 'gas'): raw['work', k] = np.concatenate([raw[w_.name, k] for w_ in works])
    TOP = {'day': float(np.percentile(raw['work', 'day'], 99.7)), 'gas': float(np.percentile(raw['work', 'gas'], 99.5))}; J = json.load(open(OUT + '/places.json')); J['top'] = TOP; json.dump(J, open(OUT + '/places.json', 'w'))
    for k in ('day', 'gas'):
        a_ = np.sqrt(np.clip(raw['work', k] / TOP[k], 0, 1)); i_ = 0
        for w_ in works: m_ = len(w_.data.vertices); w_.data.color_attributes['_COAT' + k.upper()].data.foreach_set('color', np.concatenate([a_[i_:i_ + m_], np.ones((m_, 1), 'f')], 1).ravel()); i_ += m_
    bpy.data.objects.remove(grid)
    for o in (room, *works, *panes_.values()):
        o.data.color_attributes.active_color = o.data.color_attributes['Color']; o.data.color_attributes.render_color_index = 0; o.select_set(True)
    for o in panes_.values(): o.data.materials[0].name = 'pane'
    p = OUT + '/' + NAME + '_raw.glb'; bpy.ops.object.select_all(action='SELECT'); [o.select_set(o in kept) for o in S.collection.objects]
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=True, export_animations=False, export_image_format='NONE'); print('EXPORT', p, os.path.getsize(p) // 1024, 'kB')
