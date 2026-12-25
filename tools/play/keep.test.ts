/** npx tsx tools/play/keep.test.ts : storage that works, is full, is blocked, holds rubbish */
import assert from 'node:assert/strict'; import { keep } from '../../src/game/keep.ts';
const G = globalThis as any, store = new Map<string, string>(); const set = (o: any) => Object.defineProperty(G, 'localStorage', { value: o, configurable: true });
set({ getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => { if (v.length > 60) throw new Error('full'); store.set(k, v); } });
const a = keep<string[]>('t', []); a.value = ['x']; assert.equal(a.save(), true); assert.deepEqual(keep<string[]>('t', []).value, ['x']); a.value = Array(40).fill('long'); assert.equal(a.save(), false); assert.deepEqual(keep<string[]>('t', []).value, ['x'], 'what was there stays');
store.set('paris-1896-bad', '{'); assert.deepEqual(keep('bad', [1]).value, [1]);
Object.defineProperty(G, 'localStorage', { get() { throw new Error('blocked'); }, configurable: true }); const b = keep('t', [2]); assert.deepEqual(b.value, [2]); assert.equal(b.save(), false); console.log('keep: ok');
