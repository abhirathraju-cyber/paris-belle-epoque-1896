// What a visit downloads first, and what follows (src/world/files.ts). Reads public/models, public/tex and public/world, writes public/stage.
//   node tools/stage.mjs                 everything but people
//   node tools/stage.mjs people          people: models and textures
//   node tools/stage.mjs models|tex|far  one kind
//   node tools/stage.mjs name name ...   these models or texture folders only (people-lady, setts)
// Models: <name>.bin holds all but the closest level, <name>-near.bin the closest, <name>-all.bin the whole file; each is the packed GLB, gzipped. Nothing is
// made coarser: the packed bytes are copied. The closest level of a person carries besides, over the same corners, a lighter list of triangles for
// more than an arm's length (a face of 46,000 triangles keeps its shape to 0.6 mm with a sixth of them); src/render/still.ts chooses. Nodes and meshes keep their numbers, so that a mesh finds its place in the other file.
// Textures: a small picture for each large one. Far city: near part and the rest, on a coarser grid with distance (5 cm from 600 m, 10 cm from 1200 m).
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
import path from 'node:path'; import zlib from 'node:zlib'; import sharp from 'sharp'
import { MeshoptDecoder as D } from 'three/addons/libs/meshopt_decoder.module.js'; import { MeshoptSimplifier as S } from 'three/addons/libs/meshopt_simplifier.module.js'; import { MeshoptEncoder as E } from 'meshoptimizer/encoder'
const args = process.argv.slice(2), OUT = 'public/stage', LIST = OUT + '/index.json'
const all = !args.length, kinds = ['models', 'tex', 'far', 'people'], names = args.filter(a => !kinds.includes(a)), kind = k => all || args.includes(k)
const list = existsSync(LIST) ? JSON.parse(readFileSync(LIST)) : { models: {}, tex: {} }
mkdirSync(OUT, { recursive: true })
const gz = b => zlib.gzipSync(b, { level: 9 }), kb = n => (n / 1024).toFixed(0).padStart(6)

// ---- models
/** node names that are never used are left out of both halves; `always` stays in the first file although it has no lower level */
const RULES = {
  column: { near: /names$/ },
  street_lamps: { drop: /^lamp_(rue|wall)/, always: /_(glass|flame)$/ }, street_street: { drop: /^hoarding/ }, street_wallace: {},
  street_trade: { drop: /^(flush_box|drain|kerb_1m|shutter(_L1)?$)/ }, cafe_inside: {},
  cafe_terrace: {},
  cafe_ware: { keep: /^(saucers|bock|wine_glass|coffee_cup|absinthe|carafe|ashtray)(_L1)?$/ },
}
const SPLIT = /^(column|street_(lamps|street|trade|wallace)|cafe_(inside|terrace|ware)|bike|horse_\w+|omnibus|tram|fiacre_\w+|wagon|cart|handcart|loads|people-(?!basket|cane|cigarette|clips|newspaper|tray|umbrella)[\w-]+)$/
const LOWER = /(_lod[12]|_mid|_far|_L[12]|_BB)$/
function read(file) { const b = readFileSync(file), n = b.readUInt32LE(12); return { g: JSON.parse(b.subarray(20, 20 + n)), bin: b.subarray(28 + n), size: b.length } }
await D.ready; await S.ready; await E.ready
const TYPES = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }
/** the numbers of one accessor, whole numbers brought to -1..1 if they stand for that */
function numbers(g, bin, i) { const a = g.accessors[i], v = g.bufferViews[a.bufferView], m = v.extensions?.EXT_meshopt_compression, c = WIDE[a.type], A = TYPES[a.componentType], st = (m ?? v).byteStride ?? A.BYTES_PER_ELEMENT * c, n = m?.count ?? Math.floor(v.byteLength / st), from = bin.subarray((m ?? v).byteOffset ?? 0, ((m ?? v).byteOffset ?? 0) + (m ?? v).byteLength), o = new Uint8Array(n * st); if (m) D.decodeGltfBuffer(o, n, st, from, m.mode, m.filter); else o.set(from)
  const q = new A(o.buffer), k = a.normalized ? { 5120: 1 / 127, 5121: 1 / 255, 5122: 1 / 32767, 5123: 1 / 65535 }[a.componentType] : 1, r = new (c === 1 && !a.normalized ? Uint32Array : Float32Array)(a.count * c), s = st / A.BYTES_PER_ELEMENT, off = (a.byteOffset ?? 0) / A.BYTES_PER_ELEMENT; for (let e = 0; e < a.count; e++) for (let j = 0; j < c; j++) r[e * c + j] = q[off + e * s + j] * k; return r }
