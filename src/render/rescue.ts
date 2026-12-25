/**
 * Keeps the game alive on a computer that cannot carry it: chooses the level of the picture at the start, eases it while riding, and starts again when the graphics chip is taken away.
 * What is remembered (this browser only): paris-1896-care, a lighter level for a while; paris-1896-run-<id>, "a page is running", taken away whenever the page goes, so one that is left over means the page died.
 */
import { detail } from '../world/detail.ts'; import { SMALL, takeSmall } from '../world/small.ts';
type Level = 'low' | 'standard' | 'high' | 'film'; interface Care { q?: Level; /** for the next start only, even against a choice in the menu */ once?: boolean; until?: number; hinted?: boolean }
const ORDER: Level[] = ['low', 'standard', 'high', 'film'], known = (q: any): q is Level => ORDER.includes(q), lower = (a: Level, b: Level) => ORDER[Math.min(ORDER.indexOf(a), ORDER.indexOf(b))], below = (q: Level) => ORDER[Math.max(0, ORDER.indexOf(q) - 1)];
const GAME = 'paris-1896', CARE = 'paris-1896-care', RUN = 'paris-1896-run-', AGAIN = 'paris-1896-again', DAY = 864e5, P = new URLSearchParams(location.search);
const read = (k: string, s: () => Storage = () => localStorage): any => { try { return JSON.parse(s().getItem(k) ?? 'null'); } catch { return null; } }, write = (k: string, v: any, s: () => Storage = () => localStorage) => { try { v === null ? s().removeItem(k) : s().setItem(k, JSON.stringify(v)); return true; } catch { return false; } };
const care = (v: Partial<Care>) => write(CARE, { ...read(CARE), ...v });

/** what was decided, for tests: __rescue */ export const rescue = { q: 'high' as Level, /** chosen in the menu or in the address: left alone while riding */ chosen: false, why: '', step: 0, log: [] as string[], lost: false };
(window as any).__rescue = rescue;

// ---------- pages that died
/** Every page holds a lock with its own name for as long as it lives; the browser lets it go when the page dies, however it dies. So a mark without its lock belongs to a dead page, and a second tab, a copied tab or one asleep is never taken for one. */
const id = Math.random().toString(36).slice(2, 10); let leaving = false;
const mark = (on: boolean) => write(RUN + id, on ? { q: rescue.q, at: Date.now() } : null);
async function died(): Promise<Level | null> { if (!navigator.locks) return null; try { const marks: string[] = []; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i)!; if (k.startsWith(RUN)) marks.push(k); } if (!marks.length) return null;
  const held = new Set((await navigator.locks.query()).held?.map(l => l.name)); let worst: Level | null = null; for (const k of marks) { if (held.has(k)) continue; const m = read(k); write(k, null); if (known(m?.q) && Date.now() - m.at < DAY) worst = worst ? lower(worst, m.q) : m.q; } return worst; } catch { return null; } }
function live() { if (!navigator.locks) return; /* the mark only once the lock is held, and only while somebody looks: a browser may put a hidden page to sleep for good without a word */
  const see = () => mark(!leaving && !document.hidden); navigator.locks.request(RUN + id, () => { see(); return new Promise(() => {}); }).catch(() => {}); document.addEventListener('visibilitychange', see); addEventListener('pagehide', () => { leaving = true; mark(false); }); addEventListener('pageshow', e => { if (e.persisted) { leaving = false; see(); } }); }

