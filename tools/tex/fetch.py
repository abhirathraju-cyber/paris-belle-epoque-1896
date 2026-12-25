"""Downloads the CC0 sources of build.py into raw/tex/<id>/{d.jpg,h.png,r.jpg} and writes docs/credits.d/textures.json.
  PY -I tools/tex/fetch.py [ids...]      P:<poly haven id>  A:<ambientCG id>"""
import sys, os, json, subprocess, zipfile, re
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); RAW = ROOT + '/raw/tex'
SRC = {
 'P:cobblestone_05': 'setts', 'P:cobblestone_square': 'setts', 'P:cobblestone_floor_08': 'setts', 'P:cobblestone_01': 'setts', 'P:square_cobblestone': 'setts',
 'P:sandy_gravel': 'joints, gravel', 'P:gravelly_sand': 'joints, sand', 'P:dirt': 'dung, joints', 'P:granite_tile_03': 'granite', 'P:rectangular_paving': 'slab footway', 'P:stone_pavers': 'slab footway',
 'P:clean_asphalt': 'asphalt', 'P:asphalt_04': 'asphalt', 'P:asphalt_02': 'asphalt cracks', 'P:bitumen': 'asphalt',
 'P:white_plaster_02': 'limestone, plaster', 'P:grey_plaster': 'limestone, plaster', 'P:grey_plaster_02': 'plaster', 'P:worn_plaster_wall': 'plaster', 'P:beige_wall_002': 'limestone', 'P:large_sandstone_blocks': 'limestone', 'P:sandstone_cracks': 'limestone',
 'P:brick_wall_006': 'brick', 'P:large_red_bricks': 'brick', 'P:medieval_red_brick': 'brick', 'P:brick_wall_09': 'brick', 'P:roof_slates_03': 'slate', 'P:clay_roof_tiles_03': 'tile',
 'P:wood_planks_grey': 'wood', 'P:green_metal_rust': 'iron', 'P:rust_coarse_01': 'iron rust', 'P:oak_veneer_01': 'oak', 'P:caban': 'wool', 'P:poly_wool_herringbone': 'wool', 'P:rough_linen': 'cotton, canvas', 'P:brown_leather': 'leather',
 'P:bark_platanus': 'bark', 'P:japanese_sycamore': 'bark', 'P:leafy_grass': 'grass', 'P:sparse_grass': 'grass', 'P:gravel_floor_02': 'gravel', 'P:stadium_limestone_gravel_floor': 'gravel',
 'A:PavingStones046': 'setts', 'A:PavingStones070': 'setts', 'A:Plaster007': 'plaster', 'A:Plaster006': 'plaster', 'A:PaintedPlaster017': 'plaster cracks', 'A:Concrete034': 'limestone', 'A:Metal015': 'bronze', 'A:Metal017': 'bronze', 'A:PaintedMetal006': 'iron chips',
 'A:Marble012': 'marble', 'A:Wicker010A': 'wicker', 'A:Gravel039': 'gravel', 'A:Grass004': 'grass',
}
def curl(u, o=None):
    r = subprocess.run(['curl', '-sSfL', '-m', '110', '--retry', '2', '-A', 'texture-fetch'] + (['-o', o] if o else []) + [u], capture_output=True)
    if r.returncode: raise RuntimeError(u + ' ' + r.stderr.decode()[:200])
    return r.stdout
def one(k):
    s, i = k.split(':'); d = f'{RAW}/{i}'
    try:
        if os.path.exists(d + '/meta.json'): return k, 'have'
        os.makedirs(d, exist_ok=True)
        if s == 'P':
            f = json.loads(curl(f'https://api.polyhaven.com/files/{i}')); inf = json.loads(curl(f'https://api.polyhaven.com/info/{i}'))
            for m, e, o in (('Diffuse', 'jpg', 'd.jpg'), ('Displacement', 'png', 'h.png'), ('Rough', 'jpg', 'r.jpg')):
                q = next((v for n, v in f.items() if n.lower() == m.lower()), None) or next(v for n, v in f.items() if m[:4].lower() in n.lower())
                curl(q['2k'][e]['url'], f'{d}/{o}')
            meta = {'dim': inf.get('dimensions'), 'authors': list(inf['authors']), 'name': inf['name'], 'url': f'https://polyhaven.com/a/{i}'}
        else:
            z = d + '/z.zip'; curl(f'https://ambientcg.com/get?file={i}_2K-PNG.zip', z)
            with zipfile.ZipFile(z) as a:
                for n in a.namelist():
                    m = re.search(r'_(Color|Displacement|Roughness|Metalness)\.png$', n)
                    if m: open(f"{d}/{ {'Color': 'd', 'Displacement': 'h', 'Roughness': 'r', 'Metalness': 'm'}[m[1]] }.png", 'wb').write(a.read(n))
            os.remove(z); meta = {'dim': None, 'authors': ['ambientCG (Lennart Demes)'], 'name': i, 'url': f'https://ambientcg.com/a/{i}'}
        json.dump(meta, open(d + '/meta.json', 'w')); return k, 'ok'
    except Exception as e: return k, 'FAIL ' + str(e)[:200]
if __name__ == '__main__':
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(one, sys.argv[1:] or SRC): print(*r, flush=True)
    out = []
    for k, use in SRC.items():
        p = f"{RAW}/{k[2:]}/meta.json"
        if os.path.exists(p): m = json.load(open(p)); out.append({'item': m['name'], 'author': ', '.join(m['authors']), 'licence': 'CC0 1.0', 'url': m['url'], 'use': 'textures: ' + use})
    json.dump(out, open(ROOT + '/docs/credits.d/textures.json', 'w'), indent=1, ensure_ascii=False)
