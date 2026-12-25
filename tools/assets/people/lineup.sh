#!/bin/bash
# lineup.sh out.jpg name:clip:seconds ... : front three-quarter and back view of several people, two rows
S=${TMPDIR:-/tmp}/lu$$; mkdir -p $S; out=$1; shift; D=$(dirname "$0"); js="V.clear(); await V.clips('/models/people-clips.glb');"; i=0; n=$#; ps=""
for a in "$@"; do IFS=: read p c t <<< "$a"; js="$js await V.load('/models/people-$p.glb',{as:'q$i',x:(($n-1)/2-$i)*.92}); V.pose('q$i','$c',$t);"; ps="$ps q$i"; i=$((i+1)); done
"$D/shot.sh" $S/a.jpg "$js for(const k in V.A) V.A[k].o.rotation.y=-.35; await V.view(0,1.35,-6.2,0,.90,0,$((n*8+4)))"
"$D/shot.sh" $S/b.jpg "for(const k in V.A) V.A[k].o.rotation.y=2.7; await V.draw()"
python3 -c "
from PIL import Image; import sys
a=[Image.open(f'$S/{k}.jpg') for k in 'ab']; h=int(1500*min(1,2.35/$n/.92*.62+.12)); h=min(1000,h); t=(1000-h)//2; s=Image.new('RGB',(1500,2*h)); [s.paste(im.crop((0,t,1500,t+h)),(0,i*h)) for i,im in enumerate(a)]; s.save('$out',quality=88)"; rm -r $S
