/** Builds the town of May 1896 from the raw data: buildings, streets, water, ground. No drawing here. Everything in local metres. */
import { readFileSync } from 'node:fs';
import { altToY, l93ToLocal, wgsToLocal } from '../../src/world/origin.ts';
import { area, bbox, centroid, clean, clip, dist, Grid, inPoly, inRing, inset, lerp, lineDist, lineLen, rng, segDist, sub, type P, type Ring } from './geo.ts';
import { BASIN_NORTH, BOUNDARY, CANAL_NORTH, CLEAR, LATER, LOST, NAMES, plainName, OLD_STREETS, OPEN_CANAL, REDATE, SQUARE, type Lost } from './history.ts';

export type Roof = 'flat' | 'tile' | 'mansard' | 'glass' | 'yard';
export interface Building {
  id: string; rings: Ring[]; /** street level at the building */ y: number; /** heights above y */ eave: number; ridge: number; storeys: number;
  period: 1 | 2 | 3; year: number | null; roof: Roof; status: 'kept' | 'lowered' | 'replaced' | 'restored'; conf: number; note: string; play: boolean;
  /** edges on a street: index of the edge in rings[0], ends, outward normal, length, street */ fronts: Front[];
}
export interface Front { i: number; a: P; b: P; n: P; len: number; street: string | null }
export interface Street { name: string; line: P[]; w: number }
const J = (f: string) => JSON.parse(readFileSync('data/raw/' + f, 'utf8')), loc = (r: number[][]): Ring => { const o = r.map(c => l93ToLocal(c[0], c[1]) as P); if (dist(o[0], o[o.length - 1]) < .01) o.pop(); return o; };
const polys = (g: any): number[][][][] => g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
const median = (l: number[]) => { const s = [...l].sort((a, b) => a - b); return s.length ? s[s.length >> 1] : NaN; };
export const log: Record<string, number> = {}; const tick = (k: string) => { log[k] = (log[k] ?? 0) + 1; };
export const inPlay = (p: P, grow = 0) => inRing(p, BOUNDARY) || grow > 0 && Math.min(...BOUNDARY.map((a, i) => segDist(p, a, BOUNDARY[(i + 1) % BOUNDARY.length]).d)) < grow;

// ---------- water ----------
export const LEVEL = { seine: altToY(26.7), canal: altToY(27.2) };
export interface Water { rings: Ring[]; y: number; kind: 'seine' | 'basin' | 'canal' }
export const water: Water[] = J('eau.json').filter((f: any) => f.properties.c_type !== 2 && f.properties.b_souterrain !== 'O').flatMap((f: any) => polys(f.geometry).map(g => ({ rings: g.map(loc).map(r => clean(r, .3)).filter(r => r.length > 2), y: f.properties.l_eau === 'Seine' ? LEVEL.seine : LEVEL.canal, kind: f.properties.l_eau === 'Seine' ? 'seine' : /Arsenal/.test(f.properties.l_eau) ? 'basin' : 'canal' }) as Water))
  .filter((w: Water) => w.rings[0] && Math.abs(area(w.rings[0])) > 300 && !(w.kind === 'canal' && centroid(w.rings[0])[1] > -1950));
