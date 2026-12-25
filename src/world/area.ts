/** The far city is drawn in squares; shared by distance.ts and tools/stage.mjs, so that a square is never cut in two. */
export const AREA = { /** side of a square, metres */ size: 320, /** squares whose middle is nearer than this come before the scene is shown */ first: 700 };
/** what the detailed streets replace (their houses and ground are left out by tools/bake/bake.ts) */
export const HIDE = /^column/;
export const cellOf = (o: number[]) => [Math.floor(o[0] / AREA.size), Math.floor(o[2] / AREA.size)] as const;
/** metres from the corner of Rue Saint-Antoine to the middle of the square that holds this origin */
export const areaOf = (o: number[]) => { const [x, z] = cellOf(o); return Math.hypot((x + .5) * AREA.size + 60, (z + .5) * AREA.size + 8); };
