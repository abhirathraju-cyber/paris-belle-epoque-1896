"""Builds, lights and bakes the room.   blender -b ... --python build.py -- [look|bake] [samples] [size]
look: a quick picture only. bake: raw/m3/temple_room.glb, light_{day,gas}.png, places.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from things import *; import things
A = sys.argv[sys.argv.index('--') + 1:]; MODE = A[0] if A else 'look'; N = int(A[1]) if len(A) > 1 else 32; SZ = int(A[2]) if len(A) > 2 else 1024; OUT = os.path.join(ROOT, 'raw/m3'); os.makedirs(OUT, exist_ok=True)
import time; T0 = time.time(); log = lambda *a: print('NODE', round(time.time() - T0), *a, flush=True)
reset(); S = bpy.context.scene
big = rotunda() + dome() + entablature() + chancel() + chapel(90) + chapel(270) + floors() + porch()
for o in big: lib._boxuv(o.data)
room = join(big, 'room'); log('room', tris(room))
P = around(lambda: [wrap(o, ring) for o in lib._flat([[move(q, (s * 1.47, 0, 0)) for q in lib._flat(pilaster())] for s in (-1, 1)])], (45, 135, 225, 315)); log('pilasters')
P += around(lambda: [wrap(o, ring) for o in lib._flat(great_arch())], (0, 90, 180, 270)); P += around(lambda: [wrap(o, ring) for o in lib._flat(diagonal())], (45, 135, 225, 315)); log('arches'); P += cornice() + dome_work(); log('dome')
P += oval_work(CH, CZ, 5.9, CH_H, 0, True) + oval_work(CP, PZ, 5.6, CP_H, 90, False) + oval_work(CP, PZ, 5.6, CP_H, 270, False)
GAS = [((R - .55) * math.sin(math.radians(q)), (R - .55) * math.cos(math.radians(q)), 2.75) for q in (45 + 13.2, 135 - 13.2, 135 + 13.2, 225 - 13.2, 225 + 13.2, 315 - 13.2, 315 + 13.2)]
for p in GAS: P += bracket(*p)
a = math.radians(45 - 13.2); P += [move(o, (( R - .14) * math.sin(a), (R - .14) * math.cos(a), 0), (0, 0, -a)) for o in lib._flat(pulpit())]; P += loft() + entrance() + table() + lead() + furniture()
for o in P: lib._boxuv(o.data)
work = join(P, 'work'); log('work', tris(work)); G = panes(); glass = {k: join(v[0], 'pane_' + k) for k, v in G.items()}
keep = {room, work, *glass.values()}
for o in list(S.collection.objects):
    if o not in keep: bpy.data.objects.remove(o)
# ---------------------------------------------------------------- light
json.dump({'gas': GAS, 'candles': things.FLAMES, 'windows': {k: [round(float(q), 3) for q in np.concatenate([np.array(o.bound_box).min(0), np.array(o.bound_box).max(0)])] for k, o in glass.items()}}, open(OUT + '/places.json', 'w'))
S.render.engine = 'CYCLES'; S.cycles.samples = N; S.cycles.max_bounces = 10; S.cycles.diffuse_bounces = 9; S.cycles.sample_clamp_indirect = .6; S.cycles.sample_clamp_direct = 0; S.cycles.use_denoising = MODE == 'look'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print('Error no gpu', e)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = 0
img = None
for m in bpy.data.materials:
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); o_ = o
    if m.name == 'pane': continue
    c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Color'; d = t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(c.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0])
def glow(name, col, k): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; t.links.new(e.outputs[0], o.inputs[0]); return m
for k, o in glass.items(): o.data.materials[0] = glow('day_' + k, (.93, .98, 1.0) if k != 'door' else (1, .95, .85), G[k][1] * (6 if MODE == 'x' else 1)); o.visible_shadow = False
lamps = []
def lamp(p, w, col, r=.04): l = bpy.data.lights.new('l', 'POINT'); l.color = col; l.energy = w; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = p; S.collection.objects.link(o); lamps.append(o)
for p in GAS: lamp((p[0], p[1], p[2] + .05), 22, (1, .60, .28), .08)
for x, y, z, k in things.FLAMES: lamp((x, y, z + .025), 2.6, (1, .52, .20), .015)
def show(day):
    for o in glass.values(): o.hide_render = not day
    for o in lamps: o.hide_render = day
if MODE == 'look':
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; S.render.resolution_x, S.render.resolution_y = 960, 960; S.view_settings.view_transform = 'AgX'
    V = {'choir': ((0, -5.2, 1.65), (0, 9, 4.2), 88), 'up': ((0, -3.5, 1.6), (0, 1.2, 12), 100), 'north': ((0, 5.2, 2.2), (0, -9, 4.2), 88), 'side': ((-3.6, -2.6, 1.65), (5.5, 3.6, 3.6), 80)}
    for day in (True, False):
        show(day); S.view_settings.exposure = 3.6 if day else 1.6
        for k, (a, b, f) in V.items():
            if not day and k in ('up', 'north'): continue
            cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(f); S.render.filepath = f'{OUT}/look_{k}{"" if day else "_gas"}.png'; bpy.ops.render.render(write_still=True); log('look', k, day)

if MODE == 'bake':
    # a grid of tiny boxes that catch the light from six sides: what falls on people and on things that move
    X0, Y0_, NX, NY, HZ = -8.0, -12.0, 17, 27, (.35, 1.15, 1.95); V, F = [], []
    for h in HZ:
        for j in range(NY):
            for i in range(NX):
                c = Vector((X0 + i, Y0_ + j, h + (CZ if Y0_ + j > 6.6 else PZ if abs(X0 + i) > 6.4 else 0)))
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
        for o, nm in ((work, 'work'), (grid, 'grid')):
            at = o.data.color_attributes.new('_COAT' + k.upper(), 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; S.cycles.samples = N if nm == 'grid' else N // 2; one(o); bk.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE'); a_ = np.empty(len(o.data.vertices) * 4, 'f'); at.data.foreach_get('color', a_); a_ = a_.reshape(-1, 4)[:, :3]; 
            if nm == 'work':      # a corner far brighter than all its neighbours is grain, not light
                E = np.empty(len(o.data.edges) * 2, 'i'); o.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); l_ = a_.sum(1); m_ = np.zeros(len(l_), 'f'); np.maximum.at(m_, E[:, 0], l_[E[:, 1]]); np.maximum.at(m_, E[:, 1], l_[E[:, 0]]); s_ = np.zeros(len(l_), 'f'); c_ = np.zeros(len(l_), 'f'); [(np.add.at(s_, E[:, p], l_[E[:, 1 - p]]), np.add.at(c_, E[:, p], 1)) for p in (0, 1)]; m_ = np.minimum(m_, 1.8 * s_ / np.maximum(c_, 1)); a_ = a_ * np.minimum(1, np.maximum(m_, 1e-5) / np.maximum(l_, 1e-5))[:, None]
                q_ = np.concatenate([E, E[:, ::-1]]); q_ = q_[np.argsort(l_[q_[:, 1]], kind='stable')]; best = np.arange(len(l_)); best[q_[:, 0]] = q_[:, 1]; hid = l_ < .22 * l_[best]; a_[hid] = a_[best[hid]] * .6      # corners sunk into a wall take light from their brightest neighbour, or a black rim shows
            raw[nm, k] = a_; log('light on', nm, k, a_.mean(0), np.percentile(a_, 99))
    np.savez(f'{OUT}/raw.npz', gridday=raw['grid', 'day'], gridgas=raw['grid', 'gas'], dims=np.array([X0, Y0_, NX, NY, *HZ]))
    # store as roots of the share of a fixed top level
    TOP = {'day': float(np.percentile(raw['work', 'day'], 99.7)), 'gas': float(np.percentile(raw['work', 'gas'], 99.5))}; J = json.load(open(OUT + '/places.json')); J['top'] = TOP; json.dump(J, open(OUT + '/places.json', 'w'))
    for k in ('day', 'gas'): a_ = np.sqrt(np.clip(raw['work', k] / TOP[k], 0, 1)); work.data.color_attributes['_COAT' + k.upper()].data.foreach_set('color', np.concatenate([a_, np.ones((len(a_), 1), 'f')], 1).ravel())
    bpy.data.objects.remove(grid)
    for o in (room, work, *glass.values()):
        o.data.color_attributes.active_color = o.data.color_attributes['Color']; o.data.color_attributes.render_color_index = 0; o.select_set(True)
    for o in glass.values(): o.data.materials[0].name = 'pane'
    p = OUT + '/temple_raw.glb'; bpy.ops.object.select_all(action='SELECT'); [o.select_set(o in keep) for o in S.collection.objects]
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=True, export_animations=False, export_image_format='NONE'); print('EXPORT', p, os.path.getsize(p) // 1024, 'kB')
