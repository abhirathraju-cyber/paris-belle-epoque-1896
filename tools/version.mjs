// After vite build: gives every data folder in dist a name with the hash of what it holds (/tex/ -> /tex-1a2b3c4d/), and writes those names into the code. Then all of it can be kept for a year by browsers, and a new build is seen at once.
import { createHash } from 'node:crypto'; import { existsSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
const D = 'dist', FOLDERS = ['tex', 'models', 'stage', 'world', 'light', 'audio', 'raw'], walk = d => readdirSync(d).sort().flatMap(f => statSync(join(d, f)).isDirectory() ? walk(join(d, f)) : [join(d, f)]);
rmSync(join(D, 'greybox.html'), { force: true }); const names = {};
for (const f of FOLDERS) { const h = createHash('sha1'); for (const p of walk(join(D, f))) h.update(p).update(readFileSync(p)); names[f] = `${f}-${h.digest('hex').slice(0, 8)}`; renameSync(join(D, f), join(D, names[f])); }
const found = Object.fromEntries(FOLDERS.map(f => [f, 0])), re = new RegExp('(["\'`])/(' + FOLDERS.join('|') + ')/', 'g');
for (const p of walk(join(D, 'assets')).filter(p => p.endsWith('.js'))) { const s = readFileSync(p, 'utf8'), t = s.replace(re, (_, q, f) => { found[f]++; return `${q}/${names[f]}/`; }).replaceAll('../../raw/', () => { found.raw++; return `../../${names.raw}/`; }); if (t !== s) writeFileSync(p, t); }
// the code has changed, so its files need new names too: otherwise a browser would keep the old ones
const code = walk(join(D, 'assets')), v = createHash('sha1'); for (const p of code) v.update(readFileSync(p)); const A = `assets-${v.digest('hex').slice(0, 8)}`; for (const p of [...code.filter(p => /\.(js|css)$/.test(p)), join(D, 'index.html')]) { const s = readFileSync(p, 'utf8'), t = s.replaceAll('assets/', A + '/'); if (t !== s) writeFileSync(p, t); } renameSync(join(D, 'assets'), join(D, A));
const none = FOLDERS.filter(f => !found[f]); if (none.length || !existsSync(join(D, A))) { console.error('never asked for:', none); process.exit(1); } console.log(Object.values(names).join(' '), A, found);
// two models name their cloth pictures inside the file, by the plain address
import { cpSync, mkdirSync } from 'node:fs'; mkdirSync(join(D, 'raw/m3'), { recursive: true }); for (const f of ['drape-garde.webp', 'drape-ligne.webp']) cpSync(join(D, names.raw, 'm3', f), join(D, 'raw/m3', f));
