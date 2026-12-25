# People: the contract

Fourteen people on one skeleton, four to eleven colourings of each, one shared file of clips, six things to carry. The scripts in `tools/assets/people/` are the source.

## Files
- `public/models/people-<name>.glb`: waiter, bourgeoise, gentleman, workman, cabman, customer (also the clerk), laundress, grandmother, schoolboy, policeman, rider, lady (dark walking suit, large hat), marketwoman, oldworkman (long blouse, beard). 460 to 700 KB each.
- `public/models/people-clips.glb`: all clips, no mesh (1.2 MB; slow clips keep 15 keys a second).
- `public/models/rider-walk.glb` (`near-walker` in `near.py`; build with `make.sh near-walker`): the rider's clothes a second time, cut and draped on the standing man, clothes only. Those of the saddle were pinched at the elbow and stood out behind the knee when he walked. `figure()` in `src/game/ride/rig.ts` hangs both on the same bones and `stand()` shows one: the saddle's while he rides, sits or falls, these on foot.
- Bearing: `upright()` and `swing()` in `motion.py` bring neck and chest back over the hips in every walk and stand, and let the arms swing behind the body as well as in front. `fingers(..., spread)`: above nought closes the hand of the scanned figures, below nought opens it.
- `public/models/people-{tray,basket,cane,umbrella,cigarette,newspaper}.glb`: things carried.
- `public/tex/people-<material>/{c,n,r}.webp`: skin, eyes, hair and the weave of each cloth, shared by all.
- `public/tex/people-drape/<name>.webp`: the folds of that person's own clothes (red and green: normal; blue: hollows), 1024 square, 40 to 80 KB. Everything together stays under 12 MB.

## Nodes
Three skinned meshes in each person: `<name>` (roughly 30k to 40k triangles), `<name>_mid` (about 4.2k), `<name>_far` (about 600). Extras: `lod`, `scale`, `height` in metres, `clips` (those that suit the person), `triangles`, `dyes`, `variants`.

**Scale the whole person by `extras.scale`.** All share one set of bone lengths. A clip's speed scales too: ground speed = `speed` x `scale`. The schoolboy is .765, so `walk_man` moves him at .83 m/s.

## Looks: colours, hats, beards
`dress(root, gltf, look)` in `src/render/people.ts`. `look` is any whole number: 0 is the person as made, each next number changes the colours, and the hat or beard changes too as the numbers go on. `looks(gltf)` says how many there are. Give people who stand together different numbers.
- Call it on the cloned scene **before** its parts are sorted into levels and joined, and put the look in the key of `oneDraw`. Then all three levels change together.
- Textures and materials stay shared. Each look adds one set of vertex colours per person file, however many people wear it.
- The data: `extras.dyes[i].tint[part]` multiplies `COLOR_0`; `extras.variants[i].hide` lists the parts to leave out and `.meshes` the spare hat for each level (meshes in the file that no node uses). The part number is `_LOOK.x` x 255, an index into `TAGS` in `garments.py`. `_LOOK.y` is how rumpled the garment is.
- Written in `LOOKS` in `outfits.py`, as plain linear colours.

- `dyes[0]` may hold a tint too (`first` in `LOOKS`): cloth that must be able to turn pale is woven pale and dyed dark by look 0.
- `dyes[i].pattern[part]` is `check` or `stripe`. Drawn by the shader on the nearest level only, by a material name such as `cloth_tweed#15:check`; further off it is the plain mean colour.
- `python relook.py <name>...` writes changed `LOOKS` into the finished `people-` and `near-` files without rebuilding them.
- Colours are chosen by eye from the photographs in `reference/crowds-clothing`, which are black and white: the hues are inferred.

## Gaze
`src/world/gaze.ts`, called after `mixer.update(dt)`. `pair(a.root, b.root).update(dt, distance)` makes two people look at one another; `gaze(root).at(target)` takes another person's root, any object, a point, or null. Eyes move first, the neck takes 42 %, with glances away and blinks. Fades in from 12 to 9 m; does nothing for the crowd, whose poses are baked. The head turns about 50 degrees from the chest at most, so stand talkers within about 60 degrees of facing.

