# Façade kit

`src/kit` builds Paris houses of before 1896. Pure functions: the same spec, seed and level give the same mesh. No browser or three.js except in `three.ts`.

```ts
building(spec, seed, lod) // -> { meshes, instances, rooms, signs, anchors, soots, triangles }
partMesh(name)            // one instanced part, e.g. 'leaf:3:60:200' (rows, cm, cm); a trailing R on the kind = mirrored
toThree(builts, { material, window, signs? }) // one mesh per material, one InstancedMesh per part
cornerBuildings()         // src/world/corner.ts: the houses round the Bastille, from src/world/city.json
```

## Output
- `meshes`: uv in metres; colour RGB = linear tint, A = 255 clean to low = sooted. At levels 0 and 1 the wall's weather is a painted map (below) and A only holds undersides, tops and reveals; at level 2 A holds it all. Stone tints are a share of clean stone (about .5), one tone to a house, from lately scraped to nearly black.
- `soots`: one map for each front (`soot.ts`; soot and rust, 7 cm a pixel at level 0, 14 cm at level 1), painted from that front's own ledges: near-black packed under them, fingers of uneven length below, washed strips off the ends of sills and hoods, runs only in patches, where a joint or gutter would leak; whatever stands out more than 7 cm (cornices, hoods, sills, pilasters) is left out of the map and stays paler, washed by rain; rust under guard fixings, balconies and shutter hinges. `soil` on a mesh = metres along, metres up, map number. `sootsheet.ts` packs all maps on one 4096 x 2048 texture at run time (no files), read by the `..._sooted` materials.
- `instances`: matrices (16 floats) and tints (rgb, a = grime).
- `rooms`: panes with a room behind. `room` = id, width, height, kind (0 dwelling, 1 shop, 2 café, 3 stair; +8 = open hole, no reflection). `drape` = curtain kind (0 none, 1 net, 2 side, 3 drawn, 4 blind), amount, warmth.
- `signs`: lettering, painted by `SignSheet` on one 4096 canvas in our own drawn capitals (`letters.ts`: `sans`, `latin` = wedge serif, `slab`). No font files. At LOD 2 only on houses marked `lettered` (across the square) and on painted gables.
- `anchors`: awning, table, lamp, door, pot: world point, plan normal, width.

## Levels
0: everything, bevels, goods in windows. 1: recessed openings, plain mouldings, far rails and pots. 2: massing, with window frames, hoods, sills, shopfronts and blinds as flat pieces. 1 also has goods or a drawn blind in its shop windows, flat, just in front of the glass. Whole corner: 3.4 M triangles (1.5, 1.4, .5). Farther still, `src/world/distance.ts` paints windows, balconies, dormers and shops on plain masses, gives each 14 m of street its own tone, and stands stacks and pots on the roofs, all merged into one mesh for each 320 m square.

A house with an `entresol` shop and no `groundH` gets a ground floor of 5.9 m (`src/world/corner.ts`), and all its shops take the half-storey, so that no blind hangs lower than about 3 m.

## Blinds
Material `awning`: one sheet, lit through from behind. uv = metres across, 20 + metres down the slope, 40 + metres down the valance (which stirs in the wind). Seams every .78 m. Each shop rolls its blind up at its closing hour and lets it down between 6.9 and 7.8 in the morning (`src/kit/hours.ts`, `src/world/blinds.ts`); cafes and wine shops leave theirs out (hours inferred). The blind's attribute `roll` holds the closing hour.

## Bare walls and washing
Painted words stay legible: long ones on wide walls, one short word on narrow ones, smoke and rubble as soft patches. Washing hangs only over a balcony rail or a window's own rail between open shutters.

