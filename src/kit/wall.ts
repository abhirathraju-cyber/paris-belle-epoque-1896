/** Wall sheet with real openings, thick reveals, chamfered arrises, optional channelled courses, and dirt worked out from what sticks out. */
import { B, clamp, noise, type Dirt } from './mesh.ts';
import type { P2, V3 } from './types.ts';

export type Head = 'flat' | 'seg' | 'round';
export interface Opening { x0: number; x1: number; y0: number; y1: number; head: Head; depth: number }
export const rise = (w: number, h: Head) => (h === 'round' ? w / 2 : h === 'seg' ? w * 0.13 : 0);
/** arch line from left springing to right springing */
export function arc(x0: number, x1: number, y1: number, head: Head, n = head === 'round' && x1 - x0 > 1.6 ? 24 : 10): P2[] {
  const w = x1 - x0, r = rise(w, head); if (!r) return [[x0, y1], [x1, y1]];
  const R = (w * w / 4 + r * r) / (2 * r), a = Math.asin(clamp(w / 2 / R)); return Array.from({ length: n + 1 }, (_, i) => { const t = -a + 2 * a * i / n; return [(x0 + x1) / 2 + Math.sin(t) * R, y1 - R + Math.cos(t) * R] as P2; });
}
/**
 * Weather on a front, worked out from its mouldings. Soot stays where rain never comes (under cornices, hoods, sills and balconies, in reveals);
 * rain runs off the ends of sills and hoods and keeps the wall below them pale, and washes the faces that stand out. amount 0 = lately cleaned, 1 = never.
 */
