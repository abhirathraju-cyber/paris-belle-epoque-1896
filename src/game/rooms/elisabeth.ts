// @ts-nocheck
/** Sainte-Élisabeth, Rue du Temple, inside: its sheet for church.ts (M3's map only). Origin where the choir begins; nave back to z = 23.2, round choir and the passage behind it to -10.8. What is known and what is inferred: docs/SOURCES.md. */
import { abs, float, step } from 'three/tsl'; import { makeChurch } from './church.ts';
const A = 4.7, BAY = 5, NB = 4, L = NB * BAY, F = L + 3.2, DEEP = 1.6, CH = 9.2, AO = 9.2, MID = Array.from({ length: NB }, (_, i) => L - BAY * (i + .5));
const both = f => [1, -1].flatMap(s => f().map(([a, b, c, d]) => s > 0 ? [a, b, c, d] : [-c, b, -a, d]));
/** the passage round the choir, in short straight pieces */ const RING = []; for (let i = 0; i <= 20; i++) { const a = Math.PI * i / 20, x = Math.cos(a) * 7.35, z = -DEEP - Math.sin(a) * 7.35; RING.push([x - 1.1, z - 1.1, x + 1.1, z + 1.1]); }
const WALK = [[-A, .45, A, F], [-.95, -1.0, .95, 1], ...both(() => [[A + .85, -DEEP - .4, CH, L - .1]]), ...MID.flatMap(z => both(() => [[3.4, z - 1.5, 6.4, z + 1.5]])), ...RING];
const kind = (i, west) => (i * 2 + (west ? 1 : 0)) % 4, PY = 2 * BAY;
const BLOCKS = [[.75, 1.1, 3.6, F - 6.3], [-3.6, 1.1, -.75, F - 6.3], [-4.7, PY - 2.1, -2.6, PY + 1.1], ...[-3.3, 3.3].map(x => [x - .45, .55, x + .45, 1.1]), ...[1.65, 2.75, 3.85].flatMap(x => [[x - .22, F - 2.97, x + .22, F - 2.53], [-x - .22, F - 2.97, -x + .22, F - 2.53]]), [-1.6, F - 1.75, 1.6, F], [3.4, L - .9, 4.3, L + .1], ...[-4.7, 4.2].map(x => [x, L + .45, x + .5, L + 1.05]), [-CH + .9, MID[0] - .65, -CH + 2.1, MID[0] + .65],
  ...MID.flatMap((z, i) => [0, 1].flatMap(w => { if (w && !i) return []; const altar = i === NB - 1 && !w, k = kind(i, w), d = altar ? 1.5 : k === 0 ? 1.1 : k === 3 ? .8 : 0, r = d ? [[CH - d, z - 1.35, CH, z + 1.35], ...(altar ? [-1.3, 1.3].map(q => [CH - 2.1, z + q - .4, CH - 1.5, z + q + .4]) : [])] : []; return w ? r.map(([a, b, c, e]) => [-c, b, -a, e]) : r; }))];
const floor = (x, z) => Math.abs(x) < A - .4 && z < 0 && z > -DEEP - 4 ? (z < -.35 ? .34 : .17) : 0;
/** the nave points west by south: the sun comes through the window over the door in the morning, from the left from noon. c: middle of the pane, a: the way it faces */
const WIN = [...MID.map(z => ({ c: [-5.4, 10.65, z], a: 270, w: .9, h: .9, k: .7, sun: 1 })), ...MID.map(z => ({ c: [-CH - .4, 4.1, z], a: 270, w: .85, h: 1.35, k: .5, sun: 1 })), { c: [0, 10.6, F + .5], a: 180, w: 1.25, h: 1.6, k: .8, sun: 1 }];
const CHAIRS = []; for (let z = F - 6.4; z > 1.3; z -= .92) for (const s of [-1, 1]) CHAIRS.push([s * 1.0, z]);
const at = (row, x) => [x, CHAIRS[row * 2][1]];
/** a Tuesday in May: people of the Rue du Temple and the market */
const cast = (sit, MAN) => [sit('people-grandmother', 0, ...at(15, 1.58), 0, 'sit_pray_woman', { bow: .12 }), sit('people-laundress', 0, ...at(12, -1.58), 0, 'sit_pray_woman', { bow: .08, hours: [11, 20] }), sit(MAN + 'oldworkman', 1, ...at(9, 2.16), 0, 'sit_pray', { bare: true, bow: .12, hours: [7, 14] }), sit('people-bourgeoise', 1, ...at(14, 2.16), 0, 'sit_read', { bow: 0, book: true, hours: [14, 20] }), sit(MAN + 'gentleman', 1, ...at(6, -2.16), 0, 'sit_crossed', { bare: true, bow: .1, hours: [12, 19] })];
/** FRONT: the middle of the front of src/kit/temple.ts */
export const OPEN = 7, SHUT = 20, SHEET = { name: 'elisabeth', FRONT: [-599.8, -1433.8], IN: [-.892, -.452], TURN: Math.atan2(.892, .452), title: 'Sainte-Élisabeth', stand: 1.6, reach: 4.2, door: { sill: .77, z: .79, coat: [.17, .021, .026] }, deep: F + .6, OPEN, SHUT, WALK, BLOCKS, WIN, CHAIRS, floor, cast, start: F - 4.6, out: F - 3.0, gaze: [-5, 6.2],
  light: { glow: [0, 4.6, BAY * 1.5], choirAt: 0, beam: 20, mist: .35, dust: [3400, 9.2, 13, 24, 11], floorAt: p => float(.34).mul(step(p.z, -.2)).mul(step(-DEEP - 4, p.z)).mul(step(abs(p.x), A - .4)), panes: { clere_e: .75, clere_w: .9, low_e: .4, low_w: .45, west: .75, round: .5 } },
  waits: f => Math.abs(Math.abs(f[0]) - 3.3) < .5 && Math.abs(f[2] - .85) < .3 || f[0] > CH - 2.1 && f[1] < 1.7 && Math.abs(f[0] - CH + 1.8) < .3,
  looks: [{ near: (x, z) => Math.hypot(x, z + DEEP) > 7.2 && z < -DEEP - .6, label: 'Look at the carved oak', say: 'The whole Bible in little oak pictures, one above the other. They were carved for an abbey in Arras.' },
    { near: (x, z) => x < -CH + 3.1 && Math.abs(z - MID[0]) < 1.7, label: 'Look at the font', say: 'Marble, and the year 1654. Half the Rue du Temple has been held over it, crying.' },
    { near: (x, z) => Math.abs(x) < 1.1 && z < 1.4, label: 'Look up at the painting', say: 'Saint Elisabeth among her poor, up in the half dome, a little smoked by the candles.' },
    { near: (x, z) => Math.abs(x) > 3.5 && Math.abs(x) < A && Math.abs(z - L - .75) < 1.1, label: 'Touch the holy water', say: 'Cold. An old woman nods to you.' }] };
export const makeElisabeth = g => makeChurch(g, SHEET);
