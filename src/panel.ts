// @ts-nocheck
/** The look test's own controls: places, hours, rain, and a drag to look round. Not part of the game. */
const PLACES = [['hero', 'The square'], ['cafe', 'Café Au Canon'], ['actors', 'Terrace'], ['street', 'Rue Saint-Antoine'], ['omnibus', 'Omnibus'], ['phares', 'Aux Phares'], ['column', 'July Column']], HOURS = [[7, '7:00'], [13, '13:00'], [19.25, '19:15'], [20.25, '20:15'], [23, '23:00']];
export function panel(S, start) {
  const css = document.createElement('style'); css.textContent = `#p{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);display:flex;flex-wrap:wrap;justify-content:center;gap:6px;max-width:min(94vw,1000px);font:15px/1.2 Georgia,serif}#p button{font:inherit;color:#f3ead8;background:rgba(18,16,14,.72);border:1px solid rgba(243,234,216,.28);border-radius:3px;padding:9px 12px;cursor:pointer}#p button[aria-pressed=true]{background:#f3ead8;color:#1a1612}#p button:focus-visible{outline:2px solid #e0b45a;outline-offset:2px}#p i{flex-basis:100%;height:0}#p[data-busy]{opacity:.55;pointer-events:none}`; document.head.append(css);
  const p = document.createElement('div'); p.id = 'p'; document.body.append(p); let hour = start.t, wet = start.wet, busy = false; const groups = {};
  const mark = (g, k) => groups[g].forEach(([b, v]) => b.setAttribute('aria-pressed', v === k)); const run = async f => { if (busy) return; busy = true; p.dataset.busy = 1; try { await f(); } finally { busy = false; delete p.dataset.busy; } };
  const add = (g, k, label, f) => { const b = document.createElement('button'); b.textContent = label; b.onclick = () => run(f); p.append(b); (groups[g] ??= []).push([b, k]); };
  for (const [k, l] of PLACES) add('place', k, l, async () => { mark('place', k); await S.view(k); }); p.append(document.createElement('i'));
  for (const [t, l] of HOURS) add('hour', t, l, async () => { hour = t; mark('hour', t); await S.hour(hour, wet); }); add('rain', true, 'Rain', async () => { wet = !wet; mark('rain', wet); await S.hour(hour, wet); });
  mark('place', start.view); mark('hour', hour); mark('rain', wet);
  const c = S.renderer.domElement; c.style.touchAction = 'none'; let at = null; c.onpointerdown = e => { at = [e.clientX, e.clientY]; c.setPointerCapture(e.pointerId); }; c.onpointerup = c.onpointercancel = () => (at = null);
  c.onpointermove = e => { if (!at) return; const k = S.camera.fov / 57.3 / innerHeight, r = S.camera.rotation; r.reorder('YXZ'); r.y += (e.clientX - at[0]) * k; r.x = Math.max(-.6, Math.min(.9, r.x + (e.clientY - at[1]) * k)); at = [e.clientX, e.clientY]; };
}
