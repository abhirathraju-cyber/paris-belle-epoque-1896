// @ts-nocheck
/** The outside steps of churches and public buildings are ground to stand on: g.y gives the tread that is drawn (treads.json, read off the buildings' geometry by tools/assets/rooms/treads.sh), wheels and passers-by stop at the lowest step, and each foot of the rider finds its own tread, at kerbs too. */
import { clamp } from './kit.ts'; import { STEPS } from '../../world/kerbside.ts'; import today from './treads.json'; import { M3 } from '../../world/areas.ts';
export async function makeSteps(g) {
  const more = import.meta.env.VITE_M3 && M3 ? (await import('./treads-more.json')).default : [], me = g.player, W = (f, s, d) => [f.o[0] + f.u[0] * s - f.u[1] * d, f.o[1] + f.u[1] * s + f.u[0] * d];
  const F = [...today, ...more].map(f => { const c = W(f, (f.box[0] + f.box[1]) / 2, (f.box[2] + f.box[3]) / 2); return { ...f, c, r: Math.hypot(f.box[1] - f.box[0], f.box[3] - f.box[2]) / 2 }; });
  /** the flight at a place, and how high its stone is there; null beside it */ const over = (x, z) => { for (const f of F) { if (Math.abs(x - f.c[0]) > f.r || Math.abs(z - f.c[1]) > f.r) continue; const a = x - f.o[0], b = z - f.o[1], s = a * f.u[0] + b * f.u[1], d = b * f.u[0] - a * f.u[1]; let h = -1; for (const t of f.treads) if (t[0] > h && s >= t[1] && s <= t[2] && d >= t[3] && d <= t[4]) h = t[0]; if (h > 0) return { f, h }; } return null; };
  const y0 = g.y; g.y = (x, z) => { const h = over(x, z), y = y0(x, z); return h && h.h > y ? h.h : y; };
  for (const f of F) { const [a, b, c, d] = f.box, e = .06, P = [W(f, a + e, Math.max(0, c)), W(f, a + e, d - e), W(f, b - e, d - e), W(f, b - e, Math.max(0, c))], shut = () => !STEPS.his && !(me.mode === 'ride' && over(me.x, me.z)?.f === f); /* whoever left his bicycle up here before there were steps may ride it down */
    for (let i = 0; i < 3; i++) g.solid({ a: P[i], b: P[i + 1], on: shut }); for (const [s, q, r] of f.stand) { const [x, z] = W(f, s, q); g.solid({ x, z, r }); } }
  const lift = { l: 0, r: 0, low: 0 };
  const feet = (dt, R) => { const m = R.man, b = m?.bones, on = b && me.mode === 'foot' && !me.room && !R.cam?.first && !(g.view && !me.body.visible) && R.group !== null; if (!on) { lift.l = lift.r = lift.low = 0; return; }
    const o = m.group, c = Math.cos(o.rotation.y), s = Math.sin(o.rotation.y), k = Math.min(1, dt * 16), want = {}; for (const n of ['l', 'r']) { const p = b['foot_' + n].p, z = p.z - .05; want[n] = clamp(g.y(o.position.x + p.x * c + z * s, o.position.z - p.x * s + z * c) - o.position.y, -.24, .26); }
    for (const n of ['l', 'r']) lift[n] += (want[n] - lift[n]) * k; const low = Math.min(0, lift.l, lift.r); if (Math.max(Math.abs(lift.l), Math.abs(lift.r)) < .012) return;
    const was = ['l', 'r'].map(n => [n, b['foot_' + n].p.clone(), b['foot_' + n].q.clone()]); b.pelvis.b.position.y += low; m.fk(); for (const [n, p, q] of was) { p.y += lift[n]; m.reach('f' + n, p, q, null, true); } m.fk(); };
  { const R = g.parts.ride, u0 = R?.update; if (u0) R.update = dt => { const was = STEPS.his; STEPS.his = was || me.mode === 'foot'; try { u0.call(R, dt); } finally { STEPS.his = was; } feet(dt, R); }; }
  return { over, flights: F, lift };
}
