// @ts-nocheck
/** Fetches and unpacks one picture at a time away from the page: there it holds the ride for 70 to 90 ms each, because the browser unpacks and stretches on the page's own thread. */
onmessage = async ({ data: [n, url, opt] }) => {
  try { const r = await fetch(url); if (!r.ok) throw new Error(`${r.status} ${url}`); const f = await r.blob(); if (!/^image/.test(f.type)) throw new Error('no picture ' + url); const b = await createImageBitmap(f, opt); postMessage([n, b], [b]); }
  catch (e) { postMessage([n, null, String(e?.message ?? e)]); }
};
