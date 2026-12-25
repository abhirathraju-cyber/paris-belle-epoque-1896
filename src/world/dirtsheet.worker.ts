// @ts-nocheck
/** paints one sheet of street dirt for dirt.worker.ts */
import { painter } from './dirtpaint.ts';
onmessage = e => { const [ground, seed, n, ...rest] = e.data, c = new OffscreenCanvas(n, n), g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = '#000'; g.fillRect(0, 0, n, n); const spots = painter(g, ground, seed, n)(...rest), sheet = c.transferToImageBitmap(); postMessage({ sheet, spots }, [sheet]); };
