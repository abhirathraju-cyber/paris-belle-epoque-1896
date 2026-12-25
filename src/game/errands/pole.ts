// @ts-nocheck
/** The lamplighter's pole in somebody's hand, held as the lamplighters of the street hold it (src/life/trades.ts). */
import { Euler, Matrix4 } from 'three/webgpu';
const M = (x, y, z, rx) => new Matrix4().makeRotationFromEuler(new Euler(rx, 0, 0, 'YXZ')).setPosition(x, y, z);
export function pole(L, f) { const hold = (clip, m, more, t = 0) => L.things.hold(f, 'lamp_pole', { bone: 'hand_r', m: L.things.fit(f, 'hand_r', clip, m, t), ...more }); hold('walk_pole', M(.22, .62, -.75, 1.05), { off: () => f.clip === 'pole_up' }); hold('pole_up', M(.07, .85, -.33, -.16), { off: () => f.clip !== 'pole_up' }, .9); f.load = 'walk_pole'; }
