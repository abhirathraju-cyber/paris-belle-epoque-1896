#!/bin/bash
# clipsheet.sh out.jpg person view(front|side|34) clip... : six phases of each clip in a row
S=${TMPDIR:-/tmp}/cs$$; mkdir -p $S; out=$1; who=$2; ang=$3; shift 3; D=$(dirname "$0"); n=0; F=""
"$D/shot.sh" $S/x.jpg "V.clear(); await V.clips('/models/people-clips.glb'); for(let i=0;i<6;i++) await V.load('/models/people-$who.glb',{x:(2.5-i)*.98,as:'p'+i}); if('$HANG') for(let i=0;i<6;i++) await V.hang('p'+i,'/models/people-$HANG.glb')" > /dev/null
for c in "$@"; do "$D/shot.sh" $S/$n.jpg "for(let i=0;i<6;i++){V.A['p'+i].o.rotation.y={front:0,side:-1.45,'34':-.7,back:2.6}['$ang']; V.pose('p'+i,'$c',window.D?.['$c']??i/6*V.dur('$c'));} await V.view(0,1.25,-7.4,0,.86,0,27)" | grep -i err; F="$F $S/$n.jpg"; n=$((n+1)); done
python3 - $out $F <<'P'
import sys; from PIL import Image
ims=[Image.open(f).crop((0,130,1500,840)).resize((1200,568)) for f in sys.argv[2:]]; c=1 if len(ims)<3 else 2; r=-(-len(ims)//c); s=Image.new('RGB',(1200*c,568*r)); [s.paste(i,(k%c*1200,k//c*568)) for k,i in enumerate(ims)]; s.save(sys.argv[1],quality=86)
P
rm -r $S