/** how far the lighter form may stray, in metres. Part by part (_LOOK), for beards and the like can be left out */
const STRAY = name => /^(eye|cornea)/.test(name) ? .0004 : /skin/.test(name) ? .0006 : .0012
/** Hairs: each is a narrow strip of triangles, thinner than a millimetre. Every second cross-piece is left out; root, tip and width stay, so that the hair stays as thick as it is. */
function hairs(ix, P) { const far = (a, b) => Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]), nt = ix.length / 3, edge = new Map(), next = Array.from({ length: nt }, () => []), out = []
  for (let t = 0; t < nt; t++) for (let e = 0; e < 3; e++) { const a = ix[t * 3 + e], b = ix[t * 3 + (e + 1) % 3], k = Math.min(a, b) * 4194304 + Math.max(a, b), o = edge.get(k); if (o === undefined) edge.set(k, t); else { next[t].push(o); next[o].push(t) } }
  const seen = new Uint8Array(nt), of = t => [ix[t * 3], ix[t * 3 + 1], ix[t * 3 + 2]], N = q => { const [a, b, c] = q.map(i => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]]), u = b.map((e, i) => e - a[i]), w = c.map((e, i) => e - a[i]); return [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]] }
  for (let t = 0; t < nt; t++) { if (seen[t] || next[t].length > 1) continue; const l = [t]; seen[t] = 1; for (let c = t; ;) { const n = next[c].filter(q => !seen[q]); if (n.length !== 1 || next[c].length > 2) break; seen[c = n[0]] = 1; l.push(c) }
    const whole = () => l.forEach(q => out.push(...of(q))); if (l.length < 4 || l.length % 2 === 0) { whole(); continue }
    const v = [of(l[0]).find(a => !of(l[1]).includes(a))]; { const [a, b] = of(l[0]).filter(q => q !== v[0]); v.push(...(of(l[2]).includes(a) || !of(l[1]).includes(a) ? [b, a] : [a, b])) } for (let i = 1; i < l.length; i++) v.push(of(l[i]).find(a => !v.includes(a))); if (v.includes(undefined)) { whole(); continue }
    if (far(v[0], v[1]) < far(v[1], v[2])) v.reverse() /* v: tip, then pairs down to the root */; const n = (v.length - 1) / 2, keep = []; for (let k = n - 1; k >= 0; k -= 2) keep.unshift(k); if (n > 4 && keep[0] === 1) keep.unshift(0) /* long hair bends */
    const at = [v[0]]; for (const k of keep) at.push(v[1 + k * 2], v[2 + k * 2]); /* each faces the way its hair faced just there: a hair may twist */ for (let i = 0; i + 2 < at.length; i++) { const q = [at[i], at[i + 1], at[i + 2]], m = N(q), pair = i % 2 ? [q[0], q[1]] : [q[1], q[2]], ref = N(of(l.find(t => pair.every(a => of(t).includes(a))) ?? l[0])); out.push(...(m[0] * ref[0] + m[1] * ref[1] + m[2] * ref[2] < 0 ? [q[0], q[2], q[1]] : q)) } }
  for (let t = 0; t < nt; t++) if (!seen[t]) out.push(...of(t)); return out }
function lighter(g, bin, m) { const P = m.primitives.map(p => numbers(g, bin, p.attributes.POSITION)); let lo = 1e9, hi = -1e9; for (const p of P) for (let i = 1; i < p.length; i += 3) { lo = Math.min(lo, p[i]); hi = Math.max(hi, p[i]) } const metre = (hi - lo) / 1.72
  return m.primitives.map((p, k) => { const ix = numbers(g, bin, p.indices), name = g.materials[p.material]?.name ?? ''; if (ix.length < 6000) return null; const pos = P[k], n = pos.length / 3, N = numbers(g, bin, p.attributes.NORMAL), U = p.attributes.TEXCOORD_0 !== undefined && numbers(g, bin, p.attributes.TEXCOORD_0), L = p.attributes._LOOK !== undefined && numbers(g, bin, p.attributes._LOOK), lw = L ? L.length / n : 0, w = 5, at = new Float32Array(n * w)
    for (let i = 0; i < n; i++) { for (let e = 0; e < 3; e++) at[i * w + e] = N[i * 3 + e]; if (U) for (let e = 0; e < 2; e++) at[i * w + 3 + e] = U[i * 2 + e] }
    const parts = new Map(); for (let i = 0; i < ix.length; i += 3) { const q = L ? Math.round(L[ix[i] * lw] * 255) : 0; if (!parts.has(q)) parts.set(q, []); parts.get(q).push(ix[i], ix[i + 1], ix[i + 2]) }
    const stray = STRAY(name), size = S.getScale(pos, 3) / metre, out = []; for (const l of parts.values()) for (const v of /hair/.test(name) ? hairs(l, pos) : S.simplifyWithAttributes(new Uint32Array(l), pos, 3, at, w, [1, 1, 1, U ? 50 : 0, U ? 50 : 0].map(q => q * stray * 8 / size), null, 0, stray / size, parts.size > 1 ? ['LockBorder'] : [])[0]) out.push(v)
    return out.length < ix.length * .75 ? { list: Uint32Array.from(out), of: ix.length / 3, name } : null }) }
