/** What the ground is made of, on a half-metre grid: roadway, pavement, yard, garden, low quay, water. Kerb lines come out of it. */
import { area, bbox, dist, inPoly, lineLen, ribbon, segDist, type P, type Ring } from './geo.ts';
import { CLEAR, COLUMN, GARDENS, LOST, OPEN_CANAL, SQUARE } from './history.ts';
import { buildings, lowQuay, nearestStreet, plotsNow, water, waterDist } from './model.ts';
export const X0 = -1750, Z0 = -1900, S = .5, W = 4400, H = 5500;
export const ROAD = 0, PAVE = 1, YARD = 2, GARDEN = 3, QUAY = 4, WATER = 5, HOUSE = 6;
export const cls = new Uint8Array(W * H);
/** calls f for every cell whose centre is in the polygon */
function fill(rs: Ring[], f: (k: number) => void) { const b = bbox(rs[0]), j0 = Math.max(0, Math.ceil((b[1] - Z0) / S - .5)), j1 = Math.min(H - 1, Math.floor((b[3] - Z0) / S - .5)); for (let j = j0; j <= j1; j++) { const z = Z0 + (j + .5) * S, xs: number[] = []; for (const r of rs) for (let i = 0, k = r.length - 1; i < r.length; k = i++) { const a = r[i], c = r[k]; if (a[1] > z !== c[1] > z) xs.push((c[0] - a[0]) * (z - a[1]) / (c[1] - a[1]) + a[0]); } xs.sort((p, q) => p - q); for (let n = 0; n + 1 < xs.length; n += 2) for (let i = Math.max(0, Math.ceil((xs[n] - X0) / S - .5)), e = Math.min(W - 1, Math.floor((xs[n + 1] - X0) / S - .5)); i <= e; i++) f(j * W + i); } }
for (const r of plotsNow) fill(r, k => { cls[k] = YARD; });
for (const c of CLEAR) fill([c.ring], k => { cls[k] = ROAD; }); for (const r of [OPEN_CANAL, SQUARE]) fill([r], k => { cls[k] = ROAD; }); for (const l of LOST) if (!l.kind || l.kind === 'plots') fill([l.ring], k => { cls[k] = YARD; });
for (const b of buildings) if (b.play) fill(b.rings, k => { cls[k] = HOUSE; });
for (const g of GARDENS) fill([g.ring ?? ribbon(g.line!, g.w!)], k => { if (cls[k] !== HOUSE) cls[k] = GARDEN; });
for (let j = 0; j < H; j += 2) for (let i = 0; i < W; i += 2) { const p: P = [X0 + (i + 1) * S, Z0 + (j + 1) * S], q = waterDist(p); if (q.d >= 30) { i += Math.max(0, Math.floor((q.d - 30) / S / 2) * 2); continue; } const v = q.d < 0 ? WATER : q.d < lowQuay(p, q.w) ? QUAY : -1; if (v >= 0) for (const k of [j * W + i, j * W + i + 1, (j + 1) * W + i, (j + 1) * W + i + 1]) if (cls[k] !== HOUSE) cls[k] = v; }
/** metres to the nearest cell that is not street (exact, two passes of parabolas) */
export const gap = (() => { const f = new Float32Array(W * H), INF = 1e7; for (let k = 0; k < f.length; k++) f[k] = cls[k] === ROAD ? INF : 0; const n = Math.max(W, H), d = new Float32Array(n), v = new Int32Array(n), z = new Float32Array(n + 1);
  const pass = (len: number, at: (q: number) => number) => { let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF; for (let q = 1; q < len; q++) { const fq = f[at(q)] + q * q; let s = (fq - f[at(v[k])] - v[k] * v[k]) / (2 * q - 2 * v[k]); while (s <= z[k] && k > 0) { k--; s = (fq - f[at(v[k])] - v[k] * v[k]) / (2 * q - 2 * v[k]); } if (s <= z[k]) { v[k] = q; z[k + 1] = INF; continue; } k++; v[k] = q; z[k] = s; z[k + 1] = INF; } k = 0; for (let q = 0; q < len; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) ** 2 + f[at(v[k])]; } for (let q = 0; q < len; q++) f[at(q)] = d[q]; };
  for (let i = 0; i < W; i++) pass(H, q => q * W + i); for (let j = 0; j < H; j++) pass(W, q => j * W + q); for (let k = 0; k < f.length; k++) f[k] = Math.sqrt(f[k]) * S; return f; })();
