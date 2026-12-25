#!/bin/bash
# tools/tex/look.sh NAME cols set[:kind]...   renders and joins into artifacts/tex/NAME.jpg
set -e; R=$(cd "$(dirname "$0")/../.." && pwd); n=$1; c=$2; shift 2
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python "$R/tools/tex/preview.py" -- "$n" "$@" > "$R/raw/tex/prev_$n.log" 2>&1 || { tail -20 "$R/raw/tex/prev_$n.log"; exit 1; }
python3 -c "
import json,subprocess,sys;f=json.load(open('$R/raw/tex/prev/list_$n.json'))[1];subprocess.run([sys.executable,'$R/tools/tex/sheet.py','$R/artifacts/tex/$n.jpg','$c',*f],check=True)"
