// @ts-nocheck
/**
 * Loading in two stages. First the small files: every model without its closest level, small pictures, the near part of the far city.
 * Once the scene is shown the rest follows, a few files at a time and lowest rank first, and is put in place in quiet frames. Files: tools/stage.mjs.
 */
import { BufferAttribute, Mesh, Skeleton, SkinnedMesh, Vector3, type Object3D, type Texture } from 'three/webgpu'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { parade } from '../render/still.ts'; import { PLAY } from '../mode.ts'; import { unpack } from './pictures.ts';
const BASE = '/stage/', L = new GLTFLoader(); MeshoptDecoder.useWorkers?.(2); L.setMeshoptDecoder(MeshoptDecoder);
/** sizes in bytes of the model files, and the full size in pixels of every picture that has a small one */
const index: Promise<{ models: Record<string, any>; tex: Record<string, [number, number]> }> = fetch(BASE + 'index.json').then(r => r.json()).catch(() => (console.warn('no stage files: run node tools/stage.mjs'), { models: {}, tex: {} }));

// ---------- the queue
type Rank = number | (() => number); type Job = { rank: Rank; get: () => Promise<any>; put?: (v: any) => any; name: string; /** hand it on the moment it arrives */ now?: boolean };
const AT_ONCE = 4, jobs: Job[] = [], ready: [Job, any][] = []; let S: any = null, busy = 0, putting = false, end: () => void; const value = (r: Rank) => typeof r === 'function' ? r() : r;
/** resolves when everything asked for has arrived and is in place */ export const full = new Promise<void>(r => { end = r; });
const frame = () => new Promise(r => { const t = setTimeout(r, 250); requestAnimationFrame(() => { clearTimeout(t); r(0); }); });
let line: Promise<any> = Promise.resolve(); /** Await this before heavy work on something that has arrived: it lets one caller through in each frame. */
export const turn = () => (line = line.then(frame));
/** Fetch something once the scene is shown. rank: metres from the viewer, or a function that gives them when its turn is near; lowest goes first. put: sets it in place, in a frame of its own. */
export const later = (name: string, rank: Rank, get: () => Promise<any>, put?: (v: any) => any, /** put only passes it on to somebody with a queue of his own: it need not stand behind the others. Behind the long row of pictures, a frame or more for each, nobody on the terrace had a face for half a minute after a start */ now = false) => { jobs.push({ name, rank, get, put, now }); pump(); };
/** In the game nothing is fetched before the flight down to the rider begins (his own things, rank 0, come first then), and a closest level only when somebody who wears it is within REACH metres. Fixed views fetch everything. */
const REACH = 60; let riding = !PLAY, again: any = 0; export const ride = () => { riding = true; pump(); };
function pump() { if (!S) return; while (busy < AT_ONCE && jobs.length) { let b = -1, v = Infinity; jobs.forEach((j, i) => { const r = value(j.rank); if (r < v && (riding && (!PLAY || r <= REACH || typeof j.rank === 'number'))) { v = r; b = i; } }); if (b < 0) { if (riding && !again) again = setTimeout(() => { again = 0; pump(); }, 700); break; } const [j] = jobs.splice(b, 1); busy++; j.get().then(x => { if (j.now) { j.put?.(x); return; } ready.push([j, x]); place(); }, e => console.warn('did not arrive', j.name, e)).finally(() => { busy--; pump(); }); } if (!busy && !jobs.length && !ready.length && !putting) end(); }
async function place() { if (putting) return; putting = true; while (ready.length) { const [j, x] = ready.shift()!; await frame(); try { await j.put?.(x); } catch (e) { console.warn('could not place', j.name, e); } } putting = false; pump(); }
/** The scene is shown: start fetching the rest. Called by main; if it is not, the first ready frame starts it. */
export function begin(stage: any) { if (S) return; clearInterval(watch); S = stage; S.full = full; pump(); }
export const stage = () => S;
const watch = setInterval(() => { const p = (window as any).__p; if (p?.ready) begin(p); }, 200);
/** metres from the camera to a place, for ranks */
export const metres = (x: number, z: number) => () => S ? Math.hypot(S.camera.position.x - x, S.camera.position.z - z) : 0;
/** metres from the camera to a thing that moves */
export const from = (o: Object3D) => () => S ? o.getWorldPosition(V).distanceTo(S.camera.position) : 0; const V = new Vector3();

