/** When a hoof meets the ground. Shares of one turn of the clip at which each foot lands, measured on the skeletons of horse_cab and horse_percheron (both alike): lowest and starting to move back under the body. */
export const FALLS: Record<string, [number, number][]> = { /* share, loudness: the walk is four even beats, forefeet heavier; in the trot two feet land all but together */ walk: [[0, .8], [.25, 1], [.5, .8], [.75, 1]], trot: [[.483, 1], [.983, 1]] };
const TURN = 1;
/** Books the falls of one horse up to `ahead` seconds before they happen, from the clip that really moves it. */
export class Hooves {
  private last = new Map<number, number>(); private was = NaN; private rate = 0; name = '';
  constructor(private horse: any) {}
  update(now: number, dt: number, ahead: number, hit: (when: number, loud: number, foot: number) => void) {
    let act: any = null, best = .3, name = ''; for (const k of ['trot', 'walk']) { const a = this.horse.clip(k); if (a?.isRunning() && a.getEffectiveWeight() > best) { best = a.getEffectiveWeight(); act = a; name = k; } }
    if (!act || !dt) { this.was = NaN; return; } if (name !== this.name) { this.name = name; this.last.clear(); this.was = NaN; }
    const long = act.getClip().duration, p = act.time / long % TURN; if (this.was === this.was) { /* far horses move every second or third frame: smooth over that */ const v = ((p - this.was + 1.5) % 1 - .5) / dt; this.rate += (v - this.rate) * Math.min(1, dt * 6); } else this.rate = this.horse.speed / long; this.was = p; if (this.rate < .12) return;
    const quick = Math.abs(this.rate - this.horse.speed / long) < .5 * this.rate ? this.horse.speed / long : this.rate;
    for (const [i, [at, loud]] of FALLS[name].entries()) { const wait = ((at - p + 1) % 1) / quick; if (wait > ahead || now + wait - (this.last.get(i) ?? -9) < .55 / quick) continue; this.last.set(i, now + wait); hit(now + wait, loud, i); }
  }
}
/** Steps of a walking figure from its own ankles: the heel comes down as the foot stops swinging forward. */
export class Feet {
  private bones: any[] = []; private was = [0, 0]; private up = [false, false];
  constructor(public body: any) { body.traverse((q: any) => { if (q.isBone && /^foot_[lr]$/i.test(q.name) && this.bones.length < 2) this.bones.push(q); }); }
  get known() { return this.bones.length === 2; }
  /** x, z, turn: where the body is, so that only the swing counts */
  update(x: number, z: number, turn: number, dt: number, step: (foot: number) => void) { const s = Math.sin(turn), c = Math.cos(turn); this.bones.forEach((b, i) => { const m = b.matrixWorld.elements, f = -(m[12] - x) * s - (m[14] - z) * c, v = (f - this.was[i]) / Math.max(dt, .004); if (v > .5 && v < 9) this.up[i] = true; else if (v < 0 && this.up[i]) { this.up[i] = false; if (f > .06) step(i); } this.was[i] = f; }); }
}
