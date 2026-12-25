# Vehicles, horses and the bicycle

Models in `public/models/`, made by scripts in `tools/assets/{bike,horse,vehicles}/`, packed with `tools/pack-glb.mjs`. Metres; front -Z; right +X; y = 0 is the ground. UV0 is in plain metres. Vertex alpha is grime and occlusion.

| File | KB | Triangles near / lod1 / lod2 / far |
|---|---|---|
| `bike.glb` | 1295 | 93k / 13k / - / 4k |
| `horse_percheron.glb` | 1250 | 52k / 13k / 1k / - |
| `horse_cab.glb` | 1099 | 47k / 11k / 0.4k / - |
| `omnibus.glb` | 1243 | 71k / 23k / - / 6k |
| `tram.glb` | 992 | 44k / 17k / - / 6k |
| `fiacre_victoria.glb` | 702 | 49k / 15k / - / 1k |
| `fiacre_coupe.glb` | 753 | 53k / 15k / - / 1k |
| `handcart.glb` | 340 | 17k / 7k / - / 0.7k |
| `wagon.glb` | 735 | 44k / 18k / - / 1k |
| `cart.glb` | 313 | 17k / 9k / - / 0.8k |
| `loads.glb` (four loads together) | 535 | 24k / 5k / - / 2k |

Total 9.5 MB.

**Detail levels.** `<node>_lod1` (and `_lod2` on horses) sit beside `<node>`: show one of them. `<model>_far` is one merged mesh in material `far`; when it shows, hide all else. It has no turning wheels. Left wheels hold the right wheel's mesh on a turned child (`turned_*`); lettering is its own mesh (`letters`), kept whole at lod1.

## Driving a vehicle
Origin: ground under the **rear axle** (handcart: its only axle). Wheels: `rotation.x = -distance / radius`. Steer: `foreCarriage.rotation.y`, which carries front wheels, pole or shafts, and the horse places. Keep it within about 12 degrees: beyond that the front wheels touch the body (estimated from clearances, not simulated).

Put the horse model at the `horse` node (omnibus: `horseL`, `horseC`, `horseR`). Its traces then end at the swingletrees and its shaft tugs hold the shafts (checked in a render).

| | wheel radius front / rear | wheelbase | horse z | driverSeat | reinHands |
|---|---|---|---|---|---|
| omnibus | .52 / .75 | 2.55 | -4.54, x -.95 0 .95 | 0, 3.12, -3.02 | 0, 3.40, -3.42 |
| victoria | .46 / .57 | 1.90 | -3.70 | 0, 1.53, -1.80 | 0, 1.80, -2.18 |
| coupe | .48 / .61 | 2.20 | -4.00 | 0, 1.55, -2.08 | 0, 1.82, -2.46 |
| wagon | .46 / .60 | 1.85 | -3.65 | 0, 1.52, -1.69 | 0, 1.80, -2.07 |
| tram | .36 / .36 | 1.80 | -4.54, x -.60 .60 | 0, 3.12, -3.02 | 0, 3.40, -3.42 |
| cart | - / .80 | follow with 2.5 | -2.50 | 0, 1.66, -1.11 | 0, 1.96, -1.51 |
| handcart | .56 | - | `pusher` z -2.22 | | `gripL/R` ±.26, 1.00, -1.72 (the `push_cart` bar) |

