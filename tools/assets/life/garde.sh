#!/bin/bash
# garde.sh [garde|ligne] : the sentry of the bigger map, or a soldier of the line, see garde.py
W=${1:-garde}
cd "$(dirname "$0")/../../.."; true; mkdir -p raw/m3 artifacts/people/raw; PYTHONDONTWRITEBYTECODE=1 /Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 --python tools/assets/life/garde.py -- near-$W > artifacts/life/$W.log 2>&1 || { tail -15 artifacts/life/$W.log; exit 1; }
python3 -c "
import numpy as np; from PIL import Image
i = Image.fromarray(np.load('artifacts/people/raw/drape-near-$W.npy')); i.resize((1024, 1024), 3).save('raw/m3/drape-$W.webp', quality=80, method=6)"
# the folds of his clothes lie in raw/m3, but his skin is the policeman's: name it so
python3 -c "
import struct
p = 'artifacts/people/raw/near-$W.glb'; d = open(p, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = d[20:20 + n].rstrip(b' ').replace(b'skinhdf@../../../raw/m3/drape-$W', b'skinhdf@near-policeman'); j += b' ' * (-len(j) % 4); r = d[20 + n:]
open(p, 'wb').write(d[:8] + struct.pack('<II', 20 + len(j) + len(r), len(j)) + d[16:20] + j + r)"
NEAR=17000 SKIN=46000 node tools/assets/people/pack.mjs artifacts/people/raw/near-$W.glb raw/m3/people-$W.glb; grep BUILT artifacts/life/$W.log
