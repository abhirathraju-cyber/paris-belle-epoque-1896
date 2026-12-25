// @ts-nocheck
/** Shop blinds that are rolled up when the shop shuts and let down again in the morning. Every corner of the cloth knows the way to its place in the roll and the hour (attribute roll, from kit/shop.ts); the light worked out for the day does not change. */
import { Fn, attribute, fract, positionLocal, positionPrevious, renderGroup, smoothstep, uniform } from 'three/tsl'; import { awning } from '../render/materials.ts';
const hour = uniform(13).setGroup(renderGroup); let m = null;
/** t in hours; after midnight it is still the evening before */
export const blindsHour = t => { hour.value = t < 5 ? t + 24 : t; };
export function blinds() { if (m) return m; m = awning(); m.name = 'awning'; const own = m.positionNode, r = attribute('roll', 'vec4');
  /* down between about seven and eight, each at its own minute; up within two or three minutes; 99 = never */ const morning = fract(r.w.mul(7.31)).mul(.9).add(6.9), up = smoothstep(r.w, r.w.add(.045), hour).max(smoothstep(morning.add(.05), morning, hour).mul(r.w.lessThan(90).toFloat()));
  m.positionNode = Fn(() => { const p = own.toVar(), way = r.xyz.mul(up).toVar(); positionPrevious.addAssign(way); return p.add(way); })(); return m; }