// ---------- models
/** What the first picture needs, in the order in which it is asked for. The parts of the game ask one after another, each when the last is made; so all of it is fetched side by side at the very start. A name that is missing here only comes later, one too many is fetched for nothing. */
const SOON = 'far-0 trees_plane_a-all trees_plane_b-all trees_plane_c-all trees_chestnut_a-all column cafe_terrace cafe_ware people-customer people-clips-all life_clips-all people-bourgeoise people-workman people-gentleman people-oldworkman people-lady people-waiter people-tray-all omnibus horse_percheron people-cabman fiacre_coupe horse_cab fiacre_victoria wagon loads tram cart people-s-carter street_trade handcart people-marketwoman people-rider bike people-laundress people-porter people-grandmother people-schoolboy people-policeman people-s-stallholder people-s-grandmother people-s-oldman people-s-midinette people-student people-doctor street_lamps street_street street_wallace life_props-all cafe_inside cafe_ware-all people-umbrella-all people-cane-all people-newspaper-all people-basket-all';
const early = new Map<string, Promise<Response>>(); if (PLAY) for (const n of SOON.split(' ')) { const u = `${BASE}${n}.bin`, r = fetch(u, { priority: 'low' }); r.catch(() => {}); early.set(u, r); }
export async function bytes(url: string) { const own = early.get(url); early.delete(url); const r = await (own?.catch(() => fetch(url)) ?? fetch(url)); if (!r.ok) throw new Error(`${r.status} ${url}`); const b = await r.arrayBuffer(), h = new Uint8Array(b, 0, 2); return h[0] === 31 && h[1] === 139 ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; }
/** The closest level of a person has a second, lighter list of triangles over the same corners (tools/stage.mjs). It goes behind the full one, for which the drawing range stands; userData.light = [first, how many] (render/still.ts) */
async function lighten(g: any) { const all: any[] = []; /* spare hats too, which stand on no node */ for (const [i, m] of (g.parser.json.meshes ?? []).entries()) if (m.primitives.some((p: any) => p.extras?.light !== undefined)) (await g.parser.getDependency('mesh', i)).traverse((q: any) => { const n = q.geometry?.userData.light; if (typeof n === 'number') all.push([q.geometry, n]); }); for (const [q, n] of all) { if (typeof q.userData.light !== 'number') continue; const l = (await g.parser.getDependency('accessor', n)).array, f = q.index.array, I = q.attributes.position.count < 65536 ? new Uint16Array(f.length + l.length) : new Uint32Array(f.length + l.length); I.set(f); I.set(l, f.length); q.setIndex(new BufferAttribute(I, 1)); q.setDrawRange(0, f.length); q.userData.light = [f.length, l.length]; } }
/** The loader keeps the file and every block it has unpacked for as long as the model lives, and nobody asks for them again, except for the hats and beards of people (render/people.ts): those are made now. */
async function lean(g: any, name: string) { const p = g.parser, J = p.json; if (name.startsWith('people-')) await Promise.all((J.meshes ?? []).map((_: any, i: number) => p.getDependency('mesh', i))); for (const t of ['buffer', 'bufferView', 'accessor']) (J[t + 's'] ?? []).forEach((_: any, i: number) => p.cache.remove(`${t}:${i}`)); const e = p.extensions.KHR_binary_glTF; if (e) e.body = null; }
async function open(url: string, name: string) { const g: any = await L.parseAsync(await bytes(url), '/models/'); g.parser.associations.forEach((v, o) => { if (v?.nodes !== undefined && o.isObject3D) o.userData.at = name + v.nodes; }); await lighten(g); await lean(g, name); return g; }
const once = (f: (n: string) => Promise<any>) => { const m = new Map<string, Promise<any>>(); return (n: string) => { let p = m.get(n); if (!p) m.set(n, p = f(n)); return p; }; };
/** the whole model in one file */
export const whole = once(async n => (await index).models[n] ? open(`${BASE}${n}-all.bin`, n) : L.loadAsync(`/models/${n}.glb`));
/** The model for the first picture: all nodes, clips and extras, but the closest level has no meshes yet. A file that is not split comes whole. */
export const load = once(async n => (await index).models[n]?.first ? open(`${BASE}${n}.bin`, n) : whole(n));
const asked = new Map<string, { rank: Rank }[]>();
const fetchNear = (() => { const m = new Map<string, Promise<any>>(); return (n: string, rank: Rank) => { let p = m.get(n), l = asked.get(n); if (!p) { asked.set(n, l = []); m.set(n, p = new Promise(r => later(n + '-near', () => Math.min(...l!.map(q => value(q.rank))), async () => (await index).models[n]?.near ? open(`${BASE}${n}-near.bin`, n) : null, r, true))); } l!.push({ rank }); return p; }; })();
/** The closest level of a model, some time after the scene is shown (null if its file is not split). Fetched once however often it is asked for; the lowest rank counts. */
export const near = (n: string, rank: Rank = 50): Promise<any> => fetchNear(n, rank);
/** Put the meshes of the near file into a copy of the first file's scene, each under its own node and on the copy's own bones. Returns the new meshes: set their material, shadows and visibility. */
export function fit(root: Object3D, g: any): any[] {
  const to = new Map<string, any>(), out: any[] = []; let like: any = null; root.traverse((o: any) => { if (o.userData.at !== undefined && !to.has(o.userData.at)) to.set(o.userData.at, o); if (o.isSkinnedMesh) like ??= o; });
  g?.scene.traverse((q: any) => { if (!q.isMesh) return; const own = q.userData.at !== undefined ? q : q.parent, home = to.get(own.userData.at); if (!home) return; let m: any;
    if (q.isSkinnedMesh) { m = new SkinnedMesh(q.geometry, q.material); const bones = q.skeleton.bones.map(b => to.get(b.userData.at)); m.bind(like && bones.every((b, i) => b === like.skeleton.bones[i]) ? like.skeleton : new Skeleton(bones, q.skeleton.boneInverses), q.bindMatrix); like = m; } else m = new Mesh(q.geometry, q.material);
    m.name = own.name; home.add(m); out.push(m); }); return out;
}
/** Have the shaders of new meshes built before they are seen (render/still.ts). Await it before the meshes join their level. */
export async function warm(list: any[]) {
  if (!S) return; const who = list.map(m => [m.material].flat()[0]?.userData.who).find(Boolean);
  /* a person waits for what all people share and for his own pictures. As long as he waited for those of the whole town he stood there up to ten seconds without a face after a start */
  const here = () => Promise.all([...coming].filter(([, id]) => !who || /^people-/.test(id) && (!/near-/.test(id) || id.includes(who + '/') || id.includes(who + '.'))).map(([p]) => p.catch(() => 0)));
  await here(); await turn(); await parade(S.scene, list, true); /* his own pictures may be asked for only when he is first drawn (render/people.ts, own) */ if (who) await here();
}