export class Soil {
  over: { x0: number; x1: number; y: number; d: number }[] = []; drip: { x: number; y: number; l: number; k: number; /** half width */ w: number }[] = [];
  /** brown runs below iron */ rust: { x: number; y: number; l: number; k: number; w: number }[] = [];
  constructor(public amount: number, public seed: number, public foot = true) { }
  add(x0: number, x1: number, y: number, d: number) { this.over.push({ x0, x1, y, d }); }
  /** water running off a point: a pale streak below it */
  run(x: number, y: number, l: number, k = 1, w = 0.1) { this.drip.push({ x, y, l, k, w }); }
  private n = 0; rand() { this.n++; return noise(this.seed * 97 + this.n * 17.31, this.n * 5.77) * 1.6 % 1; }
  stain(x: number, y: number, l: number, k = 0.7, w = 0.035) { this.rust.push({ x, y, l, k, w }); }
  /** what the painted map cannot know: undersides, tops and reveals */
  rel(): Dirt { const Q = 0.5 + 0.5 * this.amount; return (p, n) => { let a = 1; if (n[1] < -0.6) a *= 1 - 0.8 * Q; else if (n[1] < -0.2) a *= 1 - 0.5 * Q; else if (n[1] > 0.7) a *= 1 - 0.35 * Q; if (p[2] < -0.02) a *= 1 - 0.5 * clamp(-p[2] / 0.3); return clamp(a, 0.04, 1); }; }
  sill(x0: number, x1: number, y: number, d = 0.13) { this.over.push({ x0: x0 + 0.06, x1: x1 - 0.06, y, d }); const h = (i: number) => noise(x0 * 7 + i * 5, y * 3 + this.seed); this.run(x0, y + 0.02, 0.7 + h(1) * 1.3, 0.6 + h(2) * 0.4); this.run(x1, y + 0.02, 0.7 + h(3) * 1.3, 0.6 + h(4) * 0.4); }
  fn(): Dirt {
    const q = this.amount, Q = 0.5 + 0.5 * q, base = 1 - 0.4 * q, cell = 0.5, bin = <T,>(l: T[], lo: (t: T) => number, hi: (t: T) => number) => { const m = new Map<number, T[]>(); for (const t of l) for (let i = Math.floor(lo(t) / cell); i <= Math.floor(hi(t) / cell); i++) { const g = m.get(i); if (g) g.push(t); else m.set(i, [t]); } return m; };
    const O = bin(this.over, (o) => o.x0 - 0.2, (o) => o.x1 + 0.2), R = bin(this.drip, (o) => o.x - o.w * 2.5, (o) => o.x + o.w * 2.5), none: never[] = [];
    return (p: V3, n: V3) => {
      const [x, y, z] = p, key = Math.floor(x / cell), over = O.get(key) ?? none, drip = R.get(key) ?? none; let dark = 1, wash = 0;
      for (const o of over) if (y < o.y - 0.002 && y > o.y - 5 && z < o.d) { const t = o.y - y, e = clamp(Math.min(x - o.x0, o.x1 - x) / 0.2 + 1), near = 1 - Math.max(0, z) / o.d * 0.5; if (e) dark *= 1 - e * near * Q * Math.min(0.95, 0.85 * Math.exp(-t / (o.d * 1.9 + 0.1)) + 0.34 * Math.exp(-t / (o.d * 4 + 0.4))); }
      if (z < 0.14) for (const o of drip) if (y < o.y) { const d = (x - o.x) / o.w; if (d * d < 6) wash = Math.max(wash, o.k * Math.exp(-d * d) * Math.exp(-(o.y - y) / o.l)); }
      if (z > 0.05 && n[2] > 0.6) wash = Math.max(wash, 0.55 * clamp(z / 0.16) * (dark > 0.8 ? 1 : 0.35)); // faces that stand out in the rain
      let a = (base + (1 - base) * wash) * (dark + (1 - dark) * wash * 0.75);
      if (n[1] < -0.6) a *= 1 - 0.75 * Q; else if (n[1] < -0.2) a *= 1 - 0.5 * Q; else if (n[1] > 0.7) a *= 1 - 0.35 * Q;
      if (this.foot) a *= 1 - 0.62 * Math.exp(-Math.max(0, y) / 0.5);
      if (z < -0.02) a *= 1 - 0.5 * clamp(-z / 0.3);
      return clamp(a, 0.04, 1);
    };
  }
}
export interface WallOpt { /** extra grid lines */ xs?: number[]; ys?: number[]; mL?: number; mR?: number; /** channelled courses between y0 and y1 */ refend?: { y0: number; y1: number; pitch: number; d?: number; w?: number }; grid?: number; chamfer?: number; seed?: number; /** no extra lines for dirt: a painted map carries it */ plain?: boolean }
const uniq = (l: number[], lo: number, hi: number, e = 0.012) => { const o: number[] = []; for (const v of [lo, hi, ...l].filter((v) => v >= lo && v <= hi).sort((a, c) => a - c)) if (!o.length || v - o[o.length - 1] > e) o.push(v); else if (v === hi) o[o.length - 1] = hi; return o; };
const dense = (l: number[], g: number) => { const o = [l[0]]; for (let i = 1; i < l.length; i++) { const n = Math.ceil((l[i] - l[i - 1]) / g); for (let k = 1; k <= n; k++) o.push(l[i - 1] + (l[i] - l[i - 1]) * k / n); } return o; };

