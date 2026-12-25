/** The western end of the Rue de Venise: 1.92 m between two house corners on the map, one of the narrowest lanes of Paris. The way goes exactly between them, and No. 750019275 stands 20 cm further back (less than the map can tell), so that two metres are free. */
export function venise(out: any) {
  const near = (p: number[], x: number, z: number, r = .02) => Math.hypot(p[0] - x, p[1] - z) < r, way = out.ways.find((w: any) => near(w.way[0], -1350.54, -908.97, 1.5) && w.way.length > 20)?.way, house = out.buildings.find((b: any) => b.id === '750019275');
  if (!way || !house) throw new Error('Rue de Venise: way or house not found');
  const i = way.findIndex((p: number[]) => p[0] > -1324), j = way.findIndex((p: number[]) => p[0] > -1320.5); way.splice(i, j - i, [-1323.6, -896.5], [-1321.89, -895.5]); for (const p of way) if (p[0] > -1320.5 && p[0] < -1301) { p[0] = +(p[0] - .04).toFixed(2); p[1] = +(p[1] + .09).toFixed(2); }
  const back = (p: number[]) => { for (const [x, z] of [[-1302.09, -885.85], [-1313.97, -890.64], [-1313.8, -891.01], [-1322.42, -894.83]]) if (near(p, x, z)) { p[0] = +(x - .08).toFixed(2); p[1] = +(z + .19).toFixed(2); return; } };
  house.rings[0].forEach(back); for (const f of house.fronts) { back(f.a); back(f.b); }
}