// ---------- the start
/** The level to start with. Standard unless something else was chosen; Low on chips we do not know; one lower after a page that died. */
export async function choose(): Promise<Level> { const url = P.get('q'), c: Care = read(CARE) ?? {}, once = c.once && known(c.q) ? c.q : null; let q: Level;
  if (once) { q = once; rescue.why = 'lost the chip'; care({ once: false, q: undefined }); } else if (known(url)) { q = url; rescue.chosen = true; rescue.why = 'address'; }
  else { const kept = read(GAME)?.q, /* phones and tablets (?touch), and computers with little memory */ small = (window as any).__touch || ((navigator as any).deviceMemory ?? 8) <= 4; /* only the menu ever writes this */ const adapter = await navigator.gpu?.requestAdapter({ powerPreference: 'high-performance' }).catch(() => null) as any; if (!adapter) throw new Error('no graphics chip for this page');
    if (known(kept)) { q = kept; rescue.chosen = true; rescue.why = 'menu'; } else { q = !small && /apple|nvidia|amd/i.test(`${adapter.info?.vendor} ${adapter.info?.architecture}`) ? 'standard' : 'low'; rescue.why = 'guess'; if (known(c.q) && (c.until ?? 0) > Date.now() && lower(q, c.q) !== q) { q = c.q; rescue.why = 'was too heavy lately'; } }
    const dead = await died(); if (dead) { const to = below(dead); if (lower(q, to) !== q) { q = to; rescue.why = 'the last page died'; rescue.chosen = false; } if (!known(kept)) care({ q: to, until: Date.now() + 7 * DAY });
      /* the whole map was too much for this computer: the small one, before anything heavy is fetched */ if (import.meta.env.VITE_M3 && !SMALL && takeSmall()) { const u = new URL(location.href); u.searchParams.delete('map'); u.searchParams.delete('at'); location.replace(u); await new Promise(() => {}); } } }
  rescue.q = q; live(); return q; }

// ---------- the chip is gone
const style = 'position:fixed;inset:0;z-index:9;display:grid;place-content:center;justify-items:center;gap:20px;padding:24px;text-align:center;background:#0b0d10;color:#cfd2d6;font:17px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif';
const sheet = (text: string) => { document.getElementById('lost')?.remove(); document.getElementById('wait')?.remove(); const w = document.createElement('div'), p = document.createElement('p'); w.id = 'lost'; w.setAttribute('role', 'alertdialog'); w.setAttribute('aria-labelledby', 'lost-t'); w.style.cssText = style; p.id = 'lost-t'; p.style.cssText = 'margin:0;max-width:32em'; p.textContent = text; w.append(p); document.body.append(w); return w; };
/** the same place, hour, purse and bag; then the page starts anew, on Low */
function again(S: any, small = false) { const g = (window as any).__g, u = new URL(location.href); if (S?.playing && g?.player) try { const k = read(GAME) ?? {}; Object.assign(k, { back: (small ? /* the usual start: his place may lie outside the small map */ [-47, 3, 1.17] : [g.player.x, g.player.z, g.player.turn]).map((n: number) => +n.toFixed(2)), purse: g.purse, bag: [...g.bag], t: g.t }); write(GAME, k); u.searchParams.delete('at'); u.searchParams.delete('fresh'); u.searchParams.set('t', g.t.toFixed(3)); } catch { /* then from the beginning */ }
  u.searchParams.delete('q'); if (small) u.searchParams.delete('map'); u.hash = ''; care({ q: 'low', once: true }); location.replace(u); }
/** Once by itself; if it happens again within five minutes, a card with a button, so that the page never starts over and over. Set this before anything is sent to the chip. */
export function guard(S: any) { S.renderer.onDeviceLost = (i: any) => { if (leaving || rescue.lost) return; rescue.lost = true; S.renderer._isDeviceLost = true; console.warn('graphics device lost:', i?.reason, i?.message); S.renderer.setAnimationLoop(null); document.exitPointerLock?.(); try { (window as any).__g?.parts?.sound?.volume?.(0); } catch { /* no sound yet */ }
    const before = read(AGAIN, () => sessionStorage) ?? 0, noted = write(AGAIN, Date.now(), () => sessionStorage); if (noted && Date.now() - before > 3e5) { sheet('The picture has stopped. Starting again from the same place, with a simpler picture…'); setTimeout(() => again(S), 600); return; }
    const w = sheet('The computer has taken the graphics chip away from the game again, so the picture has stopped. Nothing is lost: you can carry on. It helps to close other games and heavy pages first.'), b = document.createElement('button'); b.textContent = 'Carry on'; b.style.cssText = 'font:600 17px system-ui,sans-serif;padding:11px 26px;border:2px solid #f3f1e6;background:#1d3f7a;color:#f6f4ea;cursor:pointer'; b.onclick = () => again(S, !!import.meta.env.VITE_M3 && !SMALL && takeSmall()); w.append(b); b.focus(); };
  const say = S.renderer.onError; S.renderer.onError = function (e: any) { if (/OutOfMemory/.test(e?.type ?? '')) short = true; return say?.call(this, e); }; }
