import earcut from 'earcut';
import type { Mat, Mesh, P2, RGB, V3, Instances } from './types.ts';

export type Rand = () => number;
export const rng = (seed: number): Rand => { let a = Math.imul(seed ^ 0x51ed270b, 0x9e3779b1) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export const pick = <T>(r: Rand, l: readonly T[]): T => l[Math.min(l.length - 1, Math.floor(r() * l.length))];
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const TAB = (() => { const r = rng(9), t = new Float32Array(4096); for (let i = 0; i < 4096; i++) t[i] = r(); return t; })();
const hash = (x: number, y: number) => TAB[(x * 57 + y * 1013) & 4095];
export function noise(x: number, y: number) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return lerp(lerp(hash(i, j), hash(i + 1, j), u), lerp(hash(i, j + 1), hash(i + 1, j + 1), u), v); }
export const mix = (a: RGB, b: RGB, t: number): RGB => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/** affine 3x4, row major */
type M = [number, number, number, number, number, number, number, number, number, number, number, number];
const ID: M = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
const mul = (a: M, b: M): M => { const o = [] as unknown as M; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) o[r * 4 + c] = a[r * 4] * b[c] + a[r * 4 + 1] * b[4 + c] + a[r * 4 + 2] * b[8 + c] + (c === 3 ? a[r * 4 + 3] : 0); return o; };
const ap = (m: M, p: V3): V3 => [m[0] * p[0] + m[1] * p[1] + m[2] * p[2] + m[3], m[4] * p[0] + m[5] * p[1] + m[6] * p[2] + m[7], m[8] * p[0] + m[9] * p[1] + m[10] * p[2] + m[11]];
const dir = (m: M, p: V3): V3 => [m[0] * p[0] + m[1] * p[1] + m[2] * p[2], m[4] * p[0] + m[5] * p[1] + m[6] * p[2], m[8] * p[0] + m[9] * p[1] + m[10] * p[2]];
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const norm = (a: V3): V3 => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

interface Buf { p: number[]; n: number[]; t: number[]; c: number[]; i: number[]; s: number[]; /** blinds: way to the rolled-up place and the hour */ r: number[]; /** stretches of the index that throw no shadow: from, to, from, to */ q: number[]; w: number[] }
/** cleanliness 0..1 at a point of the façade frame */
export type Dirt = (p: V3, n: V3) => number;
/** materials that carry a painted soot map */
const SOILED = new Set<Mat>(['limestone', 'limestoneAshlar', 'plaster', 'brick']);
/** a sweep profile: [out, up][] from bottom to top */
export type Prof = P2[];

/**
 * Mesh accumulator. Local frame of a front: x right seen from the street, y up, z towards the street (0 = wall face).
 * Two transforms: local -> façade frame (stack, `at`), façade -> world (`frame`), then `warp` in world space (sag, lean).
 */
