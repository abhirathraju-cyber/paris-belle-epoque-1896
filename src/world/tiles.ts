/**
 * Baked grey-box geometry. A mesh is a list of corners on a 2 cm grid round an origin, with a paint number and a status number each; normals are worked out on screen.
 * File: gzip of [u32 length of head][head JSON][byte streams]. Every number is the difference from the one before, zigzagged, split into low and high bytes.
 */
export const STEP = .02, CELL = 256, TILE = 64;
export interface MeshHead { id: string; /** origin, metres */ o: [number, number, number]; /** corners, triangle corners */ n: number; t: number; /** bounding box, local */ b: number[] }
export interface MeshData { head: MeshHead; pos: Int16Array; tag: Uint8Array; index: Uint32Array }
export interface Manifest { cells: { id: string; x: number; z: number; near: boolean }[]; ground: { file: string; x: number; z: number; w: number; h: number }; triangles: number; bytes: number; streets: { name: string; x: number; y: number; z: number; turn: number; len: number }[]; landmarks: { name: string; x: number; y: number; z: number }[]; tour: number[][] }
const zz = (d: number) => (d << 1) ^ (d >> 31), un = (v: number) => (v >>> 1) ^ -(v & 1);

export function pack(list: MeshData[]): Uint8Array {
  const N = list.reduce((s, m) => s + m.head.n, 0), T = list.reduce((s, m) => s + m.head.t, 0), s = [N, N, N, N, N, N, N, N, T, T, T].map(k => new Uint8Array(k)); let v = 0, t = 0;
  for (const m of list) { const p = [0, 0, 0]; for (let i = 0; i < m.head.n; i++, v++) { for (let k = 0; k < 3; k++) { const q = zz((m.pos[i * 3 + k] - p[k]) << 16 >> 16); p[k] = m.pos[i * 3 + k]; s[k * 2][v] = q; s[k * 2 + 1][v] = q >> 8; } s[6][v] = m.tag[i * 2]; s[7][v] = m.tag[i * 2 + 1]; } let l = 0; for (let i = 0; i < m.head.t; i++, t++) { const q = zz(m.index[i] - l); l = m.index[i]; s[8][t] = q; s[9][t] = q >> 8; s[10][t] = q >> 16; } }
  const h = new TextEncoder().encode(JSON.stringify(list.map(m => m.head))), out = new Uint8Array(4 + h.length + s.reduce((a, b) => a + b.length, 0)); new DataView(out.buffer).setUint32(0, h.length, true); out.set(h, 4); let o = 4 + h.length; for (const b of s) { out.set(b, o); o += b.length; } return out;
}
function open(u: Uint8Array): { heads: MeshHead[]; one: (head: MeshHead) => MeshData } {
  const hl = new DataView(u.buffer, u.byteOffset).getUint32(0, true), heads: MeshHead[] = JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + hl))), N = heads.reduce((s, m) => s + m.n, 0), T = heads.reduce((s, m) => s + m.t, 0); let o = 4 + hl; const s = [N, N, N, N, N, N, N, N, T, T, T].map(k => { const b = u.subarray(o, o + k); o += k; return b; }); let v = 0, t = 0;
  return { heads, one: head => { const pos = new Int16Array(head.n * 3), tag = new Uint8Array(head.n * 2), index = new Uint32Array(head.t), p = [0, 0, 0]; for (let i = 0; i < head.n; i++, v++) { for (let k = 0; k < 3; k++) pos[i * 3 + k] = p[k] = (p[k] + un(s[k * 2][v] | s[k * 2 + 1][v] << 8)) << 16 >> 16; tag[i * 2] = s[6][v]; tag[i * 2 + 1] = s[7][v]; } let l = 0; for (let i = 0; i < head.t; i++, t++) index[i] = l += un(s[8][t] | s[9][t] << 8 | s[10][t] << 16); return { head, pos, tag, index }; } };
}
export const unpack = (u: Uint8Array): MeshData[] => { const { heads, one } = open(u); return heads.map(one); };
/** the same during the ride: a few milliseconds of it, then `rest` */
export async function unpackSlowly(u: Uint8Array, rest: () => Promise<unknown>): Promise<MeshData[]> { const { heads, one } = open(u), l: MeshData[] = []; let t = performance.now(); for (const h of heads) { l.push(one(h)); if (performance.now() - t > 3) { await rest(); t = performance.now(); } } return l; }
/** fetch and open a pack, whether or not the server has already unzipped it */
export async function fetchPack(url: string): Promise<{ list: MeshData[]; bytes: number }> {
  const r = await fetch(url); if (!r.ok) throw new Error(`${r.status} ${url}`); let u = new Uint8Array(await r.arrayBuffer()); const bytes = u.length;
  if (u[0] === 31 && u[1] === 139) u = new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); return { list: unpack(u), bytes };
}
/** paint numbers */
export const PAINT = ['wall1', 'wall2', 'wall3', 'wallYard', 'tile', 'zinc', 'slate', 'glass', 'flat', 'chimney', 'ground', 'quay', 'quayWall', 'water', 'bridge', 'iron', 'stone', 'far1', 'far2', 'far3'] as const;
export type Paint = typeof PAINT[number];