/** pavement width by street width: narrow lanes have a strip, boulevards nine metres. Typical figures, not surveyed. */
export const paveWidth = (w: number) => w < 5 ? 0 : w < 7.5 ? .9 : w < 10 ? 1.4 : w < 13 ? 2.2 : w < 17 ? 3 : w < 24 ? 4 : w < 34 ? 5.5 : 7;
const PC = 8, PW = Math.ceil(W / PC) + 1, PH = Math.ceil(H / PC) + 1, pw = new Float32Array(PW * PH); // pavement width on a 4 m grid, smoothed
for (let j = 0; j < PH; j++) for (let i = 0; i < PW; i++) { const s = nearestStreet([X0 + i * PC * S, Z0 + j * PC * S], 45).s; pw[j * PW + i] = s ? paveWidth(s.w) : 2; }
for (let n = 0; n < 2; n++) { const o = pw.slice(); for (let j = 1; j < PH - 1; j++) for (let i = 1; i < PW - 1; i++) { let s = 0; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) s += o[(j + b) * PW + i + a]; pw[j * PW + i] = s / 9; } }
/** above 0 on the roadway, below on the pavement, 0 at the kerb */
export function kerbField(i: number, j: number) { const x = i / PC, z = j / PC, a = Math.min(PW - 2, Math.floor(x)), b = Math.min(PH - 2, Math.floor(z)), u = x - a, v = z - b, k = b * PW + a, w = (pw[k] * (1 - u) + pw[k + 1] * u) * (1 - v) + (pw[k + PW] * (1 - u) + pw[k + PW + 1] * u) * v; const p: P = [X0 + (i + .5) * S, Z0 + (j + .5) * S]; return Math.min(gap[j * W + i] - w, Math.hypot(...p) - COLUMN.r); }
for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) if (cls[j * W + i] === ROAD && kerbField(i, j) < 0) cls[j * W + i] = PAVE;

/** lines where f = 0 on a grid, joined and thinned */
export function contour(i0: number, j0: number, i1: number, j1: number, f: (i: number, j: number) => number, pos: (i: number, j: number) => P, eps = .12): P[][] {
  const w = i1 - i0 + 1, V = new Float32Array(w * (j1 - j0 + 1)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) V[(j - j0) * w + i - i0] = f(i, j) || 1e-6; const at = (i: number, j: number) => V[(j - j0) * w + i - i0];
  const pt = new Map<number, P>(), next = new Map<number, number[]>(), key = (i: number, j: number, e: number) => (j * 20000 + i) * 2 + e, link = (a: number, b: number) => { (next.get(a) ?? next.set(a, []).get(a)!).push(b); (next.get(b) ?? next.set(b, []).get(b)!).push(a); };
  const cut = (i: number, j: number, e: number) => { const k = key(i, j, e); if (!pt.has(k)) { const a = at(i, j), b = e ? at(i, j + 1) : at(i + 1, j), t = a / (a - b); pt.set(k, e ? pos(i, j + t) : pos(i + t, j)); } return k; };
  for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { const a = at(i, j) > 0, b = at(i + 1, j) > 0, c = at(i + 1, j + 1) > 0, d = at(i, j + 1) > 0, l: number[] = []; if (a !== b) l.push(cut(i, j, 0)); if (b !== c) l.push(cut(i + 1, j, 1)); if (c !== d) l.push(cut(i, j + 1, 0)); if (d !== a) l.push(cut(i, j, 1)); if (l.length === 2) link(l[0], l[1]); else if (l.length === 4) { if (a) { link(l[0], l[1]); link(l[2], l[3]); } else { link(l[0], l[3]); link(l[1], l[2]); } } }
  const seen = new Set<number>(), out: P[][] = []; const walk = (s: number) => { const l = [s]; seen.add(s); for (;;) { const n = next.get(l[l.length - 1])!.find(q => !seen.has(q)); if (n === undefined) break; seen.add(n); l.push(n); } const closed = l.length > 3 && next.get(l[l.length - 1])!.includes(s), r = l.map(k => pt.get(k)!); if (closed) r.push(r[0]); return r; };
  for (const [k, l] of next) if (l.length === 1 && !seen.has(k)) out.push(walk(k)); for (const k of next.keys()) if (!seen.has(k)) out.push(walk(k));
  const thin = (l: P[]): P[] => { if (l.length < 3) return l; let m = 0, n = 0; for (let i = 1; i < l.length - 1; i++) { const d = dist(l[0], l[l.length - 1]) < .01 ? dist(l[i], l[0]) : segDist(l[i], l[0], l[l.length - 1]).d; if (d > m) { m = d; n = i; } } return m < eps ? [l[0], l[l.length - 1]] : [...thin(l.slice(0, n + 1)).slice(0, -1), ...thin(l.slice(n))]; };
  return out.map(thin).filter(l => lineLen(l) > 2.5);
}
export const cellAt = (p: P) => { const i = Math.floor((p[0] - X0) / S), j = Math.floor((p[1] - Z0) / S); return i < 0 || j < 0 || i >= W || j >= H ? -1 : cls[j * W + i]; };
void water; void area; void inPoly;
