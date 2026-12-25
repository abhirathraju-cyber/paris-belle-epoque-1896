/** Side streets closed for the day, so that the ride keeps to the loop: a jammed wagon, a mended roadway, a small market, a house move. x, z = middle of the street at the obstacle; ox, oz = away from the loop; half = half its width, wall to wall (measured by artifacts/city/widths.ts from the house plans). What stands where is invented; that such things stood in the streets is not (docs/SOURCES.md, city). */
export interface Closure { street: string; x: number; z: number; ox: number; oz: number; half: number; kind: 'jam' | 'works' | 'market' | 'move' }
const c = (street: string, x: number, z: number, ox: number, oz: number, half: number, kind: Closure['kind']): Closure => ({ street, x, z, ox, oz, half, kind });
export const CLOSURES: Closure[] = [
  c('Rue Daval', -23.15, -300.43, .99, -.16, 7.44, 'jam'), c('Rue des Tournelles', -130.06, -68.47, .29, -.96, 6.35, 'works'), c('Rue des Tournelles', -132.41, -282.22, -.02, 1, 4.33, 'move'), c('Rue des Tournelles', -131.25, -337.2, .06, -1, 4.65, 'works'),
  c('Rue Beautreillis', -334.85, -72.32, -.59, .81, 3.97, 'move'), c('Rue de Lesdiguières', -154.59, -5.36, -.27, .96, 3.04, 'works'), c('Rue Jacques Cœur', -115.93, 2.28, -.25, .97, 5.98, 'market'), c('Rue de la Bastille', -56.11, -70.04, -.96, -.28, 6.45, 'jam'),
  c('Rue des Francs-Bourgeois', -331.54, -360.39, -.97, -.26, 4.7, 'market'), c('Rue de Béarn', -234.68, -377.9, .23, -.97, 6.91, 'works'), c('Rue du Petit-Musc', -271.63, -40.66, -.67, .75, 2.87, 'jam'), c('Rue Castex', -199.68, -14, -.3, .95, 5.12, 'market'), c('Rue Jean-Beausire', -54, -182.83, -1, .01, 3.56, 'works')];
/** a point of the closure's own measure: a across to the right as seen from the loop, d back towards the loop */
export const spot = (q: Closure, a: number, d: number): [number, number] => [q.x - q.oz * a - q.ox * d, q.z + q.ox * a - q.oz * d];
export const facing = (q: Closure) => Math.atan2(-q.ox, -q.oz);
/** red-paned lanterns on the trestles by night */ export const warnings = () => CLOSURES.filter(q => q.kind === 'works').flatMap(q => [-1, 1].map(s => { const [x, z] = spot(q, s * q.half * .42, .95); return { x, z }; }));
