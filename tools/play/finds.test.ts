/** Finds without a browser: the engine, and whether every Find can be made where it lies. npx tsx tools/play/finds.test.ts */
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import { engine, gap, inHours, type Event, type Find, type Moment, type XZ } from '../../src/game/finds/engine.ts'; import near from '../../src/game/finds/marais.ts'; import first from '../../src/game/finds/beyond.ts'; import third from '../../src/game/finds/third.ts'; import { LOOP, SQ, loopGap, seg, unsq } from '../../src/world/loop.ts';
const beyond = [...first, ...third], all = [...near, ...beyond], ways = JSON.parse(readFileSync(new URL('../../src/world/areas/rosiers.json', import.meta.url), 'utf8')).ways.map((w: any) => w.way) as XZ[][];
/** where one may ride without being turned back, as places.ts has it */ const inside = (p: XZ, m3: boolean) => { const [u, v] = unsq(p); if (u > 0 && v > 0 && u < SQ.w && v < SQ.h) return true; let d = loopGap(p); if (m3) for (const w of ways) for (let i = 1; i < w.length; i++) d = Math.min(d, seg(p, w[i - 1], w[i])); return d < 24 || Math.hypot(p[0] + 4, p[1]) < 62; };
const moment = (f: Find, o: Partial<Moment> = {}): Moment => ({ x: f.at[0][0], z: f.at[0][1], v: 0, mode: 'foot', room: null, t: f.hours ? f.hours[0] + .3 : 12, wet: f.wet ?? false, eye: [0, 1.7, 0], dir: [0, 0, -1], trick: '', held: 0, ...o });
/** the moment and the event that make it */ const doing = (f: Find): [Moment, Event[]] => { const w = f.when, m = moment(f); if (f.quarter) m.t = 12.26; let e: Event[] = []; if (w.do === 'look') { const x = f.at[0][0] + Math.min(8, f.r / 2), z = f.at[0][1]; m.x = x; m.z = z; m.eye = [x, 1.7, z]; const d = w.to.map((v, i) => v - m.eye[i]), l = Math.hypot(...d); m.dir = d.map(v => v / l) as any; } else if (w.do === 'trick') { m.trick = w.name; m.v = 5; m.mode = 'ride'; } else if (w.do === 'sit') m.mode = 'sit'; else if (w.do === 'buy' || w.do === 'drink') e = [{ k: w.do, item: w.item }]; else if (w.do !== 'stop') e = [{ k: w.do, on: true }]; return [m, e]; };
assert.equal(all.length, 60); assert.equal(near.length, 18); assert.equal(new Set(all.map(f => f.id)).size, 60);
assert.ok(all.filter(f => f.hours || f.wet !== undefined || f.quarter).length >= 15, 'fifteen by hour or weather');
for (const f of all) {
  assert.ok(f.src || f.invented, f.id + ': source or invented'); assert.ok(!(f.src && f.invented), f.id); assert.ok(f.riddle && f.line && f.title && f.stage, f.id); assert.ok(f.at.some(p => inside(p, beyond.includes(f)) || (f.id === 'genie' || f.id === 'lamp')), f.id + ': out of reach');
  const [m, e] = doing(f), run = (n: Moment, ev: Event[], s = 9) => { const E = engine([f]); let r: Find | null = null; for (let t = 0; t < s && !r; t += .1) r = E.step(.1, n, t < .05 ? ev : []); return r; };
  assert.equal(run(m, e)?.id, f.id, f.id + ': cannot be made'); assert.equal(run({ ...m, x: m.x + 400 }, e), null, f.id + ': made from afar'); if (f.hours) assert.equal(run({ ...m, t: (f.hours[1] + 1) % 24 }, e), null, f.id + ': made at any hour'); if (f.wet !== undefined) assert.equal(run({ ...m, wet: !f.wet }, e), null, f.id + ': made in any weather');
  if ('secs' in f.when) assert.equal(run(m, e, f.when.secs * .6), null, f.id + ': too soon');
  // made by riding past on an ordinary day? only the look and stop kinds could be
  if (f.when.do === 'stop') assert.equal(run({ ...m, v: 4 }, []), null, f.id + ': made in passing');
}
// two at once in one place, and what was found before is not found again
{ const E = engine(all, ['wolf', 'gone-street']); const w = all.find(f => f.id === 'wolf')!, [m, e] = doing(w); assert.equal(E.step(.1, m, e), null); assert.equal(E.count, 1); assert.ok(E.found.has('gone-street')); }
assert.ok(inHours(2, [19.8, 28.5]) && inHours(23, [19.8, 28.5]) && !inHours(12, [19.8, 28.5])); assert.equal(gap([5, 5], [[0, 0], [10, 0]]), 5);
for (const f of all) assert.ok(!/baguette/i.test(f.riddle) && !/[—]/.test(f.riddle + f.line), f.id); void LOOP;
console.log(`finds: ${all.length} can be made, ${all.filter(f => f.invented).length} invented, ${all.filter(f => f.hours || f.wet !== undefined || f.quarter).length} by hour or weather`);
