# Textures

Made by `tools/tex`. Photographs from Poly Haven and ambientCG (CC0, listed in `docs/credits.d/textures.json`) supply the grain; layouts, joints, wear and soot are generated.

```
PY=python3
$PY -I tools/tex/fetch.py            # sources into raw/tex (about 660 MB, not in git)
$PY tools/tex/build.py [set ...]     # sets into public/tex, then sets.json
tools/tex/look.sh NAME 3 setts plaster:w iron:b litter:g    # Blender renders into artifacts/tex/NAME.jpg
```

## Files
`public/tex/<set>/{c,n,r}.webp`, and `<set>/half/` at 512 (256 for the 512 sets). c colour, sRGB. n normal, +Y up, true slope for the stated size. r: R occlusion, G roughness, B height 0..1 over `height` metres. `sets.json`: `size` metres per tile, `sizeV` if the tile is not square (bark), `height`, `albedo` (mean, linear), `metal`, sizes in KB.

| Set | Size m | px | Albedo | Rough. | Height mm | KB |
|---|---|---|---|---|---|---|
| ashlar | 4.2 | 2048 | 0.27 | 0.86 | 9 | 951 |
| asphalt | 3.0 | 1024 | 0.15 | 0.81 | 9 | 277 |
| bark | 1.1 x 2.2 | 1024 | 0.2 | 0.86 | 6 | 184 |
| brickRed | 2.76 | 1024 | 0.13 | 0.89 | 12 | 448 |
| brickSlim | 2.64 | 1024 | 0.125 | 0.89 | 11 | 513 |
| bronze | 1.5 | 1024 | 0.085 | 0.56 | 2 | 259 |
| cane | 0.12 | 1024 | 0.3 | 0.42 | 2 | 326 |
| canvas | 1.08 | 1024 | 0.58 | 0.88 | 1 | 183 |
| cotton | 0.27 | 512 | 0.6 | 0.86 | 1 | 64 |
| gilt | 0.5 | 512 | 0.644 | 0.33 | 2 | 55 |
| granite | 1.0 | 1024 | 0.24 | 0.74 | 5 | 559 |
| grass | 1.6 | 1024 | 0.078 | 0.85 | 9 | 526 |
| gravel | 2.0 | 1024 | 0.27 | 0.92 | 20 | 465 |
| iron | 1.0 | 1024 | 0.55 | 0.42 | 3 | 189 |
| leather | 0.4 | 512 | 0.5 | 0.51 | 4 | 81 |
| limestone | 2.0 | 1024 | 0.29 | 0.87 | 3 | 348 |
| litter | 2.0 | 1024 | 0.066 | 0.82 | 45 | 227 |
| marble | 1.2 | 1024 | 0.6 | 0.24 | 0 | 320 |
| oak | 1.0 | 1024 | 0.135 | 0.49 | 2 | 172 |
| paintedWood | 1.0 | 1024 | 0.6 | 0.45 | 3 | 325 |
| plaster | 3.0 | 1024 | 0.42 | 0.89 | 12 | 261 |
| setts | 3.2 | 2048 | 0.15 | 0.73 | 30 | 2061 |
| slabs | 3.6 | 1024 | 0.2 | 0.74 | 20 | 326 |
| slate | 1.76 | 1024 | 0.11 | 0.58 | 13 | 158 |
| straw | 1.6 | 1024 | 0.26 | 0.82 | 10 | 971 |
| tile | 1.76 | 1024 | 0.11 | 0.87 | 32 | 301 |
| wicker | 0.5 | 1024 | 0.19 | 0.58 | 6 | 242 |
| woodblock | 1.92 | 1024 | 0.085 | 0.78 | 26 | 380 |
| wool | 0.25 | 512 | 0.5 | 0.93 | 2 | 73 |
| zinc | 1.95 | 1024 | 0.3 | 0.52 | 43 | 83 |
| zincPlain | 1.95 | 1024 | 0.3 | 0.52 | 10 | 77 |

Loose files: `grunge.webp` (R streaks down, G blotches, B speckle, A leak stains hanging from a hard top edge; 0 clean, 1 dirty; about 4 m), `clouds.webp` (2048 x 1024, square pixels, tiles both ways: R Perlin-Worley shape, G detail, B cirrus), `water_n.webp` (512, 4 m, wind towards +u), `bluenoise.png` (128, three independent channels, lossless; sample nearest). Load all four as linear data. `grunge.half.webp` and `clouds.half.webp` are half size.

## Using them
- **Direction.** Courses of setts, woodblock and slabs run along u: map u across the road. Walls, wood grain, zinc battens and streaks: v is up.
- **Alpha in c.** `paintedWood` and `iron`: 1 is paint, falling to .15 on bare wood or rust, so tint with `mix(tex, tex * tint, a)`. `cane`, `straw`, `litter`: coverage. Load with `premultiplyAlpha: 'none'` (also grunge), or low alpha spoils the colour.
- **Neutral sets** (tint sets the colour): paintedWood, iron, wool, cotton, canvas, leather.
- **litter** is a 4 x 4 atlas of 0.5 m decals; names in `cells`, row 0 at the top.
- **zinc** has battens every 65 cm and sheet laps; `zincPlain` has neither, for dormers, flashings and modelled battens.
- **granite**, **limestone** have no joints: kerb stones and mouldings are geometry. Offset the UV per stone.
- Walls are deliberately even. Stains, soot and splashback belong to grunge and vertex alpha, where they have a cause.

## Checked against period photographs
`artifacts/tex/compare.jpg`. Place de la Bastille about 1900 and 1910, Rue Saint-Antoine 1914: plaster is almost featureless, ashlar joints hardly show, and paving is paler, dustier and flatter than modern cobble scans, with joints choked with sand. Contrast of plaster, limestone and ashlar was lowered and sett joints filled for that reason.

## Inferred, not sourced
Sett size (12 to 13 cm courses, 14 to 21 cm stones), wood block size (8 cm by about 19 cm), 65 cm zinc bays, 35 cm ashlar courses, brick sizes.

## Weak ones
- woodblock: reads as dark brick at a distance; end grain shows only close up. No close period photograph to check it against.
- litter: the leaves, wheel smear and bark flakes are drawn, not photographed. Fresh dung is passable from the saddle, not close up.
- grass: fine as ground colour, needs blades near the camera.
- gilt: depends wholly on good reflections; looks like khaki paint without them.
- asphalt: patch outlines repeat every 3 m when seen from above. Break up with grunge G.
- slate and tile: flat texture only; the eaves edge needs geometry.