## Rig
66 bones, rest rotations all identity, origin on the ground, front -Z.
`pelvis`, `spine_01..03`, `neck_01`, `head`; for `_l` and `_r`: `clavicle`, `upperarm`, `lowerarm`, `forearm_twist`, `hand`, `{thumb,index,middle,ring,pinky}_01..03`, `thigh`, `calf`, `foot`, `ball`; `eye_l`, `eye_r`, `lid_l`, `lid_r`, which sit at each person's own eyes (the clips only turn them); and `skirt_{f,b,l,r}_01..02`, which drive skirts, aprons and coat tails and are already in the clips.

## Clips (30 fps, all loop, in place)
| Clip | s | m/s at scale 1 | |
|---|---|---|---|
| walk_man | 1.1 | 1.081 | built from the measures of normal gait (`gait.py`, checkpoints of hip, knee and ankle after Winter 1991), not from a capture: heels 10 cm apart, toes 7 degrees out, arms 25 degrees forward and 15 back, shoulders against hips 5 degrees; slip under 1 mm. The cane and umbrella walks stand on it |
| walk_brisk | 1.067 | 1.42 | the same at the rider's pace; phases agree with walk_man, so the two blend |
| walk_man_b | 1.167 | 1.186 | upright, slower |
| walk_cane | 1.1 | 1.081 | `people-cane`; tip on the ground from phase 0 to .56 |
| walk_umbrella, walk_umbrella_woman | 1.1, 1.067 | 1.081, 1.093 | `people-umbrella`, open |
| walk_woman | 1.067 | 1.093 | long skirt |
| walk_woman_b | 1.133 | .841 | slower, left hand at the waist |
| stroll | 1.267 | .893 | hands behind the back, one held in the other |
| walk_old | 1.3 | .451 | bent; feet slip up to 5.7 mm |
| push_cart | 1.167 | 1.049 | bar 1.00 m high, .50 m ahead of the hips |
| waiter_walk_tray | 1.1 | 1.081 | tray on `hand_l` |
| waiter_serve | 7 | | table .72 high at z -.60 |
| idle_a, idle_b, idle_c | 10, 9, 9 | | weight on one leg: arms loose; hands behind; hands folded in front (women, old people) |
| stand_pocket | 10 | | men: right hand in the pocket |
| stand_hip | 10 | | hand on the hip: workman, laundress, market woman |
| stand_umbrella, stand_umbrella_woman | 7 | | `people-umbrella`, open; standing in the rain |
| stand_folded | 10 | | arms folded: workmen, waiter, cabman, market woman |
| stand_cane | 10 | | gentleman, with `people-cane`; tip on the ground |
| talk | 8 | | right hand gestures, small and at the waist |
| sit_idle, sit_sip, sit_smoke | 10, 7, 9 | | seat .45, table .72 |
| sit_lean | 10 | | both forearms on the table, looking at the street |
| sit_talk, sit_talk_l | 9 | | turned to a neighbour on the right, on the left; pair them |
| sit_crossed | 10 | | legs crossed, hands on the upper knee |
| sit_slouch | 10 | | men: leaning back, feet stretched out |
| sit_chin | 10 | | cheek on the right fist, left hand on the table |
| sit_folded | 10 | | sitting back, arms folded; needs no table |
| read_paper | 10 | | standing |
| ride_bicycle | 1.067 | | one turn of the crank |
| drive_cab | 8 | | seat .45, reins in `hand_l` |

Foot slip in the other walks is .1 to .2 mm. Extras on each clip repeat these numbers and say where a glass, cigarette or newspaper belongs. Seat, table and handle heights are for scale 1.

`ride_bicycle`: origin on the ground midway between the axles, phase 0 = right crank forward. Bottom bracket (0, .29, .10), crank .165, pedals at x .135, saddle (0, .93, .36), grips (+-.262, 1.02, -.03), wheel radius .355, axles at z +-.55.

**First person:** use the rider with the camera at the `head` bone plus (0, .07, -.19). Further back it ends up inside the collar. Checked at one phase of `ride_bicycle` only.

## Things carried
Parent the prop to the bone named in its `extras.hold`, with that position and quaternion (local to the bone).
- Tray: `hand_l` (.0118, -.0867, -.0032), quaternion (-.5844, -.5446, -.5474, .2497). Level in `waiter_walk_tray`, 2.9 degrees off at worst in `waiter_serve`.
- Basket: `hand_l`, made for `walk_woman`.
- Cane, umbrella, cigarette: `hand_r`. Newspaper: `spine_03`. `extras.hold.clips` names the clips each is made for; with any other clip it will point the wrong way.

