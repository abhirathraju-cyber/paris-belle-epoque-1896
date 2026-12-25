#!/bin/bash
# portrait.sh out.jpg name clip seconds : figure from the front, figure from behind, and the head close up, side by side
S=${TMPDIR:-/tmp}/po$$; mkdir -p $S; D=$(dirname "$0")
"$D/shot.sh" $S/a.jpg "V.clear(); await V.clips('/models/people-clips.glb'); await V.load('/models/people-$2.glb',{as:'w',ry:-.4}); V.pose('w','$3',$4); await V.view(0,1.2,-3.4,0,.92,0,34)" > /dev/null
"$D/shot.sh" $S/b.jpg "V.A.w.o.rotation.y=2.5; await V.draw()" > /dev/null
"$D/shot.sh" $S/c.jpg "V.A.w.o.rotation.y=-.45; V.A.w.o.updateMatrixWorld(true); const h=V.A.w.o.getObjectByName('head').getWorldPosition(new V.THREE.Vector3()); await V.view(h.x,h.y+.04,h.z-1.5,h.x,h.y+.0,h.z,24)" > /dev/null
python3 -c "
from PIL import Image
a=[Image.open('$S/%s.jpg'%k) for k in 'abc']; s=Image.new('RGB',(2100,1000)); s.paste(a[0].crop((450,0,1050,1000)),(0,0)); s.paste(a[1].crop((450,0,1050,1000)),(600,0)); s.paste(a[2].crop((300,0,1200,1000)),(1200,0)); s.save('$1',quality=88)"; rm -r $S
