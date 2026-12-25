#!/bin/bash
# run.sh x.py [args] : a Blender script, without a window
f=$1; shift; cd "$(dirname "$0")/../../.." || exit 1; true
/Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 --python "tools/assets/life/$f" -- "$@" 2>&1 </dev/null | grep -E "NODE|EXPORT|Error|error|Traceback|File \"|^ +\w" | grep -v "tbbmalloc\|INFO"
