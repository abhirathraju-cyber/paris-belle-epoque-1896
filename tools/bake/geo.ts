/** Plane geometry for the bake. Points are [x, z] in local metres; rings are open (last point is not the first). */
export type P = [number, number];
export type Ring = P[];
export const sub = (a: P, b: P): P => [a[0] - b[0], a[1] - b[1]], dist = (a: P, b: P) => Math.hypot(a[0] - b[0], a[1] - b[1]);
export const lerp = (a: P, b: P, t: number): P => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
/** positive when the ring runs anticlockwise seen from above with north up (x east, z south) */
export function area(r: Ring) { let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += r[i][0] * r[j][1] - r[j][0] * r[i][1]; return s / 2; }
export function centroid(r: Ring): P { const o = r[0]; let a = 0, x = 0, y = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const p = sub(r[j], o), q = sub(r[i], o), k = p[0] * q[1] - q[0] * p[1]; a += k; x += k * (p[0] + q[0]); y += k * (p[1] + q[1]); } return Math.abs(a) < 1e-9 ? [...o] : [x / (3 * a) + o[0], y / (3 * a) + o[1]]; }
export function inRing(p: P, r: Ring) { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const a = r[i], b = r[j]; if (a[1] > p[1] !== b[1] > p[1] && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; }
export const inPoly = (p: P, rs: Ring[]) => inRing(p, rs[0]) && !rs.slice(1).some(h => inRing(p, h));
export function segDist(p: P, a: P, b: P): { d: number; t: number } { const u = sub(b, a), l = u[0] ** 2 + u[1] ** 2, t = l ? Math.max(0, Math.min(1, ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1]) / l)) : 0; return { d: Math.hypot(p[0] - a[0] - u[0] * t, p[1] - a[1] - u[1] * t), t }; }
export function lineDist(p: P, l: P[]) { let m = 1e9; for (let i = 1; i < l.length; i++) m = Math.min(m, segDist(p, l[i - 1], l[i]).d); return m; }
export const lineLen = (l: P[]) => l.slice(1).reduce((s, p, i) => s + dist(p, l[i]), 0);
/** drop repeated points and points within eps of the line through their neighbours */
export function clean(r: Ring, eps = .06): Ring {
  let o = r.filter((p, i) => dist(p, r[(i + r.length - 1) % r.length]) > .02); if (o.length > 1 && dist(o[0], o[o.length - 1]) < .02) o.pop();
  for (let go = true; go && o.length > 3;) { go = false; for (let i = 0; i < o.length && o.length > 3; i++) { const a = o[(i + o.length - 1) % o.length], b = o[(i + 1) % o.length]; if (dist(a, b) < .02 || segDist(o[i], a, b).d < eps) { o.splice(i, 1); go = true; i--; } } }
  return o;
}
export const bbox = (r: Iterable<P>) => { const b = [1e9, 1e9, -1e9, -1e9]; for (const p of r) { b[0] = Math.min(b[0], p[0]); b[1] = Math.min(b[1], p[1]); b[2] = Math.max(b[2], p[0]); b[3] = Math.max(b[3], p[1]); } return b; };
/** part of a simple ring on the side where f >= 0 (f = n.p - c). Good for near-convex rings. */
export function clip(r: Ring, n: P, c: number): Ring { const o: Ring = [], f = (p: P) => n[0] * p[0] + n[1] * p[1] - c; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const a = r[j], b = r[i], fa = f(a), fb = f(b); if (fa >= 0 !== fb >= 0) o.push(lerp(a, b, fa / (fa - fb))); if (fb >= 0) o.push(b); } return o; }
/** ring moved inwards by d (mitred, capped); null if it collapses */
export function inset(r: Ring, d: number): Ring | null {
  const s = Math.sign(area(r)), n = r.length, o: Ring = [];
  for (let i = 0; i < n; i++) { const a = r[(i + n - 1) % n], b = r[i], c = r[(i + 1) % n], u = sub(b, a), v = sub(c, b), lu = Math.hypot(...u), lv = Math.hypot(...v), nu: P = [u[1] / lu * s, -u[0] / lu * s], nv: P = [v[1] / lv * s, -v[0] / lv * s], k = 1 + nu[0] * nv[0] + nu[1] * nv[1], m = d / Math.max(.35, k); o.push([b[0] - (nu[0] + nv[0]) * -m, b[1] - (nu[1] + nv[1]) * -m]); }
  // every edge must still run the same way
  for (let i = 0; i < n; i++) { const a = sub(r[(i + 1) % n], r[i]), b = sub(o[(i + 1) % n], o[i]); if (a[0] * b[0] + a[1] * b[1] <= 0) return null; } return Math.sign(area(o)) === s ? o : null;
}
/** ribbon round a line, flat ends */
export function ribbon(l: P[], w: number): Ring { const L: P[] = [], R: P[] = []; for (let i = 0; i < l.length; i++) { const a = l[Math.max(0, i - 1)], b = l[Math.min(l.length - 1, i + 1)], u = sub(b, a), k = Math.hypot(...u) || 1; L.push([l[i][0] - u[1] / k * w / 2, l[i][1] + u[0] / k * w / 2]); R.push([l[i][0] + u[1] / k * w / 2, l[i][1] - u[0] / k * w / 2]); } return [...L, ...R.reverse()]; }
/** quick lookup of boxes by place */
export class Grid<T> { private m = new Map<number, T[]>(); constructor(private s = 25) { } private k(i: number, j: number) { return (i + 5000) * 10000 + j + 5000; }
  add(b: number[], v: T) { for (let i = Math.floor(b[0] / this.s); i <= Math.floor(b[2] / this.s); i++) for (let j = Math.floor(b[1] / this.s); j <= Math.floor(b[3] / this.s); j++) { const k = this.k(i, j), l = this.m.get(k); if (l) l.push(v); else this.m.set(k, [v]); } }
  at(p: P): T[] { return this.m.get(this.k(Math.floor(p[0] / this.s), Math.floor(p[1] / this.s))) ?? []; }
  near(p: P, r: number): Set<T> { const o = new Set<T>(); for (let i = Math.floor((p[0] - r) / this.s); i <= Math.floor((p[0] + r) / this.s); i++) for (let j = Math.floor((p[1] - r) / this.s); j <= Math.floor((p[1] + r) / this.s); j++) for (const v of this.m.get(this.k(i, j)) ?? []) o.add(v); return o; } }
/** deterministic random numbers from a number or text */
export function rng(seed: number | string) { let h = 2166136261; for (const c of String(seed)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return () => { h = Math.imul(h ^ h >>> 15, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296; }; }