water.push({ rings: [OPEN_CANAL], y: LEVEL.canal, kind: 'canal' }, { rings: [CANAL_NORTH], y: LEVEL.canal, kind: 'canal' }, { rings: [BASIN_NORTH], y: LEVEL.canal, kind: 'basin' });
const waterEdges = new Grid<[P, P, Water]>(40); for (const w of water) for (const r of w.rings) r.forEach((a, i) => { const b = r[(i + 1) % r.length]; waterEdges.add(bbox([a, b]), [a, b, w]); });
const waterBoxes = water.map(w => bbox(w.rings[0]));
export const waterAt = (p: P) => water.find((w, i) => p[0] > waterBoxes[i][0] && p[0] < waterBoxes[i][2] && p[1] > waterBoxes[i][1] && p[1] < waterBoxes[i][3] && inPoly(p, w.rings));
/** metres to the nearest water edge (negative in the water), capped at 60 */
export function waterDist(p: P): { d: number; w: Water | null } { let d = 60, w: Water | null = null; for (const [a, b, q] of waterEdges.near(p, 60)) { const e = segDist(p, a, b).d; if (e < d) { d = e; w = q; } } const i = waterAt(p); return i ? { d: -d, w: i } : { d, w }; }
/** width of the low quay beside the water at p, metres: ports on the Right Bank and the basin, sheer walls elsewhere (read off the 1950 photograph, simplified) */
export function lowQuay(p: P, w: Water | null) {
  if (!w) return .4; if (w.kind === 'basin') return p[0] > -73 - (p[1] - 128) * .29 + 17 && p[1] > 140 ? 26 : 7; if (w.kind === 'canal') return 3;
  if (p[0] > -585 && p[1] > 90) return 14; if (p[1] < -60 + (p[0] + 1000) * .55 && p[0] > -1330) return 13; return .4;
}

// ---------- ground ----------
interface Raw { p: any; rings: Ring[]; c: P; a: number }
const raw: Raw[] = J('apur.json').flatMap((f: any) => polys(f.geometry).map(g => { const rings = g.map(loc).map(r => clean(r)).filter((r, i) => r.length > 2 && (i === 0 || Math.abs(area(r)) > 3)); return { p: f.properties, rings, c: rings[0] ? centroid(rings[0]) : [0, 0] as P, a: rings[0] ? Math.abs(area(rings[0])) : 0 }; })).filter((r: Raw) => r.a > 6);
const alt = new Grid<Raw>(60); for (const r of raw) if (r.p.al_med_mnt > 25 && r.p.al_med_mnt < 62) alt.add([...r.c, ...r.c], r);
const G0 = -2400, G1 = -2500, GS = 8, GW = 420, GH = 440, heights = new Float32Array(GW * GH).fill(NaN);
for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) { const p: P = [G0 + i * GS, G1 + j * GS]; let l: [number, number][] = []; for (const R of [60, 140]) { l = [...alt.near(p, R)].map(r => [dist(p, r.c), r.p.al_med_mnt] as [number, number]).filter(q => q[0] < R); if (l.length > 5) break; } if (l.length) { const m = median(l.map(q => q[1])); let s = 0, w = 0; for (const [d, h] of l) if (Math.abs(h - m) < 1.6) { const k = 1 / (d * d + 400); s += k * h; w += k; } heights[j * GW + i] = altToY(w ? s / w : m); } }
for (let n = 0; n < 160; n++) { let gap = 0; const o = heights.slice(); for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) if (Number.isNaN(o[j * GW + i])) { let s = 0, w = 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const h = i + a < 0 || i + a >= GW ? NaN : o[(j + b) * GW + i + a]; if (h === h && h !== undefined) { s += h; w++; } } if (w) heights[j * GW + i] = s / w; else gap++; } if (!gap) break; }
for (let n = 0; n < 6; n++) { const o = heights.slice(); for (let j = 1; j < GH - 1; j++) for (let i = 1; i < GW - 1; i++) heights[j * GW + i] = (o[j * GW + i] * 4 + o[j * GW + i - 1] + o[j * GW + i + 1] + o[(j - 1) * GW + i] + o[(j + 1) * GW + i]) / 8; }
const g0 = (() => { const i = -G0 / GS, j = -G1 / GS; const a = Math.floor(i), b = Math.floor(j); return heights[b * GW + a]; })();
/** street level, metres; exactly 0 beside the column */
export function ground(p: P) { const x = Math.max(0, Math.min(GW - 1.001, (p[0] - G0) / GS)), z = Math.max(0, Math.min(GH - 1.001, (p[1] - G1) / GS)), i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, k = j * GW + i, h = (heights[k] * (1 - u) + heights[k + 1] * u) * (1 - v) + (heights[k + GW] * (1 - u) + heights[k + GW + 1] * u) * v; return h - g0 * Math.exp(-(p[0] ** 2 + p[1] ** 2) / 14400); }

