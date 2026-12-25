// @ts-nocheck
/** The July Column with its railing: the model holds one panel and one gate, set out here round the circle; detail levels by distance. The closest level arrives after the scene is shown. */
import { Group, LOD } from 'three/webgpu'; import { at, find, glbFirst, glbNear, scatter } from './assets.ts'; import { metres } from './files.ts';
export const PANELS = 20; /** true bearing, tools/assets/street/column.py */ const TURN = 71.5 * Math.PI / 180;
export async function column() {
  const g = await glbFirst('column'), G = new Group(), body = new LOD(); G.name = 'column';
  const level = (g, l) => { const n = new Group(), /* the lion looks west, down the Rue Saint-Antoine (docs/BASTILLE.md); the railing has its own places, its gate in the west */ turned = new Group(); turned.rotation.y = TURN; n.add(turned); turned.add(find(g, 'column' + l), find(g, 'column_genie' + l)); if (l !== '_L2') { const ring = []; for (let i = 1; i < PANELS; i++) ring.push(at(0, .15, 0, Math.PI / 2 + i / PANELS * Math.PI * 2)); n.add(scatter(find(g, 'column_railing' + l), ring), scatter(find(g, 'column_railing_gate' + l), [at(0, .15, 0, Math.PI / 2)])); } if (l === '') turned.add(find(g, 'column_names')); return n; };
  body.addLevel(level(g, '_L1'), 0); body.addLevel(level(g, '_L2'), 260);
  glbNear('column', metres(0, 0)).then(q => { if (!q) return; const n = level(q, ''); n.visible = false; body.levels[0].distance = 130; body.addLevel(n, 0); });
  body.children.forEach((c, i) => (c.visible = i === 0)); G.add(body); return G;
}
