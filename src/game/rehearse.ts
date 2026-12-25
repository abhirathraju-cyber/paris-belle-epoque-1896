// @ts-nocheck
/**
 * Chrome paints the page's own lettering and panels with the same graphics process as the game, and has to make a small shader the first time it meets a new kind of panel.
 * If that falls into the seconds when our own shaders fill the queue (the flight of a first visit), it waits behind all of them and every picture with it: 2 to 5.5 s, seen in a recording of the
 * graphics process on 24 Dec 2026 (RasterDecoderImpl::DoEndRaster). So every kind is painted once before the ride begins, all but invisible (one part in a hundred: at nought it would be left out).
 */
export async function rehearse() {
  const H = document.getElementById('h'); if (!H) return;
  const all = H.cloneNode(true); all.removeAttribute('data-subs'); all.dataset.w = ''; all.setAttribute('aria-hidden', 'true'); all.inert = true; all.style.cssText = 'z-index:9;opacity:.01;transition:none;will-change:opacity';
  for (const e of all.children) { e.removeAttribute('aria-live'); e.style.transition = 'none'; e.style.opacity = '1'; }
  const say = (c, html) => { const e = all.querySelector('.' + c); if (e) e.innerHTML = html; };
  say('prompt', '<b>E</b>Get off'); say('sub', 'Vitrier ! Au carreau cassé !<i>Glazier! Broken panes!</i>'); say('hint', 'W pedal, A and D steer'); say('clock', '17:42'); say('purse', '4 fr 75'); say('place', 'Place de la Bastille'); say('cue', '←  Dog barking');
  /* the fingers' buttons, one of them pressed */ const T = all.querySelector('.touch'); if (T) { T.hidden = false; T.querySelector('.pedal')?.setAttribute('data-on', ''); for (const b of T.querySelectorAll('button,.row')) { b.hidden = false; b.textContent ||= 'Get off'; } }
  const card = document.createElement('div'); card.className = 'card'; card.innerHTML = '<h2>Paris, 1896</h2><button><span>Ride on</span><span>Esc</span></button><button disabled><span>Bread</span><span>40 centimes</span></button><label>Time<input type="range"></label><label>Rain<input type="checkbox" checked></label><label>Picture<select><option>Standard</option></select></label><section><h3>Sound</h3><label><span>Everything</span><span class="val"><input type="range"><output>80 %</output></span></label></section><p class="keys">W, S</p>'; all.append(card);
  document.body.append(all); const frame = () => new Promise(r => { const t = setTimeout(r, 400); requestAnimationFrame(() => { clearTimeout(t); r(0); }); });
  /* half faded as well, as when the lettering comes in after the flight */ for (let i = 0; i < 6; i++) { await frame(); all.style.opacity = i % 2 ? '.01' : '.012'; } all.remove();
}
