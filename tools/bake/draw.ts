/** Plan pictures: old maps underneath, our shapes on top. */
import sharp, { type OverlayOptions } from 'sharp'; import { existsSync } from 'node:fs'; import type { P, Ring } from './geo.ts'; import { localToL93, l93ToLocal } from '../../src/world/origin.ts';
const SET: Record<string, [number, number]> = { em1901: [1500, 0], ign1906: [1500, 0], verniquet: [1500, 0], vasserot: [750, 0], ortho50: [750, 0] };
export class Plan {
  private s: string[] = []; private under: string | null = null;
  constructor(public box: number[], public ppm: number) { }
  get W() { return Math.round((this.box[2] - this.box[0]) * this.ppm); } get H() { return Math.round((this.box[3] - this.box[1]) * this.ppm); }
  x(p: P) { return ((p[0] - this.box[0]) * this.ppm).toFixed(1) + ' ' + ((p[1] - this.box[1]) * this.ppm).toFixed(1); }
  map(name: string) { this.under = name; return this; }
  poly(rs: Ring[], style: string) { this.s.push(`<path fill-rule="evenodd" d="${rs.map(r => 'M' + r.map(p => this.x(p)).join('L') + 'Z').join('')}" ${style}/>`); }
  line(l: P[], style: string) { this.s.push(`<path fill="none" d="M${l.map(p => this.x(p)).join('L')}" ${style}/>`); }
  dot(p: P, r: number, style: string) { const [x, y] = this.x(p).split(' '); this.s.push(`<circle cx="${x}" cy="${y}" r="${r}" ${style}/>`); }
  text(p: P, t: string, size = 12, style = 'fill="#000"', turn = 0) { const [x, y] = this.x(p).split(' '); this.s.push(`<text x="${x}" y="${y}" font-size="${size}" font-family="Helvetica" text-anchor="middle" ${turn ? `transform="rotate(${turn} ${x} ${y})"` : ''} ${style}>${t.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</text>`); }
  grid(step: number) { for (let x = Math.ceil(this.box[0] / step) * step; x <= this.box[2]; x += step) { this.line([[x, this.box[1]], [x, this.box[3]]], 'stroke="#06c" stroke-width=".6" opacity=".6"'); this.text([x, this.box[1] + 14 / this.ppm], String(x), 13, 'fill="#04a" font-weight="bold"'); } for (let z = Math.ceil(this.box[1] / step) * step; z <= this.box[3]; z += step) { this.line([[this.box[0], z], [this.box[2], z]], 'stroke="#06c" stroke-width=".6" opacity=".6"'); this.text([this.box[0] + 20 / this.ppm, z - 2 / this.ppm], String(z), 13, 'fill="#04a" font-weight="bold"'); } }
  async save(file: string) {
    let base = sharp({ create: { width: this.W, height: this.H, channels: 3, background: '#fff' } }); const lay: OverlayOptions[] = [];
    if (this.under) { const T = SET[this.under][0], [e0, n0] = localToL93(this.box[0], this.box[1]), [e1, n1] = localToL93(this.box[2], this.box[3]);
      for (let e = 651600; e < 654600; e += T) for (let n = 6863900; n > 6860900; n -= T) { const f = `data/raw/maps/${this.under}_${e}_${n}.jpg`; if (!existsSync(f) || e + T <= e0 || e >= e1 || n - T >= n0 || n <= n1) continue; const m = await sharp(f).metadata(), k = m.width! / T, x0 = Math.max(e, e0), x1 = Math.min(e + T, e1), y0 = Math.min(n, n0), y1 = Math.max(n - T, n1), L = Math.floor((x0 - e) * k), U = Math.floor((n - y0) * k), w = Math.min(m.width! - L, Math.ceil((x1 - x0) * k)), h = Math.min(m.height! - U, Math.ceil((y0 - y1) * k)); if (w < 2 || h < 2) continue;
        const [lx, lz] = l93ToLocal(x0, y0), W = Math.min(this.W, Math.max(1, Math.round((x1 - x0) * this.ppm))), H = Math.min(this.H, Math.max(1, Math.round((y0 - y1) * this.ppm))); lay.push({ input: await sharp(f).extract({ left: L, top: U, width: w, height: h }).resize(W, H, { fit: 'fill' }).toBuffer(), left: Math.round((lx - this.box[0]) * this.ppm), top: Math.round((lz - this.box[1]) * this.ppm) }); } }
    lay.push({ input: Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${this.W}" height="${this.H}">${this.s.join('')}</svg>`), left: 0, top: 0, limitInputPixels: false } as any);
    base = base.composite(lay); await (file.endsWith('.png') ? base.png() : base.jpeg({ quality: 85 })).toFile(file); return file;
  }
}
