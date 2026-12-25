/**
 * Signs, dirt, papers and labels are drawn on 2D canvases. Chrome paints those with the graphics chip unless told otherwise, and on a first visit such a painting stands in the queue behind
 * all our shaders, and every picture behind it (0.7 to 1.6 s, seen in a recording of the graphics process on 24 Dec 2026). So all of them are painted by the processor. Import this first.
 */
for (const C of [globalThis.HTMLCanvasElement, globalThis.OffscreenCanvas] as any[]) { if (!C) continue; const go = C.prototype.getContext; C.prototype.getContext = function (kind: string, o?: any) { return go.call(this, kind, kind === '2d' ? { willReadFrequently: true, ...o } : o); }; }
