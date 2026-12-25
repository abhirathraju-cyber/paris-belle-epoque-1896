/** Sun and moon over Paris on 26 May 1896, in Paris Mean Time (GMT + 9 min 21 s). Low-precision almanac formulas (Meeus), good to about 0.02 deg (sun) and 0.5 deg (moon). */
const R = Math.PI / 180, LAT = 48.856 * R, LON = 2.36, PMT = 9.35 / 60;
const J2000 = 2451545;
/** Julian date of 26 May 1896, 0 h GMT */ export const JD0 = 2413705.5;
export interface Body { /** towards the body; +X east, +Y up, -Z north */ dir: [number, number, number]; alt: number; az: number }
const norm = (a: number) => ((a % 360) + 360) % 360;
function place(ra: number, dec: number, d: number): Body {
  const gmst = norm(280.46061837 + 360.98564736629 * d), H = (gmst + LON - ra) * R, D = dec * R;
  const alt = Math.asin(Math.sin(LAT) * Math.sin(D) + Math.cos(LAT) * Math.cos(D) * Math.cos(H));
  const az = Math.atan2(-Math.sin(H) * Math.cos(D), Math.sin(D) * Math.cos(LAT) - Math.cos(D) * Math.sin(LAT) * Math.cos(H));
  return { alt: alt / R, az: norm(az / R), dir: [Math.sin(az) * Math.cos(alt), Math.sin(alt), -Math.cos(az) * Math.cos(alt)] };
}
const days = (t: number) => JD0 - J2000 + (t - PMT) / 24;
export function sun(t: number): Body {
  const d = days(t), g = norm(357.529 + .98560028 * d) * R, q = norm(280.459 + .98564736 * d);
  const L = (q + 1.915 * Math.sin(g) + .02 * Math.sin(2 * g)) * R, e = (23.439 - 3.6e-7 * d) * R;
  return place(norm(Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)) / R), Math.asin(Math.sin(e) * Math.sin(L)) / R, d);
}
export function moon(t: number): Body & { phase: number } {
  const d = days(t), e = 23.44 * R, s = (a: number) => Math.sin(norm(a) * R);
  const Lp = 218.316 + 13.176396 * d, M = 134.963 + 13.064993 * d, F = 93.272 + 13.22935 * d, D = 297.85 + 12.190749 * d, Ms = 357.529 + .98560028 * d;
  const lon = (Lp + 6.289 * s(M) + 1.274 * s(2 * D - M) + .658 * s(2 * D) - .186 * s(Ms)) * R, lat = (5.128 * s(F) + .28 * s(M + F)) * R;
  const ra = Math.atan2(Math.sin(lon) * Math.cos(e) - Math.tan(lat) * Math.sin(e), Math.cos(lon)), dec = Math.asin(Math.sin(lat) * Math.cos(e) + Math.cos(lat) * Math.sin(e) * Math.sin(lon));
  const b = place(norm(ra / R), dec / R, d), k = sun(t).dir;
  return { ...b, phase: (1 - (b.dir[0] * k[0] + b.dir[1] * k[1] + b.dir[2] * k[2])) / 2 };
}
/** hour at which the sun crosses an altitude (degrees) between two hours */
export function crossing(alt: number, a: number, b: number) { const up = sun(b).alt > sun(a).alt; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; (sun(m).alt > alt) === up ? b = m : a = m; } return (a + b) / 2; }