Nodes in every four-wheeler: `body`, `foreCarriage` > `wheelFL`, `wheelFR`; `wheelRL`, `wheelRR`; `driverSeat` (seat surface), `driverFeet`, `reinHands`, `lampL`, `lampR` (flame). Root node: `omnibus`, `victoria`, `coupe`, `wagon`, `handcart`.
- Omnibus: `poleEnd`, `conductor` (standing on the platform), `seatInL0..7`, `seatInR0..7` (inside, facing the middle), `seatTopL0..6`, `seatTopR0..6` (roof, facing outwards).
- Cabs: `seatL/R`, `footL/R`, `shaftEndL/R`. Wagon: `shaftEndL/R`. Handcart: `load` can be hidden.
- Tram: same seat, conductor and driver nodes as the omnibus. Rails 1.44 m apart; its axles are at z -.32 and -2.12.
- Cart: two wheels (`wheelRL/RR`), `bed`, `walker` (a man at the horse's near side).
- Loads: `loads.glb` holds `barrels`, `sacks`, `crates`, `furniture`. Add one to the node `bed` of the cart, or of the wagon with its node `tilt` (canvas, hampers and trade name) hidden. Each fits 1.04 x 2.1 m and carries its own detail levels.

Reins from the terrets (`terretL/R` on the horse) to `reinHands` are not modelled: draw them at run time.

## Horses
28 joints. Clips, looped, on the spot. Speed at playback rate 1:

| | walk | trot | stand |
|---|---|---|---|
| Percheron | 1.76 m/s | 2.90 m/s | 16 s: feet apart, rests one hind leg then the other, ears, tail, tosses head |
| Cab horse | 1.67 m/s | 2.76 m/s | same |

One stride per second; `clip.userData.stride` is its length. Set `phase = distance / stride` and the feet hold at any speed. A brisk cab trot is about rate 1.3. Measured in three with `tools/assets/horse/check.mjs`: slip while on the ground at most 0.3 mm walking and 3.2 mm trotting; hooves dip at most 4.4 mm. There is no start or stop clip: slow the phase with the speed, then cross-fade to `stand` over about .4 s.

Empties: `terretL/R`, `traceL/R`, `bitL/R`, `breechingL/R`, `poleStrap`; cab horse also `shaftTugL/R`.

**Individuals.** `tools/assets/horse/looks.js` turns two files into eight horses: `dressHorse(actor, look)` sets the coat, side of the mane (mirrored), build, neck, head size, how high the head is carried, ears and small head movements. Lists `TEAM`, `WAGON`, `CAB`. Start each horse of a team at a different point of its clip.

**Coats.** `COLOR_0` is the dapple grey (Percheron) or bay (cab horse). Other coats are RGB attributes to copy into `color` on the `horse` and `hair` meshes: `_coat_white`, `_coat_iron`, `_coat_flea`; `_coat_dark`, `_coat_chestnut`, `_coat_flea`. They are on the near mesh and its detail levels. Hair textures are in `public/tex/horse` (.4 m) and `public/tex/horse-grey` (.8 m, with dapples). The material uses `horse`; it draws the flecks of the flea-bitten coat itself.

## Bicycle
Origin: ground under the rear wheel. Wheel radius .356, wheelbase 1.12, crank .165, gear 2.25.
`bike` > `frame`, `saddle`, `steer` (tilted 68 degrees) > `fork` (turn about its own Y; bars, bell, lamp, foot rests) > `brakeLever`, `brakeRod` (slide y 0 to -.002), `basket`, `wheelF`, `gripL/R`, `restL/R`, `lampFlame`, `basketFloor`; `wheelR`; `crank` > `pedalL/R` > `soleL/R`; `chain` (morph `advance` = one pitch); `bike_far`. Wheels `-distance / .356`, crank `-distance / .356 / 2.25`, pedals turn back by the same angle. Grips at ±.256, 1.043, -.593; saddle top 0, .929, -.196.

## What it is based on
- **Omnibus.** Shape, three greys abreast, six windows and a quarter light, board MADELEINE-BASTILLE, "E", route board "Opéra, Bd Montmartre, Pte St Martin, Pce de la République", light wheels, dark body with fine lines: press photograph of the preserved car, 1932, Agence Rol, Gallica btv1b532634524. Platform, curved stair, rail: Atget, about 1910. Both in `reference/omnibus/`. The 40-seat car with platform and stair dates from 1878 and took three horses: search summary of paris.fr, "Les bus parisiens, cinq siècles d'histoire" (https://www.paris.fr/pages/les-bus-parisiens-cinq-siecles-d-histoire-16339); page itself not read.
- **Inferred, omnibus.** All sizes (scaled from the photograph by eye). **Body colour: green is a guess.** The 1932 plate shows a dark body with much paler lettering, which speaks against yellow for that car as then painted; no source for 1896. Straw wheels, blue board, red and clear lamps, fleet number 218, one pole right of the middle horse, seat count per side.
- **Cabs.** Four-seat fiacre, Carnavalet PH1060, about 1900 (`reference/traffic/`); Met coachbuilders' drawings (CC0): victoria 213, eight-spring victoria 646, coupés 792 and 894. American drawings, used for general form only. Inferred: colours, numbers 7402 and 9156, sizes.
- **Handcart and wagon.** General types; inferred. "BLANCHISSERIE / LINGE FIN" names a trade, not a firm.
- **Tram.** Proved: line TI, Bastille - Cimetière de Saint-Ouen, ran from the square, and steam came only on 23 June 1897 (`docs/BASTILLE.md` 6). **Not proved:** that it was horse-drawn in May 1896 (likely), and its colours. Form from Carnavalet PH78524 (about 1890: roof seats, stair, pale waist panel, TRAMWAYS) and PH76314 (rear stair, small wheels), in `reference/traffic/`. Inferred: blue-green and cream, number 147, sizes, the shortened board "BASTILLE - ST OUEN".
- **Two-wheeled cart.** Loaded two-wheeler with big wheels in PH76314. Ladder sides, colours and number 62 inferred.
- **Loads.** Casks lying across the bed: PH78630, about 1890. Sacks, crates and the household move: inferred.
- **Lettering** is our own drawn alphabet, not a font.
- **Horses.** Grey draught horses in the 1932 and 1895 (Carnavalet PH68) photographs. Harness inferred in detail; the photographs show a breast-strap or light collar on some teams, ours all wear full collars.

## Known faults
Omnibus interior is dark; its driver's apron is stiff. Horses' faces are plain at under 1 m; the near horse's dapples look soft in flat light. At lod1 (from 22 m) window sashes, the omnibus stair rail and small parts are gone. The cart has no strap from the shafts over the horse's back. Victoria hood is modelled folded only. Coupé doors do not open.
