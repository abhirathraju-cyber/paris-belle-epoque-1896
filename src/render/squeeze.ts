// @ts-nocheck
/**
 * Pictures take a quarter of the graphics memory: they are packed on the graphics chip itself when they arrive (BC7, or BC5 for two channels), so the download stays the small webp it was.
 * A picture goes into a passing texture with its smaller copies, a small program there packs every 4 x 4 block, and only the packed one is kept. The texture object stays the same, so nothing that refers to it has to be made again.
 * For each block the best of three ways is taken: one line of 16 colours (mode 6), one channel apart from the others (mode 5), two halves with 8 colours each (mode 1).
 */
import { RGBAFormat, RGFormat, SRGBColorSpace, UnsignedByteType } from 'three/webgpu';
const CODE = /* wgsl */`
struct Job { bw: u32, bh: u32, row: u32, at: u32, level: u32, kind: u32, a: u32, b: u32 };
@group(0) @binding(0) var src: texture_2d<f32>;
@group(0) @binding(1) var<storage, read_write> dst: array<u32>;
@group(0) @binding(2) var<uniform> job: Job;
var<private> P: array<vec4f, 16>; var<private> out: vec4u; var<private> pos: u32;
const W4 = array<f32, 16>(0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64);
const W3 = array<f32, 8>(0, 9, 18, 27, 37, 46, 55, 64);
const W2 = array<f32, 4>(0, 21, 43, 64);
const HALF = array<u32, 16>(0xCCCCu, 0x8888u, 0xEEEEu, 0xECC8u, 0xC880u, 0xFEECu, 0xFEC8u, 0xEC80u, 0xC800u, 0xFFECu, 0xFE80u, 0xE800u, 0xFFE8u, 0xFF00u, 0xFFF0u, 0xF000u);
fn put(v: u32, n: u32) { let w = pos >> 5u; let s = pos & 31u; out[w] |= v << s; if (s + n > 32u) { out[w + 1u] |= v >> (32u - s); } pos += n; }
fn line(mask: u32, use4: vec4f) -> array<vec4f, 2> { /* the two ends of the line that fits the chosen points best */
  var m = vec4f(0); var n = 0f; for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { m += P[i] * use4; n += 1; } } m /= max(n, 1);
  var c0 = vec4f(0); var c1 = vec4f(0); var c2 = vec4f(0); var c3 = vec4f(0); var lo4 = vec4f(255); var hi4 = vec4f(0);
  for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { let q = P[i] * use4; let d = q - m; c0 += d * d.x; c1 += d * d.y; c2 += d * d.z; c3 += d * d.w; lo4 = min(lo4, q); hi4 = max(hi4, q); } }
  var v = hi4 - lo4 + vec4f(.01, .013, .007, .003) * use4; let big = vec4f(c0.x, c1.y, c2.z, c3.w); let mb = max(max(big.x, big.y), max(big.z, big.w)); if (big.x == mb) { v = c0; } else if (big.y == mb) { v = c1; } else if (big.z == mb) { v = c2; } else { v = c3; }
  if (dot(v, v) < 1e-6) { return array<vec4f, 2>(m, m); }
  for (var k = 0; k < 5; k++) { v = vec4f(dot(c0, v), dot(c1, v), dot(c2, v), dot(c3, v)); let l = length(v); if (l < 1e-9) { return array<vec4f, 2>(m, m); } v /= l; }
  var lo = 1e9; var hi = -1e9; for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { let t = dot(P[i] * use4 - m, v); lo = min(lo, t); hi = max(hi, t); } }
  return array<vec4f, 2>(clamp(m + v * lo, vec4f(0), vec4f(255)), clamp(m + v * hi, vec4f(0), vec4f(255)));
}
struct Fit { err: f32, e: array<vec4f, 4>, q: array<vec4u, 4>, p: vec4u, idx: array<u32, 16>, idy: array<u32, 16>, half: u32, rot: u32 };
/* better ends for chosen steps: least squares */
fn refit(mask: u32, t: ptr<function, array<f32, 16>>, use4: vec4f, was: array<vec4f, 2>) -> array<vec4f, 2> { var aa = 0f; var ab = 0f; var bb = 0f; var x = vec4f(0); var y = vec4f(0);
  for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { let b = (*t)[i]; let a = 1 - b; aa += a * a; ab += a * b; bb += b * b; x += P[i] * use4 * a; y += P[i] * use4 * b; } }
  let d = aa * bb - ab * ab; if (abs(d) < 1e-3) { return was; } return array<vec4f, 2>(clamp((x * bb - y * ab) / d, vec4f(0), vec4f(255)), clamp((y * aa - x * ab) / d, vec4f(0), vec4f(255))); }
fn step16(e0: vec4f, e1: vec4f, k: u32) -> vec4f { return floor(((64 - W4[k]) * e0 + W4[k] * e1 + 32) / 64); }
fn step8(e0: vec4f, e1: vec4f, k: u32) -> vec4f { return floor(((64 - W3[k]) * e0 + W3[k] * e1 + 32) / 64); }
fn step4(e0: vec4f, e1: vec4f, k: u32) -> vec4f { return floor(((64 - W2[k]) * e0 + W2[k] * e1 + 32) / 64); }
fn sq(v: vec4f) -> f32 { return dot(v, v); }
fn six(solid: bool) -> Fit { var best: Fit; best.err = 1e30; var e = line(0xFFFFu, vec4f(1));
  for (var r = 0; r < 3; r++) { var f: Fit; for (var j = 0u; j < 2u; j++) { var be = 1e30; for (var p = select(0u, 1u, solid); p < 2u; p++) { let q = clamp(round((e[j] - f32(p)) / 2), vec4f(0), vec4f(127)); let v = q * 2 + f32(p); let d = sq(v - e[j]); if (d < be) { be = d; f.q[j] = vec4u(q); f.e[j] = v; f.p[j] = p; } } }
    let d = f.e[1] - f.e[0]; let l = max(dot(d, d), 1e-6); var t: array<f32, 16>;
    for (var i = 0u; i < 16u; i++) { let g = clamp(dot(P[i] - f.e[0], d) / l, 0f, 1f) * 15; let k0 = u32(clamp(round(g), 0f, 15f)); var bi = k0; var bd = sq(step16(f.e[0], f.e[1], k0) - P[i]); if (k0 > 0u) { let x = sq(step16(f.e[0], f.e[1], k0 - 1u) - P[i]); if (x < bd) { bd = x; bi = k0 - 1u; } } if (k0 < 15u) { let x = sq(step16(f.e[0], f.e[1], k0 + 1u) - P[i]); if (x < bd) { bd = x; bi = k0 + 1u; } } f.idx[i] = bi; f.err += bd; t[i] = W4[bi] / 64; }
    if (f.err < best.err) { best = f; } if (best.err == 0) { break; } e = refit(0xFFFFu, &t, vec4f(1), e); } return best; }
fn turn(v: vec4f, r: u32) -> vec4f { if (r == 1u) { return v.wyzx; } if (r == 2u) { return v.xwzy; } if (r == 3u) { return v.xywz; } return v; }
fn five(rot: u32) -> Fit { /* P is already turned: w stands apart */ var best: Fit; best.err = 1e30; let u3 = vec4f(1, 1, 1, 0); var e = line(0xFFFFu, u3); var lo = 255f; var hi = 0f; for (var i = 0u; i < 16u; i++) { lo = min(lo, P[i].w); hi = max(hi, P[i].w); }
  var ai: array<u32, 16>; var ae = 1e30; var a0 = lo; var a1 = hi; var x0 = lo; var x1 = hi;
  for (var r = 0; r < 3; r++) { var er = 0f; var t: array<f32, 16>; var id: array<u32, 16>; for (var i = 0u; i < 16u; i++) { var bd = 1e30; for (var k = 0u; k < 4u; k++) { let s = step4(vec4f(x0), vec4f(x1), k).x - P[i].w; if (s * s < bd) { bd = s * s; id[i] = k; } } er += bd; t[i] = W2[id[i]] / 64; } if (er < ae) { ae = er; ai = id; a0 = x0; a1 = x1; } let g = refit(0xFFFFu, &t, vec4f(0, 0, 0, 1), array<vec4f, 2>(vec4f(x0), vec4f(x1))); x0 = round(g[0].w); x1 = round(g[1].w); }
  for (var r = 0; r < 3; r++) { var f: Fit; for (var j = 0u; j < 2u; j++) { let q = clamp(round(e[j] * 127 / 255), vec4f(0), vec4f(127)); f.q[j] = vec4u(q); f.e[j] = (q * 2 + floor(q / 64)) * u3; } var t: array<f32, 16>;
    for (var i = 0u; i < 16u; i++) { var bd = 1e30; for (var k = 0u; k < 4u; k++) { let s = sq(step4(f.e[0], f.e[1], k) - P[i] * u3); if (s < bd) { bd = s; f.idx[i] = k; } } f.err += bd; t[i] = W2[f.idx[i]] / 64; } if (f.err < best.err) { best = f; } e = refit(0xFFFFu, &t, u3, e); }
  best.err += ae; best.idy = ai; best.q[0].w = u32(a0); best.q[1].w = u32(a1); best.rot = rot; return best; }
fn spread(mask: u32) -> f32 { /* what is left when a line is laid through these points */ var m = vec3f(0); var n = 0f; for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { m += P[i].xyz; n += 1; } } m /= n; var c0 = vec3f(0); var c1 = vec3f(0); var c2 = vec3f(0);
  for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { let d = P[i].xyz - m; c0 += d * d.x; c1 += d * d.y; c2 += d * d.z; } } let tr = c0.x + c1.y + c2.z; if (tr < 1) { return 0; } var v = c0; if (c1.y > c0.x) { v = c1; } if (c2.z > max(c0.x, c1.y)) { v = c2; } var l = 0f; for (var k = 0; k < 4; k++) { v = vec3f(dot(c0, v), dot(c1, v), dot(c2, v)); l = length(v); if (l < 1e-6) { break; } v /= l; } return max(0, tr - l); }
fn one(h: u32) -> Fit { let u3 = vec4f(1, 1, 1, 0); var best: Fit; best.half = h; best.err = 0; let m1 = HALF[h]; for (var s = 0u; s < 2u; s++) { let mask = select(~m1 & 0xFFFFu, m1, s == 1u); var e = line(mask, u3); var top = 1e30; var keep: Fit;
    for (var r = 0; r < 3; r++) { var f: Fit; var be = 1e30; for (var p = 0u; p < 2u; p++) { let q0 = clamp(round((e[0] * 127 / 255 - f32(p)) / 2), vec4f(0), vec4f(63)); let q1 = clamp(round((e[1] * 127 / 255 - f32(p)) / 2), vec4f(0), vec4f(63)); let s0 = q0 * 2 + f32(p); let s1 = q1 * 2 + f32(p); let v0 = (s0 * 2 + floor(s0 / 64)) * u3; let v1 = (s1 * 2 + floor(s1 / 64)) * u3; let d = sq(v0 - e[0]) + sq(v1 - e[1]); if (d < be) { be = d; f.q[0] = vec4u(q0); f.q[1] = vec4u(q1); f.e[0] = v0; f.e[1] = v1; f.p[0] = p; } }
      var t: array<f32, 16>; for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { var bd = 1e30; for (var k = 0u; k < 8u; k++) { let x = sq(step8(f.e[0], f.e[1], k) - P[i] * u3); if (x < bd) { bd = x; f.idx[i] = k; } } f.err += bd; t[i] = W3[f.idx[i]] / 64; } } if (f.err < top) { top = f.err; keep = f; } e = refit(mask, &t, u3, e); }
    best.err += top; best.q[s * 2u] = keep.q[0]; best.q[s * 2u + 1u] = keep.q[1]; best.p[s] = keep.p[0]; for (var i = 0u; i < 16u; i++) { if (((mask >> i) & 1u) == 1u) { best.idx[i] = keep.idx[i]; } } } return best; }
fn bc7(lone: bool) { var solid = true; var flat = true; for (var i = 0u; i < 16u; i++) { solid = solid && P[i].w > 254.5; flat = flat && all(P[i] == P[0]); }
  var f = six(solid); var mode = 6u;
  if (!flat && f.err > 24) { let keep = P; for (var r = select(0u, 1u, solid); r < 4u; r++) { for (var i = 0u; i < 16u; i++) { P[i] = turn(keep[i], r); } let g = five(r); if (g.err < f.err) { f = g; mode = 5u; } } P = keep;
    if (solid) { var h = 0u; var b = 1e30; var h2 = 0u; var b2 = 1e30; for (var i = 0u; i < 16u; i++) { let s = spread(HALF[i]) + spread(~HALF[i] & 0xFFFFu); if (s < b) { b2 = b; h2 = h; b = s; h = i; } else if (s < b2) { b2 = s; h2 = i; } } let g = one(h); if (g.err < f.err) { f = g; mode = 1u; } let g2 = one(h2); if (g2.err < f.err) { f = g2; mode = 1u; } } }
  if (mode == 6u) { if (f.idx[0] > 7u) { let q = f.q[0]; f.q[0] = f.q[1]; f.q[1] = q; f.p = f.p.yxzw; for (var i = 0u; i < 16u; i++) { f.idx[i] = 15u - f.idx[i]; } } put(64u, 7u); for (var c = 0u; c < 4u; c++) { put(f.q[0][c], 7u); put(f.q[1][c], 7u); } put(f.p.x, 1u); put(f.p.y, 1u); put(f.idx[0], 3u); for (var i = 1u; i < 16u; i++) { put(f.idx[i], 4u); } }
  else if (mode == 5u) { if (f.idx[0] > 1u) { let a = f.q[0].xyz; let b = f.q[1].xyz; f.q[0] = vec4u(b, f.q[0].w); f.q[1] = vec4u(a, f.q[1].w); for (var i = 0u; i < 16u; i++) { f.idx[i] = 3u - f.idx[i]; } } if (f.idy[0] > 1u) { let a = f.q[0].w; f.q[0].w = f.q[1].w; f.q[1].w = a; for (var i = 0u; i < 16u; i++) { f.idy[i] = 3u - f.idy[i]; } }
    put(32u, 6u); put(f.rot, 2u); for (var c = 0u; c < 3u; c++) { put(f.q[0][c], 7u); put(f.q[1][c], 7u); } put(f.q[0].w, 8u); put(f.q[1].w, 8u); put(f.idx[0], 1u); for (var i = 1u; i < 16u; i++) { put(f.idx[i], 2u); } put(f.idy[0], 1u); for (var i = 1u; i < 16u; i++) { put(f.idy[i], 2u); } }
  else { let m1 = HALF[f.half]; for (var s = 0u; s < 2u; s++) { let first = select(0u, 15u, s == 1u); if (f.idx[first] > 3u) { let a = f.q[s * 2u]; f.q[s * 2u] = f.q[s * 2u + 1u]; f.q[s * 2u + 1u] = a; for (var i = 0u; i < 16u; i++) { if (((m1 >> i) & 1u) == s) { f.idx[i] = 7u - f.idx[i]; } } } }
    put(2u, 2u); put(f.half, 6u); for (var c = 0u; c < 3u; c++) { for (var j = 0u; j < 4u; j++) { put(f.q[j][c], 6u); } } put(f.p.x, 1u); put(f.p.y, 1u); for (var i = 0u; i < 16u; i++) { put(f.idx[i], select(3u, 2u, i == 0u || i == 15u)); } } }
fn bc4(c: u32) { /* eight steps between the least and the most */ var lo = 255f; var hi = 0f; for (var i = 0u; i < 16u; i++) { lo = min(lo, P[i][c]); hi = max(hi, P[i][c]); } lo = round(lo); hi = round(hi); put(u32(hi), 8u); put(u32(lo), 8u); if (hi <= lo) { pos += 48u; return; }
  for (var i = 0u; i < 16u; i++) { let k = u32(clamp(round((hi - P[i][c]) / (hi - lo) * 7), 0f, 7f)); put(select(select(k + 1u, 1u, k == 7u), 0u, k == 0u), 3u); } }
@compute @workgroup_size(8, 8) fn main(@builtin(global_invocation_id) g: vec3u) { if (g.x >= job.bw || g.y >= job.bh) { return; } let size = textureDimensions(src, 0) ;
  for (var i = 0u; i < 16u; i++) { let q = min(g.xy * 4u + vec2u(i & 3u, i >> 2u), size - 1u); P[i] = textureLoad(src, q, 0) * 255; }
  if (job.kind == 0u) { for (var i = 0u; i < 16u; i++) { P[i] = round(P[i]); } bc7(false); } else { bc4(0u); bc4(1u); }
  let o = job.at + g.y * job.row + g.x * 4u; dst[o] = out.x; dst[o + 1u] = out.y; dst[o + 2u] = out.z; dst[o + 3u] = out.w; }`;