The newspaper is headed Le Petit Journal, Mardi 26 mai 1896; its text is grey lines, not words. There is no glass and no closed umbrella.

## Materials
Names: `skin`, `eye`, `hair`, `cloth_wool`, `cloth_cotton`, `cloth_tweed`, `cloth_velvet`, `cloth_knit`, `leather`, `silk`, `straw`, `brass`, `horn`, and in the props `glassware`, `beer`, `china`, `newsprint`. `src/render/people.ts` is the real version; `tools/assets/people/materials.js` is an older, simpler one for the viewer.
- Vertex RGB is the dye: linear albedo / .8, since the cloth sets average .8. White cotton stays under .55. Alpha: 1 open, 0 closed in.
- `skin` packed texture: R = AO, G = roughness, **B = thickness** (thin ears and nostrils), for light coming through.
- `hair` colour has alpha: cut at .35, both sides.
- Cloth textures cover .256 m; straw 64 mm; knit 128 mm. UVs already allow for this.

## How the clothes are made
1. The cut comes from the body, as before (`wear.py`, `wardrobe.py`).
2. `drape.py` splits it to about 9 mm and runs Blender's cloth solver while the body under it moves from the rest pose into the pose of the commonest clip, hung from its yoke, waistband and buttons and a little too long. The result is carried back to the rest pose.
3. Large folds stay in the mesh. The rest go to the person's own map through the second set of uvs. There is no repeating rumple any more; the shared weave is fine detail only.
   The ladies' skirt is `gored` in `wardrobe.py`: flat in front and over the hips, four or five deep pleats behind, lapped seams, stitched hem, street dust. Shape by eye from `1895-devant-un-grand-magasin-ph113.jpg`.
   Tone: weave and yarn, paler only where cloth rubs (elbows, knees, seat, along folds). Free noise a few centimetres wide reads as washed denim: do not bring it back.
4. Cloth materials are named `cloth_wool@lady`: `person()` splits the name at `@` and loads `people-drape/lady.webp`.

`dress()` also gives each look one of five faces (jaw, length below the eyes, cheekbones, nose) by moving the skin and hair of the head. Look 0 is the face as built.

## How the heads, hair and hats are made
- `sculpt.py` moves each head by age, sex and weight: lids, eye bags, folds, jowls, sag, and a left side that differs from the right. The same shapes, finer, are baked into the skin normal map, one cell for each of four face families (man, old man, young woman and child, older woman). Knuckles, tendons and nails go in the same way. It is all procedural: no head scan is used, since none with a clear free licence could be fetched.
- `hair.py`: `Fur.add` lays cards of many hairs, `Fur.strand` one tapered hair. Brows, strays and the loose hairs at the nape are single hairs; beards are three layers of cards with single hairs outside.
- `drape.py` draws seams and hem stitching into each person's own map (`SEAMS`, angles round the body).
- Ladies' hats (`wardrobe.py`, `trimming`): brim rolled up at the left, ribbon loops, ostrich tips, roses of separate petals. Shapes judged by eye from `reference/crowds-clothing/1895-devant-un-grand-magasin-ph113.jpg`; the exact trimmings are inferred. The packer never thins hats, trimmings or buttons in the near level.

## The near figures
`public/models/near-<name>.glb` stands in for the near level of `people-<name>.glb`: same 66 bones, node order, scale, clips, colourings and hats. Only the mesh nodes are named differently (`near-<name>`, `_mid`, `_far`). 100k to 133k triangles, 1.1 to 1.7 MB (limit 1.7). Its own middle and far levels agree with its near level better than the old ones do.
- Rider, waiter, customer, policeman, workman, cabman, lady, marketwoman and laundress have blended scanned faces (see Scanned heads and hands). The old workman has one too.
- Graphics memory of one near figure: about 23 MB as calculated from its files (textures 18 MB without packing, shape 4 to 5 MB); it was about 77 MB with 2048 textures.
- `near.py` builds them: `figure(...)` takes the old body, a second and finer head, and the cut of the clothes.
- Head: brow ridge, cheekbones, nose, jaw, lids, pores and wrinkles are worked out for every texel and written to `public/tex/people-near-<name>/{c,n,r}.webp` (material `skinhd`). This is a computed relief, not a separate sculpted mesh.
- Hair, beards, moustaches and brows are tapered ribbons, one per strand (material `hairstrand`), over painted stubble. Hair colours are matched to the old file by `match()`.
- Cloth: the small bumps of the simulation are smoothed away and a few long folds laid from the armpit, elbow, waist and knee (`crease`). Lapels, flaps and buttons are separate pieces. Folds are in `public/tex/people-drape/near-<name>.webp` (1024).
- Hands have a relaxed pose of their own.

