/** The opening: from high over the Bastille, past the column, down behind the rider, who is already rolling when the player takes over. Any key or press ends it early. */
import { Object3D, Quaternion, Vector3 } from 'three/webgpu';
const SECS = 7.5, ease = (k: number) => k * k * k * (k * (k * 6 - 15) + 10);
/** where the flight begins; behind the title card the pictures are taken from here, so that all it shows has its shaders */ const START = [118, 46, 74], FOV = 8;
export function high(cam: any, x: number, z: number, turn: number) { const fx = -Math.sin(turn), fz = -Math.cos(turn), o = new Object3D(); o.position.set(x - fx * START[0] - fz * START[1], START[2], z - fz * START[0] + fx * START[1]); o.lookAt(x + fx * 99, 1.4, z + fz * 99); cam.position.copy(o.position); cam.quaternion.copy(o.quaternion).multiply(new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), Math.PI)); }
export function opening(g: any, S: any) {
  const P = g.player, R = g.parts.ride, cam = S.camera; if (!R?.drive || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  const turn = P.turn, f = new Vector3(-Math.sin(turn), 0, -Math.cos(turn)), side = new Vector3(-f.z, 0, f.x), me = () => new Vector3(P.x, 0, P.z), v = (back: number, right: number, up: number) => new Vector3().addScaledVector(f, -back).addScaledVector(side, right).setY(up);
  // where the usual camera stands, seen from the rider
  const home = cam.position.clone().sub(me()), homeQ = cam.quaternion.clone(), fov0 = cam.fov, A = v(START[0], START[1], START[2]), B = v(62, 30, 46), C = v(17, 5, 9), look = new Object3D(), a = new Vector3(), q = new Quaternion();
  // houses are built round the rider, not under the camera
  const eyes = new Object3D(); eyes.position.set(P.x, 1.7, P.z); eyes.rotation.y = turn; eyes.updateMatrixWorld(); S.eyes = eyes; document.body.classList.add('opening');
  /* what is not ready yet comes during the flight; it takes its time up there while much is missing, and is not cut short before the rider is there */ let t = 0, up = 0, over = false, cut = false; const late = () => S.arrived === false; const end = () => { if (over) return; if (late() && t < SECS) { cut = true; return; } over = true; document.body.classList.remove('opening'); S.eyes = null; g.view = null; cam.fov = fov0; cam.updateProjectionMatrix(); R.drive(null); R.cam?.snap?.(); for (const k of ['keydown', 'pointerdown']) removeEventListener(k, end); g.emit('opened', {}); };
  g.view = (dt: number) => { up += dt; /* up there it goes slowly until the people are there, but not for more than four seconds: the ride begins within ten and a half */ t += dt * (late() && t < 2.6 && up < 4 ? S.peopled === false ? .35 : .65 : 1); if (cut && !late()) { end(); return; } const k = ease(Math.min(1, t / SECS)), i = 1 - k, o = me(); a.set(0, 0, 0).addScaledVector(A, i * i * i).addScaledVector(B, 3 * i * i * k).addScaledVector(C, 3 * i * k * k).addScaledVector(home, k * k * k).add(o); cam.position.copy(a);
    // eyes first on the street far ahead, then on the rider
    look.position.copy(a); look.lookAt(o.x + f.x * (90 * i + 9), 1.4 + 10 * i * k, o.z + f.z * (90 * i + 9)); q.setFromAxisAngle(new Vector3(0, 1, 0), Math.PI); look.quaternion.multiply(q); cam.quaternion.copy(look.quaternion).slerp(homeQ, Math.max(0, (k - .55) / .45) ** 2); cam.fov = fov0 - FOV * i; cam.updateProjectionMatrix();
    if (t > SECS - 1.6) R.drive({ pedal: .7 }); if (t >= SECS) end(); };
  g.view(0); for (const k of ['keydown', 'pointerdown']) addEventListener(k, end);
}
