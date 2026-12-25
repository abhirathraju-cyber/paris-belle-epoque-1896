// @ts-nocheck
/** Notre-Dame-des-Blancs-Manteaux, inside: its sheet for church.ts (M3's map only). Origin where the choir begins, in the middle; the nave runs 36.8 m back to the front. What is known and what is inferred: docs/SOURCES.md. */
import { abs, float, step } from 'three/tsl'; import { makeChurch, ring } from './church.ts';
const A = 4.3, BAY = 4.6, N = 8, L = N * BAY, MID = Array.from({ length: N }, (_, i) => L - BAY * (i + .5));      // middle of each bay, from the door to the choir
const WALK = [[-A, .4, A, L], [-1.05, -1.3, 1.05, 1], [5.1, 1.9, 8.9, L - .5], [-8.9, 1.9, -5.1, L - .5], ...MID.flatMap(z => [[3, z - 1.5, 6.4, z + 1.5], [-6.4, z - 1.5, -3, z + 1.5]])];
/** chairs in two blocks, the pulpit with its stair, stands of candles, the organ's columns and porch, stove, stoups, font; along the aisles confessionals and benches */
const kind = (i, west) => (i * 2 + (west ? 1 : 0)) % 5, PY = L - BAY * 5;
const BLOCKS = [[.72, 1.2, 3.42, 29.85], [-3.42, 1.2, -.72, 29.85], [-4.3, PY - 2.1, -2.3, PY + 1.1], ...[-2.9, 2.9].map(x => [x - .45, .6, x + .45, 1.15]), ...[1.65, 2.75, 3.85].flatMap(x => [[x - .22, L - 2.97, x + .22, L - 2.53], [-x - .22, L - 2.97, -x + .22, L - 2.53]]), [-1.6, L - 1.75, 1.6, L], [3.1, L - 5.1, 4.0, L - 4.1], ...[-4.3, 3.8].map(x => [x, L - 3.9, x + .5, L - 3.3]), [-7.55, MID[0] - .55, -6.45, MID[0] + .55], ...[5.8, 8.2, -5.8, -8.2].map(x => [x - .45, 1.6, x + .45, 2.2]),
  ...MID.slice(0, -1).flatMap((z, i) => [0, 1].flatMap(w => { const k = kind(i, w), d = k === 1 ? 1.5 : k === 2 ? .8 : 0, h = k === 1 ? 1.45 : 1.15; return d ? [w ? [-8.9, z - h, -8.9 + d, z + h] : [8.9 - d, z - h, 8.9, z + h]] : []; }))];
const floor = (x, z) => Math.abs(x) < A && z < .35 ? (z < 0 ? .34 : .17) : 0;
/** the sun comes from the right (the nave points north-east): the windows in the vault on that side, and the great one over the door in the evening. c: middle of the pane, a: the way it faces */
const WIN = [...MID.map(z => ({ c: [5.0, 11.85, z], a: 90, w: .95, h: .95, k: .7, sun: 1 })), { c: [0, 11.3, L + .5], a: 180, w: 1.35, h: 1.8, k: .8, sun: 1 }, ...[-36, 36].map(a => ({ c: ring(a, 6.2, 4.9, -3.4), a, w: .6, h: 1.55, k: .6, sun: a > 0 ? 1 : 0 }))];
const CHAIRS = []; for (let z = 29.6; z > 1.5; z -= .92) for (const s of [-1, 1]) CHAIRS.push([s * .97, z]);
const at = (row, x) => [x, CHAIRS[row * 2][1]];
/** a Tuesday in May: a few people at their prayers, a lady with her book; more of them towards evening, for the month of Mary */
const cast = (sit, MAN) => [sit('people-grandmother', 0, ...at(26, 1.51), 0, 'sit_pray_woman', { bow: .12 }), sit('people-lady', 0, ...at(23, -1.51), 0, 'sit_read', { bow: 0, book: true, hours: [9, 20] }), sit('people-bourgeoise', 1, ...at(25, 2.07), 0, 'sit_read', { bow: 0, book: true, hours: [16, 20] }), sit(MAN + 'oldworkman', 1, ...at(18, 2.07), 0, 'sit_pray', { bare: true, bow: .12, hours: [7, 13] }), sit(MAN + 'gentleman', 1, ...at(20, -2.07), 0, 'sit_crossed', { bare: true, bow: .1, hours: [15, 20] }), sit('people-laundress', 1, ...at(16, 1.51), 0, 'sit_pray_woman', { bow: 0, hours: [12, 20] })];
/** where one stands before its door; the front itself is the city's (750087872) */
export const OPEN = 7, SHUT = 20, SHEET = { name: 'manteaux', title: 'Notre-Dame-des-Blancs-Manteaux', stand: 1.5, reach: 5, door: { sill: .16, z: .2, coat: [.095, .024, .019] }, FRONT: [-839.72, -629.66], IN: [.688, -.725], TURN: Math.atan2(-.688, .725), deep: L + .6, OPEN, SHUT, WALK, BLOCKS, WIN, CHAIRS, floor, cast, start: L - 4.6, out: L - 3.0, gaze: [-7, 5.6],
  light: { glow: [0, 4.4, L - BAY * 5.5], choirAt: 0, beam: 24, mist: .35, dust: [4200, 8.6, 14, 36, 18], floorAt: p => float(.34).mul(step(p.z, 0)).mul(step(abs(p.x), A)), panes: { clere_e: .9, clere_w: .75, low_e: .35, low_w: .35, west: .6, apse: .8 } },
  waits: f => Math.abs(Math.abs(f[0]) - 2.9) < .5 && Math.abs(f[2] - .9) < .3 || Math.abs(f[2] - 1.9) < .3,
  looks: [{ near: (x, z) => Math.abs(z - PY) < 2.2 && x < -1.4 && x > -A && z > PY, label: 'Look at the pulpit', say: 'Made in 1749: little pictures laid in with pale wood, pewter and ivory. Saint Michael keeps the roof.' },
    { near: (x, z) => Math.abs(x) > 3.2 && Math.abs(x) < A && Math.abs(z - (L - 3.6)) < 1.2, label: 'Touch the holy water', noise: 'temple_page', say: 'A marble stoup of the seventeenth century. The water is very cold.' },
    { near: (x, z) => Math.abs(x) < 1.1 && z < 1.2, label: 'Look at the Virgin', say: 'She stands on the globe, the snake under her foot. May is her month.' }] };
export const makeManteaux = g => makeChurch(g, SHEET);
