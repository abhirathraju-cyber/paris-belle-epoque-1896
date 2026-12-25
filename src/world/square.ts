/** Place des Vosges: 36 pavilions in four rows of nine, their piers and walls, and what is left of the house plots behind them. Pure numbers. Sources: docs/VOSGES.md. */
import type { Edge, P2, Spec } from '../kit/types.ts'; import { SQ, sq, unsq, type XZ } from './loop.ts';
export const DEEP = 9.6, NINE = 9, TOP = 140.7, EAST = 141.2;
export interface Pavilion { id: string; row: 'S' | 'N' | 'W' | 'E'; k: number; royal: boolean; /** front corners, left and right seen from the square */ a: P2; c: P2; /** inward */ n: P2; depth: number; ends?: [boolean, boolean]; cell?: 0 | 1 }
const S = SQ.w / NINE, W = 130.45 / NINE, E = 131.6 / NINE, neg = (p: XZ): P2 => [-p[0], -p[1]];
export const PAVILIONS: Pavilion[] = [];
for (let k = 0; k < NINE; k++) {
  const royal = k === 4;
  PAVILIONS.push({ id: 'vosges-S' + k, row: 'S', k, royal, a: sq((k + 1) * S, 0), c: sq(k * S, 0), n: neg(SQ.v), depth: royal ? 12.6 : DEEP, cell: k === 0 ? 1 : k === 8 ? 0 : undefined });
  PAVILIONS.push({ id: 'vosges-N' + k, row: 'N', k, royal, a: sq(k * S, TOP), c: sq((k + 1) * S, TOP), n: SQ.v, depth: DEEP });
  PAVILIONS.push({ id: 'vosges-W' + k, row: 'W', k, royal: false, a: sq(0, k * W), c: sq(0, (k + 1) * W), n: neg(SQ.u), depth: DEEP, ends: k === 8 ? [false, true] : undefined });
  PAVILIONS.push({ id: 'vosges-E' + k, row: 'E', k, royal: false, a: sq(EAST, (k + 1) * E), c: sq(EAST, k * E), n: SQ.u, depth: DEEP, ends: k === 8 ? [true, false] : undefined });
}
/** plan point of a pavilion: x along the front from the left, d inwards */ export const inPav = (p: Pavilion, x: number, d: number): P2 => { const L = Math.hypot(p.c[0] - p.a[0], p.c[1] - p.a[1]), u = (p.c[0] - p.a[0]) / L, v = (p.c[1] - p.a[1]) / L; return [p.a[0] + u * x + p.n[0] * d, p.a[1] + v * x + p.n[1] * d]; };
export const wide = (p: Pavilion) => Math.hypot(p.c[0] - p.a[0], p.c[1] - p.a[1]);
export const plan = (p: Pavilion): P2[] => { const L = wide(p); return [p.a, p.c, inPav(p, L, p.depth), inPav(p, 0, p.depth)]; };
/** which part of a house plot is left behind the pavilions; null = none of it, undefined = does not touch the square */
const FRONT: Record<string, 'S' | 'N' | 'W' | 'E'> = { 750083741: 'S', 750113312: 'S', 750016468: 'S', 750028636: 'S', 750079932: 'S', 750120464: 'S', 750007572: 'S', 750005496: 'S', 750030925: 'S', 750114609: 'N', 750040172: 'N', 750046506: 'N', 750096543: 'N', 750077208: 'N', 750041245: 'N', 750012318: 'W', 750123375: 'W', 750077678: 'W', 750084914: 'W', 750091409: 'W', 750072063: 'W', 750069790: 'E', 750095196: 'E', 750061977: 'E', 750087033: 'E', 750084646: 'E', 750117912: 'E', 750084826: 'E', 750026767: 'E' };
export const onSquare = (id: string) => FRONT[id] !== undefined;
/** open: the Rue de Béarn is ridden, so the arch under the Pavillon de la Reine leads out (set by areas/city.ts) */ export const ARCH = { open: false };
export function cut<T>(id: string, poly: P2[], edges: T[], made: T): { poly: P2[]; edges: T[] } | null {
  const row = FRONT[id]; if (id === '750028636') return null; const out = (p: P2) => { const [u, v] = unsq(p); return row === 'S' ? -DEEP - .02 - v : row === 'N' ? v - TOP - DEEP - .02 : row === 'W' ? -DEEP - .02 - u : u - EAST - DEEP - .02; };
  const P: P2[] = [], Q: T[] = [], n = poly.length; for (let i = 0; i < n; i++) { const a = poly[i], b = poly[(i + 1) % n], da = out(a), db = out(b), t = da / (da - db), x = (): P2 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; if (da >= 0) { P.push(a); Q.push(edges[i]); if (db < 0) { P.push(x()); Q.push(made); } } else if (db >= 0) { P.push(x()); Q.push(edges[i]); } }
  /* the Rue de Béarn comes out under the Pavillon de la Reine: nothing of the house stands behind the arch, for the eye or for wheels */ if (ARCH.open && id === '750096543') { const i = P.findIndex(p => p[0] < -240), k = P.filter(p => p[0] < -240).length; if (i >= 0) { P.splice(i, k, [-233.2, -350.1]); Q.splice(i, k, made); } }
  let s = 0; P.forEach((a, i) => { const b = P[(i + 1) % P.length]; s += a[0] * b[1] - b[0] * a[1]; }); return P.length < 3 || Math.abs(s) < 40 ? null : { poly: P, edges: Q };
}
/** two narrow houses that fill the north row up to its ends */
export const FILL: { id: string; poly: P2[] }[] = [['vosges-fillw', -6, 0], ['vosges-fille', SQ.w, 150.8]].map(([id, u0, u1]) => ({ id: id as string, poly: [sq(u0 as number, TOP), sq(u1 as number, TOP), sq(u1 as number, TOP + DEEP), sq(u0 as number, TOP + DEEP)] }));
export const spec = (p: Pavilion): Spec => ({ type: 'place', poly: plan(p), edges: ['street', 'party', 'yard', 'party'].map(kind => ({ kind }) as Edge), base: .13, place: { kind: p.royal ? 'royal' : 'plain', depth: p.depth, ends: p.ends, cell: p.cell, odd: p.k === 8 ? 9 : 0 } });
/** walls and piers as closed outlines, for people and wheels */
export function solidPlans(): P2[][] {
  const o: P2[][] = [], T = .78, B = 5; for (const p of PAVILIONS) { const L = wide(p), box = (x0: number, x1: number, d0: number, d1: number) => o.push([inPav(p, x0, d0), inPav(p, x1, d0), inPav(p, x1, d1), inPav(p, x0, d1)]);
    if (p.royal) { const hole = [[.19 * L, 2.45], [.5 * L, 3.9], [.81 * L, 2.45]].map(([x, w]) => [x - w / 2, x + w / 2]), ed = [0, ...hole.flat(), L]; for (let i = 0; i < ed.length; i += 2) { box(ed[i], ed[i + 1], 0, T); box(ed[i], ed[i + 1], p.depth - T, p.depth); } for (const m of [.345 * L, .655 * L]) box(m - .55, m + .55, B - .1, p.depth - T); o.push([inPav(p, 0, B), inPav(p, 0, p.depth)], [inPav(p, L, B), inPav(p, L, p.depth)]); continue; }
    const s = L / 4; for (let i = 0; i <= 4; i++) box(i ? (i - .5) * s + 1.225 : 0, i < 4 ? (i + .5) * s - 1.225 : L, 0, T); const x0 = p.cell === 0 ? -B : 0, x1 = p.cell === 1 ? L + B : L; box(x0, x1, B, B + .4); /* the sides behind the arcade: the last house of a row shows one to the street, and could be ridden into */ o.push([inPav(p, x0, B), inPav(p, x0, p.depth)], [inPav(p, x1, B), inPav(p, x1, p.depth)]);
    if (p.cell !== undefined) { const e = p.cell ? L + B : -B; o.push([inPav(p, e, 0), inPav(p, e, B)]); } }
  return o;
}
// ---------- the garden, in the square's own measure (u along the south side, v north)
const oct = (u0: number, v0: number, u1: number, v1: number, c: number): P2[] => [[u0, v1 - c], [u0, v0 + c], [u0 + c, v0], [u1 - c, v0], [u1, v0 + c], [u1, v1 - c], [u1 - c, v1], [u0 + c, v1]];
export const MID: P2 = [70.65, 70], OUTER = oct(11.2, 11.2, 130.1, 128.8, 6), FENCE = oct(14.2, 14.2, 127.1, 125.8, 4.8), world = (p: P2): P2 => sq(p[0], p[1]), at = (p: P2[]) => p.map(world);
/** heading (three.js turn) of something whose front looks along +v in the square */ export const TURN = Math.atan2(-SQ.v[0], -SQ.v[1]) + Math.PI;
/** gates: at the four cut corners and in the middle of each side; width */ const GATE = 3.4;
export const PANELS: { a: P2; b: P2 }[] = [], GATES: { p: P2; along: P2 }[] = [];
FENCE.forEach((a, i) => { const b = FENCE[(i + 1) % 8], L = Math.hypot(b[0] - a[0], b[1] - a[1]), u: P2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], pt = (t: number): P2 => [a[0] + u[0] * t, a[1] + u[1] * t], run = (t0: number, t1: number) => { const n = Math.round((t1 - t0) / 2.2); for (let k = 0; k < n; k++) PANELS.push({ a: pt(t0 + (t1 - t0) * k / n), b: pt(t0 + (t1 - t0) * (k + 1) / n) }); }; run(0, L / 2 - GATE / 2); run(L / 2 + GATE / 2, L); GATES.push({ p: pt(L / 2), along: u }); });
const sides = <T>(f: (t: number, side: number) => T | null, n: number): T[] => [0, 1, 2, 3].flatMap(s => Array.from({ length: n }, (_, i) => f((i + .5) / n, s)).filter(x => x !== null)) as T[];
/** point on the side s of a box lying d inside the railing, t from 0 to 1 */ const on = (t: number, s: number, d: number): P2 => { const a = 14.2 + d, b = 127.1 - d, c = 14.2 + d, e = 125.8 - d; return s === 0 ? [a + (b - a) * t, c] : s === 1 ? [b, c + (e - c) * t] : s === 2 ? [b + (a - b) * t, e] : [a, e + (c - e) * t]; };
const free = (p: P2) => GATES.every(g => Math.hypot(g.p[0] - p[0], g.p[1] - p[1]) > 4.2);
/** clipped limes in two rows inside the railing, chestnuts round the statue (kinds from sources, places inferred) */
export const GREEN: { p: P2; y: number; species: string; size: number }[] = [...[4, 9.5].flatMap(d => sides((t, s) => { const p = on(t, s, d); return free(p) ? p : null; }, d < 5 ? 15 : 13)).filter(p => /* a gap in the inner row where a walk looks towards the king */ Math.hypot(p[0] - MID[0] - 14.4, p[1] - MID[1] + 46.3) > 2).map(p => ({ p: world(p), y: 0, species: 'lime', size: .56 })), /* four open ways lead to the king, so that he is seen from each side: no tree within 3.6 m of them, the next ones a step back */ ...Array.from({ length: 28 }, (_, i): any => { const a = (i + .5) / 28 * 6.2832, r = [10.5, 18, 14.2, 19.5][i % 4], u = Math.cos(a) * r, v = Math.sin(a) * r, off = q => Math.abs(q) < 6.6 ? Math.sign(q) * 6.6 : q; /* and towards the walks by the lawns, where one comes in under the limes */ const slant = v < 0 && off(u) > 5 && u < 13 && v > -17.5; return slant || Math.min(Math.abs(u), Math.abs(v)) < 3.6 ? null : { p: world([MID[0] + off(u), MID[1] + off(v)]), y: 0, species: 'chestnut', size: .92 + (i % 3) * .08 }; }).filter(q => !!q)];
export const FOUNTAINS: P2[] = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [MID[0] + a * 29, MID[1] + b * 28.5]);
/** double benches between the two rows of limes and round the middle: point, turn */
export const SEATS: [number, number, number][] = [...sides((t, s) => (Math.abs(t - .5) < .05 ? null : [on(t, s, 6.8), s] as [P2, number]), 8).map(([p, s]) => [...world(p), TURN + s * Math.PI / 2] as [number, number, number]), ...[0, 1, 2, 3].map(k => { const a = k * Math.PI / 2; return [...world([MID[0] + Math.cos(a) * 8, MID[1] + Math.sin(a) * 8]), TURN + a + Math.PI / 2] as [number, number, number]; })];
/** gas lamps on the garden pavement by the railing (Atget 1900) and at the corners of the statue's (photograph of the 1890s), and lanterns hanging in the walks */
export const POSTS: { x: number; z: number }[] = [...sides((t, s) => world(on(t, s, -1.1)), 4), ...[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => world([MID[0] + a * 4.3, MID[1] + b * 5.2]))].map(([x, z]) => ({ x, z }));
export const LANTERNS: { x: number; z: number; royal: boolean }[] = PAVILIONS.flatMap(p => { const L = wide(p); return p.royal ? [{ q: inPav(p, L / 2, p.depth / 2), royal: true }] : [0, 2].map(i => ({ q: inPav(p, (i + .5) * L / 4, 2.89), royal: false })); }).map(o => ({ x: o.q[0], z: o.q[1], royal: o.royal }));
