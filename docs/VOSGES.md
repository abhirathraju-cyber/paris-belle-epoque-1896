# Place des Vosges, Tuesday 26 May 1896

Built by hand: `src/world/square.ts` (plan, pure numbers), `src/kit/pavilion.ts` (the houses), `src/world/vosges.ts` (garden, statue, fountains, railing), `tools/assets/places/` (Louis XIII). **C** certain, **L** likely, **I** inferred.

## Plan
The square's own measure: u along the south side, v north, turned 15° from the grid (`sq`, `unsq` in `src/world/loop.ts`). 141.3 m by 140.7 m between fronts, after the APUR outlines (C). Four rows of nine pavilions, 36 in all; streets leave at the two north corners; the way in from the south is through the Pavillon du Roi. Behind each pavilion's 9.6 m the old plot goes on as an ordinary house (depth I).

## Houses
| What we show | Conf. | From |
|---|---|---|
| Two storeys over an arcade, four arches to a house, steep slate roof to each house with dormers | C | Atget 1898 and 1900-01; geneawiki |
| Red brick with pale stone quoins and window frames; on many houses the brick is plaster painted as brick, and worn | C that it is so on many, I which ones | Lonely Planet; Atget's plates are black and white |
| Royal pavilion on the south side taller, three arches below | C | Atget, from Rue de Birague and from the square |
| Walk behind the arches vaulted, with ribs on square piers, stone slabs, hanging lanterns | C | Atget, inside view, August 1898 |
| Which shops stood in the arcades and all their names | I | invented |
| Soot, streaks, shutters, blinds house by house | I | general look of Atget's plates |

## Garden
| What we show | Conf. | From |
|---|---|---|
| Iron railing round the garden, gas lamps on the pavement outside it | C | Atget 1900-01 |
| Four fountains of two basins with lions' heads, by Cortot | C | Atget; Wikipedia |
| Louis XIII on horseback in white marble, by Dupaty and Cortot, set up 4 November 1829: Roman dress, laurel over long hair, right arm held out, reins in the left hand, cloak, tree trunk under the horse | C | the inscription; photographs of the statue on Wikimedia Commons (category Statue of Louis XIII, Place des Vosges) |
| Its pedestal with steps, an iron railing on a kerb round it, gas lamps by the corners of the railing, an open clearing with double benches | C; sizes L, from proportions | photograph of the 1890s, BnF Recueil btv1b8432432v; drawings D.13323, D.13324, Paris Musées |
| Trees thick round the statue, clipped rows at the edge | L | view from above, 1900-10 |
| Limes in the rows, chestnuts in the middle | L | limes planted 1783 (Wikipedia); today's trees are of 1976 and prove nothing |
| Open ways through the trees towards the statue on four sides and from the north-east walk; worn lawn edges, daisies | I | made so that he can be seen |
| Exact tree places, lawns, flower beds, benches, gates, railing pattern | I | |

## Walkers
`tools/bake/paths.ts` writes the arcades, arches, gates, garden paths and stand points (`arcade`, `bench`, `fountain`, `statue`) into `src/world/net.json`.

## Weak
The statue: MakeHuman's CC0 body and our own cab horse posed by their bones, cloth let fall over them, all fused (`horse.mjs`, `king.py`, `louis13.py`, then `touch.py`). It was judged against photographs, not measured; the face is soft and the off fore hoof was set by hand. The iron guards of young trees in the photograph of the 1890s are missing. Every plain pavilion has the same skeleton; only colour, plaster, dormers and shops differ. The view from above is after 1900.

## Pictures used
All public domain or CC0, on Wikimedia Commons, kept in `raw/vosges/` (not in git, not shipped). Atget, Bibliothèque nationale: btv1b10517791k and btv1b105177832 (August 1898), btv1b10517779b (1900-01), btv1b10517785z, btv1b105177995, btv1b10517795c. Rol 1913, btv1b6926143c. Paris Musées: 2016.0.146 (1900-10), PH4607 (1922), PH16911.
Text, read only as search results: fr.geneawiki.com "Place des Vosges"; lonelyplanet.com; Wikipedia "Place des Vosges".