// ---------- streets ----------
const LOST_OLD = CLEAR.slice(0, 2).map(c => c.ring);
export const streets: Street[] = [];
const spelt = new Map<string, string>(); for (const w of J('osm.json').elements) if (w.tags?.name) spelt.set(plainName(w.tags.name), w.tags.name); for (const s of OLD_STREETS) spelt.set(plainName(s.name.replace(' ?', '')), s.name.replace(' ?', ''));
for (const v of J('voies.json')) {
  if (!v.geometry || !v.properties.l_longmin) continue; const plain = plainName(v.properties.l_longmin); if (LATER.test(plain) && !(plain in NAMES)) continue; const name: string | null = plain in NAMES ? NAMES[plain] : spelt.get(plain) ?? v.properties.l_longmin.trim(); if (!name) continue;
  for (const l of v.geometry.type === 'LineString' ? [v.geometry.coordinates] : v.geometry.coordinates) { const line = l.map((c: number[]) => l93ToLocal(c[0], c[1]) as P); if (lineLen(line) < 4) continue;
    // parts inside a restored block belong to the modern plan
    let run: P[] = []; const flush = () => { if (run.length > 1) streets.push({ name: name!, line: run, w: 0 }); run = []; };
    for (const p of line) if (LOST.some(b => inRing(p, b.ring)) || LOST_OLD[0] && inRing(p, LOST_OLD[0]) && OLD_STREETS.some(s => s.name.replace(' ?', '') === name && !/Simon/.test(name) || /au.Lard/.test(s.name) && /au.Lard/.test(name!) && lineDist(p, s.line) < 14)) flush(); else run.push(p); flush(); }
}
for (const s of OLD_STREETS) streets.push({ name: s.name, line: s.line, w: s.w ?? 0 });
export const streetGrid = new Grid<[P, P, Street]>(40); for (const s of streets) for (let i = 1; i < s.line.length; i++) streetGrid.add(bbox([s.line[i - 1], s.line[i]]), [s.line[i - 1], s.line[i], s]);
export function nearestStreet(p: P, R = 40, toward?: P) { let d = R, s: Street | null = null; for (const [a, b, q] of streetGrid.near(p, R)) { const e = segDist(p, a, b), f = lerp(a, b, e.t); if (toward && (f[0] - p[0]) * toward[0] + (f[1] - p[1]) * toward[1] < e.d * .35 && e.d > 1.5) continue; if (e.d < d) { d = e.d; s = q; } } return { d, s }; }

// ---------- buildings ----------
const LATE = (r: Raw) => ![1, 2, 3, 99].includes(r.p.c_perconst) || r.p.an_const > 1896;
export const buildings: Building[] = [];
const oldNear = new Grid<Raw>(50); for (const r of raw) if (!LATE(r) && r.p.c_perconst !== 99 && r.p.h_med > 7) oldNear.add([...r.c, ...r.c], r);
const around = (p: P) => { let l: Raw[] = []; for (const R of [35, 70, 160]) { l = [...oldNear.near(p, R)].filter(r => dist(r.c, p) < R); if (l.length > 3) break; } const h = median(l.map(r => r.p.h_med)), n = [0, 0, 0, 0]; for (const r of l) n[r.p.c_perconst]++; return { h: h || 17, period: (n[1] >= n[2] && n[1] >= n[3] ? 1 : n[2] > n[3] ? 2 : 3) as 1 | 2 | 3 }; };
function shape(med: number, max: number, roof: Roof) { // APUR's median is of the roof surface; its top includes chimneys
  if (roof === 'flat' || roof === 'glass' || roof === 'yard') return { eave: med, ridge: med + (roof === 'glass' ? 2.5 : .3) }; const rise = Math.max(1.6, Math.min(roof === 'tile' ? 5 : 4.5, (max - med) * .8 + 1.4)); return { eave: Math.max(2.8, med - rise * .55), ridge: med + rise * .45 }; }
