// @ts-nocheck
/**
 * Where people look. A light touch on top of the clip: the head and neck turn towards somebody, the eyes go first and do the last part,
 * the look wanders off now and then and comes back, and the lids blink. Nothing turns further than a neck can.
 *
 *   const g = gaze(a.root); g.at(b.root)            // or a Vector3, any Object3D, or null for back to the clip
 *   a.mixer.update(dt); g.update(dt, metresFromCamera)   // every frame, AFTER the mixer
 *
 * Without a target the eyes wander and blink by themselves, so every near person should have one.
 * It moves bones, so it works only for a figure that has its skeleton (closer than 12 m). The crowd is drawn from baked poses: the turn
 * fades in between `far` and `far - 3` metres, so that nobody's head jumps when they change over.
 */
import { Object3D, Quaternion, Vector3 } from 'three/webgpu';
const R = Math.PI / 180, X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), I = new Quaternion();
const T = new Vector3(), P = new Vector3(), D = new Vector3(), Qc = new Quaternion(), q0 = new Quaternion(), q1 = new Quaternion(), q2 = new Quaternion(), q3 = new Quaternion(), turned = new Quaternion();
const clamp = (v, m) => Math.max(-m, Math.min(m, v)), ease = (now, goal, dt, tau) => now + (goal - now) * (1 - Math.exp(-dt / tau));
/** the turn that points -Z along yaw (left +) and pitch (up +) */ const look = (out, yaw, pitch) => out.setFromAxisAngle(Y, yaw).multiply(q3.setFromAxisAngle(X, pitch));
/** yaw and pitch of a direction */ const angles = d => [Math.atan2(-d.x, -d.z), Math.atan2(d.y, Math.hypot(d.x, d.z))];
const bone = (root, n) => { let r = null; root.traverse(o => { if (!r && o.isBone && o.name === n) r = o; }); return r; };
let seed = 1;