export class B {
  bufs = new Map<Mat, Buf>(); inst = new Map<string, { part: string; material: Mat; m: number[]; t: number[] }>();
  mat: Mat = 'limestone'; tint: RGB = [1, 1, 1]; dirt: Dirt | null = null; warp: ((p: V3) => V3) | null = null;
  /** current front has a painted soot map: its number, and the dirt of undersides and reveals that comes on top */ map: { id: number; rel: Dirt } | null = null; /** far houses make do with fewer materials */ swap: Partial<Record<Mat, [Mat, RGB]>> | null = null;
  /** a blind that can be rolled up: where each corner lies then, and the hour of it */ fold: ((p: V3) => V3) | null = null; shut = 99;
  private L: M = ID; private W: M = ID;
  use(m: Mat, tint: RGB = [1, 1, 1]) { const w = this.swap?.[m]; if (w) { m = w[0]; tint = [tint[0] * w[1][0], tint[1] * w[1][1], tint[2] * w[1][2]]; } this.mat = m; this.tint = tint; return this; }
  /** façade frame from plan point a towards c; with bend, the front is an arc of that radius with a and c as its ends (convex) and x runs along the arc */
  frame(a: P2, c: P2, y: number, bend = 0) { const l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, x = (c[0] - a[0]) / l, z = (c[1] - a[1]) / l; this.W = [x, 0, -z, a[0], 0, 1, 0, y, z, 0, x, a[1]]; this.L = ID; if (bend) { const H = Math.sqrt(Math.max(0, bend * bend - l * l / 4)); this.C = { x: (a[0] + c[0]) / 2 + z * H, z: (a[1] + c[1]) / 2 - x * H, R: bend, L: 2 * bend * Math.asin(Math.min(1, l / 2 / bend)), ux: x, uz: z, y }; } else this.C = null; return this; }
  private C: { x: number; z: number; R: number; L: number; ux: number; uz: number; y: number } | null = null;
  private place(f: V3): V3 { const c = this.C; if (!c) return ap(this.W, f); const t = (f[0] - c.L / 2) / c.R, s = Math.sin(t), k = Math.cos(t), r = c.R + f[2]; return [c.x + r * (c.ux * s - c.uz * k), c.y + f[1], c.z + r * (c.uz * s + c.ux * k)]; }
  private turn(f: V3, n: V3): V3 { const c = this.C; if (!c) return dir(this.W, n); const t = (f[0] - c.L / 2) / c.R, s = Math.sin(t), k = Math.cos(t), nx = c.ux * s - c.uz * k, nz = c.uz * s + c.ux * k, tx = c.ux * k + c.uz * s, tz = c.uz * k - c.ux * s; return [tx * n[0] + nx * n[2], n[1], tz * n[0] + nz * n[2]]; }
  world() { this.C = null; this.W = ID; this.L = ID; return this; }
  /** nested frame: move, turn about y (yaw), then about x (pitch), then z (roll) */
  at(x: number, y: number, z: number, yaw: number, fn: () => void, pitch = 0, roll = 0) {
    const k = this.L, c = Math.cos(yaw), s = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll);
    let m = mul(k, [c, 0, s, x, 0, 1, 0, y, -s, 0, c, z]); if (pitch) m = mul(m, [1, 0, 0, 0, 0, cp, -sp, 0, 0, sp, cp, 0]); if (roll) m = mul(m, [cr, -sr, 0, 0, sr, cr, 0, 0, 0, 0, 1, 0]);
    this.L = m; try { fn(); } finally { this.L = k; } return this;
  }
  pt(p: V3): V3 { const w = this.place(ap(this.L, p)); return this.warp ? this.warp(w) : w; }
  nrm(n: V3): V3 { return this.turn(ap(this.L, [0, 0, 0]), dir(this.L, n)); }
  buf(m: Mat = this.mat) { let b = this.bufs.get(m); if (!b) this.bufs.set(m, b = { p: [], n: [], t: [], c: [], i: [], s: [], r: [], q: [], w: [] }); return b; }
  /** no chamfers: for what is never seen from near by */ sharp = false; /** longest piece of a moulding: short where dirt is painted corner by corner and seen from near by */ step = 1.2;
  /** what fn builds throws no shadow: joinery deep in its opening, before the pane that throws it anyway */ quiet(fn: () => void) { const was = new Map([...this.bufs].map(([m, b]) => [m, b.i.length])); fn(); for (const [m, b] of this.bufs) { const a = was.get(m) ?? 0; if (b.i.length > a) b.q.push(a, b.i.length); } }
  /** what fn builds throws a shadow only where the rider can see it: wares behind a pane */ ware(fn: () => void) { const was = new Map([...this.bufs].map(([m, b]) => [m, b.i.length])); fn(); for (const [m, b] of this.bufs) { const a = was.get(m) ?? 0; if (b.i.length > a) b.w.push(a, b.i.length); } }
  v(p: V3, n: V3, uv?: P2, a?: number): number {
    const b = this.buf(), f = ap(this.L, p), m = dir(this.L, n), w = this.place(f), W = this.warp ? this.warp(w) : w, N = this.turn(f, m);
    if (!uv) { const ax = Math.abs(m[0]), ay = Math.abs(m[1]), az = Math.abs(m[2]); uv = az >= ax && az >= ay ? [f[0], f[1]] : ax > ay ? [f[2] + f[0], f[1]] : [f[0], f[2]]; }
    const soiled = SOILED.has(this.mat), jut = soiled && f[2] > 0.07 && m[1] > -0.2, g = soiled ? this.map : null; if (soiled) /* what stands out is washed by the rain: it does not wear the wall's soot */ b.s.push(f[0], f[1], g && !jut ? g.id : -1); const k = a ?? (g ? g.rel(f, m) * (jut ? 0.9 : 1) : this.dirt ? this.dirt(f, m) : m[1] < -0.5 ? 0.5 : 0.9);
    if (this.mat === 'awning') { if (this.fold) { const q = this.place(ap(this.L, this.fold(p))), e = this.warp ? this.warp(q) : q; b.r.push(e[0] - W[0], e[1] - W[1], e[2] - W[2], this.shut); } else b.r.push(0, 0, 0, 99); }
    b.p.push(W[0], W[1], W[2]); b.n.push(N[0], N[1], N[2]); b.t.push(uv[0], uv[1]); b.c.push(this.tint[0], this.tint[1], this.tint[2], k); return b.p.length / 3 - 1;
  }
  tri(a: number, c: number, d: number) { this.buf().i.push(a, c, d); }
  /** convex polygon, counter-clockwise from the front */
  poly(pts: V3[], uv?: P2[], a?: number, nn?: V3): this {
    if (this.C && pts.length === 4) { // on a bent front long flat pieces follow the curve
      const X = pts.map((p) => ap(this.L, p)[0]), u = Math.max(Math.abs(X[1] - X[0]), Math.abs(X[2] - X[3])), v = Math.max(Math.abs(X[3] - X[0]), Math.abs(X[2] - X[1])), n = Math.ceil(Math.max(u, v) / 0.45);
      if (n > 1) { const m = <T extends number[]>(p: T, q: T, t: number) => p.map((e, i) => lerp(e, q[i], t)) as T, [p, q, r, s] = u >= v ? [0, 1, 2, 3] : [1, 2, 3, 0], keep = nn; for (let k = 0; k < n; k++) { const t = k / n, w = (k + 1) / n, Q = [m(pts[p], pts[q], t), m(pts[p], pts[q], w), m(pts[s], pts[r], w), m(pts[s], pts[r], t)], T = uv && [m(uv[p], uv[q], t), m(uv[p], uv[q], w), m(uv[s], uv[r], w), m(uv[s], uv[r], t)]; this.raw(Q, T, a, keep); } return this; }
    }
    return this.raw(pts, uv, a, nn);
  }
  private raw(pts: V3[], uv?: P2[], a?: number, nn?: V3) {
    let n: V3 = [0, 0, 0]; if (nn) n = nn; else { for (let i = 1; i + 1 < pts.length; i++) { const c = cross(sub(pts[i], pts[0]), sub(pts[i + 1], pts[0])); n = [n[0] + c[0], n[1] + c[1], n[2] + c[2]]; } if (Math.hypot(...n) < 1e-9) return this; n = norm(n); }
    const id = pts.map((p, i) => this.v(p, n, uv?.[i], a)); for (let i = 1; i + 1 < id.length; i++) this.tri(id[0], id[i], id[i + 1]); return this;
  }
  quad(a: V3, b: V3, c: V3, d: V3, uv?: P2[], k?: number) { return this.poly([a, b, c, d], uv, k); }
  /** box with chamfered edges (bevel 0 = plain). skip: any of 'lrbtfk' (left right bottom top front back) */
  box(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, e = 0, skip = 'k') {
    const f = (c: string) => !skip.includes(c), X = [x0, x1], Y = [y0, y1], Z = [z0, z1];
    e = this.sharp ? 0 : Math.min(e, (x1 - x0) / 2.01, (y1 - y0) / 2.01, (z1 - z0) / 2.01);
    // a face pulled in by e on its two tangent axes unless the neighbour is skipped
    const xa = f('l') ? x0 + e : x0, xb = f('r') ? x1 - e : x1, ya = f('b') ? y0 + e : y0, yb = f('t') ? y1 - e : y1, za = f('k') ? z0 + e : z0, zb = f('f') ? z1 - e : z1;
    if (f('f')) this.quad([xa, ya, z1], [xb, ya, z1], [xb, yb, z1], [xa, yb, z1]);
    if (f('k')) this.quad([xb, ya, z0], [xa, ya, z0], [xa, yb, z0], [xb, yb, z0]);
    if (f('r')) this.quad([x1, ya, zb], [x1, ya, za], [x1, yb, za], [x1, yb, zb]);
    if (f('l')) this.quad([x0, ya, za], [x0, ya, zb], [x0, yb, zb], [x0, yb, za]);
    if (f('t')) this.quad([xa, y1, zb], [xb, y1, zb], [xb, y1, za], [xa, y1, za]);
    if (f('b')) this.quad([xa, y0, za], [xb, y0, za], [xb, y0, zb], [xa, y0, zb]);
    if (!e) return this;
    const S = 'lr', T = 'bt', D = 'kf', cx = [xa, xb], cy = [ya, yb], cz = [za, zb];
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      if (f(S[i]) && f(T[j])) this.edge([X[i], cy[j], za], [X[i], cy[j], zb], [cx[i], Y[j], zb], [cx[i], Y[j], za], i === j);
      if (f(S[i]) && f(D[j])) this.edge([X[i], ya, cz[j]], [X[i], yb, cz[j]], [cx[i], yb, Z[j]], [cx[i], ya, Z[j]], i !== j);
      if (f(T[i]) && f(D[j])) this.edge([xa, Y[i], cz[j]], [xb, Y[i], cz[j]], [xb, cy[i], Z[j]], [xa, cy[i], Z[j]], i === j);
      for (let k = 0; k < 2; k++) if (f(S[i]) && f(T[j]) && f(D[k])) { const t: V3[] = [[X[i], cy[j], cz[k]], [cx[i], Y[j], cz[k]], [cx[i], cy[j], Z[k]]]; if ((i + j + k) % 2 === 0) t.reverse(); this.poly(t); }
    }
    return this;
  }
  private edge(a: V3, b: V3, c: V3, d: V3, flip: boolean) { return flip ? this.poly([d, c, b, a]) : this.poly([a, b, c, d]); }
  /**
   * Moulding along x with profile [z, y][] bottom to top. mL/mR: mitre factors (tan of half the turn) so that it meets the next front;
   * capL/capR close the ends. Shallow angles between segments are smoothed.
   */
  sweep(prof: Prof, x0: number, x1: number, o: { y?: number; mL?: number; mR?: number; capL?: boolean; capR?: boolean; maxStep?: number } = {}) {
    const { y = 0, mL = 0, mR = 0, capL = true, capR = true } = o, n = prof.length - 1, sn: P2[] = [];
    for (let i = 0; i < n; i++) { const dz = prof[i + 1][0] - prof[i][0], dy = prof[i + 1][1] - prof[i][1], l = Math.hypot(dz, dy) || 1; sn.push([dy / l, -dz / l]); }
    const N = Math.max(1, Math.ceil((x1 - x0) / (o.maxStep ?? this.step))), avg = (a: P2, c: P2): P2 => { const l = Math.hypot(a[0] + c[0], a[1] + c[1]); return [(a[0] + c[0]) / l, (a[1] + c[1]) / l]; };
    for (let i = 0; i < n; i++) {
      const s = sn[i], p = prof[i], q = prof[i + 1]; if (Math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-5) continue;
      const na = i && sn[i - 1][0] * s[0] + sn[i - 1][1] * s[1] > 0.72 ? avg(sn[i - 1], s) : s, nb = i + 1 < n && sn[i + 1][0] * s[0] + sn[i + 1][1] * s[1] > 0.72 ? avg(sn[i + 1], s) : s;
      const row = (r: P2, m: P2) => { const id: number[] = []; for (let k = 0; k <= N; k++) { const a = x0 - r[0] * mL, c = x1 + r[0] * mR; id.push(this.v([lerp(a, c, k / N), y + r[1], r[0]], [0, m[1], m[0]])); } return id; };
      const A = row(p, na), C = row(q, nb); for (let k = 0; k < N; k++) { this.tri(A[k], A[k + 1], C[k + 1]); this.tri(A[k], C[k + 1], C[k]); }
    }
    if (capL) this.cap(prof, x0, y, -1); if (capR) this.cap(prof, x1, y, 1); return this;
  }
  private cap(prof: Prof, x: number, y: number, s: number) {
    const z0 = Math.min(0, ...prof.map((p) => p[0])), pts: P2[] = [...prof]; if (prof[prof.length - 1][0] > z0) pts.push([z0, prof[prof.length - 1][1]]); if (prof[0][0] > z0) pts.push([z0, prof[0][1]]);
    this.flat(pts, (p) => [x, y + p[1], p[0]], [s, 0, 0]);
  }
  /** any simple polygon given in 2D, placed by `to`, facing n */
  flat(pts: P2[], to: (p: P2) => V3, n: V3, a?: number, uv?: (p: P2) => P2) {
    const t = earcut(pts.flat()), q = pts.map(to), id = q.map((p, i) => this.v(p, n, uv?.(pts[i]), a));
    for (let i = 0; i < t.length; i += 3) { const c = cross(sub(q[t[i + 1]], q[t[i]]), sub(q[t[i + 2]], q[t[i]])); if (c[0] * n[0] + c[1] * n[1] + c[2] * n[2] > 0) this.tri(id[t[i]], id[t[i + 1]], id[t[i + 2]]); else this.tri(id[t[i]], id[t[i + 2]], id[t[i + 1]]); }
    return this;
  }
  /** profile [z, y][] (closed outline, counter-clockwise when seen from +x with z to the left... any winding) extruded along x */
  slab(outline: P2[], x0: number, x1: number, back = true) {
    let s = 0; outline.forEach((p, i) => { const q = outline[(i + 1) % outline.length]; s += p[0] * q[1] - q[0] * p[1]; }); const o = s > 0 ? outline : [...outline].reverse();
    // o is counter-clockwise in (z right, y up); outward normal of p->q is (dy, -dz)
    for (let i = 0; i < o.length; i++) { const p = o[i], q = o[(i + 1) % o.length]; if (!back && p[0] <= 0 && q[0] <= 0) continue; this.poly([[x0, p[1], p[0]], [x1, p[1], p[0]], [x1, q[1], q[0]], [x0, q[1], q[0]]]); }
    this.flat(o, (p) => [x1, p[1], p[0]], [1, 0, 0]); this.flat(o, (p) => [x0, p[1], p[0]], [-1, 0, 0]); return this;
  }
  /** flat bar bent in the xy plane: w wide in the plane, d deep (z0 back). */
  bar(pts: P2[], w: number, d: number, z0 = 0, closed = false, back = true, /** two faces meeting in a ridge: enough for thin ironwork */ ridge = false) {
    const N = pts.length, o = (i: number): P2 => { const a = closed ? pts[(i + N - 1) % N] : pts[Math.max(0, i - 1)], c = closed ? pts[(i + 1) % N] : pts[Math.min(N - 1, i + 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1; return [-(c[1] - a[1]) / l * w / 2, (c[0] - a[0]) / l * w / 2]; };
    const e = Math.min(w, d) * 0.22, z1 = z0 + d;
    for (let i = 0; i < (closed ? N : N - 1); i++) {
      const j = (i + 1) % N, p = pts[i], q = pts[j], a = o(i), c = o(j), k = 1 - 2 * e / w;
      const F = (P: P2, O: P2, s: number, z: number): V3 => [P[0] + O[0] * s, P[1] + O[1] * s, z];
      if (ridge) { this.poly([F(p, a, 1, z0), F(p, a, 0, z1), F(q, c, 0, z1), F(q, c, 1, z0)]); this.poly([F(q, c, -1, z0), F(q, c, 0, z1), F(p, a, 0, z1), F(p, a, -1, z0)]); continue; }
      this.poly([F(p, a, -k, z1), F(q, c, -k, z1), F(q, c, k, z1), F(p, a, k, z1)]);
      this.poly([F(p, a, 1, z0), F(p, a, k, z1), F(q, c, k, z1), F(q, c, 1, z0)]); this.poly([F(q, c, -1, z0), F(q, c, -k, z1), F(p, a, -k, z1), F(p, a, -1, z0)]);
      if (back) this.poly([F(p, a, 1, z0), F(q, c, 1, z0), F(q, c, -1, z0), F(p, a, -1, z0)]);
    }
    return this;
  }
  /** turned shape about y: [radius, y][] bottom to top */
  lathe(prof: P2[], seg = 12, a?: number) {
    const s: P2[] = []; for (let i = 0; i + 1 < prof.length; i++) { const dr = prof[i + 1][0] - prof[i][0], dy = prof[i + 1][1] - prof[i][1], l = Math.hypot(dr, dy) || 1; s.push([dy / l, -dr / l]); }
    s.forEach((n, i) => {
      const row = (r: P2) => Array.from({ length: seg + 1 }, (_, k) => { const t = k / seg * Math.PI * 2, c = Math.cos(t), q = Math.sin(t); return this.v([c * r[0], r[1], q * r[0]], [c * n[0], n[1], q * n[0]], [t * Math.max(0.05, r[0]), r[1]], a); });
      const A = row(prof[i]), C = row(prof[i + 1]); for (let k = 0; k < seg; k++) { if (prof[i][0] > 1e-5) this.tri(A[k], C[k + 1], A[k + 1]); if (prof[i + 1][0] > 1e-5) this.tri(A[k], C[k], C[k + 1]); }
    }); return this;
  }
  /** tube between two points */
  rod(a: V3, c: V3, r: number, seg = 5) {
    const d = norm(sub(c, a)), u = norm(cross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), w = cross(d, u), P = (o: V3, t: number): [V3, V3] => { const x = Math.cos(t), y = Math.sin(t), n: V3 = [u[0] * x + w[0] * y, u[1] * x + w[1] * y, u[2] * x + w[2] * y]; return [[o[0] + n[0] * r, o[1] + n[1] * r, o[2] + n[2] * r], n]; };
    const id: number[] = []; for (let k = 0; k <= seg; k++) { const t = k / seg * Math.PI * 2; for (const o of [a, c]) { const [p, n] = P(o, t); id.push(this.v(p, n)); } }
    for (let k = 0; k < seg; k++) { const i = k * 2; this.tri(id[i], id[i + 2], id[i + 3]); this.tri(id[i], id[i + 3], id[i + 1]); } return this;
  }
  /** instance of a part at a local place; scale sx,sy,sz */
  put(part: string, material: Mat, x: number, y: number, z: number, yaw = 0, s: V3 = [1, 1, 1], tint: RGB = [1, 1, 1], a?: number, pitch = 0, roll = 0) {
    const k = part + '|' + material; let q = this.inst.get(k); if (!q) this.inst.set(k, q = { part, material, m: [], t: [] });
    this.at(x, y, z, yaw, () => {
      const o = this.pt([0, 0, 0]), h = 0.5, ax = ([[h, 0, 0], [0, h, 0], [0, 0, h]] as V3[]).map((e, i) => { const p = this.pt(e); return [0, 1, 2].map((j) => (p[j] - o[j]) / h * s[i]); });
      q!.m.push(...ax[0], 0, ...ax[1], 0, ...ax[2], 0, ...o, 1);
      const f = ap(this.L, [0, 0, 0]); q!.t.push(...tint, a ?? (this.dirt ? this.dirt([f[0], f[1], Math.max(0, f[2])], [0, 0, 1]) : 0.9));
    }, pitch, roll); return this;
  }
  finish(): Mesh[] {
    /* the lists go with it: whoever keeps the builder in a function of his would keep some 45 MB of them */ const all = [...this.bufs]; this.bufs.clear();
    return all.filter(([, b]) => b.i.length).map(([material, b]) => {
      const color = new Uint8Array(b.c.length); b.c.forEach((v, i) => { color[i] = Math.round(clamp(v) * 255); });
      /* our own numbers, that no file shares: once they are on the graphics chip the page may let them go (render/still.ts) */ const position = Object.assign(new Float32Array(b.p), { made: true });
      return { material, position, normal: new Float32Array(b.n), uv: new Float32Array(b.t), color, index: new Uint32Array(b.i), ...(b.s.length ? { soil: new Float32Array(b.s) } : {}), ...(b.r.length ? { roll: new Float32Array(b.r) } : {}), ...(b.q.length ? { quiet: b.q } : {}), ...(b.w.length ? { ware: b.w } : {}) };
    });
  }
  instances(): Instances[] { return [...this.inst.values()].map((q) => ({ part: q.part, material: q.material, matrices: new Float32Array(q.m), tints: new Float32Array(q.t) })); }
}
/** mitre factor at a corner between plan directions: tan of half the turn, + for an outside corner */
export function mitre(a: P2, b: P2, c: P2) { const u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - b[0], c[1] - b[1]], cr = u[0] * v[1] - u[1] * v[0], dt = u[0] * v[0] + u[1] * v[1]; return Math.max(-3, Math.min(3, Math.tan(Math.atan2(-cr, dt) / 2))); }
/** curve helper for mouldings: quarter turns etc. from (z0,y0) to (z1,y1). kind 'ovolo' bulges, 'cavetto' hollows, 'cyma' does both */
export function curve(z0: number, y0: number, z1: number, y1: number, kind: 'ovolo' | 'cavetto' | 'cyma', n = 5): Prof {
  const o: Prof = []; for (let i = 0; i <= n; i++) { const t = i / n, a = t * Math.PI / 2; let u: number, w: number; if (kind === 'ovolo') { u = Math.sin(a); w = 1 - Math.cos(a); } else if (kind === 'cavetto') { u = 1 - Math.cos(a); w = Math.sin(a); } else { u = t; w = t - Math.sin(t * Math.PI * 2) / (Math.PI * 2) * 0.9; } o.push([lerp(z0, z1, kind === 'cyma' ? w : u), lerp(y0, y1, kind === 'cyma' ? u : w)]); } return o;
}
