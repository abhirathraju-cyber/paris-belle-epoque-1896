// @ts-nocheck
/** All soot maps on one texture (browser side). The first corner is clean, for everything that has no map. */
import { Atlas } from './atlas.ts'; import { raster } from './pack.ts';
export const W = 4096, H = 4096; export const soots = new Atlas(W, H, 2); export const sootTexture = soots.tex;
/** x, y in metres and map number for each vertex -> uv on the sheet (the facade bench; the town uses pack.ts) */
export function sootUV(soil, maps) { const none = { backend: { get: () => null } }, at = maps.map((m) => (m.at === undefined ? (m.at = soots.put(none, raster(m.data, m.w, m.h, 2))) : m.at)), n = soil.length / 3, o = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const k = soil[i * 3 + 2], m = maps[k]; if (k < 0 || !m || !at[k]) { o[i * 2] = 8 / W; o[i * 2 + 1] = 8 / H; continue; } o[i * 2] = (at[k].x + 0.5 + Math.min(m.w - 1, Math.max(0, soil[i * 3] / m.px))) / W; o[i * 2 + 1] = (at[k].y + 0.5 + Math.min(m.h - 1, Math.max(0, (soil[i * 3 + 1] - m.y0) / m.px))) / H; } return o; }
