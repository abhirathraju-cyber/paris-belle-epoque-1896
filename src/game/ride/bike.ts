/** The bicycle as a moving thing: push, drag, steering held to what a rider would dare, kerbs, rails, skids, hops and tricks.
 *  Adapted from our earlier game Westminster 1895 (src/sim/bike.ts). Speeds follow our own timing of the bicycle in Ride a bike through New York. x, z = where the rear wheel stands; turn 0 looks to -z, plus = left. */
import type { Game } from '../api.ts';
export const BASE = 1.12, WHEEL_R = .356, GEAR = 2.6, G = 9.81;
const RF = .27, RR = .24, HOP = 2.6;
export const RIDE = { start: 3.7, cruise: 7.4, surge: 4.5, sprint: 11.2, brake: 4.6, coast: .34, air: .0052 };
export interface Input { pedal: number; steer: number; brake: number; sprint: boolean; hop: boolean; skid: boolean; wheelie: boolean; noHands: boolean }
export const STILL: Input = { pedal: 0, steer: 0, brake: 0, sprint: false, hop: false, skid: false, wheelie: false, noHands: false };
export interface Touch { nx: number; nz: number; depth: number; what: 'wall' | 'person' | 'vehicle'; v?: number; dx?: number; dz?: number; who?: any }
export type Surface = 'wood' | 'setts' | 'slab' | 'asphalt' | 'gravel';
/** drag, shake at speed (m), grip */ const ROAD: Record<Surface, [number, number, number]> = { wood: [1, .15, 1], asphalt: [1, .1, 1], slab: [1.05, .35, .95], setts: [1.3, 1, .95], gravel: [2.2, .8, .7] };
const clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v, wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
export type Rails = (x: number, z: number) => { d: number; turn: number } | null;
export class Bike {
  x = 0; z = 0; y = 0; yF = 0; turn = 0; v = 0; steer = 0; lean = 0; pitch = 0; wheel = 0; crank = 0; stand = 0; foot = 1; bump = 0; shake = 0; slip = 0; skidding = false; air = false; hopping = 0; nose = 0; noseV = 0; hands = 1; surface: Surface = 'setts'; wobble = 0; kerb = false; squeeze = 0; trick = '';
  /** seconds the present trick has lasted */ held = 0;
  private vy = 0; private vyF = 0; private hopWas = false; private snagged = 0; private back = 0; private t = 0; private up = false; private rearUp = false; private snag = 0;
  events: { k: 'bump' | 'fall' | 'hop' | 'land' | 'skid' | 'rail'; v: number; what?: string; who?: any; why?: string }[] = [];
  g: Game; touch: (x: number, z: number, r: number) => Touch | null; rails: Rails; road: (x: number, z: number) => Surface;
  constructor(g: Game, touch: Bike['touch'], rails: Rails, road: Bike['road']) { this.g = g; this.touch = touch; this.rails = rails; this.road = road; }
  /** put the middle of the bicycle here */
  place(x: number, z: number, turn: number) { this.turn = turn; this.x = x + Math.sin(turn) * BASE / 2; this.z = z + Math.cos(turn) * BASE / 2; this.y = this.g.y(this.x, this.z); const [fx, fz] = this.front(); this.yF = this.g.y(fx, fz); this.v = this.steer = this.lean = this.slip = this.nose = this.noseV = this.vy = this.vyF = this.bump = this.snag = this.wobble = 0; this.air = this.skidding = false; this.foot = 1; this.up = this.yF > .1; this.rearUp = this.y > .1; this.pitch = Math.atan2(this.yF - this.y, BASE); }
  front(): [number, number] { return [this.x - Math.sin(this.turn) * BASE, this.z - Math.cos(this.turn) * BASE]; }
  mid(): [number, number] { return [this.x - Math.sin(this.turn) * BASE / 2, this.z - Math.cos(this.turn) * BASE / 2]; }
  update(dt: number, i: Input) { const n = Math.max(1, Math.ceil(dt * 120)); for (let k = 0; k < n; k++) this.step(dt / n, i); }
  private step(dt: number, i: Input) {
    this.t += dt; const wet = this.g.wet, v = Math.abs(this.v), [drag, rough, grip0] = ROAD[this.surface], grip = grip0 * (1 - .38 * wet * (this.surface === 'asphalt' ? .5 : 1)); this.bump *= Math.exp(-6 * dt);
    let pedal = clamp(i.pedal, 0, 1), brake = clamp(i.brake, 0, 1); const steerIn = clamp(i.steer, -1, 1);
    // ---- steering: held so that the sideways push stays near half a g, tight at walking pace and calm at speed
    this.squeeze = brake ? Math.min(brake, this.squeeze + dt * 3) : 0;
    const side = (4.1 + 1.6 * clamp((v - 2) / 3, 0, 1)) * (.55 + .45 * grip) * (1 + .15 * this.squeeze) * (this.hands < .5 ? .3 : 1), most = Math.min(.8, Math.atan(BASE * side / Math.max(.01, v * v)));
    const want = Math.sign(steerIn) * Math.abs(steerIn) ** 1.2 * most, rate = (steerIn ? 3.2 : 5) * (v > 4 ? .7 : 1); this.steer += clamp((want - this.steer) * Math.min(1, dt * 11), -rate * dt, rate * dt); this.steer = clamp(this.steer, -most - .05, most + .05);
    if (this.wobble > .001) { this.wobble *= Math.exp(-2.2 * dt); this.steer += Math.sin(this.t * 17) * this.wobble * 3.2 * dt; }
    // ---- push and drag
    const sprint = i.sprint && pedal > 0; this.stand += ((sprint && v > .6 ? 1 : 0) - this.stand) * Math.min(1, dt * 6);
    let a = 0; if (!this.air) { const roll = RIDE.coast * drag + RIDE.air * v * v, top = sprint ? RIDE.sprint : RIDE.cruise, q = this.v / top;
      a = pedal ? (q < 1 ? pedal * (sprint ? Math.min(RIDE.start + .7, RIDE.surge * (1 - q ** 3)) : RIDE.start * (1 - q * q)) - (drag - 1) * .3 : -.8 * roll) : this.v > 0 ? -roll : this.v < 0 && !brake ? 3 : 0;
      a -= .06 * Math.min(9, v * v * Math.abs(Math.tan(this.steer)) / BASE); if (this.v > 0) a -= this.squeeze * RIDE.brake * (.5 + .5 * grip); if (this.skidding) a -= 2.6 * grip; a -= G * Math.sin(this.pitch) * (v < .05 && !pedal ? 0 : .7); }
    const was = this.v; this.v += a * dt; if (!pedal && was > 0 && this.v < .03) this.v = 0; if (was < 0 && this.v > 0 && !pedal) this.v = 0;
    // stopped with the brake still held: after a moment he paddles it backwards
    if (brake && this.v <= .02) { this.back += dt; if (this.back > .5) this.v = Math.max(-.9, this.v - 1.8 * dt); } else if (!brake) this.back = 0;
    this.foot += ((v < .5 && !pedal && !i.wheelie ? 1 : 0) - this.foot) * Math.min(1, dt * 7); this.hands += ((i.noHands && v > 2 ? 0 : 1) - this.hands) * Math.min(1, dt * 5);
    // ---- skid: the tail comes round, the bicycle goes on where it was going
    const dir0 = this.turn - this.slip, loose = i.skid || (brake > .9 && wet > .5 && v > 5 && Math.abs(steerIn) > .5); const on = loose && v > 2 && !this.air;
    if (on && !this.skidding) this.events.push({ k: 'skid', v }); this.skidding = on; const old = this.slip; if (on) { const to = -clamp(steerIn, -1, 1) * 1.02; this.slip += (to - this.slip) * Math.min(1, dt * (steerIn ? 5.5 : 2)); } else this.slip *= Math.exp(-7 * dt);
    // ---- wheelie, and the back wheel lifted: a pole balanced by hand
    if (i.wheelie && !this.air) { const nose = brake > .1; if (nose ? v > 2 || this.nose < -.05 : true) { const to = nose ? -.42 : .5; this.noseV += ((to - this.nose) * 26 - this.noseV * 8) * dt; if (!nose) this.v += (Math.min(this.v, 5) - this.v) * Math.min(1, dt * .8); } } else this.noseV += (-this.nose * 60 - this.noseV * 11) * dt;
    this.nose += this.noseV * dt; if (!i.wheelie && Math.abs(this.nose) < .015 && Math.abs(this.noseV) > .8) { this.bump = Math.max(this.bump, 1.2); this.events.push({ k: 'land', v: 1 }); this.nose = this.noseV = 0; }
    const trick = i.wheelie && this.nose > .15 ? (v < .6 ? 'Balance' : 'Wheelie') : this.nose < -.15 ? 'Back wheel' : this.hands < .3 ? 'No hands' : this.skidding && Math.abs(this.slip) > .3 ? 'Skid' : ''; if (trick !== this.trick) { this.trick = trick; this.held = 0; } else if (trick) this.held += dt;
    // ---- hop: the bicycle crouches while the key is held and leaves the ground when it is let go
    if (i.hop && !this.air) this.hopping = Math.min(.35, this.hopping + dt); if (this.hopWas && !i.hop && !this.air) { this.vy = HOP * (.72 + this.hopping * .8); this.vyF = this.vy * 1.05; this.air = true; this.hopping = 0; this.events.push({ k: 'hop', v }); } this.hopWas = i.hop; if (!i.hop) this.hopping = 0;
    // ---- go: about the rear wheel, or in a skid about the front one
    const w = this.air ? 0 : -this.v * Math.tan(this.steer) / BASE * (on ? .35 : 1); const dir = dir0 + w * dt + (on ? 0 : (old - this.slip) * .75), turn = dir + this.slip; const [fx, fz] = this.front(); this.turn = wrap(turn);
    if (Math.abs(this.slip) > .02) { this.x = fx + Math.sin(this.turn) * BASE; this.z = fz + Math.cos(this.turn) * BASE; }
    this.x -= Math.sin(dir) * this.v * dt; this.z -= Math.cos(dir) * this.v * dt; this.collide(); this.wheels(dt); if (!on) this.wheel += this.v * dt / WHEEL_R;
    // freewheel: legs rest while he coasts, level pedals; a touch of back-pedal while braking
    if (pedal && this.v > -.1) this.crank += Math.max(this.v, .5) * dt / WHEEL_R / GEAR; else { const c = this.crank, level = Math.round(c / Math.PI) * Math.PI - (this.squeeze > .1 ? .35 : 0); this.crank += (level - c) * Math.min(1, dt * 3.5); }
    const lean = Math.atan(this.v * w / G) * .95 + this.slip * .35; this.lean += ((this.air ? this.lean : lean) - this.lean) * Math.min(1, dt * 7.5);
    this.shake = rough * Math.min(1, v / 5) * (this.air ? 0 : 1);
    // ---- tram rails: the wheel drops into the groove when it meets it nearly in line
    this.snag = Math.max(0, this.snag - dt); this.snagged = Math.max(0, this.snagged - dt); if (v > 1.5 && !this.air && !this.snagged) { const [px, pz] = this.front(), r = this.rails(px, pz); if (r && r.d < .045) { let q = wrap(r.turn - this.turn); if (q > Math.PI / 2) q -= Math.PI; else if (q < -Math.PI / 2) q += Math.PI; const k = Math.abs(q); this.snagged = .35;
      if (k < .24 && k > .015) { this.turn += q * .7; this.wobble = Math.min(.5, .12 + v * .035); this.bump = Math.max(this.bump, 1.6); this.events.push({ k: 'rail', v }); if (v > 5.5 && this.snag > 0 && (Math.abs(steerIn) > .4 || (wet > .5 && sprint))) this.events.push({ k: 'fall', v, why: 'rail' }); this.snag = 1.2; } else this.bump = Math.max(this.bump, .5 * Math.min(1, v / 4)); } }
  }
  private collide() {
    for (let n = 0; n < 3; n++) { const sx = -Math.sin(this.turn), sz = -Math.cos(this.turn); let any = false;
      for (const part of [1, .62, 0]) { const r = part === 1 ? RF : part ? .3 : RR, px = this.x + sx * BASE * part, pz = this.z + sz * BASE * part; const c = this.g.clear(px, pz, r); let h: Touch | null = null; if (c.hit) { const dx = c.x - px, dz = c.z - pz, d = Math.hypot(dx, dz); if (d > 1e-5) h = { nx: dx / d, nz: dz / d, depth: d, what: 'wall' }; }
        const o = this.touch(px, pz, r); if (o && (!h || o.depth > h.depth)) h = o; if (!h) continue; any = true; const along = sx * h.nx + sz * h.nz, push = h.depth + .001;
        if (!part) { this.x += h.nx * push; this.z += h.nz * push; } else { const k = part === 1 ? .8 : .5, fx = this.x + sx * BASE + h.nx * push * k, fz = this.z + sz * BASE + h.nz * push * k; this.turn = Math.atan2(-(fx - this.x), -(fz - this.z)); this.x += h.nx * push * (1 - k * .5); this.z += h.nz * push * (1 - k * .5); }
        const other = h.v ? (h.dx! * h.nx + h.dz! * h.nz) * h.v : 0, hit = Math.max(0, other - this.v * along); if (hit > .05) { const q = Math.abs(along), slide = q < .45 && Math.abs(this.v) > 3; if (this.v * along < 0) this.v *= 1 - q * q * (slide ? .15 : .98); if (hit > .6) this.events.push({ k: 'bump', v: hit, what: h.what, who: h.who }); this.bump = Math.max(this.bump, hit * .5); if (hit > (h.what === 'person' ? 4.8 : 7.6) && !slide) { this.v = 0; this.events.push({ k: 'fall', v: hit, why: h.what, who: h.who }); } } }
      if (!any) break; }
  }
  private wheels(dt: number) {
    const [fx, fz] = this.front(), gf = this.g.y(fx, fz), gr = this.g.y(this.x, this.z), up = gf > .1, v = Math.abs(this.v), sx = -Math.sin(this.turn), sz = -Math.cos(this.turn);
    if (up && !this.up && !this.air && this.yF < gf - .06) { // the front wheel meets a kerb: which way does it face?
      let nx = 0, nz = 0; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.2832, c = Math.cos(a), s = Math.sin(a); if (this.g.y(fx + c * .22, fz + s * .22) < .1) { nx += c; nz += s; } } const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l; const n = Math.abs(sx * nx + sz * nz);
      if (n < .1 && v > 1.2) { /* only a wheel that runs along the edge rubs on it */ this.turn += Math.sign(sx * nz - sz * nx) * -.05 * Math.sign(nx * sx + nz * sz || 1); const px = fx + nx * .05, pz = fz + nz * .05; this.turn = Math.atan2(-(px - this.x), -(pz - this.z)); this.v -= Math.min(v, 6 * n * dt) * Math.sign(this.v); if (!this.kerb) this.events.push({ k: 'bump', v: v * n, what: 'kerb' }); this.kerb = true; this.x += nx * .01; this.z += nz * .01; return this.land(dt, this.g.y(...this.front()), this.g.y(this.x, this.z)); }
      /* he takes the weight off the front wheel and rides up, at any speed and slant: a jolt and a little way lost, never a fall */ this.v *= 1 - .1 * Math.min(1, v / 3) * n; this.bump = Math.max(this.bump, Math.min(1.8, v * .24)); this.events.push({ k: 'bump', v: v * n * .45, what: 'kerb' }); }
    this.kerb = false; if (up !== this.up && !up) this.bump = Math.max(this.bump, v * .12); this.up = up; const ru = gr > .1; if (ru !== this.rearUp) { this.bump = Math.max(this.bump, v * .2); this.rearUp = ru; } this.surface = this.road(this.x, this.z); this.land(dt, gf, gr);
  }
  private land(dt: number, gf: number, gr: number) {
    const climb = Math.max(1.2, Math.abs(this.v) * 1.4) * dt, fall = (y: number, g: number, vy: number): [number, number, boolean] => { vy -= G * dt; let n = y + vy * dt; if (n <= g) { if (-vy > 1) { this.bump = Math.max(this.bump, -vy * .45); if (this.air && -vy > 1.4) this.events.push({ k: 'land', v: -vy }); } n = Math.min(g, Math.max(y + climb, n)); return [Math.max(n, g - .17), 0, false]; } return [n, vy, n > g + .03]; };
    const a = fall(this.y, gr, this.vy), b = fall(this.yF, gf, this.vyF); [this.y, this.vy] = a; [this.yF, this.vyF] = b; this.air = a[2] && b[2]; this.pitch += (Math.atan2(this.yF - this.y, BASE) - this.pitch) * Math.min(1, dt * 26);
  }
}
