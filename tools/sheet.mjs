// node tools/sheet.mjs out.jpg cols tileWidth a.jpg b.jpg ...   contact sheet with file names
import sharp from 'sharp'; import { basename } from 'node:path';
const [out, cols, w, ...f] = process.argv.slice(2); const W = +w, C = +cols;
const im = await Promise.all(f.map(async p => { const b = await sharp(p).resize({ width: W }).toBuffer({ resolveWithObject: true }); return { b: b.data, h: b.info.height, n: basename(p).replace(/\.\w+$/, '') }; }));
const H = Math.max(...im.map(i => i.h)) + 22, R = Math.ceil(im.length / C);
await sharp({ create: { width: W * C, height: H * R, channels: 3, background: '#111' } }).composite(im.flatMap((i, k) => { const x = (k % C) * W, y = (k / C | 0) * H; return [{ input: i.b, left: x, top: y + 22 }, { input: Buffer.from(`<svg width="${W}" height="22"><text x="6" y="16" font-size="14" font-family="Helvetica" fill="#eee">${i.n}</text></svg>`), left: x, top: y }]; })).jpeg({ quality: 86 }).toFile(out);
