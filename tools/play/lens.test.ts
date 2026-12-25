/** npx tsx tools/play/lens.test.ts */
import assert from 'node:assert/strict'; import { cut, fov, hour, link, mount, readLink, whole } from '../../src/game/lens.ts';
assert.ok(Math.abs(fov(50) - 26.99) < .05); assert.ok(fov(28) > fov(50) && fov(50, true) > fov(50));
for (const [w, h] of [[1600, 900], [1024, 768], [390, 844]]) for (const tall of [false, true]) { const c = cut(w, h, tall); assert.ok(c.x >= 0 && c.y >= 0 && c.x + c.w <= w && c.y + c.h <= h - 60); assert.ok(Math.abs(c.w / c.h - (tall ? 2 / 3 : 1.5)) < .01); assert.ok(whole(50, tall, c, h) > fov(50, tall)); }
const s = { x: -47.123, y: 1.7, z: 3, yaw: 1.2345, pitch: -.1, mm: 85, tall: true }, u = link('http://localhost:5196/?play=more&fresh&hold&q=high&at=1,2', { x: -50, z: 4, turn: 1, t: 17.7, wet: true }, s), q = new URL(u).searchParams;
assert.deepEqual(readLink(q), { ...s, x: -47.12, yaw: 1.2345 }); assert.equal(q.get('at'), '-50,4,1'); assert.equal(q.get('play'), 'more'); assert.ok(q.has('wet') && !q.has('fresh') && !q.has('q')); assert.equal(readLink(new URLSearchParams('photo=1,2,x')), null); assert.equal(readLink(new URLSearchParams('')), null);
assert.equal(hour(17.7), '17 h 42'); assert.equal(hour(9), '9 h 00'); const m = mount(1500, 1000); assert.ok(m.W > 1500 && m.H - 1000 - m.y > m.y); console.log('lens: ok');
