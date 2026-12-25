#!/bin/bash
# run.sh x.py [args]   run a Blender script headless, quiet
f=$1; shift; cd "$(dirname "$0")/../../.." || exit 1
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python "tools/assets/street/$f" -- "$@" 2>&1 </dev/null | grep -E "NODE|EXPORT|RENDER|Error|error|Traceback|File \"|^ +\w|CPU|SAY" | grep -v "tbbmalloc\|INFO"
