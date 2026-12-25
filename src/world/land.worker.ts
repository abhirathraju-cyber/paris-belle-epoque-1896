// @ts-nocheck
/** Pavements, rails and the river bank off the main thread: made by the same functions, handed over as plain lists (land.ts). */
import { pavement, rails, short, sink } from './paving.ts';
const packed = g => ({ material: g.material, position: new Float32Array(g.position), normal: short(g.normal), uv: new Float32Array(g.uv), color: new Float32Array(g.color), index: new Uint32Array(g.index) });
const lists = (o, l = []) => { for (const v of Object.values(o ?? {})) if (ArrayBuffer.isView(v)) l.push(v.buffer); else if (v && typeof v === 'object') lists(v, l); return l; };
onmessage = async e => { const { pave, lines, bank, river } = e.data; let r; try {
  /* the port lies lower than the streets (areas/city.ts says so on the page) */ sink.at = import.meta.env.VITE_M3 && bank ? (await import('./areas/bank.ts')).below : null;
  if (pave) r = { pave: pave.map(([ring, o]) => pavement(ring, o).map(packed)), rails: lines.map(l => rails(l).map(packed)) };
  else if (import.meta.env.VITE_M3 && river) { const m = await import('../kit/river.ts'), pieces = m.river(); r = { pieces, stops: m.STOPS }; }
  postMessage(r, [...new Set(lists(r))]); } catch (x) { postMessage({ error: String(x) }); } };
