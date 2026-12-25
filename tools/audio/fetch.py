"""Gets the open recordings that cuts.py works from into raw/audio (not in git). python3 -I tools/audio/fetch.py . The lists are sources.json and sources-m3.json; every file is on archive.org, whose metadata names author and licence."""
import json, os, subprocess, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.dirname(os.path.dirname(HERE)) + '/raw/audio/'
os.makedirs(RAW, exist_ok=True)
for f in sorted({f for j in ("sources", "sources-m3") for l in json.load(open(HERE + "/" + j + ".json")).values() for f in l}):
    if os.path.exists(RAW + f): continue
    item, name = f.split('__', 1); url = 'https://archive.org/download/' + item + '/' + urllib.parse.quote(name.replace('__', '/'))
    print(f, subprocess.run(['curl', '-sfL', '--retry', '3', '-o', RAW + f, url]).returncode)
