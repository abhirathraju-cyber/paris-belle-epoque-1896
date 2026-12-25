// Pack a GLB for the web: weld, reorder, quantise, meshopt-compress (EXT_meshopt_compression, KHR_mesh_quantization).
//   node tools/pack-glb.mjs in.glb out.glb [--lods .35,.08] [--lod-skip regex] [--simplify regex=ratio] [--pos 15] [--uv 12] [--nrm 10] [ [--quiet]
// Node, mesh, material and clip names, extras, skins, morph targets and images are kept. Unused accessors are dropped.
// --lods adds simplified siblings `<node>_lod1`, `<node>_lod2`, ... with the same transform (skins too).
// --simplify thins the matching nodes in place (for a merged far model); several rules: 'a=.5;b=.1', the first match counts.
// --lod-min 'regex=ratio;...' keeps matching meshes (wheels: spokes!) from being thinned below ratio in lod1 (tested against mesh/material).
// Positions and UVs stay floats (exponential filter), so no node gains a scale and pivots can be animated freely.
// Load with GLTFLoader.setMeshoptDecoder(MeshoptDecoder) from three/examples/jsm/libs/meshopt_decoder.module.js.
import { readFileSync, writeFileSync } from 'node:fs'
import { MeshoptEncoder as E, MeshoptSimplifier as S } from 'meshoptimizer'

const args = process.argv.slice(2), opt = {}, files = []
for (let i = 0; i < args.length; i++) {
  const a = args[i]
  if (!a.startsWith('--')) files.push(a)
  else if (a === '--quiet') opt[a.slice(2)] = true
  else opt[a.slice(2)] = args[++i]
}
if (files.length !== 2) { console.error('usage: node tools/pack-glb.mjs in.glb out.glb [--lods .35,.08] [--lod-skip regex]'); process.exit(1) }
await E.ready; await S.ready
const POS = +(opt.pos ?? 15), UV = +(opt.uv ?? 12)
const lods = opt.lods ? opt.lods.split(',').map(Number) : [], skip = opt['lod-skip'] ? new RegExp(opt['lod-skip']) : null
const parse = t => (t ?? '').split(';').filter(Boolean).map(r => { const k = r.lastIndexOf('='); return [new RegExp(r.slice(0, k)), +r.slice(k + 1)] }), rules = parse(opt.simplify), lodRules = parse(opt['lod-min'])

// ---- read
const file = readFileSync(files[0])
if (file.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB: ' + files[0])
let g, bin
for (let o = 12; o < file.length;) {
  const n = file.readUInt32LE(o), t = file.readUInt32LE(o + 4), d = file.subarray(o + 8, o + 8 + n)
  if (t === 0x4e4f534a) g = JSON.parse(d.toString()); else if (t === 0x004e4942) bin = d
  o += 8 + n
}
if (g.extensionsRequired?.some(e => /meshopt|draco/.test(e))) throw new Error('already compressed')
const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }
const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }
const SC = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 }
const read = (i, raw) => {                                    // -> {a, n, count}; normalised integers become floats unless raw
  const c = g.accessors[i], T = CT[c.componentType], n = NC[c.type], bv = g.bufferViews[c.bufferView]
  if (c.sparse) throw new Error('sparse accessors not supported')
  const st = bv?.byteStride || n * T.BYTES_PER_ELEMENT, out = new (raw ? T : Float32Array)(c.count * n)
  if (bv) {
    const base = (bv.byteOffset || 0) + (c.byteOffset || 0), k = c.normalized && !raw ? SC[c.componentType] : 1
    const dv = new DataView(bin.buffer, bin.byteOffset + base)
    const get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[c.componentType]
    for (let v = 0; v < c.count; v++) for (let j = 0; j < n; j++) out[v * n + j] = dv[get](v * st + j * T.BYTES_PER_ELEMENT, true) / k
  }
  return { a: out, n, count: c.count }
}

