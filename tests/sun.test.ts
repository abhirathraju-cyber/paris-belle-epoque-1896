import test from 'node:test'; import assert from 'node:assert/strict'; import { crossing, moon, sun, JD0 } from '../src/core/sun.ts';
const hm = (h: number) => `${h | 0}:${String(Math.round(h % 1 * 60)).padStart(2, '0')}`; const near = (a: number, b: number, tol: number, n: string) => assert.ok(Math.abs(a - b) <= tol, `${n}: ${a} vs ${b}`);
test('26 May 1896 is a Tuesday', () => assert.equal(Math.floor(JD0 + 1.5) % 7, 2));
test('the almanac in the brief', () => { console.log('rise', hm(crossing(-.833, 2, 8)), 'noon', sun(12).alt.toFixed(1), 'set', hm(crossing(-.833, 16, 22)), 'dusk', hm(crossing(-6, 16, 23)), 'moon 23h', moon(23));
  near(crossing(-.833, 2, 8), 4 + 5 / 60, .04, 'rise'); near(crossing(-.833, 16, 22), 19 + 49 / 60, .04, 'set'); near(crossing(-6, 16, 23), 20 + 29 / 60, .04, 'dusk'); near(sun(12).alt, 62, 1, 'noon'); });
test('the moon is full that night', () => assert.ok(moon(23).phase > .98, String(moon(23).phase)));