const storeys = (eave: number, period: number) => eave < 4.5 ? 1 : Math.max(1, 1 + Math.round((eave - (period === 3 ? 4.2 : 3.6)) / (period === 3 ? 3.15 : 2.95)));
function add(b: Omit<Building, 'fronts' | 'storeys' | 'y' | 'play'>) { const c = centroid(b.rings[0]); let y = 1e9; for (const p of b.rings[0]) y = Math.min(y, ground(p)); buildings.push({ ...b, y, play: inPlay(c, 40) || Math.hypot(...c) < 300, storeys: storeys(b.eave, b.period), fronts: [] }); }
for (const r of raw) {
  const q = r.p, play = inPlay(r.c, 40) || Math.hypot(...r.c) < 300, z = CLEAR.find(k => inRing(r.c, k.ring)), re = REDATE.find(d => inPoly([d[0], d[1]], r.rings)); let period = q.c_perconst as number, year: number | null = q.an_const ?? null, late = LATE(r), note = '', conf = year ? .9 : .8;
  const out = (k: string) => { if (play) tick(k); }; let med = q.h_med ?? 10, max = q.h_max ?? med + 3;
  if (re) { period = re[3]; year = re[2]; late = false; note = re[4]; conf = .9; }
  const und = period === 99 && !late, env = around(r.c);
  if (z && (z.all || late || und)) { out('removed: cleared site'); continue; } if (waterAt(r.c)) { out('removed: in the water'); continue; }
  if (LOST.some(l => inRing(r.c, l.ring)) && (late || und)) { out('removed: cleared site'); continue; }
  if ((late || und) && r.a < 45) { out('removed: small modern or undated'); continue; }
  if ((late || und) && q.b_dalle === 'O' && med < 2.2) { out('removed: slab'); continue; }
  if (med < 1.2) { out('removed: slab'); continue; }
  if (und) { if (med < 27 && r.a < 900 && !['ER', 'IGH', 'HBM'].includes(q.c_tissu)) { period = env.period; conf = .5; note = 'undated in the data; period taken from its neighbours'; out('undated, kept'); } else late = true; }
  let roof: Roof = q.b_dalle === 'O' && med < 6 ? 'yard' : q.c_forme_toit === 1 ? 'flat' : q.c_forme_toit === 2 || q.c_forme_toit === 3 || q.m2_tuile > r.a * .5 ? 'tile' : 'mansard'; let status: Building['status'] = 'kept';
  if (late) { status = 'replaced'; conf = .35; note = `modern building (${year ?? 'period ' + q.c_perconst}); same outline, height and period of its neighbours`; year = null; period = env.period; const R = rng(q.OBJECTID); if (med > 6) { med = Math.min(21.5, Math.max(8, Math.min(med + 3, env.h + (R() - .5) * 3))); max = med + 3; roof = period === 1 && R() < .6 ? 'tile' : 'mansard'; if (r.a > 1200) { med = Math.min(med, 13); note += '; large outline, plots not known'; conf = .2; } } else { med = Math.min(5.5, Math.max(3, med)); roof = 'yard'; } out('replaced'); }
  else { if (q.an_surelevation > 1896 && med > 10) { med -= 3.1; max -= 3.1; status = 'lowered'; note = `one storey taken off: raised in ${q.an_surelevation}`; conf = Math.min(conf, .6); out('lowered'); } if (play && !und) out('kept'); }
  if (roof === 'flat' && med > 9 && !late) roof = 'mansard'; const s = shape(med, max, roof);
  add({ id: String(q.n_sq_eb) + (buildings.length && buildings[buildings.length - 1].id === String(q.n_sq_eb) ? 'b' : ''), rings: r.rings, eave: s.eave, ridge: s.ridge, period: period as 1 | 2 | 3, year, roof, status, conf, note });
}
// ---------- blocks that are gone ----------
export const grid = new Grid<Building>(25); const reg = (b: Building) => grid.add(bbox(b.rings[0]), b); buildings.forEach(reg);
export const buildingAt = (p: P) => grid.at(p).find(b => inPoly(p, b.rings)); const kept = [...buildings];
/** cut a block into plots along its streets, with yards behind */
function plots(l: Lost) {
  const R = rng(l.id), out: { ring: Ring; back: boolean }[] = [], ring = area(l.ring) > 0 ? l.ring : [...l.ring].reverse();
  let D = 13, inner: Ring | null = null; for (; D > 6.5; D -= .5) { inner = inset(ring, D); if (inner && Math.abs(area(inner)) > 120) break; inner = null; }
  if (!inner) { // thin block: plots run through
    let best = 0, dir: P = [1, 0]; ring.forEach((a, i) => { const b = ring[(i + 1) % ring.length], d = dist(a, b); if (d > best) { best = d; dir = [(b[0] - a[0]) / d, (b[1] - a[1]) / d]; } }); const t = ring.map(p => p[0] * dir[0] + p[1] * dir[1]), t1 = Math.max(...t); let u = Math.min(...t);
    while (u < t1 - 1) { let w = 6.5 + R() * 6; if (t1 - u - w < 5) w = t1 - u; const s = clean(clip(clip(ring, dir, u), [-dir[0], -dir[1]], -(u + w))); u += w; if (s.length > 2 && Math.abs(area(s)) > 25) out.push({ ring: s, back: false }); } return out; }
  ring.forEach((a, i) => { const j = (i + 1) % ring.length, b = ring[j], c = inner![j], d = inner![i], len = dist(a, b), n = Math.max(1, Math.round(len / (7.5 + R() * 2.5))); let t = 0; const cut = Array.from({ length: n }, () => .7 + R() * .6), sum = cut.reduce((x, y) => x + y); for (const w of cut) { const t1 = Math.min(1, t + w / sum), m = 1 - R() * .3; const q: Ring = [lerp(a, b, t), lerp(a, b, t1), lerp(lerp(a, b, t1), lerp(d, c, t1), m), lerp(lerp(a, b, t), lerp(d, c, t), m)]; if (Math.abs(area(q)) > 12) out.push({ ring: q, back: false }); t = t1; } });
  const b = bbox(inner), S = 11; for (let x = b[0]; x < b[2]; x += S) for (let z = b[1]; z < b[3]; z += S) { if (R() < .42) continue; const w = 7 + R() * 4, h = 7 + R() * 4, q = clean(clip(clip(clip(clip(inner, [1, 0], x), [-1, 0], -(x + w)), [0, 1], z), [0, -1], -(z + h))); if (q.length > 2 && Math.abs(area(q)) > 35) out.push({ ring: q, back: true }); }
  return out;
}
for (const l of LOST) {
  const R = rng(l.id + 'h'), list = l.kind && l.kind !== 'plots' ? [{ ring: l.ring, back: false }] : plots(l); let n = 0;
  for (const q of list) {
    if (!l.kind || l.kind === 'plots') { const b = bbox(q.ring); let t = 0, hit = 0; for (let x = b[0] + .5; x < b[2]; x += 1.5) for (let z = b[1] + .5; z < b[3]; z += 1.5) if (inRing([x, z], q.ring)) { t++; if (grid.at([x, z]).some(k => !k.id.startsWith('lost') && inPoly([x, z], k.rings))) hit++; } if (t && hit / t > .25) continue; }
    const med = q.back ? 5 + R() * 7 : l.h[0] + (l.h[1] - l.h[0]) * R(), roof: Roof = l.roof === 'glass' ? 'glass' : l.roof === 'tile' || (!l.roof && R() < .65) ? 'tile' : 'mansard', s = l.roof === 'glass' ? { eave: med, ridge: med + 3.5 } : { eave: med, ridge: med + (q.back ? 1.8 : 3.2) };
    add({ id: `lost-${l.id}-${++n}`, rings: [q.ring], ...s, period: l.period, year: l.year ?? null, roof, status: 'restored', conf: l.kind && l.kind !== 'plots' ? .6 : .3, note: l.why + (l.kind && l.kind !== 'plots' ? '' : '; block outline from the plan, plots and heights invented') }); reg(buildings[buildings.length - 1]); tick('restored');
  }
}
void kept;

