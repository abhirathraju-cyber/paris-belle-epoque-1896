#!/bin/bash
# shot.sh out.jpg 'js using V' : run code in the open viewer page, then save a picture
curl -s --data-binary "const n=log.length; const r=await page.evaluate(async()=>{const V=window.V; $2 ; return await V.draw()}); await wait(250); await page.evaluate(()=>V.draw()); await page.screenshot({path:'$1',type:'jpeg',quality:90}); return [r,...log.slice(n).slice(0,6)]" localhost:${PORT:-5232}
