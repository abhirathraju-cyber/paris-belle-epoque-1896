// @ts-nocheck
/**
 * The fourth light grid of the bigger map travels: at most four grids may exist (each costs every material a picture), so the areas share one.
 * An area is a box of 510 x 34 x 606 m with 42 x 4 x 48 points and a folder of baked files of its own. When the rider nears another area its files are fetched first; then box and light change together, in one frame.
 * Only behind M3 for now. Bake one area: tools/light.mjs with &area=<name> (docs/M3.md).
 */
import { daylight } from './daylight.ts'; import { STREETS } from '../world/areas.ts';
/** With the side streets (world/areas.ts) nearly every area has other houses, and so light of its own, in light/streets/. Here stand the areas already baked with them; the others use the light without them. */
export const BAKED: string[] = ['a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'a9', 'a10', 'a11', 'a12', 'a13', 'a14', 'a15', 'a16', 'a17'];
/** areas that only the side streets bring */ const MORE = [{ name: 'a14', c: [-1400, 14, -1060] }, { name: 'a15', c: [-740, 14, -1460] }, { name: 'a16', c: [-300, 14, -430] }, { name: 'a17', c: [-290, 14, 20] }];
const baking = typeof location !== 'undefined' && /[?&]bakelight\b/.test(location.search);
export const AREAS = [
  { name: 'a1', c: [-648, 14, -380] },
  { name: 'a2', c: [-1158, 14, -330] },
  /* the quays east of the Pont Louis-Philippe, the Rue Saint-Paul, most of the Arsenal; the western quays lie in a2 */ { name: 'a3', c: [-650, 14, 10] },
  /* the Boulevard Henri IV, the Boulevard Bourdon and the Arsenal basin */ { name: 'a4', c: [-270, 14, 355] },
  /* the 3rd: Rue de Bretagne and the Temple; Archives and the lower Rue du Temple; Place de la République; Rue de Turenne and the boulevards */ { name: 'a5', c: [-530, 14, -960] }, { name: 'a6', c: [-1000, 14, -930] }, { name: 'a7', c: [-430, 14, -1390] }, { name: 'a8', c: [-170, 14, -785] },
  /* the Boulevard Richard-Lenoir, lower and upper half; the open canal */ { name: 'a9', c: [60, 14, -400] }, { name: 'a10', c: [60, 14, -1000] }, { name: 'a11', c: [-60, 14, -1560] },
  /* Arts et Métiers, Turbigo, Réaumur */ { name: 'a12', c: [-985, 14, -1510] },
  /* Châtelet, Tour Saint-Jacques */ { name: 'a13', c: [-1560, 14, -520] },
  ...(STREETS ? MORE.filter(a => baking || BAKED.includes(a.name)) : []),
];
export const BOX = [510, 34, 606], POINTS = [42, 4, 48];
/** how far outside a box, in metres (below 0: inside) */ export const outside = (a, x, z) => Math.max(Math.abs(x - a.c[0]) - BOX[0] / 2, Math.abs(z - a.c[2]) - BOX[2] / 2);
/** the area whose box has him deepest inside; the present one is kept until another is better by 40 m, so that a rider on the border does not make it flicker */
export const areaFor = (x, z, now = null) => { let best = null, d = Infinity; for (const a of AREAS) { const o = outside(a, x, z) - (a === now ? 40 : 0); if (o < d) { d = o; best = a; } } return best; };
export function lightSlot(renderer, grid, base) {
  const days = new Map(); let now = null, busy = false, next = 0;
  const place = a => { grid.position.set(...a.c); grid.updateMatrixWorld(true); grid.updateBoundingBox(); };
  const day = a => { let d = days.get(a.name); if (!d) days.set(a.name, d = daylight(renderer, [grid], `${base}${STREETS && BAKED.includes(a.name) ? 'streets/' : ''}${a.name}/`)); return d; };
  return { get area() { return now?.name; }, place,
    /** light for this hour in the present area. false: none baked for it */
    async set(t, wet) { if (!now) return false; return day(now).set(t, wet); },
    /** call as often as you like; looks twice a second */
    async follow(x, z, t, wet, ms = performance.now()) {
      if (busy || ms < next) return; next = ms + 500; const a = areaFor(x, z, now); if (!a || a === now) return; busy = true;
      try { const d = day(a), was = now; await d.ready(t, wet); /* the other area's light in the texture is not this one's: forget what it thinks it holds */ d.forget(); now = a; const done = d.set(t, wet); place(a); if (!await done) { grid.intensity = 0; grid.visible = false; } else { grid.intensity = 1; grid.visible = true; } if (was) for (const [k, v] of days) if (k !== a.name) v.rest(); } finally { busy = false; }
    } };
}