const ways = new WeakMap();
const program = device => { let p = ways.get(device); if (!p) ways.set(device, p = device.createComputePipeline({ label: 'squeeze', layout: 'auto', compute: { module: device.createShaderModule({ label: 'squeeze', code: CODE }), entryPoint: 'main' } })); return p; };
export const formatOf = (two, srgb) => two ? 'bc5-rg-unorm' : srgb ? 'bc7-rgba-unorm-srgb' : 'bc7-rgba-unorm';
/** pack passing textures (rgba8 or rg8, all their levels) into a packed one: each { from, width, height, levels, x, y }, x and y whole blocks at every level. Bytes are taken as they are stored, so colours are weighed as the eye sees them */
export function pack(device, to, list, two) { const p = program(device), E = device.createCommandEncoder({ label: 'squeeze' }), jobs = []; let at = 0; const A = Math.max(256, device.limits.minUniformBufferOffsetAlignment);
  for (const q of list) for (let l = 0; l < q.levels; l++) { const bw = Math.ceil(Math.max(1, q.width >> l) / 4), bh = Math.ceil(Math.max(1, q.height >> l) / 4), row = Math.ceil(bw * 16 / 256) * 64; jobs.push({ bw, bh, row, at, l, q }); at += row * bh; }
  const store = device.createBuffer({ label: 'squeeze', size: at * 4, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC }), u = device.createBuffer({ label: 'squeeze', size: A * jobs.length, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST }), nums = new Uint32Array(A / 4 * jobs.length); jobs.forEach((j, i) => nums.set([j.bw, j.bh, j.row, j.at, j.l, two ? 1 : 0], i * A / 4)); device.queue.writeBuffer(u, 0, nums);
  const C = E.beginComputePass(); C.setPipeline(p); jobs.forEach((j, i) => { C.setBindGroup(0, device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [{ binding: 0, resource: j.q.from.createView({ format: two ? 'rg8unorm' : 'rgba8unorm', baseMipLevel: j.l, mipLevelCount: 1 }) }, { binding: 1, resource: { buffer: store } }, { binding: 2, resource: { buffer: u, offset: i * A, size: 32 } }] })); C.dispatchWorkgroups(Math.ceil(j.bw / 8), Math.ceil(j.bh / 8)); }); C.end();
  for (const j of jobs) E.copyBufferToTexture({ buffer: store, offset: j.at * 4, bytesPerRow: j.row * 4, rowsPerImage: j.bh }, { texture: to, mipLevel: j.l, origin: [(j.q.x ?? 0) >> j.l, (j.q.y ?? 0) >> j.l] }, [j.bw * 4, j.bh * 4]);
  device.queue.submit([E.finish()]); store.destroy(); u.destroy(); }
