# Inside the Temple du Marais (M3)

Temple Sainte-Marie, 17 rue Saint-Antoine. François Mansart, 1632 to 1634; Reformed church since 1802. Asked for by the maker: near enough to today's interior, with liberties, lived in and moving. Models are made by `tools/assets/temple/` into `raw/m3/`.

## What is known
C = certain, L = likely, I = inferred or a liberty. Sources: `docs/SOURCES.md`, Temple du Marais, inside.

| Thing | | |
|---|---|---|
| Round room, about 13 m across; oval chancel to the south, two shallow oval chapels, porch and organ loft to the north, small round chapels on the diagonals | C | Lèbe-Sigun's plan with scale (Carnavalet), plan of Mansart's office (BnF) |
| Curved steps up to the chancel and both chapels | C | both plans |
| Corinthian pilasters, four great arches, garlands over them, heavy cornice with brackets, ribbed dome with four windows, eight cartouches of words ("Gloria in excelsis Deo", "et in terra pax hominibus bonae voluntatis"), lantern | C | photographs of today; stonework is of the 1630s |
| Oval second dome over the chancel, lit from hidden windows | C | photographs |
| Oak pulpit with sounding board and curved stair, to the right as one faces the chancel, by the diagonal door | L | photograph of today; its age not found |
| Marble table with open Bible; text "Gloire à Dieu dans l'Église par Jésus-Christ" on the chancel wall | L | photographs; the table is older, the text's date not found |
| Organ by Merklin, 1895, in the loft on oak columns: one year old in the game | L | English Wikipedia only; a second source is wanted |
| Straw-seated chairs and oak benches, a number board for psalms, gas brackets, stove | I | ordinary fittings of the time |
| Many candles burning on a weekday, open all day | I | liberty asked for by the maker: Reformed churches were plain, and mostly shut between services |
| Heights: cornice at 9 to 10.6 m, dome to 17 m, lantern to 20 m | I | read off photographs and the outside as built in the game |

The bright flower painting on the pilasters today is modern: left out, bare painted stone.

People sit or stand to pray here, heads bowed; they do not kneel, cross themselves or light candles to saints. The candles are therefore light to read by: on the table, the pulpit, and iron stands by the benches.

## The room
Frame: origin at the middle of the round room, floor y = 0, walking in looks to -Z.
- **Architecture** one mesh, made in Blender from the plan. **Its light is baked in Blender too, twice**: daylight through dome, lantern and chancel windows; and candles with gas. The game mixes the two by the hour, so soft bounced light costs nothing.
- **Furniture** in a second file, instanced. **Flames, shafts of sun with dust, window glare** are drawn live. Shafts turn with the real sun: south and west windows only.
- It stands apart from the street, 60 m below it, and the city is not drawn meanwhile: the old outer walls would otherwise cut through it, and the frame gets cheaper.

## Life
| Who | What | When |
|---|---|---|
| 5 to 7 people | sit reading a psalm book, bowed in prayer, one standing at the back with hat in hand | thinning out after 20:00 |
| Sexton | sweeps from the steps towards the door, stops, leans on the broom | 8 to 10, 14 to 16 |
| His wife | goes round with a taper; candles light one after another | from 18:00 |
| Organist | practises, starts again after a mistake | 11 to 12, 17 to 18:30 |
| The rider | cap off indoors, sits down, reads the open Bible, lights a candle, climbs no pulpit | always |

Sound wanted from the sound agent: street cut to a murmur when the inner door shuts; steps on stone with about 4 s of echo; organ practice, soft flue stops, public-domain psalm tunes (Genevan Psalter); whispers; page; broom; chair scrape; candle; door thud.

## Way in
Steps and front stay as they are (`kit/landmark.ts`). At the door, "Push the door" (E); the right leaf opens on a dark wooden porch; two steps in, the picture dims for a third of a second while the outer door falls shut behind, then the padded inner door opens on the room. Leaving is the same backwards. Open 8:00 to 21:00 (I), else "Closed. Opens at eight." The bicycle stays at the foot of the steps. Needs from others: a real leaf in `landmark.ts` instead of the painted one, and solids that let the rider up the steps (`world/kerbside.ts`).

## Order
1. Room and baked light, looked at empty. 2. Furniture and flames. 3. People. 4. Shafts and dust. 5. Door, prompts, hours, sound events. 6. Speed, then move the files to `public/`.

## State, 23 December
Finished for the public game, and switched off until the maker says yes. On the dev server it is there with `?temple` (or `?m3`). It has its own switch, `TEMPLE` in `src/world/areas.ts`; the rest of the bigger map stays with `M3`.

**To put it into a build:** `tools/assets/temple/public.sh on && VITE_TEMPLE=1 npm run build`. The first copies eleven files from `raw/m3/` to `public/models/temple/` (12.1 MB, 8.7 MB compressed); `public.sh off` takes them away. Without the variable the build holds nothing of the Temple (tested both ways). The files are fetched when the rider is within 45 m of the door, not before. The bundler does not follow a switch through another file: `(import.meta.env.DEV || import.meta.env.VITE_TEMPLE) && TEMPLE` is spelled out where each `import()` is.

What one can do: up the steps, through the door, down the aisle, sit in a pew, stand up, light a candle, read the Bible, out again. `tools/play.mjs` does it with the keys (in, walk, sit, stand, out) when the build has the Temple.

Code: `src/game/rooms/temple-door.ts` (way in, what the rider does), `temple-front.ts` (door leaves, board), `temple.ts` (room, light, collision), `temple-life.ts` (people), `temple-bible.ts` (the page); steps and landing in `src/kit/landmark.ts`.

- **Outside:** old dark green paint, rubbed to the wood at the foot and round the iron ring; landing of cut stone with open joints; steps greyer towards the pavement; a painted board with the hours. That the door was green, the wording of the board and its hours (service on Sunday at 10, prayer on Thursday at 5, open from 8 to 21) are inferred.
- **People:** clips `raw/m3/temple_clips.glb` for praying, reading, the organ, sweeping and the taper; men without hats, `raw/m3/people-bare-*.glb`; the rider's own hair, `raw/m3/near-rider-hair.glb`, seen in here only (all made by the people's scripts, docs/PEOPLE.md). The candle woman begins anew each time the rider comes in, from 16:30.
- Passers-by cannot use the steps; the sexton makes room; the street is not drawn from inside. 16.7 ms a frame by day and in the evening (M-series Mac, 1440 x 810).

Not done: one stretch of hours a day for each person.

Make it: `tools/assets/temple/run.sh bake 160 1024` (5 to 12 minutes), then with the Python of CLAUDE.md `light.py` and after it `slim.py` (two lights in one attribute, unused coordinates out), then `node tools/pack-glb.mjs raw/m3/temple_slim.glb raw/m3/temple.glb --pos 13 --nrm 7 --uv 11 --simplify "work=.8"`: 3.4 MB, 2.0 MB compressed. The dev server reads `temple.glb`, `light_day.webp`, `light_gas.webp`, `light_grid.bin`, `places.json` from `/raw/m3/`; a build reads them from `public/models/temple/` (`FILES` in `temple.ts`).