// ---- write side
const accessors = [], views = [], chunks = []
let size = 0, fallback = 0
const push = b => { const o = size; chunks.push(b); size += b.length; const p = (4 - size % 4) % 4; if (p) { chunks.push(Buffer.alloc(p)); size += p } return o }
const plain = b => views.push({ buffer: 0, byteOffset: push(b), byteLength: b.length }) - 1
const bytes = a => new Uint8Array(a.buffer, a.byteOffset, a.byteLength)
const packed = (src, count, stride, mode, filter) => {        // src already filtered
  // bitstream version 0 is what the EXT_ extension allows
  const enc = Buffer.from(mode === 'ATTRIBUTES' ? E.encodeVertexBufferLevel(src, count, stride, 3, 0) : E.encodeGltfBuffer(src, count, stride, mode, 0))
  const m = { buffer: 0, byteOffset: push(enc), byteLength: enc.length, byteStride: stride, count, mode }
  if (filter) m.filter = filter
  const v = { buffer: 1, byteOffset: fallback, byteLength: count * stride, extensions: { EXT_meshopt_compression: m } }
  fallback += (count * stride + 3) & ~3
  bySize[tag] = (bySize[tag] || 0) + enc.length
  return views.push(v) - 1
}
let tag = ''; const bySize = {}
const add = (view, componentType, count, type, more = {}) => accessors.push({ bufferView: view, componentType, count, type, ...more }) - 1
const TYPE = { 1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4' }
const minmax = (a, n) => {
  const min = Array(n).fill(Infinity), max = Array(n).fill(-Infinity)
  for (let i = 0; i < a.length; i++) { const j = i % n; if (a[i] < min[j]) min[j] = a[i]; if (a[i] > max[j]) max[j] = a[i] }
  return { min: min.map(Math.fround), max: max.map(Math.fround) }
}
const vertexView = (src, count, stride, filter) => { const v = packed(src, count, stride, 'ATTRIBUTES', filter); views[v].byteStride = stride; views[v].target = 34962; return v }
const expAttr = (a, n, bits, mode, mm) => {
  const c = a.length / n, m = mm ? minmax(a, n) : {}
  if (mm) for (let j = 0; j < n; j++) { const e = Math.max(1e-6, (m.max[j] - m.min[j]) * 2 ** (1 - bits)); m.min[j] = Math.fround(m.min[j] - e); m.max[j] = Math.fround(m.max[j] + e) }
  return add(vertexView(E.encodeFilterExp(a, c, n * 4, bits, mode), c, n * 4, 'EXPONENTIAL'), 5126, c, TYPE[n], m)
}
const octAttr = (a, n, bits) => {                              // int16, stride 8
  const c = a.length / n, f = new Float32Array(c * 4)
  for (let i = 0; i < c; i++) {
    let x = a[i * n], y = a[i * n + 1], z = a[i * n + 2]; const l = Math.hypot(x, y, z) || 1
    if (l === 1 && !x && !y && !z) y = 1
    f.set([x / l, y / l, z / l, n === 4 ? a[i * n + 3] : 0], i * 4)
  }
  return add(vertexView(E.encodeFilterOct(f, c, 8, bits), c, 8, 'OCTAHEDRAL'), 5122, c, TYPE[n], { normalized: true })
}
// Colours are linear, so 8 bits would band in the blacks: 16-bit steps that shrink with the value (5 significant bits), alpha in 64 steps
const unorm = (a, n) => {
  const c = a.length / n, o = new Uint16Array(c * 4)
  for (let i = 0; i < c; i++) for (let j = 0; j < 4; j++) {
    let v = Math.min(1, Math.max(0, j < n ? a[i * n + j] : 1))
    const q = j === 3 ? 1 / 63 : Math.max(1 / 4096, 2 ** (Math.floor(Math.log2(v || 1e-6)) - 4)); v = Math.min(1, Math.round(v / q) * q)
    o[i * 4 + j] = Math.round(v * 65535)
  }
  return add(vertexView(bytes(o), c, 8), 5123, c, 'VEC4', { normalized: true })
}

const stat = { tris: 0, verts: 0, per: {} }
const buildPrim = (p, ratio, label) => {
  const src = {}
  for (const [k, i] of Object.entries(p.attributes)) src[k] = read(i, k.startsWith('JOINTS'))
  const targets = (p.targets || []).map(t => Object.fromEntries(Object.entries(t).map(([k, i]) => [k, read(i)])))
  const nv = src.POSITION.count
  let idx = p.indices !== undefined ? Uint32Array.from(read(p.indices, true).a) : Uint32Array.from({ length: nv }, (_, i) => i)
  if ((p.mode ?? 4) !== 4) throw new Error('only triangles are supported')
  if (ratio < 1) {
    const nrm = src.NORMAL?.a ?? new Float32Array(nv * 3), col = src.COLOR_0, uv = src.TEXCOORD_0
    const at = new Float32Array(nv * 8)
    for (let i = 0; i < nv; i++) {
      at.set(nrm.subarray(i * 3, i * 3 + 3), i * 8)
      for (let j = 0; j < 3; j++) at[i * 8 + 3 + j] = col ? col.a[i * col.n + j] : 0
      if (uv) { at[i * 8 + 6] = uv.a[i * 2]; at[i * 8 + 7] = uv.a[i * 2 + 1] }
    }
    const flags = p.targets ? ['LockBorder'] : ratio > .4 ? [] : ['Prune'] /* a light thinning must not drop whole small parts */
    const [r] = S.simplifyWithAttributes(idx, src.POSITION.a, 3, at, 8, [.35, .35, .35, .3, .3, .3, .2, .2], null, Math.max(3, Math.floor(idx.length * ratio / 3) * 3), 1, flags)
    idx = r
    if (!idx.length) return null
  }
  // weld identical vertices, then order for the cache and for size
  const all = [...Object.values(src), ...targets.flatMap(t => Object.values(t))], seen = new Map(), re = new Uint32Array(nv), keep = []
  const used = new Uint8Array(nv); for (const i of idx) used[i] = 1
  for (let v = 0; v < nv; v++) {
    if (!used[v]) continue
    let k = ''; for (const s of all) for (let j = 0; j < s.n; j++) k += Math.fround(s.a[v * s.n + j]) + ','
    let q = seen.get(k); if (q === undefined) { q = keep.length; keep.push(v); seen.set(k, q) } re[v] = q
  }
  idx = idx.map(i => re[i])
  const out = []                                               // drop triangles that became degenerate
  for (let i = 0; i < idx.length; i += 3) if (idx[i] !== idx[i + 1] && idx[i + 1] !== idx[i + 2] && idx[i] !== idx[i + 2]) out.push(idx[i], idx[i + 1], idx[i + 2])
  if (!out.length) return null
  idx = Uint32Array.from(out)
  const [remap, uniq] = E.reorderMesh(idx, true, true)
  const order = new Uint32Array(uniq); keep.forEach((v, i) => { if (remap[i] !== 0xffffffff) order[remap[i]] = v })
  const pick = s => { const o = new s.a.constructor(uniq * s.n); for (let i = 0; i < uniq; i++) for (let j = 0; j < s.n; j++) o[i * s.n + j] = s.a[order[i] * s.n + j]; return o }
  const at = {}
  for (const [k, s] of Object.entries(src)) {
    const a = pick(s); tag = k
    if (k === 'POSITION') at[k] = expAttr(a, 3, POS, 'SharedVector', true)
    else if (k === 'NORMAL' || k === 'TANGENT') at[k] = octAttr(a, s.n, +(opt.nrm ?? 10))
    else if (k.startsWith('TEXCOORD')) at[k] = expAttr(a, 2, UV, 'SharedComponent')
    else if (/^(COLOR|_COAT)/.test(k)) at[k] = unorm(a, s.n)
    else if (k.startsWith('WEIGHTS')) {                        // sums must stay exactly 1
      const o = new Uint8Array(uniq * 4)
      for (let i = 0; i < uniq; i++) {
        const w = a.subarray(i * 4, i * 4 + 4), t = w[0] + w[1] + w[2] + w[3] || 1, q = Array.from(w, x => Math.round(x / t * 255))
        q[q.indexOf(Math.max(...q))] += 255 - (q[0] + q[1] + q[2] + q[3]); o.set(q, i * 4)
      }
      at[k] = add(vertexView(o, uniq, 4), 5121, uniq, 'VEC4', { normalized: true })
    } else if (k.startsWith('JOINTS')) {
      const wide = Math.max(...new Set(a)) > 255, o = (wide ? Uint16Array : Uint8Array).from(a)
      at[k] = add(vertexView(bytes(o), uniq, wide ? 8 : 4), wide ? 5123 : 5121, uniq, 'VEC4')
    } else at[k] = expAttr(a, s.n, 15, 'Separate')
  }
  tag = 'index'; const small = uniq < 65535, ib = small ? Uint16Array.from(idx) : idx
  const iv = packed(bytes(ib), ib.length, small ? 2 : 4, 'TRIANGLES'); views[iv].target = 34963
  const q = { ...p, attributes: at, indices: add(iv, small ? 5123 : 5125, ib.length, 'SCALAR') }
  tag = 'morph'; if (targets.length) q.targets = targets.map(t => Object.fromEntries(Object.entries(t).map(([k, s]) => [k, k === 'POSITION' ? expAttr(pick(s), 3, POS, 'SharedVector', true) : expAttr(pick(s), 3, 10, 'SharedVector')])))
  stat.tris += idx.length / 3; stat.verts += uniq; stat.per[label] = (stat.per[label] || 0) + idx.length / 3
  return q
}

// ---- meshes and LODs
const srcMeshes = g.meshes || [], meshes = [], lodMesh = {}
srcMeshes.forEach((m, i) => {
  meshes[i] = { ...m, primitives: m.primitives.map(p => buildPrim(p, rules.find(r => r[0].test(m.name))?.[1] ?? 1, m.name)).filter(Boolean) }
})
if (lods.length) {
  const parentOf = {}; g.nodes.forEach((n, i) => n.children?.forEach(c => (parentOf[c] = i)))
  g.nodes.slice().forEach((n, i) => {
    if (n.mesh === undefined || skip?.test(n.name || '')) return
    lods.forEach((r, l) => {
      const key = n.mesh + ':' + l, name = `${srcMeshes[n.mesh].name}_lod${l + 1}`
      if (!(key in lodMesh)) {
        const pr = srcMeshes[n.mesh].primitives.map(p => { const id = srcMeshes[n.mesh].name + '/' + (g.materials?.[p.material]?.name ?? ''), rule = l ? null : lodRules.find(q => q[0].test(id)); return buildPrim(p, rule ? Math.max(r, rule[1]) : r, name) }).filter(Boolean)
        lodMesh[key] = pr.length ? meshes.push({ ...srcMeshes[n.mesh], name, primitives: pr }) - 1 : -1
      }
      if (lodMesh[key] < 0) return
      const { children, ...rest } = n, id = g.nodes.push({ ...rest, name: `${n.name}_lod${l + 1}`, mesh: lodMesh[key] }) - 1
      if (parentOf[i] !== undefined) g.nodes[parentOf[i]].children.push(id)
      else for (const s of g.scenes) if (s.nodes.includes(i)) s.nodes.push(id)
    })
  })
}

// ---- skins, animations, images
const raw = new Map()
for (const s of g.skins || []) if (s.inverseBindMatrices !== undefined) {
  if (!raw.has(s.inverseBindMatrices)) { const r = read(s.inverseBindMatrices); raw.set(s.inverseBindMatrices, add(plain(Buffer.from(bytes(r.a))), 5126, r.count, 'MAT4')) }
  s.inverseBindMatrices = raw.get(s.inverseBindMatrices)
}
tag = 'animation'
for (const an of g.animations || []) {
  const inOf = new Map(), outOf = new Map(), path = {}
  for (const c of an.channels) path[c.sampler] = c.target.path
  an.samplers.forEach((s, i) => {
    if (!inOf.has(s.input)) { const r = read(s.input), mm = minmax(r.a, 1); inOf.set(s.input, add(packed(E.encodeFilterExp(r.a, r.count, 4, 22, 'Separate'), r.count, 4, 'ATTRIBUTES', 'EXPONENTIAL'), 5126, r.count, 'SCALAR', mm)) }
    const key = s.output + path[i]
    if (!outOf.has(key)) {
      const r = read(s.output)
      if (path[i] === 'rotation' && s.interpolation !== 'CUBICSPLINE') outOf.set(key, add(packed(E.encodeFilterQuat(r.a, r.count, 8, 15), r.count, 8, 'ATTRIBUTES', 'QUATERNION'), 5122, r.count, 'VEC4', { normalized: true }))
      else outOf.set(key, add(packed(E.encodeFilterExp(r.a, r.count, r.n * 4, 16, 'SharedVector'), r.count, r.n * 4, 'ATTRIBUTES', 'EXPONENTIAL'), 5126, r.count, TYPE[r.n]))
    }
    s.input = inOf.get(s.input); s.output = outOf.get(key)
  })
}
for (const im of g.images || []) if (im.bufferView !== undefined) {
  const b = g.bufferViews[im.bufferView]; im.bufferView = plain(bin.subarray(b.byteOffset || 0, (b.byteOffset || 0) + b.byteLength))
}
if (g.meshes) g.meshes = meshes
g.accessors = accessors; g.bufferViews = views
g.buffers = [{ byteLength: size }, { byteLength: fallback, extensions: { EXT_meshopt_compression: { fallback: true } } }]
const ext = ['EXT_meshopt_compression', 'KHR_mesh_quantization']
g.extensionsUsed = [...new Set([...(g.extensionsUsed || []), ...ext])]; g.extensionsRequired = [...new Set([...(g.extensionsRequired || []), ...ext])]
let js = Buffer.from(JSON.stringify(g)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 32)])
const body = Buffer.concat(chunks), head = Buffer.alloc(20), bh = Buffer.alloc(8)
head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + js.length + body.length, 8); head.writeUInt32LE(js.length, 12); head.writeUInt32LE(0x4e4f534a, 16)
bh.writeUInt32LE(body.length, 0); bh.writeUInt32LE(0x004e4942, 4)
writeFileSync(files[1], Buffer.concat([head, js, bh, body]))
if (!opt.quiet) {
  console.log(`${files[1]}: ${(file.length / 1024).toFixed(0)} -> ${((28 + js.length + body.length) / 1024).toFixed(0)} KB, ${stat.tris} triangles, ${stat.verts} vertices`)
  console.log('  bytes: ' + Object.entries(bySize).map(([k, v]) => k + ' ' + v).join(', '))
  for (const [k, v] of Object.entries(stat.per)) console.log('  ' + k + ' ' + v)
}