// ---------- which edges face a street ----------
const parcels = new Grid<Ring[]>(30); /** plots, without those that are really public ground: the canal and squares have plot numbers too */
export const plotsNow: Ring[][] = J('parcelles.json').flatMap((f: any) => polys(f.geometry).map(g => g.map(loc))).filter((r: Ring[]) => { if (!(r[0]?.length > 2)) return false; const b = bbox(r[0]); let n = 0; for (const s of streets) if (!/^(Cour|Passage|Impasse|Cité|Villa|Ruelle|Square)/.test(s.name)) for (let i = 1; i < s.line.length; i++) { const p = s.line[i - 1], q = s.line[i], d = dist(p, q); if (Math.max(p[0], q[0]) < b[0] || Math.min(p[0], q[0]) > b[2] || Math.max(p[1], q[1]) < b[1] || Math.min(p[1], q[1]) > b[3]) continue; for (let t = 1.5; t < d; t += 3) if (inPoly(lerp(p, q, t / d), r)) n += 3; } return n < 18; });
for (const r of plotsNow) parcels.add(bbox(r[0]), r);
const cleared = (p: P) => CLEAR.some(c => inRing(p, c.ring)), lostRing = (p: P) => LOST.some(l => (!l.kind || l.kind === 'plots') && inRing(p, l.ring));
/** open to the public: no building, no private plot */
export function isPublic(p: P) { if (grid.at(p).some(b => inPoly(p, b.rings))) return false; if (cleared(p) || inRing(p, OPEN_CANAL) || inRing(p, SQUARE)) return !lostRing(p); return !parcels.at(p).some(r => inPoly(p, r)); }
for (const b of buildings) {
  if (!b.play || b.roof === 'yard' && b.eave < 3.5) continue; const r = b.rings[0], s = Math.sign(area(r));
  r.forEach((a, i) => { const c = r[(i + 1) % r.length], len = dist(a, c); if (len < .8) return; const u = sub(c, a), n: P = [-u[1] / len * s, u[0] / len * s]; let open = 0; for (const t of [.2, .5, .8]) { const m = lerp(a, c, t); if (isPublic([m[0] + n[0] * 1.3, m[1] + n[1] * 1.3]) && !grid.at([m[0] + n[0] * 2.6, m[1] + n[1] * 2.6]).some(k => k !== b && inPoly([m[0] + n[0] * 2.6, m[1] + n[1] * 2.6], k.rings))) open++; } if (open < 2) return; const m = lerp(a, c, .5), st = nearestStreet(m, 70, n); b.fronts.push({ i, a, b: c, n, len, street: st.s?.name ?? nearestStreet(m, 30).s?.name ?? null }); });
}
// width between the fronts of each street: median of rays both ways
for (const s of streets) { if (s.w) continue; const l: number[] = []; for (let i = 1; i < s.line.length; i++) { const a = s.line[i - 1], b = s.line[i], d = dist(a, b), n: P = [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]; for (let t = 4; t < d - 2; t += 8) { const p = lerp(a, b, t / d); if (!inPlay(p, 60)) continue; let w = 0; for (const k of [1, -1]) { let q = 0; while (q < 45 && isPublic([p[0] + n[0] * q * k, p[1] + n[1] * q * k])) q += .5; w += q; } l.push(w); } } s.w = l.length ? median(l) : 10; }
export { lineDist, lineLen };
