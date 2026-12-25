import { uniform } from 'three/tsl';
/** how far the eye is open; set by stage.ts, read by the film curve and by the limit on points of light (steady.ts) */
export const exposure = uniform(1);
