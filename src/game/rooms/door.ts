// @ts-nocheck
/** A door that swings, and the gap for it in the house's wall. */
import { Group } from 'three/webgpu'; import { clamp, ease } from './kit.ts';
/** the house walls (whole façades, one solid each) are taken out where they cross the way in, and put back as two pieces beside it. at(u, v): u along the front, v inwards */
export function cut(g, at, half, /** how far before the door the wall may stand */ out = .9) {
  const [ax, az] = at(0, 0), [bx, bz] = at(0, 1), vx = bx - ax, vz = bz - az, done = new Set(); let n = 0;
  for (let again = 0; again < 6; again++) { let found = false; for (let v = -out; v <= 1.4; v += .15) for (const u of [-.25, 0, .25]) { const p = at(u, v), h = g.clear(p[0], p[1], .2).hit; if (!h?.a || h.mine || done.has(h)) continue; done.add(h); found = true; const was = h.on; h.on = () => false; n++;
    const dx = h.b[0] - h.a[0], dz = h.b[1] - h.a[1], L = Math.hypot(dx, dz), X = dx / L, Z = dz / L, s = (ax - h.a[0]) * X + (az - h.a[1]) * Z, along = Math.abs(X * vx + Z * vz) < .5; if (!along) continue; /* a wall across the room is simply gone; the front keeps its two sides */ const w = half + .02; const put = (p, q) => { if (Math.hypot(q[0] - p[0], q[1] - p[1]) > .05) g.solid({ a: p, b: q, /* not `mine`: a second room in the same house must find the piece and cut its own gap in it */ on: was }); }; if (s - w > 0) put(h.a, [h.a[0] + X * (s - w), h.a[1] + Z * (s - w)]); if (s + w < L) put([h.a[0] + X * (s + w), h.a[1] + Z * (s + w)], h.b); } if (!found) break; }
  return n;
}
/** shut(): words shown instead of the way in while the place is closed. leaf: hinge at its own origin, reaching +x, opening to -z. Shuts by itself when nobody is in the way */
export function swing(g, o) {
  const pivot = new Group(); pivot.add(o.leaf); pivot.position.set(...o.at); pivot.rotation.y = o.turn; let want = 0, k = 0, still = 0; const w = o.at, D = { pivot, get open() { return k > .6; }, /** who may be passing: [x, z][] */ near: o.near ?? (() => []), push(on = true, alone) { if (!alone && o.with) { for (const l of o.with()) l.push(on, true); return; } if (!!want === on) return; want = on ? 1 : 0; still = 0; if (!o.quiet) g.emit('door', { name: o.name, open: on, x: w[0], z: w[2] }); if (!o.quiet) g.emit('noise', { name: on ? 'door_open' : 'door_shut', x: w[0], y: 1.2, z: w[2], gain: .6 }); if (o.bell) o.bell(on); },
    update(dt) { if (want && (still += dt) > 2.2) { const P = g.player, busy = [[P.x, P.z], ...D.near()].some(p => Math.hypot(p[0] - o.mid[0], p[1] - o.mid[1]) < 1.15); if (busy) still = 1.2; else D.push(false); } k = clamp(k + (want ? dt * 1.5 : -dt * 1.2)); pivot.rotation.y = o.turn + (o.hand ?? 1) * ease(k) * 1.5 + (want ? 0 : Math.sin(k * 20) * .004); } };
  g.solid({ a: o.a, b: o.b, mine: true, on: () => k < .55 }); if (!o.quiet) g.spot({ x: o.mid[0], z: o.mid[1], r: 1.3, rank: 1, label: () => want ? null : o.shut?.() ?? 'Open the door', act: () => { if (!o.shut?.()) D.push(); } }); return D;
}