**Tried and dropped: clothes draped on a seated body.** The frock coat's skirts stuck out in the air, the workman's blouse rode up and rolled, the lady gained nothing and the customer was only partly better. The standing cut is used for sitting people. A next try would need skirts and blouse pinned to the seat, or cut for sitting.

Faults of the near figures: moustaches are spiky and too dark; the customer's left lapel is rough; the lady's button strip ends loose at the hem and the inner edge of her lapels is wavy; dark ragged lining at the workman's cuffs; the edges of the market woman's shawl and apron are ragged when she pushes a cart; the cabman's skirts break into stiff strips when he sits; trouser knees are angular when seated; the workman's moustache in some colourings is lighter than in the old middle level.

## Adding an outfit
1. Write a function in `outfits.py`: `mh.macro(sex, age, muscle, weight)` and `face(...)` give the body; put clothes on **from the skin outwards**, since the order decides what gets hidden; then hair; then `finish(...)`. Add it to `CAST`.
2. Garments are in `wear.py` (boots, trousers, shirt, waistcoat, collar, cuffs, long apron) and `wardrobe.py` (coat, belt, bodice, puff sleeve, skirt, shawl, cape, hats).
3. `tools/assets/people/make.sh <name>` builds and packs (4 to 8 minutes the first time, 1 minute when nothing about the cloth changed). Cloth simulations are cached in `artifacts/people/cache`.
4. Look: `node tools/assets/people/serve.mjs 5231`, then `node tools/drive.mjs 5232 http://localhost:5231/tools/assets/people/view.html 1500 1000`, then `portrait.sh` and `clipsheet.sh`. Check every clip from the front and back.

In `garments.py`, `tuck` presses inner cloth under outer cloth and `hide` deletes what outer cloth always covers. If a layer pokes through, look there first.

Clips are made by `motion.py`, props by `props.py`, textures by `tex.py`.

## Known faults
- Faces: the lady and bourgeoise share a skin and look like sisters; so do the men of one family. Close up, eyes sit dark in the shade of a hat, and expressions hardly change.
- Hair and beard cards still read as flat tufts within about 1 m, worst on the schoolboy and at the edge of the gentleman's beard.
- Hands: the relaxed fingers can look clawed, and in `talk` the palm turns up a little stiffly. The colour changes in a visible step at the wrist or neck on sunburnt people.
- `sit_talk` and `sit_talk_l` keep their older, higher gestures. People at the terrace still look alike from across the street.
- Lady: the jacket collar stands off the neck behind and shows a gap. Puff sleeves have small dark holes at the shoulder seam.
- A white sliver of tooth can show at one corner of the women's mouths.
- Each garment was draped in one pose. Folds do not change as people move; sleeves crease softly at a bent elbow, and seated coats lie stiffly.
- Folds on the bodies of men's coats are slight, and their shoulders are round. Trousers still gather a little too tightly at the ankle.
- Neither the lady nor the bourgeoise wears a short cape yet.
- Grandmother and market woman no longer wear shawls: laid over arms that are spread in the rest pose, every length read as a jumper, and one that hangs free went through the arms. The grandmother has a black gathered blouse with long sleeves and a dark apron instead. The scanned grandmother keeps her shawl, which is right.
- Black straw shows grey on its sunny side.
- Coat collars: small light flecks at the nape. Workman: a small dark wedge on the neck above the collar, both sides, cause not found.
- Cane, umbrella and newspaper were looked at in one to six phases each, not from every side. The umbrella may touch a top hat.
- Policeman: he wears no cape (left at the station on a warm day: **inferred**); near moustache too heavy.
- The rider's jacket below the belt is a laid-out tube (`even_skirt` in `wardrobe.py`), not draped cloth. Handlebar grips, the riding clip and `GL`/`GR` in `src/game/ride/acts.ts` must be changed together.
## What is known and what is inferred
Clothes were judged by eye against photographs and prints in `reference/` (`crowds-clothing`, `police`, `waiters`). The policemen's photograph is from 1900 to 1906 and shows long belted greatcoats; our tunic, short cape and kepi badge are **inferred**. Colours are inferred throughout, since the photographs have none. So are the cabman's coat and hat, the schoolboy's beret and the clothes of the lady, market woman and old workman, which are made up from several photographs in `crowds-clothing` and `street-trades`. That *Le Petit Journal* was on sale is general knowledge; its layout here is **inferred**.