## Spec
`poly` in plan (either winding), one `edge` per side: `street`, `party` or `yard`. A street edge can fix its `units` (shop, cafe, door, porte, window, arch, blank), `bays`, `plate`, `number`, `boards` (gilt bands by storey), `crest` (free-standing roof letters), `stacks` (chimneys across the roof), `bow` (iron bow windows), `dome`. A unit can have an `entresol` (glazed half-storey under the same dark front) or a `marquee` (low zinc-roofed front) with a `parapet` for the name. `dormer`: flat or arched; a storey can have `pilasters`. Anything left out is chosen by the seed. Three or more short street edges that turn a corner become one curved front. Types: old, stone18, restoration, haussmann, late, shed.

## Evidence
- Phares de la Bastille. **Bands, from the 1896 poster**: two black bands right across front and corners, yellow capitals nearly filling them and running almost without a break: "VETEMENTS SUR MESURE VETEMENTS DE TRAVAIL" over "HABILLEMENTS POUR HOMMES ET ENFANTS", "DRAPERIE" over "BONNETERIE" on the Rue de la Bastille corner (no accents, as drawn). On the other corner only "...LERIE" and "...IE" show: CHAPELLERIE and CHEMISERIE are inferred, and so is all wording on the side streets. The photograph of about 1910 and Atget's of 1912 show the lower band still there with "HABILLE(MEN)TS", but no upper band; the poster is followed as the only view of 1896.
- **Its domes**: poster and photographs (1910, 1912, 1926) agree on two domes of one size, so both have a radius of 4.1 m. The tall glazed lanterns follow the photographs, not the poster, which draws them smaller (that they were so tall in 1896 is inferred). **Roof sign**: letters free between the domes and clear of the chimneys as in the poster; the photographs show stacks just behind the letters, so ours are kept low and set back, which is a compromise.
- Also from the poster: 8 bays, glazed half-storey, greyer first floor, small names over the shop windows ("(ARTIC)LES DE VOYAGE", "CORDONNERIE"; the others inferred). From 1910: pediments, long upper balcony, corner arches. From 1926 and today: flat dormers, round windows at the foot of the domes. Inferred: paint colours, plain blinds.
- 1 Boulevard Beaumarchais: long balconies and flat dormers after the photograph of about 1910; shutters, hoods and soot inferred.
- "Au Canon": low front, parapet, name, model gun and plain blinds are seen in 1910-12; inferred for 1896. Storeys, balconies and dome after the building today, nearly black stone after Atget's view of 1912. All its lettering other than the name is invented.
- Blinds are mostly plain canvas, as in the photographs of about 1890 and 1910; the few striped ones are inferred. Sign letters: mostly wedge serif, some slab and some without serifs, after street photographs of 1893-95.
- Roof letters are dark: black on the 1896 poster, dark against the sky in the photograph of about 1910.
- Far side, after the Photochrom of about 1890-1900 in `reference/place-bastille/` (public domain). Read there: E. Binguet's black gable with pale letters ("Pierre Boyer" and "successeur" above and below the name are uncertain readings), a yellow gable with "...TORES" (taken as "stores", blinds) beside a low house with "ROEL" in yellow on its roof (reading uncertain), "Change", "Avances sur titres", "À la Place de..." in black on white along a top storey, and a white and a yellow board standing on low roofs, whose words cannot be used or read: "Moutarde", "Vins du Midi", "Papiers peints, tentures" and "Fabrique" are our inventions. "Américaine ... Machines à coudre": undated panorama PH58614. Dufayel: a carried board in the photochrom; on a gable it is inferred. Which of our footprints carries each is inferred. Drawing and letters are ours.
- Soot, rust, blinds let down and shutter tones by storey: pattern after the photograph of about 1910, amounts inferred.
- Hours (`src/world/hours.ts`), all inferred: bakery from about 5:40, grocers and butchers from 6:10, the rest by 6:55; boards up between about 8 and 9 in the evening, wine shops towards midnight. Shop fronts close with loose boards and two iron bars.
- Carriage doors: about three in five stand open by day on a passage and a yard with a workshop, and are shut from about ten to six. Which ones, and what is in the yards, is invented; that yards of the quarter held workshops is well known, no source is cited for a single house.
- Bills on the foot of the open gable in Rue Saint-Antoine, second rows of goods, pitches and canvas stands at that kerb: inferred.
- Other shop names, awning colours, hanging signs, lanterns and the bow window at 6 Rue Saint-Antoine are invented or inferred.
- The Gare de Vincennes follows a drawing of 1874 and a photograph of 1912 (`reference/gare-vincennes`); that its middle was glazed in 1896 as in 1912, its sides and its back are inferred.

