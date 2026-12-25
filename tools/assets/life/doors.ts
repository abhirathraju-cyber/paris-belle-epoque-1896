// @ts-nocheck
/** Every house door and shop front of the public map, worked out from the houses as the kit builds them: src/life/fronts.json, [kind 0 door / 1 awning, x, z, way out x, way out z, width, open yard]. Run again when the houses change:
 *   npx esbuild tools/assets/life/doors.ts --bundle --platform=node --format=esm --define:import.meta.env='{"DEV":true}' --outfile=artifacts/life/doors.mjs && node --import ./tools/assets/life/browserish.mjs artifacts/life/doors.mjs src/life/fronts.json */
import { building } from '../../../src/kit/index.ts'; import * as C from '../../../src/world/corner.ts'; import { writeFileSync } from 'node:fs';
const A = []; let n = 0; for (const p of C.cornerBuildings()) { n++; for (const a of building(p.spec, p.seed, 0).anchors) if (a.kind === 'door' || a.kind === 'awning') A.push([+(a.kind === 'awning'), +a.p[0].toFixed(2), +a.p[2].toFixed(2), +a.n[0].toFixed(3), +a.n[1].toFixed(3), +(a.w ?? 0).toFixed(2), a.yard ? 1 : 0]); }
writeFileSync(process.argv[2], '[' + A.map(a => JSON.stringify(a)).join(',\n') + ']\n'); console.log(n, 'houses', A.filter(a => !a[0]).length, 'doors', A.filter(a => a[0]).length, 'awnings');
