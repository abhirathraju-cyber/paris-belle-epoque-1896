/**
 * Round the Conservatoire des Arts et Métiers (M4, fifth stretch): where its parts, the two churches, the theatre and the square stand, in world metres. Pure numbers; drawn by src/kit/arts.ts.
 * Outlines from today's map (raw/m4/world/b4-arts.json), which these buildings have kept; what the pictures give is named in src/kit/arts.ts and docs/M3.md.
 */
import type { XZ } from '../loop.ts';
/** the square: its middle, and the way down its length towards the Conservatoire */ export const SQ = { c: [-1111, -1567] as XZ, u: [.94, .341] as XZ, half: 34.6, wide: 23.2 };
/** a place in the square: s along it towards the Conservatoire, d across it, south positive */ export const sq = (s: number, d: number): XZ => [SQ.c[0] + SQ.u[0] * s - SQ.u[1] * d, SQ.c[1] + SQ.u[1] * s + SQ.u[0] * d];
/** the two basins, long ways along the square */ export const BASINS: XZ[] = [sq(-4, -11), sq(-4, 11)]; /** the column to the army of the Crimea, on the middle walk */ export const COLUMN: XZ = sq(14, 0);
/** trees in rows of the square, clear of the basins and the middle walk (Didier's view of 1878; number and places inferred) */
export const TREES: XZ[] = [-30, -23.5, -17, -10.5, -4, 2.5, 9, 15.5, 22, 28.5].flatMap(s => [-19, -4.6, 4.6, 19].filter(d => Math.abs(d) > 5 || s < 8 || s > 20).map(d => sq(s, d)));
/** gas lamps along the middle walk and at the corners of the square, and on round refuges in the great crossing (inferred) */ export const LAMPS: XZ[] = [...[-31, -15, 3, 27].flatMap(s => [-3.7, 3.7].map(d => sq(s, d))), ...[-31, 31].flatMap(s => [-20.8, 20.8].map(d => sq(s, d)))]; export const REFUGES: XZ[] = [[-957.5, -1364.5], [-928, -1374.5], [-938.5, -1357], [-947, -1382]];
/** what is drawn by hand and so leaves the plain houses: Conservatoire along the Rue Saint-Martin, its old refectory, the two churches and the low wing beside one of them */
export const MINE = ['750037932', '750003958', '750071645', '750041748', '750032102', '750010770', '750109522'];
/** walls that stop people: along the two streets */
export const WALLS: XZ[][] = [
  [[-1022, -1618], [-1031, -1612], [-1043.4, -1579.1], [-1050.2, -1553.5], [-1053.4, -1547.6]], [[-1057.2, -1538.2], [-1058.5, -1533.7], [-1068.7, -1510.2], [-1071.9, -1511.7], [-1089.2, -1471.7], [-1087, -1470.6], [-1088.4, -1466], [-1095.6, -1450.2]], [[-1096, -1449.9], [-1098.1, -1451.1], [-1100.6, -1445.1], [-1076.6, -1435.5], [-1078.2, -1431.5], [-1071, -1428.7], [-1063.5, -1436], [-1035.7, -1426.1], [-1038.6, -1421.1], [-1032, -1417.2], [-1021.2, -1416.7], [-1010.5, -1418], [-1003.3, -1417.4], [-998, -1420.3], [-997.3, -1425], [-1001, -1430], [-1005, -1437], [-1012, -1444.6], [-1010, -1449], [-968, -1434], [-964.6, -1442.6], [-921, -1545]],
  [[-1049.3, -1383.3], [-1114.9, -1409.3], [-1123.2, -1378.3], [-1119.7, -1377.1], [-1122.2, -1369.8], [-1113, -1366.6], [-1101.8, -1365.9], [-1062.3, -1350.3], [-1055, -1349.3], [-1047, -1352.5], [-1035, -1358.8], [-1034, -1366]]];
type Bay = { kind: 'porte' | 'window'; bars?: boolean; round?: boolean; rustic?: boolean }; const school = (L: number) => { const n = Math.max(2, Math.round(L / 3.3)); return { units: Array.from({ length: n }, (_, i): Bay => n > 12 && i === n >> 1 ? { kind: 'porte', round: true, rustic: true } : { kind: 'window', bars: true }) }; };
/** the École centrale of 1884 between the Rues Montgolfier, Conté and Vaucanson: one great plain school; the house of the theatre and that of the winged figure have no shutters */
/** behind the theatre's front: no shops, no awning */ const behind = (L: number) => ({ units: L > 14 ? [{ kind: 'blank' as const }] : [{ kind: 'window' as const }, { kind: 'porte' as const }] });
export const EVERY = { 750070058: school, 750075870: behind }; export const LOOK: Record<string, object> = { 750070058: { type: 'haussmann', tint: [.76, .73, .66], soot: .6, life: 0, floors: 3, shutters: null, groundH: 5 } };