Third-party sources and licences: `docs/credits.d/people.json`.

## Close-up skin
`tools/assets/people/even_skin.py` runs once on each new `people-near-*/c.webp` (made by `near_tex.py`) and evens the broad colour, because the front of the face was projected paler than the sides. Running it twice flattens the colour further.

## Scanned heads and hands
The near men take face and hands from HSRD-100 scans (CC BY 4.0). Nobody in the game is a portrait: every head is a weighted blend of two scanned men and a generic head, then nose, jaw, cheeks, brow and ears are changed again, and the fine skin comes from both scans in soft patches.
1. `scanned.py` reads a scan from `raw/people/hsrd/`; `scanfit.py m1 m2` wraps our head on each from landmarks picked by eye. The hand is unposed and mirrored.
2. `blend.sh bank men m1 m2` puts all heads on one mesh (`artifacts/people/raw/bank-men.npz`); `scan_tex.py bank men m1 m2` bakes their skin once.
3. `make.sh near-<name>` builds a figure. `SKINS` in `near.py` holds its blend, changes, age, redness, stubble and where its hair begins.
4. `scan_tex.py near-<name>` paints `c`, `n`, `r`. Run it after `make.sh`. Do not run `near_tex.py` or `even_skin.py` on these figures.

The scalp is dyed like the hair and painted as combed hair in greys, so no skin shines between the strands. Shade in the hair is averaged over neighbouring strands (`build.py`): one by one they came out speckled. Waiters are clean-shaven (docs/SOURCES.md). In `build.py`, change the skin only in the list that `hide` returns: `p['skin']` is an old copy by then. The skin of an open lid faces down under the brow, so its normals are turned to point out from the eyeball; otherwise a shut lid is black. Points that go with the lower jaw carry .45 in `_look.y`: `src/world/speak.ts` moves them.

Women have their own bank: `scanfit.py w1 w2`, `blend.sh bank women w1 w2`, `scan_tex.py bank women w1 w2`, and `bank='women'` in `SKINS`. Put `w2` first in a blend: `w1` wears a fringe over her brows. Hands and ears come from the men's scans, made smaller and smoother. The scans' edges under fringe and loose hair are smoothed away over forehead and temples, and moles are taken out. `womanline` is the hairline for strands, dye and paint alike.

Near coats have no lining: the game draws cloth from both sides, and a second layer 8 mm inside came through the tails as dark slits. To find what shows in a slit, export the posed points from the page and colour them by layer and by side; pictures alone misled three times.

The rider is cut and draped on the saddle (`kind='ride'`, `saddle`, `vent`, `short` in `wardrobe.coat`): below the belt his jacket has the same joints as the breeches under it.

