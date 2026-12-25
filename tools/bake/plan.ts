/** Plan of any part of the play area with house ids, for choosing by hand: npx tsx tools/bake/plan.ts out.png x0 z0 x1 z1 pixels-per-metre [old map underneath] */
import { readFileSync } from 'node:fs'; import { Plan } from './draw.ts'; import { area, centroid, lerp } from './geo.ts';
const [,,out,x0,z0,x1,z1,k,under]=process.argv; const box=[+x0,+z0,+x1,+z1]; const {buildings}=JSON.parse(readFileSync('data/plots.json','utf8'));const streets=JSON.parse(readFileSync('data/streets.json','utf8'));
const p=new Plan(box,+k); if(under)p.map(under); const o=under?'fill-opacity=".2"':'';const C:any={1:'#d9a08c',2:'#e8c79a',3:'#efe3ae'};
const list=buildings.filter((b:any)=>b.rings[0].some((q:any)=>q[0]>box[0]-5&&q[0]<box[2]+5&&q[1]>box[1]-5&&q[1]<box[3]+5));
for(const b of list)p.poly(b.rings,`fill="${b.status==='replaced'?'#a9bfe6':b.status==='restored'?'#a5d6a0':C[b.period]}" ${o} stroke="#555" stroke-width=".8"`);
for(const b of list){const r=b.rings[0];for(const f of b.fronts)p.line([r[f[0]],r[(f[0]+1)%r.length]],'stroke="#c00" stroke-width="2"');}
if(+k>=4)for(const b of list){const r=b.rings[0],c=centroid(r);if(Math.abs(area(r))>45){p.text(c,b.id.replace(/^75000|^7500/,''),10);p.text([c[0],c[1]+12/+k],`${b.eave.toFixed(0)}m ${b.y.toFixed(1)}`,9,'fill="#555"');}for(const f of b.fronts)if(f[1]>4){const m=lerp(r[f[0]],r[(f[0]+1)%r.length],.5);p.text(m as any,f[1].toFixed(1),9,'fill="#c00"');}}
for(const s of streets){p.line(s.line,'stroke="#06c" stroke-width="1" stroke-dasharray="8 6"');}
p.grid(50);await p.save(out);console.log(list.length)
