/**
 * Weather painted for each front from its own ledges: soot packed under whatever keeps the rain off and hanging down in fingers,
 * clean stone where water runs, rust below iron. Two bytes a pixel (soot, rust). Pure: runs in the workers.
 */
import { clamp, noise, rng } from './mesh.ts';
import type { Soil } from './wall.ts';

export interface SootMap { w: number; h: number; /** metres a pixel */ px: number; /** height of the first row */ y0: number; data: Uint8Array }
export function paintSoot(s: Soil, L: number, y0: number, y1: number, px: number): SootMap {
  const w = Math.max(2, Math.ceil(L / px) + 1), h = Math.max(2, Math.ceil((y1 - y0) / px) + 1), q = s.amount, Q = 0.45 + 0.55 * q, k = s.seed * 13.7, r = rng(Math.round(s.seed * 1000) + 3);
  const T = new Float32Array(w * h), W = new Float32Array(w * h), R = new Float32Array(w * h), X = (i: number) => i * px, Y = (j: number) => y0 + j * px;
  // finger length for each column: most are short, a few run far
  const F = new Float32Array(w), slow = new Float32Array(w), /** runs come in patches, where a joint or gutter leaks, not down every pier */ patch = new Float32Array(w); for (let i = 0; i < w; i++) { const n = 0.5 * noise(X(i) / 0.1 + k, 3.1) + 0.3 * noise(X(i) / 0.29 + k, 7.7) + 0.2 * noise(X(i) / 0.9 + k, 1.3); F[i] = 0.3 + 5.2 * n * n * n + 0.35 * n; slow[i] = noise(X(i) / 2.6 + k, 5.5); const m = noise(X(i) / 1.15 + k, 9.1 + 0.37 * s.seed); patch[i] = 0.12 + 0.88 * clamp((m - 0.42) / 0.22); }
  for (let j = 0; j < h; j++) { const y = Y(j); for (let i = 0; i < w; i++) T[j * w + i] = 1 - q * (0.2 + 0.12 * slow[i]) * (0.8 + 0.4 * noise(X(i) / 1.9 + k, y / 4.7)); }
  const box = (a: number, c: number, lo: number, hi: number, f: (i: number, j: number, n: number) => void) => { const i0 = Math.max(0, Math.floor(a / px)), i1 = Math.min(w - 1, Math.ceil(c / px)), j0 = Math.max(0, Math.floor((lo - y0) / px)), j1 = Math.min(h - 1, Math.ceil((hi - y0) / px)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) f(i, j, j * w + i); };
  for (const o of s.over) { const thin = clamp(o.d / 0.1), reach = 0.8 + o.d * 11; box(o.x0 - 0.12, o.x1 + 0.12, o.y - reach, o.y, (i, j, n) => { const t = o.y - Y(j); if (t < 0) return; const x = X(i), e = clamp(Math.min(x - o.x0, o.x1 - x) / 0.12 + 1), f = F[i], core = 0.98 * Math.exp(-Math.pow(t / (0.17 + o.d * (1.15 + 1.1 * f)), 1.9)), tail = 0.66 * patch[i] * Math.exp(-t / (0.2 + (o.d + 0.12) * 2.1 * f)); T[n] *= 1 - e * Q * thin * Math.max(core, tail) * clamp((reach - t) / 0.5); }); }
  // a few long dark runs from leaking joints and gutters
  for (const o of s.over) if (o.d > 0.2) for (let m = Math.round((o.x1 - o.x0) / 7 * r() * q * 1.6); m > 0; m--) { const x = o.x0 + r() * (o.x1 - o.x0), l = 1.5 + r() * 4, wd = 0.05 + r() * 0.11, a = 0.45 + r() * 0.4; box(x - wd * 2, x + wd * 2, o.y - l * 2, o.y, (i, j, n) => { const t = o.y - Y(j); if (t < 0) return; const d = (X(i) - x - 0.03 * Math.sin(t * 2 + x)) / wd; T[n] *= 1 - a * Math.exp(-d * d) * Math.exp(-t / l); }); }
  // washed: water off the ends of sills and hoods keeps a strip of wall clean
  for (const o of s.drip) { const l = o.l * 1.3; box(o.x - o.w * 2.6, o.x + o.w * 2.6, o.y - l * 2.4, o.y, (i, j, n) => { const t = o.y - Y(j); if (t < 0) return; const d = (X(i) - o.x) / (o.w * (0.7 + 0.35 * F[i])), v = o.k * Math.exp(-d * d) * Math.exp(-Math.pow(t / l, 1.5)); if (v > W[n]) W[n] = v; }); }
  for (const o of s.rust) box(o.x - o.w * 2.5, o.x + o.w * 2.5, o.y - o.l * 2, o.y, (i, j, n) => { const t = o.y - Y(j); if (t < 0) return; const d = (X(i) - o.x - 0.012 * Math.sin(t * 5 + o.x * 3)) / (o.w * (1.25 + t * 0.4)); R[n] = Math.max(R[n], 1.35 * o.k * Math.exp(-d * d) * Math.exp(-t / o.l)); });
  const data = new Uint8Array(w * h * 2); for (let j = 0; j < h; j++) { const y = Y(j); for (let i = 0; i < w; i++) { const n = j * w + i; let a = T[n] + (0.97 - T[n]) * W[n] * 0.8; if (s.foot) a *= 1 - 0.7 * Math.exp(-Math.max(0, y) / (0.28 + 0.22 * F[i])); data[n * 2] = Math.round(255 * (1 - clamp(a, 0.02, 1))); data[n * 2 + 1] = Math.round(255 * clamp(R[n])); } }
  return { w, h, px, y0, data };
}
