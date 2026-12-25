/** Look at the raw data over an old map: tsx tools/bake/look.ts out.jpg em1901|vasserot|ign1906|verniquet|none x0 z0 x1 z1 pxPerMetre [b][g] */
import {Plan} from './draw.ts';import{l93ToLocal}from'../../src/world/origin.ts';import{readFileSync}from'fs';
const [out,map,x0,z0,x1,z1,ppm,mode='']=process.argv.slice(2);const p=new Plan([+x0,+z0,+x1,+z1],+ppm);if(map!='none')p.map(map);
const J=(f:string)=>JSON.parse(readFileSync('data/raw/'+f,'utf8')),loc=(r:any)=>r.map((c:any)=>l93ToLocal(c[0],c[1]));
const polys=(g:any)=>g.type=='Polygon'?[g.coordinates]:g.coordinates;
const col:any={1:'#b03030',2:'#e08030',3:'#d8c020'};
if(mode.includes('b'))for(const f of J('apur.json')){const q=f.properties,late=!(q.c_perconst in col)||(q.an_const>1896);for(const rs of polys(f.geometry)){const L=rs.map(loc);const c=L[0][0];if(c[0]<+x0-80||c[0]>+x1+80||c[1]<+z0-80||c[1]>+z1+80)continue;p.poly(L,`fill="${late?(q.c_perconst==99?'#a0a':'#2060ff'):col[q.c_perconst]}" fill-opacity="${map=='none'?.7:late?.45:.12}" stroke="#222" stroke-width="${map=='none'?.4:.6}"`)}}
if(mode.includes('g'))p.grid(+ppm>=1.5?100:+ppm<.45?250:100);
await p.save(out);console.log(p.W,p.H)