## The better near heads (`heads.py`, `head_tex.py`, `src/render/heads.ts`)
A near figure whose entry in `near.SKINS` has `fine` gets one: `near.figure()` hands over to `heads.put_on()`, `build.py` calls `heads.after()` for the shade. `head_tex.py near-<name>` paints the skin (2048 across, hands on the same sheet), `head_tex.py eyes` the eyes. Then `make.sh near-<name>` and `tools/stage.mjs people-<name> people-near-<name>`.
- Why the older faces look like wax: `scan_tex.paint` averages two photographs and damps their marks. Here **one photograph stays whole**, on a skull mixed from two people and changed again; moles go, stubble takes a neutral tone.
- Eyes: the iris lies 3 mm behind a clear shell (`cornea`, light added only). The shade of the lids is a film that stays with the lids (`dusk`). Each lid shuts exactly on the other (`rims`, `lids`). The glint is drawn, not reflected: our picture of the sky is too coarse to show one.
- Hair: the mass is painted on the scalp in greys and dyed by the points; broad strands lie over it, fine ones only at the edges, in brows, lashes and moustache. The moustache stays with the upper lip when the jaw moves.
- Size of the customer: 1.59 MB near file and .32 MB of pictures, about 160,000 triangles; geometry 9.2 MB in memory against 6.0 before. Pictures 2048 instead of 1024 across. Frame time with three in view: not measured yet on a quiet machine.
- `make.sh bare-<name>`: the same man with his hat off, all levels in one file in `raw/m3` (not in git, not public), for the temple.
- New heads are built into `raw/pending/<name>/public` (`PUB=... head_tex.py`, `PUB=... make.sh`) and go into `public/` when somebody has looked at them; `portrait.py` draws one in Blender, without the game.
- Brow and eyes of one person can be set over the nose and mouth of another (`top` in `head_tex.SKIN`), so that eight skins make more than eight faces.
- Not done: the shade under the hat is worked out for the first hat only; no teeth.
- Three of these heads side by side (lady, waiter, old workman, nothing else in the scene): 451,000 triangles and 25 MB of geometry, against 256,000 and 13 MB before. Their cost could not be told from that of the old ones: about 0.6 ms for the new and 1.6 ms for the old, on a Mac with other work running, so the difference is noise.
- The hat of any figure is the triangles whose `_LOOK.x` × 255 is 8 or 10. `rider_hair.mjs` makes a crown of hair to put in its place.

**So that nobody is known by his face.** Compared side by side with the photograph of the scan by the maker, not by anyone else.
| Head | Skin | Changed |
|---|---|---|
| customer | a man of 50 | skull 26 % another man's; nose narrower, longer, humped, tip down; chin longer and narrower; cheeks hollower; eyes wider open and closer together; ears smaller without lobes; mouth narrower; brows higher, partly painted out and grown anew; full beard, chestnut hair for grey |
| gentleman | a second man | skull 16 % the first man's, 22 % MakeHuman's; the first version was still too like and was done again: face much leaner, nose humped and narrow, chin longer and narrower, cheekbones out, eyes wider apart and more open, brows higher, ears and lobes larger; big moustache |
| bourgeoise | a woman of 21 | skull 40 % hers, 18 % another woman's, 42 % MakeHuman's; nose longer, narrower, slightly humped; lids and corners of the eyes, mouth and chin changed; every mole out; ears from another scan |
| waiter | the man of 50 again | half his skull, 36 % MakeHuman's; long lean face, narrow nose, high cheekbones, longer chin, wider mouth, ears out; the furrows of the forehead gone (`smooth`), brows mostly painted out and grown higher, black parted hair. No moustache: cafés forbade it to their waiters (docs/SOURCES.md) |
| marketwoman (also the bakery) | a woman of 60 | 46 % her skull, 22 % another woman's; round full face for a lean one, short broad nose turned up, eyes further apart, brows higher, corners of the mouth up, grey hair in a knot; frown and the shadow on the lip weakened |
| oldworkman (also the tobacconist) | the second man again | half his skull; heavier nose, low forehead and brows, eyes closer together, hollow cheeks, full grey beard |
| lady | nose and mouth of a woman of 41, brow and eyes of the woman of 23 | skull 24 % hers, 26 % the woman of 21's, half MakeHuman's; long oval face, narrow humped nose, high cheekbones, hollow cheeks, narrow forward chin, larger eyes, forehead smooth, black hair |
| laundress | a woman of 23 | 44 % her skull, 20 % the woman of 41's; round face, short nose turned up, wider mouth, eyes further apart, broader shorter chin; brows grown anew |
| porter (new: `people-porter`, `near-porter`) | the same two men and the man of 24 | 18 %, 18 % and 12 % of their skulls, more than half MakeHuman's at 32; oval face, narrow longer nose with a hump, longer chin, brown moustache |
| workman | nose and mouth of the man of 50, brow and eyes of the second man | 44 % and 16 % of the two; short square face, broad flat nose, low forehead, strong cheekbones, cleft chin, ears out; black hanging moustache |
| cabman | nose and mouth of the second man, brow and eyes of the man of 50 | 52 % and 30 % of the two, the nearest to the scans; made fat, with double chin, swollen red nose, brows slanting down, long grey moustache, whiskers |
| policeman | nose and mouth of the man of 50, brow and eyes of the second man | 22 % and 36 % of the two; long rectangular face, long narrow nose, strong chin, small ears, brows higher; brown waxed moustache |
| student (new: `people-student`, `near-student`) | an African man of 24 | half his skull, 12 % the man of 50's, the rest MakeHuman's; leaner long face, longer nose with a slight hump, high cheekbones, narrower longer chin, eyes further apart, brows higher and grown anew, short curled hair (`crop`), moustache. The customer's suit, in blue, black, grey or brown |
| doctor (new: `people-doctor`, `near-doctor`) | an African man of 64 | 46 % his skull, 16 % the second man's; long square face, straight longer nose, broader longer chin, high forehead, larger ears, grey curled hair and moustache. The gentleman's frock coat, bowler, soft or top hat |
| grandmother | a woman of 60 and another | 26 % and 18 % of their skulls, the rest MakeHuman's at 74; first try (40 % of the older one) could be matched by frown, lip and the furrows at the mouth and was thrown away; now a rounder face, corners of the mouth up, small eyes closer together, long nose with a hump, frown and shadow on the lip painted out, grey hair in a knot |
| rider (the player, and the other cyclist) | the man of 50 | 28 % his skull, 3 % the second man's, the rest MakeHuman's at 26; crow's feet, bags and folds taken out of the skin (`young` in `head_tex.py`), fair skin, little stubble; brown hair and brows grown anew, short hair with a ragged nape, thin moustache with the tips up. Looks about 28 to 30 |
| schoolboy | no child was scanned | MakeHuman's boy of ten, 15 % of two women for liveliness, a woman's skin smoothed; his own hair, brows and beret |

