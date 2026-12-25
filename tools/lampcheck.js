// Leaves and trunks near every lamp of the ride, counted:  curl --data-binary @tools/lampcheck.js 127.0.0.1:<port of tools/drive.mjs>
log.length=0;await page.goto('http://localhost:5196/?play&at=-70,-14,1.3&t=13&hold&off=sound',{waitUntil:'commit'});for(let i=0;i<400;i++){if(await page.evaluate(()=>window.__p?.playing).catch(()=>0))break;await wait(200)}
return page.evaluate(async()=>{
 let b=await (await fetch('/models/trees_leaves.bin')).arrayBuffer();if(new Uint8Array(b,0,2)[0]===0x1f)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const n=new DataView(b).getUint32(0,true),head=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))),base=4+n;
 const kinds=['plane_a','plane_b','plane_c','chestnut_a'],sh=kinds.map(k=>{const h=head[k],p=new Uint16Array(b,base+h.at,h.n*3),o=[];for(let i=0;i<h.n;i++)o.push([0,1,2].map(a=>h.lo[a]+(h.hi[a]-h.lo[a])*p[i+a*h.n]/65535));return o});
 const noise=n=>{const s=Math.sin(n*91.7)*43758.5;return s-Math.floor(s)};
 const data=(await import('/src/world/city.json')).default,{streetTrees}=await import('/src/world/setting.ts'),{GREEN}=await import('/src/world/square.ts');

 const B=await import('/src/world/bastille.ts');const rings=(await B.ground()).rings;const L=[...streetTrees(data.trees,rings,data.gardens[0].ring),...GREEN];
 const pts=[];L.forEach((t,i)=>{const [x,z]=t.p,k=/chest/i.test(t.species)?3:[1,2,2,1,0][Math.floor(noise(i)*5)],s=(.92+noise(i+99)*.2)*(t.size??1),a=noise(i+50)*6.28;pts.push({x,z,k,s,c:Math.cos(a),n:Math.sin(a)})});
 const near=(x,y,z,r)=>{let c=0;for(const t of pts){if(Math.hypot(t.x-x,t.z-z)>6)continue;const X=(x-t.x)/t.s,Z=(z-t.z)/t.s,Y=(y-.15)/t.s,lx=X*t.c-Z*t.n,lz=X*t.n+Z*t.c,q=(r/t.s)**2;for(const p of sh[t.k])if((p[0]-lx)**2+(p[1]-Y)**2+(p[2]-lz)**2<q)c++}return c};
 const LL=__p.lamps.all.map((l,i)=>{const [x,y,z]=l.p.at;return{i,x:+x.toFixed(1),y,z:+z.toFixed(1),n:near(x,y+.15,z,.7),m:near(x,y+.15,z,1.3),trunk:+Math.min(99,...pts.map(t=>Math.hypot(t.x-x,t.z-z))).toFixed(1)}});
 return {trees:pts.length,street:pts.filter(t=>t.s>.8).length,touch:LL.filter(l=>l.n>0).length,near:LL.filter(l=>l.m>0).length,trunks:LL.filter(l=>l.trunk<2).length,worst:LL.sort((a,b)=>b.n-a.n).slice(0,45).map(l=>Object.values(l).join(' '))}})