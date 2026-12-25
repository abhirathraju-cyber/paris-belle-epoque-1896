// @ts-nocheck
/** The small moment when a Find is made, out of what the street already has: people who are there turn and point, a pigeon flock, a scene, a noise. Nobody appears from nowhere. */
import { turnTo } from '../../life/fig.ts';
export function stager(g) {
  const L = () => g.parts.life?.L, wait = [];
  /** people near enough, with nothing better to do, those in the picture first */
  const free = (x, z, r, n) => (L()?.figs ?? []).filter(f => f.out && !f.role && !f.keep && !f.flat && !f.lift && !f.sill && !f.queue && !f.follow && !f.mate?.out && f.a.group.visible).map(f => [Math.hypot(f.x - x, f.z - z) - (L().sees(f.x, f.z, 0) ? 8 : 0), f]).filter(q => q[0] < r).sort((a, b) => a[0] - b[0]).slice(0, n).map(q => q[1]);
  /** stop, turn, a gesture, and on with the day */
  const turn = (f, to, clip, secs, first) => { const l = L(); f.role = 'find'; f.way = null; f.job = (function* () { yield* f.wait(first); f.regard?.(null); f.face = turnTo(f.x, f.z, to[0], to[1]); yield* f.hold_(f.still, .45, null); yield* f.hold_(clip, secs, 0); f.face = null; f.role = null; l.day.live(f); })(); };
  return { /** this one turns and points there */ point: (f, to) => { if (f.role === 'law') { const l = L(), beat = f.job; f.way = null; f.job = (function* () { f.face = turnTo(f.x, f.z, to[0], to[1]); yield* f.hold_('point', 3.4, 0); f.face = null; f.job = beat; })(); } else turn(f, to, 'point', 3.4, .1); },
    update(dt) { for (let i = wait.length - 1; i >= 0; i--) if ((wait[i].t -= dt) < 0) { const [w] = wait.splice(i, 1); try { w.f(); } catch (e) { console.error('find', e); } } },
    play(s) { const l = L(), P = g.player, x = P.x, z = P.z, later = (t, f) => wait.push({ t, f }), to = s.at ? [s.at[0], s.at[2]] : [x, z];
      (s.noise ?? []).forEach((name, i) => later(.2 + i * 1.6, () => g.emit('noise', { name, x: to[0], z: to[1], gain: .9 }))); if (!l) return;
      if (s.crumbs && l.beasts) { const B = l.beasts, at = [x - Math.sin(P.turn) * 2.6 + Math.cos(P.turn), z - Math.cos(P.turn) * 2.6 - Math.sin(P.turn)], far = f => Math.hypot(f.x - at[0], f.z - at[1]), here = () => B.flocks.some(f => f.on && !f.scared && far(f) < 7); B.crumbs(...at); /* all three are out and in sight: the farthest one hears of it */ if (!here()) { const f = [...B.flocks].sort((a, b) => far(b) - far(a))[0]; if (f) { f.on = false; B.crumbs(...at); } } } if (s.scene) l.scenes?.play(s.scene, x, z); if (s.lamplighter && !(l.trades?.active ?? []).some(a => a.k === 'lamp' && a.figs[0]?.d < 60)) { const n = l.net?.any(n => n.d > 14 && n.d < 45 && !l.sees(n.x, n.z, .1)); if (n) { const p = l.net.spot(n, 0); l.trades?.make?.('lamp', p[0], p[1], 0); } }
      const near = free(x, z, 17, s.gather ? 4 : 1), speaker = near[0];
      if (s.gather) near.forEach((f, i) => turn(f, to, s.gather === 'idle_a' ? f.still : s.gather, 3.2 + i * .5, .3 + i * .45)); else if (speaker && s.say) turn(speaker, [x, z], 'talk', 3, .3);
      if (speaker && s.say) later(1.1, () => { if (speaker.out) g.say({ ...s.say, at: { x: speaker.x, y: speaker.y + 1.6 * speaker.size, z: speaker.z }, voice: speaker.woman ? 'woman' : speaker.child ? 'child' : 'man', secs: 3.4, first: true }); });
      if (s.run) for (const [i, f] of free(x, z, 40, 9).filter(f => f !== speaker).entries()) { f.role = 'find'; f.job = (function* () { yield* f.wait(i * .35); yield* f.go(s.run[0] + (i % 3) * .8, s.run[1], { hurry: 2, r: 2 }); f.role = null; l.day.live(f); })(); } } };
}
