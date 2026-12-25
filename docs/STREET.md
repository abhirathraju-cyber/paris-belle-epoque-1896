# Street and café props

Made by scripts in `tools/assets/street/`. Origin on the ground, front to -Z, metres, unless noted. Every prop is one node with one primitive per material. LODs are separate nodes: `name`, `name_L1`, `name_L2` (café ware, inside and trade stop at `_L1`). Numbers are triangles per LOD.

**All together 15.3 MB against a budget of 7.** Column 2.7, trees 3.1, café 2.0, street 5.0, atlases 2.4. Load `column_names`, the ware and the trade goods late.

## Rebuild
`tools/assets/street/run.sh cafe.py | furniture.py [lamps street trade plates] | wallace.py`; `trees.sh`; `posters.py`, `signs.py` (Python). Column: `run.sh column.py`, then `node tools/pack-glb.mjs artifacts/street/column_all.glb public/models/column.glb --pos 13 --nrm 7 --uv 7`. Look: `shots.sh out.jpg cols width -- file.glb node:az:el:dist:x,y,z`.

## Things to know
- **Atlas orientation.** The runtime's `tex()` leaves flipY on, so faces using `signs`, `posters` and `leaves` are exported with v turned over (`flipv.py`). Do not also set flipY to false for these. The rects in the JSON files count from the top left of the image.
- `signs` needs alpha: `opacityNode = texture.a`, transparent. `printed()` is opaque today, so letters on the awnings get dark boxes. `signs_mr.webp`: G roughness, B metalness.
- Materials the runtime does not have yet: `posters` (opaque atlas, `printed('posters')`), `veg` (vertex colour only, both sides, roughness .5).
- UV0 is plain metres; `surface()` divides by the set size.
- Water in the carafe and siphon is `glass`; wine, beer, coffee and absinthe are `liquid`.
- `lampglass` and `flame` are separate nodes so they can be drawn last and switched on at dusk.

## Column: `column.glb`
Turn +71.5° about Y. `column` 157k/42k/7.8k; `column_names` 35k (near only, hide past 100 m); `column_genie` 22k/6k/1.6k at y 46.02; `column_railing` 15.8k/3.1k/1k, one 18° sector, 20 about Y; `column_railing_gate` 23k/8.3k/1.4k replaces one sector. 50.33 m to the torch, base radius 9.05, railing radius 14.9.
Bearing and plan from OpenStreetMap, height from French Wikipedia (the English page says 47 m), the rest scaled from Baldus's photograph of about 1860. Inferred: the lion faces west; surnames are of the period, not the real roll; rear inscription.

## Café
`cafe_terrace.glb`: table_round (.6 across, .72 high) 4.3k/1.7k/.7k, table_square (1.0 x .58) 4.5k/1.4k/.5k, table_wood 1.7k/.4k/.1k, chair_bent (Thonet no. 14, .93) 5.2k/1.5k/.7k, chair_iron 3.3k/.9k/.5k, stool_straw 1.7k/.5k/.2k.
`cafe_ware.glb` (origin at its foot; marble top is y .723): saucer, saucer_25, saucers, wine_glass, bock, absinthe, coffee_cup, coffee_glass, carafe, siphon, ashtray, matches, tray, menu, newspaper_stick, newspaper_flat, bottle_wine, bottle_liqueur, bottle_absinthe, bottle_clear. 0.02k to 4.5k near, .02k to 1.7k far.
`cafe_awning.glb`: awning_cafe (4 m, CAFÉ DU PONT-LEVIS), awning_grey (4 m) 9k/2.3k/1.8k, awning_plain (3 m) 6.6k/1.7k/1.3k. Origin at the wall on the ground; roller 3.05 m up, front bar 2.32 m up. 1.75 m out (plain 1.4).
`cafe_inside.glb`: counter (3 m) 11.6k/1.1k, backbar (3 m; shelves at y .905, 1.287, 1.642, 1.982) 10.7k/.9k, bottles_a 9.5k/2.8k, bottles_b 8.4k/2.4k, mirror, banquette (1.8 m), rack, gas_pendant (origin at the ceiling, flames at x ±.32, y about -.68).

## Lamps: `street_lamps.glb`
Each has `_glass` and `_flame`. Flame points from the origin:

| Node | Flame | Triangles |
|---|---|---|
| lamp_street (round lantern) | 0, 3.5, 0 | 12.5k/4.5k/1.4k |
| lamp_rue (square lantern) | 0, 3.5, 0 | 9.6k/3.2k/1.2k |
| lamp_square | 0, 4.401, 0 | 11k/4.2k/1.8k |
| lamp_multi (five flames) | 0, 5.312, 0 and ±.467, 4.509, ±.467 | 32k/15k/5.5k |
| lamp_wall (origin on the wall) | 0, .665, -.78 | 7.5k/2.9k/1.3k |

## Street
`street_street.glb`: morris (5.12 high) 11.4k/3.6k/2.4k, kiosk (4.49) 13.5k/4.1k/2.2k, urinal (3.44) 6.4k/2.3k/.8k, bench (Davioud, double, 2.35 long) 7.5k/1.1k/.4k, tree_grille (2.04 across, flush, hole .57) 6.8k/2.9k/12, tree_corset (1.76) 3k/1.6k/1k, hoarding (2.42 x 2.55) 5.9k/1k/.4k.
`street_wallace.glb`: wallace 60k/16.6k/7.5k, 2.98 high on its granite kerb. After a photograph of the Place de la République, 1898 (Musée Carnavalet). It is a hero piece: place one, not many.
`street_trade.glb`: barrel, barrel_small, crate, basket_cabbage, basket_carrots, basket_cherries, asparagus, sack, broom, bucket, shutter, shutters_stacked. Kerb pieces have their top at y 0 and must be set at pavement height: flush_box, drain (1.2 m, mouth to the gutter), kerb_1m.
`street_plates.glb` (origin on the wall, plate centre), `plate_` + saint_antoine, place_bastille, place_bastille_11, place_bastille_12, beaumarchais, henri_iv, de_la_bastille, charenton, lyon, bd_bastille, faubourg, roquette, tournelles. .6k each, no LOD.

## Trees
`trees_plane_a` (9 m), `_plane_b` (11), `_plane_c` (13), `trees_chestnut_a` (11; in the files, but no tree at this corner uses it yet). The GLBs hold only wood: near, `_L1`, `_L2`, nodes without the `trees_` prefix. UV1: x sway phase, y stiffness (1 trunk, 0 tip). Vertex alpha is occlusion, not opacity.
Foliage: `trees_leaves.bin` (172 kB, gzip) stores leafy shoots, one row each (foot, turn, length, tone, light, phase, stiffness, kind), 2,700 to 5,200 a tree. `src/world/trees.ts` gives every shoot its 11 to 16 overlapping leaves at load: about 35,000, 52,000 and 69,000 leaves on the three planes. Levels by distance from the walked line, in the same file: to 9 m all leaves, to 70 m 65 in 100, to 140 m 6, beyond 2; the leaves kept are made larger. All of it is 3.5 million triangles in 18 meshes. The material is `leaves()` in `src/render/materials.ts`. Rebuild with `tools/assets/street/trees.sh` (`geo` keeps the leaf pictures).
Leaf size: grown London plane leaves are 15 to 18 cm long and 20 to 25 cm wide, stalk 5 to 10 cm ([NC State Extension](https://plants.ces.ncsu.edu/plants/platanus-hispanica/)); horse chestnut has 5 to 7 leaflets of 13 to 30 cm ([Wikipedia](https://en.wikipedia.org/wiki/Aesculus_hippocastanum)). Neither gives a size for late May. Ours are smaller, plane blades 5 to 14 cm wide and leaflets 13 to 18 cm, for shoots still growing on pruned street trees: **inferred**.

## Atlases in `public/tex`
`posters.webp` + `posters.json`: 22 real posters, 1893 to spring 1896, and 7 invented bills (`notice_*`). `signs.webp`, `signs_mr.webp`, `signs.json`: 107 invented signs, plates, labels and papers, with `wm`, `hm` (metres), style and gilt. `leaves.webp`, `leaves.json`. Sources: `docs/credits.d/street-posters.json`.

## Inferred
Sizes of most posters, menu prices, prop dimensions scaled by eye from photographs, colours of awnings and shutters, lettering of the street plates, and which props stood at this corner. The month of the Chat Noir poster is not verified.

## Known faults
Column capital leaves simplified and the Génie too smooth. Trees: overlapping leaves of one shoot run together into a soft patch nearer than about 12 m, and wind softens them further; crowns are alike in outline; seen from below against a bright sky the heart of the crown is still very dark; bark plain, no collars where limbs join. Caryatid robes are plainer than the bronze-green originals, dolphins on the dome are plain ribs. Poster scans are small, soft closer than about 1 m. `chair_bent_L1` is visibly angular nearer than about 4 m. Leaf shimmer and level changes not tested on a moving ride.