let short = false;

// ---------- while riding
const SPAN = 5000, REST = 3500, mid = (l: number[], k = .5) => l.sort((a, b) => a - b)[Math.min(l.length - 1, l.length * k | 0)];
/**
 * Looks at the time from picture to picture in spans of five seconds, only while the rider is under way and somebody looks. Two slow spans, or one very slow one, and something is taken away:
 * first the number of people with a face close by and of houses built in full, then the size of the picture, twice. If a smaller picture does not help, the processor is what is slow, and it goes back to its size.
 * Nothing ever goes up by itself. Call it once a frame with the milliseconds since the last picture.
 */
export function pace(S: any) { const R = S.renderer, full = R.getPixelRatio(); let times: number[] = [], sum = 0, rest = performance.now() + REST, slow = 0, was = 0, easy = 0, done: number[] = [], asked = 0;
  const size = (k: number) => { R.setPixelRatio(full * k); S.resize(); S.record?.(); }, note = (t: string) => { rescue.log.push(`${(performance.now() / 1000).toFixed(0)} s ${t}`); console.log('picture:', t); };
  const down = (m: number) => { rescue.step++; if (rescue.step === 1) { const n = detail.near, [a, b] = detail.houses; detail.near = { show: Math.min(n.show, 5), get: Math.min(n.get, 10), lose: Math.min(n.lose, 16), most: Math.min(n.most, 6) }; detail.houses = [Math.min(a, 18), Math.min(b, 55)]; } else size(rescue.step === 2 ? .8 : .65); was = m; note(`step ${rescue.step}, ${m.toFixed(0)} ms a frame`); };
  return (ms: number) => { const g = (window as any).__g, now = performance.now(); if (short && !rescue.chosen && rescue.step < 1) { short = false; down(0); rest = now + REST; }
    if (rescue.chosen || !S.playing || S.arrived === false || S.eyes || document.hidden || g?.paused || ms > 400) { times = []; sum = 0; if (ms > 400) rest = now + 1000; return; } if (now < rest) return; times.push(ms); sum += ms;
    /* how long the chip itself needs, now and then: from the start of a frame until all its work is done */ if (easy >= 0 && now - asked > 1000) { asked = now; const q = R.backend.device?.queue; queueMicrotask(() => q?.onSubmittedWorkDone().then(() => done.push(performance.now() - now)).catch(() => {})); }
    if (sum < SPAN) return; const m = mid(times), late = mid(times, .95); times = []; sum = 0;
    if (rescue.step >= 2 && was) { if (m > was * .92) { rescue.step === 2 ? size(1) : size(.8); note('a smaller picture did not help: back'); rescue.step = 9; } was = 0; slow = 0; }
    if (m > 21) { easy = -1; slow++; if ((slow > 1 || m > 38) && rescue.step < 3) { slow = 0; down(m); rest = performance.now() + REST; } else if (slow > 3 && m > 28) { slow = -1e9; if (rescue.q !== 'low') { care({ q: below(rescue.q), until: Date.now() + DAY }); note('still slow: the next start is lighter'); } } return; } slow = Math.min(slow, 0);
    if (easy < 0 || rescue.step || rescue.q !== 'standard') return; const chip = done.length ? mid(done) : 99; done = []; if (late > 18.5 || chip > 8) { easy = -1; return; } if (++easy * SPAN < 12e4) return; easy = -1; if (read(CARE)?.hinted) return; care({ hinted: true }); note('easy'); g?.hud?.hint?.('This computer can manage High: Esc, Picture.'); }; }