/** wall x0..x1, y0..y1 at z=0 in the current material */
export function wall(b: B, x0: number, x1: number, y0: number, y1: number, ops: Opening[], o: WallOpt = {}) {
  const c = o.chamfer ?? 0.012, g = o.grid ?? 0.7, mL = o.mL ?? 0, mR = o.mR ?? 0, X: number[] = [...(o.xs ?? [])], hard: number[] = [], soft: number[] = [...(o.ys ?? [])];
  for (const q of ops) { X.push(q.x0 - c, q.x1 + c); hard.push(q.y0, q.y1 + c); if (o.plain) continue; if (g < 2) soft.push(q.y0 - 0.13, q.y0 - 0.35, q.y0 - 0.9); else if (g < 9) soft.push(q.y0 - 0.6); }
  if (g < 2 && !o.plain) for (const q of ops) { X.push(q.x0 - 0.14, q.x0 - 0.34, q.x1 + 0.14, q.x1 + 0.34); }
  // grid lines must not fall inside a neighbour's opening too close to its edge: drop soft ones that crowd hard ones
  const hx = ops.flatMap((q) => [q.x0 - c, q.x1 + c]), Xs = uniq([...hx, ...X.filter((v) => !hx.some((h) => Math.abs(h - v) < 0.05))], x0, x1, 0.004);
  const Z: P2[] = []; // breakpoints of the depth profile [y, z]
  if (o.refend) { const f = o.refend, n = Math.max(1, Math.round((f.y1 - f.y0) / f.pitch)), P = (f.y1 - f.y0) / n, d = f.d ?? 0.024, w = (f.w ?? 0.03) / 2; for (let i = 0; i <= n; i++) { const y = f.y0 + i * P; Z.push([y - w - d * 0.55, 0], [y - w, -d], [y + w, -d], [y + w + d * 0.55, 0]); } }
  const zAt = (y: number) => { for (let i = 0; i + 1 < Z.length; i++) if (y >= Z[i][0] - 1e-7 && y <= Z[i + 1][0] + 1e-7) { const [a, za] = Z[i], [e, ze] = Z[i + 1]; return za + (ze - za) * clamp((y - a) / (e - a || 1)); } return 0; };
  const zy = Z.map((z) => z[0]), keep = [...hard.filter((v) => true), ...zy], Ys = uniq([...keep, ...soft.filter((v) => !keep.some((h) => Math.abs(h - v) < 0.03))], y0, y1, 0.002);
  const xs = dense(Xs, g), ys = dense(Ys, g), NX = xs.length, hole = (x: number, y: number) => ops.find((q) => x > q.x0 - c && x < q.x1 + c && y > q.y0 && y < q.y1 + c);
  /* a flat wall under a painted map needs corners only where an opening has one: on every line across, the same ones for the row above and the row below, so that nothing gapes */
  const free = !!o.plain && g >= 3, solid = free ? ys.slice(1).map((e, j) => xs.slice(1).map((x, i) => !hole((xs[i] + x) / 2, (ys[j] + e) / 2))) : [], line = free ? ys.map((_, j) => { const need: number[] = []; for (let i = 0; i < NX; i++) if (i === 0 || i === NX - 1 || [solid[j - 1], solid[j]].some((r) => r && r[i - 1] !== r[i])) need.push(i); const out = [need[0]]; for (let k = 1; k < need.length; k++) { for (let i = out[out.length - 1] + 1; i < need[k]; i++) if (xs[i + 1] - xs[out[out.length - 1]] > g + 1e-6) out.push(i); out.push(need[k]); } return out; }) : [];
  const px = (x: number, z: number) => (x === x0 ? x - z * mL : x === x1 ? x + z * mR : x);
  let up: number[] | null = null; const mx = Array.from({ length: NX - 1 }, (_, i) => (xs[i] + xs[i + 1]) / 2);
  for (let j = 0; j + 1 < ys.length; j++) {
    const a = ys[j], e = ys[j + 1], m = (a + e) / 2, h = 1e-5, za = zAt(a + h), ze = zAt(e - h), dy = e - a, l = Math.hypot(dy, ze - za), n: V3 = [0, -(ze - za) / l, dy / l], plane: boolean = za === 0 && ze === 0, A: number[] = up ?? new Array(NX).fill(-1), C: number[] = new Array(NX).fill(-1);
    const V = (R: number[], i: number, z: number, y: number) => { if (R[i] < 0) R[i] = b.v([px(xs[i], z), y, z], n, [xs[i], y]); }; up = plane ? C : null; if (!plane) A.fill(-1);
    if (free) for (let i = 0; i + 1 < NX; i++) { if (!solid[j][i]) continue; let f = i; while (f + 1 < NX && solid[j][f]) f++; const p = line[j].filter((v) => v >= i && v <= f), q = line[j + 1].filter((v) => v >= i && v <= f); for (const v of p) V(A, v, za, a); for (const v of q) V(C, v, ze, e);
      for (let s = 0, t = 0; s + 1 < p.length || t + 1 < q.length;) if (t + 1 >= q.length || s + 1 < p.length && xs[p[s + 1]] <= xs[q[t + 1]]) { b.tri(A[p[s]], A[p[s + 1]], C[q[t]]); s++; } else { b.tri(A[p[s]], C[q[t + 1]], C[q[t]]); t++; } i = f; }
    else for (let i = 0; i + 1 < NX; i++) if (!hole(mx[i], m)) { V(A, i, za, a); V(A, i + 1, za, a); V(C, i, ze, e); V(C, i + 1, ze, e); b.tri(A[i], A[i + 1], C[i + 1]); b.tri(A[i], C[i + 1], C[i]); }
    // reveals, following the channels
    for (const q of ops) { const top = q.y1 - rise(q.x1 - q.x0, q.head) + (q.head === 'flat' ? c : 0); if (m < q.y0 || a >= top) continue; const t = Math.min(e, top), zt = zAt(t - h), D = -q.depth;
      b.quad([q.x0 - c, a, za], [q.x0, a, za - c], [q.x0, t, zt - c], [q.x0 - c, t, zt]); b.quad([q.x1, a, za - c], [q.x1 + c, a, za], [q.x1 + c, t, zt], [q.x1, t, zt - c]);
      const M = D * 0.45; b.quad([q.x0, a, M], [q.x0, a, D], [q.x0, t, D], [q.x0, t, M], [[M, a], [D, a], [D, t], [M, t]]); b.quad([q.x0, a, za - c], [q.x0, a, M], [q.x0, t, M], [q.x0, t, zt - c], [[-c, a], [M, a], [M, t], [-c, t]]);
      b.quad([q.x1, a, D], [q.x1, a, M], [q.x1, t, M], [q.x1, t, D], [[-D, a], [-M, a], [-M, t], [-D, t]]); b.quad([q.x1, a, M], [q.x1, a, za - c], [q.x1, t, zt - c], [q.x1, t, M], [[-M, a], [0, a], [0, t], [-M, t]]);
    }
  }
  for (const q of ops) {
    const D = -q.depth, w = q.x1 - q.x0; b.quad([q.x0 - c, q.y0, 0], [q.x1 + c, q.y0, 0], [q.x1, q.y0, D], [q.x0, q.y0, D]);
    if (q.head === 'flat') { const z = zAt(q.y1 + c); b.quad([q.x0, q.y1, D], [q.x1, q.y1, D], [q.x1, q.y1, z - c], [q.x0, q.y1, z - c]); b.quad([q.x0, q.y1, z - c], [q.x1, q.y1, z - c], [q.x1 + c, q.y1 + c, z], [q.x0 - c, q.y1 + c, z]); continue; }
    const p = arc(q.x0, q.x1, q.y1, q.head), o2 = arc(q.x0 - c, q.x1 + c, q.y1 + c, q.head), sy = q.y1 - rise(w, q.head); o2[0] = [q.x0 - c, sy]; o2[o2.length - 1] = [q.x1 + c, sy]; const mid = o2.length >> 1, Y = q.y1 + c;
    for (let i = 0; i + 1 < p.length; i++) {
      const [ax, ay] = p[i], [bx, by] = p[i + 1]; b.quad([ax, ay, D], [bx, by, D], [bx, by, -c], [ax, ay, -c]); b.quad([ax, ay, -c], [bx, by, -c], [o2[i + 1][0], o2[i + 1][1], 0], [o2[i][0], o2[i][1], 0]);
      const k: V3 = i < mid ? [q.x0 - c, Y, 0] : [q.x1 + c, Y, 0]; b.poly([[o2[i][0], o2[i][1], 0], [o2[i + 1][0], o2[i + 1][1], 0], k]);
    }
    b.poly([[o2[mid][0], o2[mid][1], 0], [q.x1 + c, Y, 0], [q.x0 - c, Y, 0]]);
  }
}