/** pieces of a sheet (kit/atlas.ts): their levels are bytes already */
export function packPieces(device, to, pieces, two) { const list = pieces.map(({ x, y, r }) => { const from = device.createTexture({ label: 'squeeze', size: [r.W, r.H], mipLevelCount: r.levels.length, format: two ? 'rg8unorm' : 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST }); r.levels.forEach((d, l) => device.queue.writeTexture({ texture: from, mipLevel: l }, d, { bytesPerRow: (r.W >> l) * (two ? 2 : 4) }, [r.W >> l, r.H >> l])); return { from, width: r.W, height: r.H, levels: r.levels.length, x, y }; }); pack(device, to, list, two); for (const q of list) q.from.destroy(); }
/** pictures that lose too much: the paving, right under the rider's nose */ const WHOLE = /setts\/n/;
/** from now on every still picture that arrives as an image is packed */
export function squeeze(renderer) { const B = renderer.backend, device = B.device, I = renderer.info; if (!device?.features.has('texture-compression-bc') || new URLSearchParams(location.search).has('nosqueeze')) return;
  const images = [globalThis.ImageBitmap, globalThis.HTMLImageElement].filter(Boolean), create = B.createTexture, update = B.updateTexture, small = B.generateMipmaps, two = t => t.format === RGFormat;
  const drawn = (t, o) => globalThis.HTMLCanvasElement && t.image instanceof HTMLCanvasElement && o.width * o.height > 1e6, fits = (t, o) => (images.some(c => t.image instanceof c) || drawn(t, o)) && !t.isRenderTargetTexture && !t.isStorageTexture && !t.isArrayTexture && !t.isCubeTexture && !t.isCompressedTexture && t.type === UnsignedByteType && (t.format === RGBAFormat || two(t)) && !t.internalFormat && !t.mipmaps?.length && o.width % 4 === 0 && o.height % 4 === 0 && o.width >= 128 && o.height >= 128 && !WHOLE.test(t.image.from ?? '');
  B.squeezes = true; B.createTexture = function (t, o) { const sheet = t.userData.sheet; if (!sheet && !fits(t, o)) return create.call(this, t, o); if (sheet) o.levels = sheet; const d = this.get(t), format = formatOf(two(t), t.colorSpace === SRGBColorSpace), D = { label: t.name, size: { width: o.width, height: o.height, depthOrArrayLayers: 1 }, mipLevelCount: o.levels, sampleCount: 1, dimension: '2d', format, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.COPY_SRC };
    d.format = format; d.texture = device.createTexture(D); d.initialized = true; d.textureDescriptorGPU = D; d.squeezed = true; };
  B.updateTexture = function (t, o) { const d = this.get(t); if (!d.squeezed) return update.call(this, t, o); if (t.userData.sheet) { d.version = t.version; return; } const { width: w, height: h } = d.textureDescriptorGPU.size, levels = d.textureDescriptorGPU.mipLevelCount, plain = two(t) ? 'rg8unorm' : 'rgba8unorm', srgb = t.colorSpace === SRGBColorSpace && !two(t);
    const T = device.createTexture({ label: 'squeeze', size: [w, h], mipLevelCount: levels, format: srgb ? plain + '-srgb' : plain, viewFormats: [plain], usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.RENDER_ATTACHMENT });
    device.queue.copyExternalImageToTexture({ source: o.image, flipY: t.flipY }, { texture: T, premultipliedAlpha: t.premultiplyAlpha }, [w, h]); if (levels > 1) this.textureUtils._generateMipmaps(T); pack(device, d.texture, [{ from: T, width: w, height: h, levels }], two(t)); T.destroy(); d.version = t.version;
    /* the largest are made once and never sent again: let the copy outside the graphics chip go too */ if (w * h > 2.4e7 && o.image.close) { o.image.close(); t.image = { width: w, height: h }; } };
  B.generateMipmaps = function (t, e) { if (!this.get(t).squeezed) small.call(this, t, e); };
  /* and count them as what they are */ const size = I._getTextureMemorySize; if (size) I._getTextureMemorySize = function (t, o) { const d = B.get(t); if (!d.squeezed) return size.call(this, t, o); let n = 0; const D = d.textureDescriptorGPU; for (let l = 0; l < D.mipLevelCount; l++) n += Math.ceil(Math.max(1, D.size.width >> l) / 4) * Math.ceil(Math.max(1, D.size.height >> l) / 4) * 16; return n; }; }
