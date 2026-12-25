/** The clock and the light that follows it: 48 minutes a day, the sun moved in small steps, the bounce light renewed a slice at a time. */
import { WEATHER } from '../render/atmosphere.ts';
export function makeTime(S: any, P: URLSearchParams) {
  let since = 0, drawn = S.state.t; const o = { t: P.has('t') ? +P.get('t')! : 18, rate: P.has('hold') ? 0 : 1 / 120, haste: 1, hold: P.has('hold'),
    /** the menu's slider, or waking up */ jump(t: number) { o.t = (t + 24) % 24; drawn = o.t; S.setTime(o.t); S.bakeSoon?.() ?? S.bake().then(() => S.record()); },
    weather(k: string) { S.setTime(o.t, (WEATHER as any)[k]); },
    update(dt: number) { o.t = (o.t + dt * o.rate * o.haste) % 24; since += dt; const gone = Math.abs(o.t - drawn); /* twilight changes fast, noon does not */ const step = o.haste > 1 ? .02 : (o.t > 3.3 && o.t < 6) || (o.t > 18 && o.t < 21) ? .02 : .05; if (since > .25 && gone > step) { since = 0; drawn = o.t; S.setTime(o.t, undefined, true); S.bakeSoon?.(); } S.stepSky(); } };
  if (Math.abs(o.t - drawn) > .01) o.jump(o.t); return o;
}
