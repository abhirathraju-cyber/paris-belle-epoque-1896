/** World frame: metres, +X east, +Y up, -Z north. Origin: centre of the July Column, y = 0 at the street beside it. Pure maths, safe anywhere. */
export type XZ = [x: number, z: number];

// Lambert-93 (EPSG:2154): conic conformal on GRS80, parallels 44 and 49 N, centre 3 E 46.5 N.
const RAD = Math.PI / 180, E1 = 0.0818191910428158, L0 = 3 * RAD;
const iso = (la: number) => Math.log(Math.tan(Math.PI / 4 + la / 2) * ((1 - E1 * Math.sin(la)) / (1 + E1 * Math.sin(la))) ** (E1 / 2));
const gn = (la: number) => 6378137 / Math.sqrt(1 - (E1 * Math.sin(la)) ** 2);
const P1 = 44 * RAD, P2 = 49 * RAD, P0 = 46.5 * RAD;
const N = Math.log(gn(P2) * Math.cos(P2) / (gn(P1) * Math.cos(P1))) / (iso(P1) - iso(P2));
const C = gn(P1) * Math.cos(P1) / N * Math.exp(N * iso(P1)), YS = 6600000 + C * Math.exp(-N * iso(P0));

/** degrees to Lambert-93 east, north */
export function wgsToL93(lon: number, lat: number): [e: number, n: number] {
  const r = C * Math.exp(-N * iso(lat * RAD)), g = N * (lon * RAD - L0); return [700000 + r * Math.sin(g), YS - r * Math.cos(g)];
}
export function l93ToWgs(e: number, n: number): [lon: number, lat: number] {
  const dx = e - 700000, dy = YS - n, L = -Math.log(Math.hypot(dx, dy) / C) / N, lon = L0 + Math.atan(dx / dy) / N;
  let la = 2 * Math.atan(Math.exp(L)) - Math.PI / 2; for (let i = 0; i < 8; i++) { const s = E1 * Math.sin(la); la = 2 * Math.atan(((1 + s) / (1 - s)) ** (E1 / 2) * Math.exp(L)) - Math.PI / 2; }
  return [lon / RAD, la / RAD];
}

/** July Column centre: the mean of its concentric shaft and plinth outlines in OpenStreetMap (ways 227757687..91), good to about 0.3 m */
export const ORIGIN_E = 653708.82, ORIGIN_N = 6861643.46;
/** altitude of y = 0 (IGN69 metres): ground of the square, from APUR's al_med_mnt round it */
export const ORIGIN_ALT = 36.5;
/** turn from local -Z (grid north) to true north, radians, + = clockwise seen from above. True north lies 0.46 degrees east of -Z here. */
export const TRUE_NORTH = -N * (l93ToWgs(ORIGIN_E, ORIGIN_N)[0] * RAD - L0);

export const l93ToLocal = (e: number, n: number): XZ => [e - ORIGIN_E, ORIGIN_N - n];
export const localToL93 = (x: number, z: number): [e: number, n: number] => [x + ORIGIN_E, ORIGIN_N - z];
export const wgsToLocal = (lon: number, lat: number): XZ => { const [e, n] = wgsToL93(lon, lat); return l93ToLocal(e, n); };
export const localToWgs = (x: number, z: number): [lon: number, lat: number] => l93ToWgs(x + ORIGIN_E, ORIGIN_N - z);
export const altToY = (alt: number) => alt - ORIGIN_ALT;