/** limits in degrees. attention: share of the time spent on the target. turn: how much of the clip's own head movement is replaced */
export function gaze(root: Object3D, o: { head?: number; up?: number; attention?: number; turn?: number; far?: number } = {}) {
  const lim = { head: 58, up: 22, attention: .78, turn: .86, far: 12, ...o }, B = Object.fromEntries(['spine_03', 'neck_01', 'head', 'eye_l', 'eye_r', 'lid_l', 'lid_r'].map(n => [n, bone(root, n)]));
  let s = (seed = (seed * 16807) % 2147483647); const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647, between = (a, b) => a + (b - a) * rnd();
  /* The mixer writes a bone only when its value has changed. What we wrote last frame must not be taken for the clip's pose */
  const kept = new Map(); const clip = b => { let k = kept.get(b); if (!k) kept.set(b, k = { clip: b.quaternion.clone(), ours: new Quaternion(9, 9, 9, 9) }); if (!b.quaternion.equals(k.ours)) k.clip.copy(b.quaternion); return k.clip; }, put = (b, q) => { b.quaternion.copy(q); kept.get(b).ours.copy(b.quaternion); };
  let target: any = null, tHead = null, w = 0, yaw = 0, pitch = 0, ey = 0, ep = 0, first = true, away = 0, ay = 0, ap = 0, next = between(2, 6), jy = 0, jp = 0, jump = 0, blink = between(.5, 4), shut = 0, skip = false, late = 0;
  const g = {
    /** somebody's root (their eyes are used), a thing, a point, or null */
    at(t: any) { target = t; tHead = t?.isObject3D ? bone(t, 'head') ?? t : null; return g; },
    get weight() { return w; },
    /** half: every second frame only; in between the last look stands, whatever the clip has written meanwhile */
    update(dt: number, dist = 0, half = false) {
      if (!B.head || !B.spine_03) return; if (half && (skip = !skip) && !first) { late += dt; for (const [b, k] of kept) { clip(b); b.quaternion.copy(k.ours); } return; } dt = Math.min(dt + late, .1); late = 0; const near = Math.max(0, Math.min(1, (lim.far - dist) / 3)); if (!near) { w = 0; first = true; return; }
      const cn = clip(B.neck_01), ch = clip(B.head); let goal = 0, wy = 0, wp = 0;
      B.spine_03.updateWorldMatrix(true, false); B.spine_03.getWorldQuaternion(Qc); B.neck_01.quaternion.copy(cn); B.head.quaternion.copy(ch); B.neck_01.updateWorldMatrix(false, false); B.head.updateWorldMatrix(false, false); B.head.getWorldPosition(P);
      if (target) { if (tHead) { tHead.updateWorldMatrix(true, false); tHead.getWorldPosition(T); if (tHead.isBone) T.y += .07; } else T.copy(target); P.y += .07; D.copy(T).sub(P).applyQuaternion(q0.copy(Qc).invert()); [wy, wp] = angles(D); goal = Math.abs(wy) > 115 * R || D.lengthSq() < .04 ? 0 : 1; }      // behind the back: do not try
      /* nobody to look at: the eyes still wander and blink, and the head goes a little way with them; without that people stared like dolls */ if (!target) goal = away * .5;
      // now and then the look goes elsewhere for a moment, mostly down or to the side
      if ((next -= dt) < 0) { if (away) { away = 0; next = between(2.5, 7) * lim.attention / .78; } else if (rnd() < 1.15 - lim.attention) { away = 1; ay = between(14, 34) * R * (rnd() < .5 ? -1 : 1); ap = between(-13, 4) * R; next = between(.6, 1.7); } else next = between(1.5, 4); }
      if ((jump -= dt) < 0) { jy = between(-2.2, 2.2) * R; jp = between(-1.6, 1.2) * R; jump = between(.35, 1.9); }
      const hy = clamp(wy * .88 + away * ay * .35, lim.head * R), hp = clamp(wp * .7 + away * ap * .35, lim.up * R); if (first) { yaw = hy; pitch = hp; first = false; w = goal; } w = ease(w, goal, dt, .45); yaw = ease(yaw, hy, dt, .24); pitch = ease(pitch, hp, dt, .28);
      const k = w * near; q1.copy(cn).multiply(ch); look(q2, yaw, pitch); turned.copy(q1).slerp(q2, lim.turn * k);                                    // the head as it should stand on the chest
      q2.copy(turned).multiply(q3.copy(q1).invert()); q1.copy(I).slerp(q2, .42).multiply(cn); put(B.neck_01, q1); q2.copy(q1).invert().multiply(turned); put(B.head, q2);          // the neck does two fifths of the turn
      if (!B.eye_l) return; q0.copy(Qc).multiply(turned).invert();
      B.neck_01.updateWorldMatrix(false, false); B.head.updateWorldMatrix(false, false); let up = 0;
      const t = target && goal ? 1 : 0; for (const e of ['eye_l', 'eye_r']) { const b = B[e], c = clip(b); b.updateWorldMatrix(false, false); b.getWorldPosition(P); let a = 0, u = 0; if (t) { D.copy(T).sub(P).applyQuaternion(q0); [a, u] = angles(D); } if (e === 'eye_l') { ey = ease(ey, clamp(away * ay + jy, 30 * R), dt, .025); ep = ease(ep, clamp(away * ap + jp, 16 * R), dt, .025); } a = clamp(a + ey, 27 * R); u = clamp(u + ep, 17 * R); up += u / 2; look(q2, a, u); put(b, q1.copy(c).slerp(q2, near)); }
      if ((blink -= dt) < 0) { shut = 1; blink = rnd() < .14 ? .32 : between(1.8, 5.2); } shut = Math.max(0, shut - dt / .19); const s_ = shut ? Math.sin(Math.PI * Math.min(1, (1 - shut) * 1.25)) : 0, lid = -(Math.max(0, s_) * (36 * R + up * .5) - up * .55);
      for (const e of ['lid_l', 'lid_r']) { const b = B[e], c = clip(b); put(b, q1.copy(c).slerp(q2.setFromAxisAngle(X, lid), near)); }
    },
  };
  return g;
}
/** two people in talk look at one another: const p = pair(a.root, b.root); after both mixers p.update(dt, metres) */
export function pair(a: Object3D, b: Object3D, o = {}) { const p = gaze(a, o).at(b), q = gaze(b, o).at(a); return { a: p, b: q, update(dt, dist = 0) { p.update(dt, dist); q.update(dt, dist); } }; }
