// Wikimedia Commons reference photographs. One request at a time, maxlag, generic User-Agent.
//   node tools/refs.mjs subcats "Category:Place de la Bastille"      list subcategories and file counts
//   node tools/refs.mjs find out.json [max] "cat:Name" "words" ...    collect candidates (metadata only)
//   node tools/refs.mjs get picks.json                               download picks: [{title, street, proves, tag?, shot? (year)}]
//   node tools/refs.mjs drop file.jpg ...                            delete files and their index entries
import { mkdir, readFile, writeFile, rm, rmdir, stat } from 'node:fs/promises'; import { existsSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const API = 'https://commons.wikimedia.org/w/api.php', UA = 'paris-refs/1.0', INDEX = 'reference/index.json';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const json = async (p, d) => existsSync(p) ? JSON.parse(await readFile(p, 'utf8')) : d;
// Several agents run this at once, so requests share one lock and one "wait until" time: Commons sees one polite client.
const LOCK = join(tmpdir(), 'paris-refs.lock'), hold = url => join(tmpdir(), `paris-refs.until-${new URL(url).host}`);
async function locked(fn, gap, HOLD) {
  for (;;) { const w = +(await readFile(HOLD, 'utf8').catch(() => 0)) - Date.now(); if (w > 0) { await sleep(w); continue; } try { await mkdir(LOCK); break; } catch { const s = await stat(LOCK).catch(() => null); if (s && Date.now() - s.mtimeMs > 90000) await rmdir(LOCK).catch(() => {}); await sleep(200 + Math.random() * 300); } }
  try { const r = await fn(); await sleep(gap); return r; } finally { await rmdir(LOCK).catch(() => {}); }
}
async function req(url, n = 0) {
  const r = await locked(async () => {
    try { const r = await fetch(url, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(40000) }); if (r.status === 429 || r.status >= 500) await writeFile(hold(url), String(Date.now() + 1000 * Math.max(+r.headers.get('retry-after') || 0, 10 * (n + 1)) + 1000)); return { ok: r.ok, status: r.status, body: r.ok ? Buffer.from(await r.arrayBuffer()) : null }; } catch (e) { return { status: 599, error: e }; }
  }, url.startsWith(API) ? 1000 : 700, hold(url));
  if (r.ok) return r; if ((r.status === 429 || r.status >= 500) && n < 10) return req(url, n + 1); throw new Error(`${r.status} ${url}`);
}
async function api(p, n = 0) {
  const j = JSON.parse((await req(`${API}?${new URLSearchParams({ format: 'json', formatversion: '2', maxlag: '5', ...p })}`)).body);
  if ((j.error?.code === 'maxlag' || /busy/.test(j.error?.info)) && n < 6) { await sleep(5000 * (n + 1)); return api(p, n + 1); }
  if (j.error) throw new Error(j.error.info); return j;
}
const text = h => (h || '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#0?39;|&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
const info = { prop: 'imageinfo', iiprop: 'url|size|mime|extmetadata', iiurlwidth: '1280', iiextmetadatalanguage: 'en' };
function row(p) {
  const i = p.imageinfo?.[0]; if (!i || !/image\/(jpeg|png|tiff)/.test(i.mime)) return null; const m = i.extmetadata || {}, v = k => text(m[k]?.value);
  const date = v('DateTimeOriginal'), desc = v('ImageDescription').slice(0, 400);
  const year = +((date.match(/1[789]\d\d|20\d\d/) || (p.title + ' ' + desc).match(/\b1[789]\d\d\b/) || [])[0]) || null;
  return { title: p.title, page: i.descriptionurl, thumb: i.thumburl || i.url, w: i.width, h: i.height, author: v('Artist').slice(0, 160), date, year, licence: v('LicenseShortName'), desc, gps: m.GPSLatitude ? [+m.GPSLatitude.value, +m.GPSLongitude.value] : null };
}
async function find(q, max) {
  const cat = q.startsWith('cat:'), out = []; let cont = {};
  do {
    const g = cat ? { generator: 'categorymembers', gcmtitle: 'Category:' + q.slice(4), gcmtype: 'file', gcmlimit: '50' } : { generator: 'search', gsrsearch: q, gsrnamespace: '6', gsrlimit: '50' };
    const j = await api({ action: 'query', ...g, ...info, ...cont }); out.push(...(j.query?.pages || []).map(row).filter(Boolean).map(r => ({ ...r, q }))); cont = j.continue;
  } while (cont && out.length < max); return out.slice(0, max);
}
const slug = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/^file:/, '').replace(/\.\w+$/, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').replace(/^(.{54}).{4,}(.{14})$/, '$1-$2').replace(/-+/g, '-');
const [cmd, ...a] = process.argv.slice(2);
if (cmd === 'subcats') for (const c of a) {
  let cont = {}; do { const j = await api({ action: 'query', generator: 'categorymembers', gcmtitle: c, gcmtype: 'subcat', gcmlimit: '200', prop: 'categoryinfo', ...cont }); for (const p of j.query?.pages || []) console.log(p.categoryinfo?.files ?? 0, p.categoryinfo?.subcats ?? 0, p.title); cont = j.continue; } while (cont);
} else if (cmd === 'find') {
  const out = a.shift(), max = /^\d+$/.test(a[0]) ? +a.shift() : 100, all = new Map((await json(out, [])).map(r => [r.title, r]));
  for (const q of a) { let r; try { r = await find(q, max); } catch (e) { console.log('FAIL', q, e.message); continue; } let n = 0; for (const x of r) if (!all.has(x.title)) { all.set(x.title, x); n++; } console.log(r.length, 'found', n, 'new', q); await writeFile(out, JSON.stringify([...all.values()], null, 1)); }
  await writeFile(out, JSON.stringify([...all.values()], null, 1));
} else if (cmd === 'get') {
  const picks = await json(a[0], []), index = await json(INDEX, []), have = new Set(index.map(e => e.page)), byTitle = new Map(picks.map(p => [p.title, p]));
  const titles = picks.map(p => p.title);
  for (let k = 0; k < titles.length; k += 25) {
    // a pick that carries its own metadata (from "find") needs no second API call
    const part = titles.slice(k, k + 25), bare = part.filter(t => !byTitle.get(t).thumb), found = bare.length ? (await api({ action: 'query', titles: bare.join('|'), ...info })).query.pages.map(row) : [];
    for (const r of [...part.map(t => byTitle.get(t)).filter(p => p.thumb), ...found]) {
      const pick = r && byTitle.get(r.title); if (!pick || have.has(r.page)) continue;
      const dir = `reference/${pick.street}`, y = pick.shot ?? r.year, file = `${dir}/${y || 'nd'}-${slug(r.title)}.jpg`; await mkdir(dir, { recursive: true });
      try { await writeFile(file, (await req(r.thumb)).body); } catch (e) { console.log('FAIL', r.title, e.message); continue; }
      index.splice(0, Infinity, ...(await json(INDEX, [])).filter(e => e.page !== r.page)); // two runs may overlap: add to what is on disk now
      index.push({ file, page: r.page, title: r.title.replace(/^File:/, ''), author: r.author, year: y, date: r.date, licence: r.licence, street: pick.street, proves: pick.proves || '', tag: pick.tag || (y > 1950 ? 'modern' : 'period'), desc: r.desc, gps: r.gps });
      have.add(r.page); await writeFile(INDEX, JSON.stringify(index, null, 1)); await sleep(400);
    }
    console.log(Math.min(k + 25, titles.length), '/', titles.length, 'index', index.length);
  }
} else if (cmd === 'drop') {
  const s = new Set(a); for (const f of s) await rm(f, { force: true }); await writeFile(INDEX, JSON.stringify((await json(INDEX, [])).filter(e => !s.has(e.file)), null, 1));
} else console.log('subcats | find | get | drop');