## Landmarks
`src/kit/landmark.ts`, chosen by `spec.landmark` (table `LANDMARKS` in `src/world/corner.ts`): Temple du Marais, Hôtel de Sully, Saint-Paul-Saint-Louis. Sizes read off photographs; the church's front is stretched by 1.2 to reach about 40 m. The Hôtel de Sully is today's restored front. Evidence: `docs/SOURCES.md`.

## Great houses
`Spec.great` adds what one particular house has and no other (`src/kit/great.ts`); walls, shops, windows and party walls stay those of the kit. Street side only.
- `turret`: 44 Rue des Francs-Bourgeois / 54 Rue Vieille-du-Temple, about 1510. After a drawing of 1887 and Atget's pictures of 1901 and 1906 (list in `areas/vieille-du-temple.ts`). Sizes read against the shop doors, good to half a metre. The tracery on the turret is simpler than the real one.
- `lamoignon`: 25 Rue des Francs-Bourgeois, corner of the Rue Pavée: square look-out on a stone trumpet. The front to the Rue Pavée follows the drawing of 1850; the 43 m side front is the kit's own.
- `carnavalet`: 14 Rue des Francs-Bourgeois and 23 Rue de Sévigné, after the photograph of 1898. The carved figures are plain shapes that hold at a street's width, not copies.
- `nazareth`: 16 Rue des Francs-Bourgeois. We have pictures of the garden side only.
- `market`: 48 Rue Vieille-du-Temple, a building of its own (`hall`). Its gates are shut.
- Quick look without a browser: bundle `building()` with esbuild and draw the triangles; it caught every fault of shape before the game was opened.

## Look at it
`/facade.html?set=street|corner|<type>&seed=1&lod=0&t=13&cam=x,y,z,tx,ty,tz&fov=45`; script it through `window.F`. `node tools/facade/map.mjs radius x z` draws the plan. Tests: `npx tsx --test tests/facade.test.ts`.

## After the critic of 24 Dec 2026 (façades 6.5, ground 6, materials 6)
- **No two houses keep the same step** (`front` in `src/kit/building.ts`): bays in pairs, closer to the middle, or set out by eye, as far as the shutters leave room; three in ten old houses of five bays or more have one outer column of windows that was never opened. Not for houses with their own number of bays, rounded corners, or the great houses. All by a lot of its own (`own`, `wear`), so nothing else has moved.
- **Every flat its own hand:** paint of frames and shutters, how many shutters are drawn, one pair in twelve gone, and a cloth blind before one flat window in eight where there are no shutters on the wall. The shares are inferred, chosen by eye and not counted from photographs.
- **Gate stones** (`rustic`) stop at the next opening; at 47 Rue Vieille-du-Temple they ran across the small door. Behind them stands a pier, so their joints are a finger deep.
- **Doors:** the moulding over the leaf lies down in the doorway (it was drawn in the face of the wall). One number plate a house, at the carriage gate or else the first door: right, left or over it, where nothing is in the way (`plateAt`). A channelled wall is solid behind a door's frame; sun fell through the joints on to the reveal in rows of dots.
- **Bare rubble on gables** (`paintGable`) has a torn edge; single bricks are drawn only where the sheet gives a course three pixels or more. Before, it was a stack of rectangles.
- **Pavements** (`trodden` in `src/world/dirt.ts`): bitumen warmed and darkened, laid in lengths with tarred seams, about three in ten of them darker and fresher; grease, slops, mud. Kerb stones have a gutter-brown foot. Kerb granite is a copy of the material, so bridges and walls keep theirs. Lengths, shares and tones are inferred.