// ---------- pictures
const bitmap = async (url: string, size?: [number, number]) => { const b: any = await unpack(url, size); b.from = url; return b as ImageBitmap; };
const show = (t: Texture, b: ImageBitmap) => { /* one that nobody has drawn yet would keep its pixels: 17 MB for the largest */ (t.image as any)?.close?.(); t.image = b; t.onUpdate = () => { b.close(); t.onUpdate = null; }; t.needsUpdate = true; };
/** The ground first, then walls and what is seen close by; people's cloth and the rest after. */
const FIRST = ['setts', 'asphalt', 'slabs', 'granite', 'limestone', 'ashlar', 'plaster', 'grunge.webp', 'signs.webp', 'posters.webp', 'paintedWood', 'people-skin', 'people-drape'], order = (id: string) => { if (/^people-(near-|eyes)/.test(id)) return 3; /* a face somebody already stands in front of */ const i = FIRST.indexOf(id.split('/')[0]); return i < 0 ? 30 : 4 + i * 2; };
/** Fill a texture from public/tex. A small picture comes first, stretched to the full size: the full one is then written into the same texture on the graphics chip, and nothing that is recorded has to be recorded again. */
export function picture(t: Texture, id: string) { const p = fill(t, id); coming.set(p, id); p.finally(() => coming.delete(p)).catch(() => {}); return p; }
async function fill(t: Texture, id: string) {
  const size = (await index).tex[id]; if (!size) return false; const b = await bitmap(BASE + 'tex/' + id, size); t.dispose(); show(t, b); if (PLAY && riding) await send(t, /^people-/.test(id));
  later(id, order(id), () => bitmap('/tex/' + id), f => { show(t, f); return send(t); }); return true;
}
/** pictures on their way to the graphics chip, and one of them in each frame: three or four large ones at once halt the ride for a tenth of a second */
const coming = new Map<Promise<any>, string>(), queued: (() => void)[] = []; let sending = false; /** soon: before all that wait already */ const send = (t: Texture, soon = false) => new Promise<void>((done, fail) => { const job = () => { try { S.renderer.initTexture(t); done(); } catch (e) { fail(e); } }; if (soon) queued.unshift(job); else queued.push(job); if (!sending) { sending = true; (async () => { while (queued.length) { await frame(); queued.shift()!(); } sending = false; })(); } });
