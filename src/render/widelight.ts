// @ts-nocheck  TSL nodes: the shipped types reject much valid shader code
/**
 * Light that comes from something wide, such as a lit café window. A point grows without limit as one comes near (1/d²), and burned faces out to white
 * within a metre; a disc of radius R gives 1/(d² + R²) straight before it, the same far off and an even light close by.
 * The clustered lights have no room for a radius, so it travels in the place of the decay, as -R²: a real decay is never below 0.
 */
import ClusteredLightsNode from 'three/addons/tsl/lighting/ClusteredLightsNode.js'; import { dot, positionView, select, float } from 'three/tsl';
export const widen = (light, R) => { light.decay = -R * R; return light; };
const P = ClusteredLightsNode.prototype, get = P._getLightData;
P._getLightData = function (i) { const o = get.call(this, i), wide = o.decay.lessThan(0), v = o.viewPosition.sub(positionView), d2 = dot(v, v).max(.01); return { ...o, color: o.color.mul(select(wide, d2.div(d2.sub(o.decay)), float(1))), decay: select(wide, float(2), o.decay) }; };