/** light: the same model as g, untouched, if its closest level is to have the lighter list */
function write(g, bin, want, side, light = false) { // want(node) says if a node keeps its mesh. side: 'near' keeps no clips and no extras
  g = structuredClone(g); const meshes = new Set(), acc = [], views = [], chunks = [], ma = new Map(), mv = new Map(); let size = 0
  const view = i => { if (mv.has(i)) return mv.get(i); const v = structuredClone(g.bufferViews[i]), m = v.extensions?.EXT_meshopt_compression ?? v, b = bin.subarray(m.byteOffset ?? 0, (m.byteOffset ?? 0) + m.byteLength); m.byteOffset = size; chunks.push(b); size += b.length; const p = (4 - size % 4) % 4; if (p) { chunks.push(Buffer.alloc(p)); size += p } mv.set(i, views.push(v) - 1); return mv.get(i) }
  const take = i => { if (!ma.has(i)) { const a = { ...g.accessors[i] }; if (a.bufferView !== undefined) a.bufferView = view(a.bufferView); ma.set(i, acc.push(a) - 1) } return ma.get(i) }
  g.nodes.forEach(n => { if (n.mesh !== undefined && !want(n)) { delete n.mesh; delete n.skin } if (n.mesh !== undefined) meshes.add(n.mesh) })
  // spare hats are not on a node: the person's extras name them, one for each level
  for (const n of g.nodes) for (const v of n.extras?.variants ?? []) v.meshes?.forEach((m, l) => { if ((l === 0) === (side === 'near')) meshes.add(m) })
  g.meshes.forEach((m, i) => { m.primitives = meshes.has(i) ? m.primitives.map(p => ({ ...p, attributes: Object.fromEntries(Object.entries(p.attributes).map(([k, a]) => [k, take(a)])), indices: take(p.indices), ...(p.targets ? { targets: p.targets.map(t => Object.fromEntries(Object.entries(t).map(([k, a]) => [k, take(a)]))) } : {}) })) : [] })
  if (light) g.meshes.forEach((m, i) => { if (!m.primitives.length) return; lighter(light, bin, light.meshes[i]).forEach((q, k) => { if (!q) return
    const two = q.list.reduce((a, b) => Math.max(a, b), 0) < 65535, st = two ? 2 : 4, b = Buffer.from(E.encodeGltfBuffer(new Uint8Array((two ? Uint16Array.from(q.list) : q.list).buffer), q.list.length, st, 'TRIANGLES')), v = views.push({ buffer: 0, byteOffset: size, byteLength: q.list.length * st, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: size, byteLength: b.length, byteStride: st, count: q.list.length, mode: 'TRIANGLES' } } }) - 1
    chunks.push(b); size += b.length; const pad = (4 - size % 4) % 4; if (pad) { chunks.push(Buffer.alloc(pad)); size += pad } m.primitives[k].extras = { light: acc.push({ bufferView: v, componentType: two ? 5123 : 5125, count: q.list.length, type: 'SCALAR' }) - 1 }; console.log('  ', q.name.padEnd(28), q.of, '->', q.list.length / 3) }) })
  for (const s of g.skins ?? []) if (s.inverseBindMatrices !== undefined) s.inverseBindMatrices = take(s.inverseBindMatrices)
  if (side === 'near') { delete g.animations; g.nodes.forEach(n => delete n.extras) } else for (const a of g.animations ?? []) for (const s of a.samplers) { s.input = take(s.input); s.output = take(s.output) }
  for (const m of g.images ?? []) if (m.bufferView !== undefined) m.bufferView = view(m.bufferView)
  g.accessors = acc; g.bufferViews = views; g.buffers[0].byteLength = size
  let js = Buffer.from(JSON.stringify(g)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 32)]); const h = Buffer.alloc(20), bh = Buffer.alloc(8)
  h.writeUInt32LE(0x46546c67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + js.length + size, 8); h.writeUInt32LE(js.length, 12); h.writeUInt32LE(0x4e4f534a, 16); bh.writeUInt32LE(size, 0); bh.writeUInt32LE(0x004e4942, 4)
  return gz(Buffer.concat([h, js, bh, ...chunks]))
}
const models = readdirSync('public/models').filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4))
for (const n of models) {
  if (names.length ? !names.includes(n) : /^near-/.test(n) || (/^people-/.test(n) ? !args.includes('people') : !kind('models'))) continue // people only when asked for
  const { g, bin, size } = read(`public/models/${n}.glb`), R = RULES[n] ?? {}, whole = gz(readFileSync(`public/models/${n}.glb`)); writeFileSync(`${OUT}/${n}-all.bin`, whole); const e = list.models[n] = { all: whole.length }
  if (SPLIT.test(n)) {
    const used = q => !(R.drop?.test(q.name) || R.keep && !R.keep.test(q.name)), close = q => !LOWER.test(q.name) && !R.always?.test(q.name)
    if (!g.nodes.some(q => q.mesh !== undefined && LOWER.test(q.name))) throw new Error(n + ' has no lower level')
    const c = existsSync(`public/models/${n.replace('people-', 'near-')}.glb`) && /^people-/.test(n) ? read(`public/models/${n.replace('people-', 'near-')}.glb`) : null // five people have a finer closest level in a file of its own, with the same nodes
    if (c && c.g.nodes.length !== g.nodes.length) throw new Error(n + ': the finer file has other nodes')
    const own = c?.g.asset.extras?.standin, a = write(own ? c.g : g, own ? c.bin : bin, q => used(q) && !close(q), 'first') // its plainer levels too, if they were made from the fine head (tools/assets/people/standin.mjs)
    const b = c ? write(c.g, c.bin, q => close(q), 'near', c.g) : write(g, bin, q => used(q) && close(q), 'near', /^people-/.test(n) && g); writeFileSync(`${OUT}/${n}.bin`, a); writeFileSync(`${OUT}/${n}-near.bin`, b); e.first = a.length; e.near = b.length
  }
  console.log(n.padEnd(20), kb(size), '->', kb(e.all), 'KB; first', kb(e.first ?? e.all), 'near', kb(e.near ?? 0))
}