The student and the doctor are two among many passers-by and are to be used sparingly: one of each at most in a crowd, walking, sitting at the café or talking like anybody else. They have to be entered in `src/life/pool.ts` (CAST) before they walk about.

## The plainer levels (stand-ins)
Each near figure's middle and far level is seen for some seconds after every jump, for longer on a slow computer, and always beyond 10 m. They used to come from the older file people-X: a thinned head, brows of a few cards, eyes without iris. `tools/assets/people/standin.mjs` (called by pack.mjs for every figure with a fine head) now makes them from the near figure itself: skin, lips, lids and iris are taken from its pictures into the corners; the single hairs become one closed shape in their own colour (hair, beard and moustache apart, so that dyes and shaved variants still work); brows are a thin patch; a hat keeps its own share of triangles; skin inside the clothes is left out. `tools/stage.mjs` puts these levels into the first file (people-X.bin). About 4,900 and 700 triangles (before: 4,200 and 600), 59 to 88 KB a figure (before: 64 to 85). `peek.mjs` draws them in a second without browser or Blender. Known faults: at the back of a stand-up collar the skin shows through, hat bands are ragged, the parting of the waiter is a slit.
- Hands of the middle level have 700 triangles (330 gave mittens). Cloth that lies unlit under other cloth is left out there, cotton and skirts excepted: thinned out, it came through shawls and coats as dark tears.
- A stand-up collar is pushed out where the real nape is thicker than the plain neck it was cut for (`collar_clear` in `near.py`).
- Hanging hands: `RELAX` in `clips.py` is added to a rest hand that is already half closed, so it is mostly below nought. With more curl on top the fingers bent out of sight and the hands read as fists.
- `life_clips.glb` got its open hands by `hands_only.py old.glb new.glb out.glb`, which takes over finger tracks only: building it again with today's `clips.py` also moves feet and skirts, which nobody has looked at. The raw file with the right hands is `artifacts/life/clips.glb`. The Temple's clips have no hanging hands.
- More cloth colours: `MORE` in `outfits.py` (inferred), always after the first ones, so looks below the old count keep their colours. The number of dyes must share no factor with the number of hats. Write them into the files with `relook.py`, then `tools/stage.mjs`.
- Bare forearms take the tone of the scanned wrist (`arm` in `head_tex.py`).

