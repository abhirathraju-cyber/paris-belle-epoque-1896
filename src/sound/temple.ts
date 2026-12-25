/** The inside of the Temple du Marais: what only it needs, made by arithmetic when somebody first goes in, so that it costs nothing to download. Runs in temple.worker.ts. Only index.ts imports it, behind the switch TEMPLE (world/areas.ts). In the public build only if VITE_TEMPLE=1 was set for the build as well. */
import { Feet } from './gait.ts'; import { echo, mulberry, type Spec } from './space.ts';
import { RATE, dc, join, peak, ring, type Made } from './made.ts';
/** a round stone church, 13 m across under a dome of 17: about 4 s */
const CHURCH: Spec = { len: 4.7, t60: 4, start: .014, dark: .3, rise: .06, rough: .3, taps: [[19, .5], [27, .55], [38, .6], [46, .4], [63, .4], [88, .35], [99, .5], [131, .25], [176, .2]] };
/** the other churches one can go into (game/rooms/church.ts), each with its own length; the seconds are worked out roughly from size and stuff, not measured (inferred). paul: 40 m of bare stone under a dome of 26 m. manteaux: 44 m long, 8.6 m wide between its aisles, plaster and rows of chairs. gervais: 66 m of stone under vaults of 19 m, with passages and chapels round it */
const CHURCHES: Record<string, Spec> = { temple: CHURCH,
  paul: { len: 7, t60: 6.2, start: .02, dark: .27, rise: .09, rough: .35, taps: [[27, .5], [41, .5], [58, .5], [77, .4], [104, .4], [139, .35], [161, .3], [228, .2]] },
  gervais: { len: 6.6, t60: 5.8, start: .018, dark: .28, rise: .08, rough: .35, taps: [[28, .5], [38, .5], [55, .5], [75, .4], [110, .35], [150, .3], [205, .25], [310, .2]] },
  elisabeth: { len: 4.9, t60: 4.1, start: .015, dark: .3, rise: .06, rough: .3, taps: [[27, .5], [36, .5], [54, .45], [82, .35], [110, .3], [160, .2]] },
  manteaux: { len: 5.4, t60: 4.6, start: .016, dark: .31, rise: .07, rough: .3, taps: [[25, .55], [31, .5], [52, .5], [77, .4], [90, .35], [128, .3], [214, .2]] },
};
export const churchEcho = (rate: number, channel: number, church = 'temple') => echo(CHURCHES[church] ?? CHURCH, 677 + channel * 1000, rate);
/** noise -> what is heard: [file, first shot, last shot, level, full at, silent at, speed, after s, low-pass]; t_ files are made here */
export const TEMPLE: Record<string, [string, number, number, number, number, number, number, number, number][]> = {
  temple_door_open: [['door', 0, 0, .6, 3, 60, .6, 0, 9000], ['t_creak', 2, 2, .3, 3, 60, .7, .35, 5000]], temple_door_shut: [['door', 1, 1, .7, 3, 60, .55, 0, 9000], ['t_boom', 0, 0, .9, 4, 80, 1, .02, 9000]],
  temple_inner_door: [['door', 0, 0, .3, 2.5, 50, .85, 0, 2200], ['t_boom', 0, 0, .16, 2.5, 50, 1.6, .75, 1200]], pew_sit: [['t_creak', 0, 1, .34, 1.8, 40, 1, 0, 9000], ['ride', 8, 9, .16, 2, 40, .7, .05, 1500]], pew_rise: [['t_creak', 2, 3, .34, 1.8, 40, 1.1, 0, 9000]],
  temple_match: [['match', 0, 2, .6, 1.4, 40, 1, 0, 17000]], temple_candle: [['odds', 5, 5, .14, 1.2, 25, 1.25, 0, 7000]], temple_broom: [['broom', 0, 3, .15, 2, 50, .64, 0, 4500]], temple_page: [['paper', 0, 2, .34, 1.4, 40, .92, 0, 14000]], temple_whisper: [['t_whisper', 0, 3, .3, 1.4, 40, 1, 0, 9000]],
  temple_chair: [['chair', 0, 2, .32, 2, 50, .9, 0, 12000]], temple_cough: [['mutter', 6, 6, .42, 2, 50, .94, 0, 9000]],
};
/** old oak: it sticks and slips, faster and slower, and the board rings */
function creak(seed: number, secs: number, from: number, to: number) {
  const n = Math.round(secs * RATE), e = new Float32Array(n), y = new Float32Array(n), rnd = mulberry(seed); let t = .02;
  while (t < secs - .12) { const u = t / secs, rate = from * (to / from) ** u * (.75 + rnd() * .5) * (.6 + .8 * Math.sin(Math.PI * u)); const i = Math.round(t * RATE), g = (.35 + .65 * rnd()) * Math.sin(Math.PI * Math.min(1, u * 1.1)) ** .6; for (let j = 0; j < 9; j++) e[i + j] += g * (rnd() * 2 - 1); t += 1 / Math.max(12, rate); }
  for (const [f, q, g] of [[310, 9, 1], [540, 12, .9], [890, 14, .8], [1430, 16, .55], [2250, 18, .35], [3600, 14, .16]]) ring(e, f * (.93 + rnd() * .14), q, y, g); return peak(y, .7);
}
/** a heavy leaf home in its frame: the air of the porch and a stone wall answering */
function boom() { const n = Math.round(1.9 * RATE), y = new Float32Array(n), e = new Float32Array(n), rnd = mulberry(31); for (let i = 0; i < 260; i++) e[i] = (rnd() * 2 - 1) * (1 - i / 260); for (const [f, q, g] of [[44, 8, 1.6], [61, 9, 1.8], [88, 9, 1.8], [131, 8, 1.8], [205, 8, 1.7], [338, 7, 1.4], [560, 6, .9], [930, 5, .5]]) ring(e, f, q, y, g); return peak(dc(y), .85); }
/** the murmurs of the street with the voice taken out: noise shaped by their own bands */
function whisper(m: Float32Array, rate: number, seed: number) {
  const n = Math.floor(m.length / rate * RATE), y = new Float32Array(n), rnd = mulberry(seed), src = Float32Array.from({ length: n }, (_, i) => { const p = i * rate / RATE, k = Math.floor(p); return m[k] + ((m[k + 1] ?? 0) - m[k]) * (p - k); }), noise = Float32Array.from({ length: n }, () => rnd() * 2 - 1);
  for (let f = 520; f < 8500; f *= 1.32) { const a = new Float32Array(n), b = new Float32Array(n); ring(src, f, 5, a, 1); ring(noise, f, 5, b, 1); let env = 0; const k = 1 - Math.exp(-1 / (.012 * RATE)), up = Math.min(60, (f / 520) ** 2.1); for (let i = 0; i < n; i++) { env += k * (Math.abs(a[i]) - env); y[i] += env * b[i] * up; } }
  const fade = .03 * RATE; for (let i = 0; i < fade; i++) { y[i] *= i / fade; y[n - 1 - i] *= i / fade; } return peak(y, .5);
}
/* ---- the organist at practice: the tune of Psalm 134 in the Genevan Psalter (Loys Bourgeois, 1551), sung to Psalm 100 in English; even notes, as it was sung in the nineteenth century. Harmony, stops and mistakes are ours. */
const TUNE: [number, number][][] = [ // midi of the tune, midi of the bass
  [[67, 43], [67, 55], [66, 50], [64, 52], [62, 47], [67, 52], [69, 50], [71, 43]], [[71, 43], [71, 55], [71, 52], [69, 50], [67, 55], [72, 45], [71, 43], [69, 50]],
  [[67, 52], [69, 50], [71, 55], [69, 54], [67, 52], [64, 48], [66, 50], [67, 43]], [[74, 47], [71, 55], [67, 52], [69, 50], [72, 45], [71, 47], [69, 50], [67, 43]],
];
const CHORD: Record<number, number[]> = { 43: [7, 11, 2], 55: [7, 11, 2], 47: [7, 11, 2], 50: [2, 6, 9], 54: [2, 6, 9], 52: [4, 7, 11], 48: [0, 4, 7], 45: [9, 0, 4] };
function pipes(y: Float32Array, midi: number, t: number, secs: number, gain: number, rnd: () => number) {
  /* a stopped flute of 8 feet and an open one of 4: few overtones, a breath as each pipe speaks, a hair out of tune with its neighbours */
  const f = 435 * 2 ** ((midi - 69) / 12) * (1 + (rnd() - .5) * .0016), n = Math.round((secs + .16) * RATE), i0 = Math.round(t * RATE), att = .035 + .05 * Math.min(1, 130 / f), W = 2 * Math.PI / RATE, h: [number, number][] = [[1, 1], [2, .1], [3, .17], [5, .03], [2.0016, .3], [4.0032, .05], [6, .025]]; let lp = 0;
  for (const [k, a] of h) { const w = W * f * k; if (f * k > RATE * .42) continue; const ph = rnd() * 6.28; for (let i = 0; i < n && i0 + i < y.length; i++) { const s = i / RATE, e = Math.min(1, s / (att / Math.sqrt(k))) * (s > secs ? Math.max(0, 1 - (s - secs) / .16) ** 2 : 1); y[i0 + i] += gain * a * e * Math.sin(w * i + ph); } }
  for (let i = 0; i < .07 * RATE && i0 + i < y.length; i++) { lp += .35 * (rnd() * 2 - 1 - lp); y[i0 + i] += gain * .22 * lp * Math.sin(Math.PI * i / (.07 * RATE)); }
}
export function practice(): Made {
  const rnd = mulberry(1551), notes: [number, number, number, number][] = []; let t = 1; const B = .98;
  const play = (l: [number, number][], o: { beat?: number; only?: boolean; hold?: boolean; wrong?: number } = {}) => { const b = B * (o.beat ?? 1); l.forEach(([s, bass], i) => { const last = i === l.length - 1 && o.hold !== false, d = b * (last ? 1.9 : 1) * (1 + (rnd() - .5) * .05), sing = o.wrong === i ? s + 1 : s;
    notes.push([sing, t, d - .05, .17]); if (!o.only) { const set = CHORD[bass], under: number[] = []; for (let m = s - 1; m > 52 && under.length < 2; m--) if (set.includes(m % 12)) under.push(m); for (const m of under) notes.push([m, t + rnd() * .025, d - .07, .085]); notes.push([bass, t + rnd() * .03, d - .05, .15]); } t += d; }); };
  /* the first two lines; into the third, a wrong note, a stop; the hard bar alone, slowly, then again; then on to the end */
  play(TUNE[0]); t += .35; play(TUNE[1]); t += .4; play(TUNE[2].slice(0, 6), { hold: false, wrong: 5 }); t += 2.2; play(TUNE[2].slice(3, 7), { beat: 1.35, only: true, hold: false }); t += 1.3; play(TUNE[2].slice(3), { beat: 1.2 }); t += 1.8; play(TUNE[2]); t += .4; play(TUNE[3]); t += 9;
  play(TUNE[3].slice(2, 6), { only: true }); t += 1.6; play(TUNE[3]); t += 7;
  const y = new Float32Array(Math.round((t + .3) * RATE)); for (const [m, at, d, g] of notes) pipes(y, m, at + .12, d, g, rnd); peak(y, .8); return { name: 't_organ', x: y, shots: [], loop: t };
}
export const make = (mutter: Float32Array[], rate: number): Made[] => [join('t_creak', [creak(5, .8, 38, 90), creak(9, .65, 55, 30), creak(14, 1.1, 24, 75), creak(23, .9, 45, 120)]), join('t_boom', [boom()]), join('t_whisper', mutter.map((m, i) => whisper(m, rate, 40 + i))), practice()];
/** the part of the sound that index.ts asks: is the player in, what does this noise sound like, is the organist at work */
export function temple(o: any) {
  const { P, hear, guard } = o, LOUD = .14, /* small noises, lifted over the street's murmur as measured in the room */ LIFT = 1.7; /** past the inner door; before it, the small wooden porch */ let nave = true, begun = false, organ: any = null, /** whose echo is hung in the hall */ hung = ''; const inside = () => P.room in CHURCHES;
  const begin = () => { if (begun || !o.live) return; begun = true; const { bank, c } = o; for (const k of ['door', 'match', 'broom', 'paper', 'chair', 'odds']) bank.want(k);
    bank.want('mutter').then((k: any) => guard('temple', () => { const from = k?.buffer.sampleRate ?? 44100, x = k?.buffer.getChannelData(0), cut = (i: number) => { const [a, d] = k.shots[i]; return x.slice(Math.round((a + k.skew) * from), Math.round((a + k.skew + d) * from)); };
      const w = new Worker(new URL('./temple.worker.ts', import.meta.url), { type: 'module' }); w.onerror = e => console.error('sound temple', e.message); w.postMessage({ church: hung = inside() ? P.room : 'temple', rate: c.sampleRate, from, mutter: k ? [0, 3, 1, 4].map(cut) : [] });
      w.onmessage = e => { guard('temple', () => { if (e.data.kind) o.add(e.data); else if (e.data.made) o.keepClip(e.data.made); else w.terminate(); }); }; })); };
  /** another church than the last: its own echo in place of the old one, which is silent by then */ const hang = () => { if (!hung || hung === P.room || !inside()) return; hung = P.room; const w = new Worker(new URL('./temple.worker.ts', import.meta.url), { type: 'module' }); w.onerror = e => console.error('sound church', e.message); w.onmessage = e => guard('temple', () => { if (e.data.kind) o.add(e.data); else w.terminate(); }); w.postMessage({ church: hung, rate: o.c.sampleRate }); };
  hear('room', (e: any) => { if (e.name in CHURCHES) { nave = !!e.in; begin(); hang(); } });
  hear('organ', (e: any) => { organ ??= { l: null, strip: null, at: null }; organ.on = !!e.on; if (e.on) organ.at = { x: e.x, y: e.y, z: e.z }; begin(); });
  /* whoever walks in the room is heard to: the sexton, the woman with the taper */ let walkers: { body: any; feet: Feet; x: number; z: number }[] = [], looked = 0;
  const steps = (dt: number) => { if (o.now > looked) { looked = o.now + 2; const root = o.S.scene.children.find((q: any) => q.isGroup && q.name === P.room) ?? o.S.scene.getObjectByName(P.room), had = new Map(walkers.map(w => [w.body, w])); walkers = []; const bodies = new Set<any>(); root?.traverse((q: any) => { if (q.isBone && /^foot_l$/i.test(q.name)) { let b = q; while (b.parent && b.parent !== root) b = b.parent; bodies.add(b); } }); for (const b of bodies) walkers.push(had.get(b) ?? { body: b, feet: new Feet(b), x: 0, z: 0 }); }
    for (const w of walkers) { if (!w.feet.known || !w.body.visible) continue; const e = w.body.matrixWorld.elements, x = e[12], z = e[14]; w.feet.update(x, z, Math.atan2(e[8], e[10]), dt, () => { if (Math.hypot(x - w.x, z - w.z) > .12) { w.x = x; w.z = z; o.sound('steps', o.rnd() * 8 | 0, { x, y: e[13] + .1, z }, .34, 1.6, 40, { rate: .9 + o.rnd() * .1 }); } }); } };
  return { inside, deep: () => inside() && nave,
    play(name: string, at: any, gain: number) { const l = TEMPLE[name]; if (!l) return false; begin(); for (const [file, a, b, level, ref, max, rate, after, cap] of l) o.sound(file, a + Math.floor(o.rnd() * (b - a + 1)), at ?? null, level * gain * LIFT, ref, max, { rate: rate * (.96 + o.rnd() * .08), when: after ? o.now + after : 0, cap }); return true; },
    update(dt = 0) { if (inside()) begin(); if (inside()) steps(dt); const q = organ; if (!q || (!q.on && !q.l?.src) || !o.bank.clips.has('t_organ')) return; if (!q.l) { q.strip = o.keep(false, { ref: 5, max: 60 }); q.l = new o.Loop(q.strip); q.l.from = () => 0; } Object.assign(q.strip, { level: 1, ref: 5, max: 60 }); q.strip.place(q.at.x, q.at.y ?? o.ear.y, q.at.z); q.l.set('t_organ', q.on && inside() ? LOUD * (o.deep ? 1 : .25) : 0, 1, 1); } };
}
