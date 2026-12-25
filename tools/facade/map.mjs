// node tools/facade/map.mjs radius cx cz : plan of src/world/city.json with ids and eaves -> artifacts/facade/map.jpg
import fs from 'node:fs'; import sharp from 'sharp';
const j=JSON.parse(fs.readFileSync('src/world/city.json'));const R=+process.argv[2]||230,cx=+process.argv[3]||0,cz=+process.argv[4]||0,S=1800/(2*R),X=x=>((x-cx+R)*S).toFixed(1),Z=z=>((z-cz+R)*S).toFixed(1);
let s='<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1800"><rect width="1800" height="1800" fill="#eee"/>';
for(const k of j.kerbs){const p=k.line||k.ring||k;s+=`<polyline points="${p.map(q=>X(q[0])+','+Z(q[1])).join(' ')}" fill="none" stroke="#99a" stroke-width="1"/>`}
const col={kept:'#cba',lowered:'#ad9',replaced:'#e99',added:'#9bd'};const stat=[...new Set(j.buildings.map(b=>b.status))];const pal=['#d8c8a8','#e8a0a0','#a0c8e8','#a8d8a0','#d0a0e0','#eee090'];
for(const b of j.buildings){for(const r of b.rings)s+=`<polygon points="${r.map(q=>X(q[0])+','+Z(q[1])).join(' ')}" fill="${pal[stat.indexOf(b.status)]}" stroke="#666" stroke-width=".7"/>`;const r=b.rings[0];for(const f of b.fronts){const i=typeof f==='number'?f:f.edge??f.i;const a=r[i],c=r[(i+1)%r.length];if(a&&c)s+=`<line x1="${X(a[0])}" y1="${Z(a[1])}" x2="${X(c[0])}" y2="${Z(c[1])}" stroke="#c00" stroke-width="3"/>`}
if(b.fronts.length)s+=`<text x="${X(r.reduce((s,p)=>s+p[0],0)/r.length)}" y="${Z(r.reduce((s,p)=>s+p[1],0)/r.length)}" font-size="11" text-anchor="middle" fill="#003">${b.id.slice(-6)} ${b.eave}</text>`}
for(const t of j.streets){const m=t.line[t.line.length>>1];s+=`<text x="${X(m[0])}" y="${Z(m[1])}" font-size="13" fill="#070">${t.name}</text>`}
s+=`<circle cx="${X(0)}" cy="${Z(0)}" r="14" fill="#080"/><text x="10" y="20" font-size="16">${stat.map((q,i)=>q+pal[i]).join(' ')}</text></svg>`;await sharp(Buffer.from(s)).jpeg().toFile('artifacts/facade/map.jpg');
