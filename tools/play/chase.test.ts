/** npx tsx tools/play/chase.test.ts */
import assert from 'node:assert/strict'; import { BREATH, chase, GIVE_UP, wanted } from '../../src/game/chase.ts';
const run = (c: any, s: number, e: any, two = false) => { let r = ''; for (let i = 0; i < s * 5; i++) { r = c.step(.2, e, two); if (r === 'lost' || r === 'relay') return r; } return r; }, see = { seen: true, d: 12, foot: false, room: false }, not = { ...see, seen: false };
{ const c = chase(); assert.equal(run(c, 20, see), 'seen'); assert.equal(run(c, 5, not), 'hidden'); assert.equal(run(c, 4, see), 'seen', 'found again'); assert.equal(run(c, GIVE_UP + 1, not), 'lost'); }
{ const a = chase(), b = chase(); run(a, 6, not); run(b, 6, { ...not, foot: true }); assert.equal(a.state, 'hidden'); assert.equal(b.state, 'lost', 'off the bicycle one is lost sooner'); }
{ const c = chase(); assert.equal(run(c, 20, { ...see, d: 35 }, true), 'relay'); assert.equal(run(c, 20, { ...see, d: 35 }, true), 'relay'); assert.notEqual(run(c, 20, { ...see, d: 35 }, true), 'relay', 'two at most'); assert.equal(run(c, BREATH, see), 'lost', 'nobody runs for ever'); }
{ const w = wanted(); w.set(100); let hit = false; for (let i = 0; i < 50; i++) hit ||= w.step(.3, true, false); assert.ok(!hit, 'a man on foot is just a man'); for (let i = 0; i < 9; i++) hit ||= w.step(.3, true, true); assert.ok(hit); assert.ok(!w.on); }
console.log('chase: ok');
