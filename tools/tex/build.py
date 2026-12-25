"""Builds the texture sets of public/tex from raw/tex (tools/tex/fetch.py) and noise.
  PY tools/tex/build.py [names...]     without names: everything, in parallel. See docs/TEXTURES.md."""
import sys, subprocess, json, glob, os
from concurrent.futures import ThreadPoolExecutor
import sets_ground, sets_wall, sets_small, sets_extra
ALL = {}
for m in (sets_ground, sets_wall, sets_small, sets_extra): ALL.update(m.SETS)
def index():
    from lib import RAW, OUT
    d = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(RAW + '/meta/*.json'))}
    open(OUT + '/sets.json', 'w').write('{\n' + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in d.items()) + '\n}\n'); print('total KB full', sum(sum(v['kb']) for v in d.values()), 'half', sum(sum(v.get('halfKb', [])) for v in d.values()))
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 1 and a[0] != 'index': ALL[a[0]]()
    elif a != ['index']:
        def run(n): r = subprocess.run([sys.executable, __file__, n], capture_output=True, text=True); print(r.stdout.strip() or n, r.stderr.strip()[-600:], flush=True)
        with ThreadPoolExecutor(5) as ex: list(ex.map(run, a or ALL))
    index()
