// @ts-nocheck
/** Pictures for the graphics chip, unpacked by two helpers (pictures.worker.ts) so that no frame waits for them. If a helper cannot run, the page does the work itself. */
const wait = new Map<number, [any, any, string, any]>(); let men: Worker[] | null = null, next = 0;
const here = async (url: string, opt: any) => { const r = await fetch(url); if (!r.ok) throw new Error(`${r.status} ${url}`); const f = await r.blob(); if (!/^image/.test(f.type)) throw new Error('no picture ' + url); return createImageBitmap(f, opt); };
const alone = () => { const left = [...wait.values()]; wait.clear(); men?.forEach(w => w.terminate()); men = []; for (const [ok, no, url, opt] of left) here(url, opt).then(ok, no); };
const hire = () => { try { men = [0, 1].map(() => { const w = new Worker(new URL('./pictures.worker.ts', import.meta.url), { type: 'module' }); w.onmessage = ({ data: [n, b, err] }) => { const q = wait.get(n); if (!q) { b?.close(); return; } wait.delete(n); if (b) q[0](b); else q[1](new Error(err)); }; w.onerror = e => { console.warn('pictures: no helper', e.message ?? ''); alone(); }; return w; }); } catch { men = []; } };
/** size: stretch or shrink to this many pixels */
export function unpack(url: string, size?: [number, number]): Promise<ImageBitmap> {
  const opt = { premultiplyAlpha: 'none', colorSpaceConversion: 'none', ...(size ? { resizeWidth: size[0], resizeHeight: size[1], resizeQuality: 'high' } : {}) }; if (!men) hire(); if (!men!.length) return here(url, opt);
  return new Promise((ok, no) => { const n = next++; wait.set(n, [ok, no, url, opt]); men![n % men!.length].postMessage([n, url, opt]); });
}
