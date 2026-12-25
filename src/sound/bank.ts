/** Fetches and decodes the sound files (from our earlier game Westminster 1895, src/audio/loader.ts). A file that fails stays silent; the ride never waits for sound. */
import manifest from './manifest.json';
export type Name = keyof typeof manifest;
interface Entry { set: string; bytes: number; v: string; loop?: number; shots?: number[][]; onset?: number }
export const MANIFEST = manifest as unknown as Record<Name, Entry>;
export const PAD = .12;
export interface Clip { buffer: AudioBuffer; loop: number; shots: readonly (readonly number[])[]; /** how far the decoder shifted it, seconds */ skew: number }
/** AAC codes the two copies of a seam a little differently: blend the last 12 ms of the loop into what leads up to its start. */
export function heal(x: Float32Array, start: number, length: number, fade: number) { for (let i = 1; i <= fade; i++) { const w = .5 + .5 * Math.cos(Math.PI * (i - 1) / fade), k = start + length - i; x[k] = x[k] * (1 - w) + x[start - i] * w; } }
export class Bank {
  readonly clips = new Map<string, Clip>(); readonly failed: string[] = []; private asked = new Map<string, Promise<Clip | null>>(); bytes = 0;
  constructor(private ctx: BaseAudioContext, private base: string) {}
  get(name: Name) { return this.clips.get(name); }
  want(name: Name): Promise<Clip | null> { const e = MANIFEST[name]; /* a recording of the bigger map: whoever needs it has asked by file(), and it may still be on its way */ if (!e) return this.asked.get(name) ?? Promise.resolve(null); return this.file(name, `${name}.m4a?v=${e.v}`, e); }
  /** any file by its own key: the voices use it */
  file(key: string, path: string, e: Partial<Entry> = {}): Promise<Clip | null> { let p = this.asked.get(key); if (!p) this.asked.set(key, p = this.one(key, path, e)); return p; }
  async load(set: string) { const names = (Object.keys(MANIFEST) as Name[]).filter(k => MANIFEST[k].set === set); let i = 0; const work = async () => { while (i < names.length) await this.want(names[i++]); }; await Promise.all(Array.from({ length: set === 'first' ? 8 : 2 }, work)); }
  private async one(key: string, path: string, e: Partial<Entry>): Promise<Clip | null> {
    for (let k = 0; k < 2; k++) try {
      const r = await fetch(/^(\/|[a-z]+:)/.test(path) ? path : this.base + path, { priority: 'low' } as RequestInit); if (!r.ok) throw new Error(String(r.status)); const raw = await r.arrayBuffer(); this.bytes += raw.byteLength; const buffer = await this.ctx.decodeAudioData(raw), x = buffer.getChannelData(0), sr = buffer.sampleRate; let skew = 0;
      if (e.onset !== undefined) { let peak = 0; for (let j = 0; j < x.length; j++) peak = Math.max(peak, Math.abs(x[j])); let i = 0; while (i < x.length && Math.abs(x[i]) <= .02 * peak) i++; skew = i / sr - e.onset; if (Math.abs(skew) < .015 || Math.abs(skew) > .1) skew = 0; }
      if (e.loop) heal(x, Math.round(PAD * sr), Math.round(e.loop * sr), Math.round(.012 * sr)); const c = { buffer, loop: e.loop ?? 0, shots: (e.shots ?? [[0, 99]]).map(([a, d]) => [a, Math.min(d, buffer.duration - a)]), skew }; this.clips.set(key, c); return c;
    } catch { if (k) this.failed.push(key); }
    return null;
  }
}
