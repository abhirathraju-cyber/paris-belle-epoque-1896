# The map data

How the map of Tuesday 26 May 1896 was made, and how far to trust it. `npm run bake` (about a minute) runs `tools/bake/bake.ts`; `npx tsx tools/bake/corner.ts` makes the corner by the column. `node tools/fetch-apur.mjs` and `node tools/fetch-map.mjs <job>` fetch the raw data into `data/raw/` (not in git). Look at it on `greybox.html` (P: colours by what was changed).

## Frame
Metres, `[x, z]`: +X east, -Z grid north, +Y up. Origin: centre of the July Column, Lambert-93 E 653 708.82, N 6 861 643.46; y = 0 is 36.5 m above sea level (IGN69). True north lies 0.46° east of -Z. Code: `src/world/origin.ts`.

## Files
| File | What |
|---|---|
| `data/plots.json` | 8,255 buildings of the play area: outline, base `y`, `eave` and `ridge` (above y), storeys, roof, period (1 before 1800, 2 1801-50, 3 1851-96), `status`, `conf`, note, street fronts `[edge, length, street]` |
| `src/world/city.json` | the same within 260 m of the column, with kerbs, trees and streets |
| `data/streets.json` | centre lines, names, rough width between fronts |
| `public/world/` | grey-box, 5.4 MB: `far.bin` (whole town, simplified; ground, water, bridges, skyline), `near_*.bin` (256 m packs of 64 m tiles), `trees.bin`, `ground.webp` (1 m a pixel), `manifest.json`, `streets.json`. Format: `src/world/tiles.ts` |

## Sources
| Source | Used for | Licence |
|---|---|---|
| APUR, Emprise bâtie Paris | outlines, period, year, heights, roof shape | ODbL |
| APUR: cadastral plots, blocks, pavements, water, roads | plots, ground, streets | ODbL |
| Ville de Paris, Les arbres | trees | ODbL |
| OpenStreetMap | street lines and spelling, monuments | ODbL |
| Vasserot, Atlas (1810-36), APUR's joined sheets | lost blocks and streets | looked at and traced, not shipped |
| IGN: 1901 État-major sheet, 1906 sheet, air photographs 1950-65 | checking, Gare de Vincennes | looked at and traced, not shipped |

ODbL asks for the attribution and that a published changed database stays under ODbL: this applies to `data/*.json` and `public/world`. Credits: `docs/credits.d/data.json`.

## What was changed (play area: the brief's boundary and everything within 300 m of the column)
| | Buildings |
|---|---|
| kept, of the period | 6,499 (120 of them undated, judged by height, size and neighbours) |
| lowered: a storey added lately was taken off | 20 |
| modern, replaced on the same outline with the height and period of its neighbours | 947 |
| vanished, put back | 789 |
| removed: small modern or undated 202, on cleared sites 88, slabs 23, in the water 1 | 314 |

- **Put back:** Beaubourg and the Quartier de l'Horloge, the blocks north of Saint-Merri, unhealthy block 16 (Saint-Gervais to Saint-Paul), the Gare de Vincennes on the opera site, the Temple market pavilions.
- **Water:** the canal is open from the Rue du Faubourg-du-Temple towards the boundary (now Boulevard Jules-Ferry); no marina hut; quays without the expressway.
- **Names:** modern squares and streets named later are dropped; Boulevard de la Contrescarpe (Boulevard de la Bastille since 1898) and Rue Daval (its west part is Rue du Pasteur-Wagner since 1925) were checked, see below.
- **Trees:** today's city trees, kept only on boulevards, avenues, quays, squares and in gardens.

Sources for names: [Boulevard de la Bastille](https://en.wikipedia.org/wiki/Boulevard_de_la_Bastille), [Commission du Vieux Paris, 6 October 1898](https://fr.wikisource.org/wiki/Commission_du_Vieux_Paris/6_octobre_1898), [Rue du Pasteur-Wagner](https://fr.wikipedia.org/wiki/Rue_du_Pasteur-Wagner). Temple market, part pulled down in 1905: [Carreau du Temple](https://fr.wikipedia.org/wiki/Carreau_du_Temple). Read through search summaries, not page by page.

## How it was checked
- Projection against known values; the column on the 1950 photograph sits on 0,0.
- Outlines and restored blocks lie on Vasserot's streets by eye (`artifacts/greybox/plans-against-maps.jpg`). No offset was measured.
- The 1901 sheet is too coarse and lies some 70-85 m off here: it confirms the layout only. The 1906 sheet is about 20 m off.

## Doubts
**Invented or inferred**
- Plots, heights and roofs in all restored blocks. The block outlines are Vasserot's, sixty years older than our date: anything rebuilt between 1836 and 1896 is missed.
- Replaced buildings: the modern outline is kept, so where several old plots were joined the front is too long. Large ones are capped at 13 m.
- Roof heights, from APUR's median and highest points; ridge lines run along the longest street front. Roofs of churches and monuments are plain house roofs: towers are only on the skyline list.
- Gare de Vincennes: outline from the 1950 photograph, heights guessed. Goods shed: date guessed.
- The north end of the Arsenal basin (z about 96), the place of the vault openings, the low quays.
- Kerbs: from usual pavement widths, not surveyed. Traffic islands, kiosks and trees on the square itself are not known.
- Everything outside the baked far city (x -2304 to 768, z -2304 to 1280), out to 3.8 km: `src/world/horizon.ts` makes up plain blocks, with the Seine and the hills roughly in place. Seen only from above the roofs. Until the far city has been fetched it also stands in for it.
- Trees of the Place des Vosges and of Boulevard Beaumarchais (places inferred).
- `far.bin` still holds an old, misplaced dome of Saint-Paul; `src/world/distance.ts` leaves it out. It goes at the next `npm run bake`.

**Not verified**
- Most 1896 names in `NAMES` and the pairing of names with the lost Beaubourg streets come from memory: Rue de Bondy, des Marais, Albouy, de l'Entrepôt, d'Angoulême, des Juifs, Rue de Béarn for Rue Roger-Verlomme. Check them before painting street plates.
- 75 street fronts have no name.
- Rue Beaubourg stands at Vasserot's width (1810-36); what was cut from it before 1896 is not known.
- Caserne des Célestins (1895-1901): shown finished. The long building on Boulevard Bourdon and the Préfecture site use today's outlines.
- Street widths are measured by ray and wrong at crossings and squares.

**Known wrong, outside the boundary**
- Les Halles shows today's shapes, not Baltard's pavilions. The Left Bank and the islands have APUR's outlines with only automatic corrections.