// ---- textures
/** longest side and quality of the small picture */
const SMALL = [[/^scan-/, 256, 60], [/^signs\.webp/, 1536, 50], [/^posters/, 1024, 45], [/^(setts|asphalt|slabs)\/c/, 768, 55], [/^setts\/[nr]/, 768, 42], [/^people-(drape|skin)/, 512, 50], [/\/c\.webp$|^grunge/, 512, 55], [/\/n\.webp$/, 512, 40], [/\/r\.webp$/, 512, 38]]
const pics = []; const walk = d => { for (const f of readdirSync(d, { withFileTypes: true })) { const p = path.join(d, f.name); if (f.isDirectory()) { if (f.name !== 'half') walk(p) } else if (p.endsWith('.webp')) pics.push(p) } }; walk('public/tex')
let before = 0, after = 0
for (const p of pics) {
  const id = path.relative('public/tex', p), set = id.split('/')[0]; if (names.length ? !names.includes(set) : /^people-/.test(id) ? !args.includes('people') : !kind('tex')) continue
  const r = SMALL.find(q => q[0].test(id)), was = statSync(p).size; delete list.tex[id]; if (!r || was < 24000) continue
  const m = await sharp(p).metadata(), k = r[1] / Math.max(m.width, m.height); if (k >= 1) continue
  const b = await sharp(p).resize(Math.round(m.width * k), Math.round(m.height * k), { kernel: 'lanczos3' }).webp({ quality: r[2], alphaQuality: 70, smartSubsample: true, effort: 6 }).toBuffer(); if (b.length > was * .6) continue
  const o = `${OUT}/tex/${id}`; mkdirSync(path.dirname(o), { recursive: true }); writeFileSync(o, b); list.tex[id] = [m.width, m.height]; before += was; after += b.length
}
if (before) console.log('textures', kb(before), '-> first', kb(after), 'KB')

// ---- far city
if (kind('far')) {
  const { register } = await import('tsx/esm/api'); register(); const { pack, unpack } = await import('../src/world/tiles.ts'), { AREA, HIDE, areaOf } = await import('../src/world/area.ts')
  const l = unpack(new Uint8Array(zlib.gunzipSync(readFileSync('public/world/far.bin')))).filter(d => !HIDE.test(d.head.id)), parts = [[], []]
  for (const d of l) { const far = Math.hypot(d.head.o[0] + 60, d.head.o[2] + 8), s = far < 600 ? 1 : far < 1200 ? 2.5 : 5; if (s > 1) { d.head.s = s; d.pos = d.pos.map(v => Math.round(v / s)) } parts[areaOf(d.head.o) < AREA.first ? 0 : 1].push(d) }
  parts.forEach((p, i) => { const b = gz(pack(p)); writeFileSync(`${OUT}/far-${i}.bin`, b); console.log('far', i, p.length, 'tiles', kb(b.length), 'KB') })
}
writeFileSync(LIST, JSON.stringify(list))
