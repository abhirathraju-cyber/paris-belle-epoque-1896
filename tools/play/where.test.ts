/** Being set down from the map: always on a way one can ride. npx tsx tools/play/where.test.ts */
import assert from 'node:assert/strict'; import { setDown, toWay } from '../../src/game/where.ts'; import { LOOP, loopGap } from '../../src/world/loop.ts';
for (let x = -420; x < 90; x += 13) for (let z = -400; z < 90; z += 13) { const s = setDown([x, z], () => false); assert.ok(loopGap([s.x, s.z]) < .01); assert.ok(Number.isFinite(s.turn)); const o = setDown([x, z], () => true); assert.ok(o.off === 0 ? o.x === x && o.z === z : loopGap([o.x, o.z]) < .01); }
{ const s = toWay([-109, -30], 0), n = toWay([-21, -142], Math.PI); assert.ok(Math.cos(s.turn) >= 0, 'heads north when it can'); assert.ok(Math.cos(n.turn - Math.PI) >= 0); assert.ok(LOOP.length > 20); }
console.log('where: every click lands on a way');