## The rider
- **Nape:** the hair of every man now ends in a ragged line that thins out over a finger's breadth (`NAPE` in near.py), in the points, the painted scalp and the strands alike. The other men get it when they are built again.
- **Crown:** `make.sh bare-rider`, then `node tools/assets/people/rider_hair.mjs` writes `public/models/rider-crown.glb` (scalp and parted hair in the frame of the head bone, 36,000 triangles, 375 KB to fetch). `rig.ts` loads it with the rest of him into `man.crown` and has it compiled at once; before it comes, a plain dome stands in. Whoever takes his hat off sets `man.crown.visible`.
- **Jacket:** joined to its new skirt (`even_skirt`) it had lost its fold map and was as smooth as felt; it is split again now. `style='norfolk'` draws the stitched pleats of the back into the map and presses the cloth in at the armhole, `gain` strengthens the folds, `belt(at, loops)` sets buckle and keepers. The jacket with pleats and belt is inferred from cyclists' dress of the time, not taken from one source. The herringbone is a third smaller.
- **Gathered sleeves** (lady, bourgeoise): a bound cord round the armhole, thin on the shoulder and thick under the arm (`sewn`), closes the dark gaps.
- His nape is worked out as open skin (floor .62, `after` in `heads.py`): the shade is baked with the head upright, and bent over the bars the shut skin came out of the collar and glowed dark red. Nape and ears are cooled (`cool` in `head_tex.py`) and his ears let less sun through. The light through ears and hair ends (`Thin` in `src/render/heads.ts`) is part of the sun's own light now and stays out in shade.
- His elbows: blending the skin of a bent joint turned the normals up to 70 degrees away from the cloth, black smudges in low sun. `bent` in `drape.py` keeps normals there that are 70 % those of the riding pose. A soft dark fold is left at the elbow when he stands.
- His lapels lie on the cut edge of the coat, which is straightened after draping (`wardrobe.py`); the button strip goes under the cloth steeply, or its edge comes out as a saw.
- Stiff cuffs move with the end of the sleeve, and the sleeve is lifted over them (`over_cuffs` in `near.py`; gentleman and doctor). Small cotton parts (collar, cuffs) are packed whole (`pack.mjs`): thinned, their two layers came through each other in dark patches. All near figures are packed that way since 24 December. In the middle level such parts keep at least 160 triangles: with their share alone the shirt front was gone, and one saw the street through the opening of the coat.

## People near the lens, 24 December
- **Middle level in cloth:** it has no pictures, and close to the lens it looked like clay. `crowd.ts` now works creases and threads out of where a corner sits on the figure at rest; the fourth byte of the normal says what is cloth (`onedraw.ts`). Full to 9 m, gone at 24 m. Faces there are still plain colour.
- **Who stands close in it:** nobody for want of a model. The near levels are made one after another, so after a jump some stay plain for several seconds. The five scanned people (`people-s-*`) have their near level in their own file, not in a `near-s-*.glb`.
- **Scanned people's skin:** `TONE` in `src/render/scans.ts` (shop girl, stallholder, grandmother): beside the others their skin was too light and stood white in the shade.
- **Old workman:** the light and dark hairs of beard and head are closer to each other in tone; far apart they flickered as white specks. His neck is less red.
- **Laundress and market woman:** a gathered blouse with collar, buttoned strip and wide sleeves rolled three times over the elbow (`rolled`, `buttoned` in `near.py`, `pleats` and `full` in `wear.shirt`). Long full sleeves, high necks and gathered blouses are in `reference/crowds-clothing/1895-devant-un-grand-magasin-ph113.jpg`; that these two roll them up at work, and the number of turns, is **inferred**. The market woman has no shawl any more: in the length that shows the sleeves it looked like a tunic of today. Its colours went to her bodice.
- **Porter** (`porter` in `near.py` and `outfits.py`): loose collarless shirt with rolled sleeves, flannel sash wound three times (`wd.sash`), corduroys, neckerchief, broad round straw hat (`kind='straw'`), or a cap. Shirt, sash and straw hat are on the men who card wool on the quays in `reference/street-trades/1899-cardeurs-de-matelas-sur-les-quais-paris-ph1145.jpg`; corduroys and sleeves turned up in `1890-paul-geniaux-fish-porters-*`. Both pictures are a little later than 1896 or of uncertain year. Colours (red, blue or black sash) and the neckerchief are **inferred**.
- **Eyes:** `gaze.ts` lets the eyes wander and the lids blink also when somebody has nobody to look at; `actors.ts` gives every near person a gaze for that. Beyond 4 m only every second frame.
- **What near people cost** (High, 2560x1440, Vieille-du-Temple, settled, busy Mac): 7 to 10 of them about 4 ms together. Their triangles make no measurable difference; it is the ten or so drawings each. So people out of the picture do without the near model, eyes' wet and loose hairs end at 6 m, buttons at 8.5 m. A gain from this is not proven: 38.6 against 41.5 ms over 16 values, within the scatter.
