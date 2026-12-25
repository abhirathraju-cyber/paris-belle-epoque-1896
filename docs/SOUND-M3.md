# M3: sounds for areas 2 and 3

Written as a plan on 23 December 2026; built on 24 December (section "What plays now"). The areas are those of docs/M3.md. Same rules as today: only CC0, public domain or CC BY; no real person's voice imitated.

**S** has a source at the end, **I** inferred, **ours** invented. Hours are ours unless marked.

## What each place should say by ear
- **Rue de Rivoli:** wide, busy and even. Many light wheels, few cries. One notices that one has left the old streets.
- **Place de l'Hôtel de Ville:** suddenly open. The wheels draw back, one hears single steps, pigeons, a cab horse shaking its bit, and the clock every quarter of an hour.
- **The Bazar:** a crowd that moves and handles things. The door is the event: noise in, noise out.
- **Upper quay:** the town on one side, nothing on the other. River below, wind, a whistle that comes back from the island.
- **Low quay:** the town is gone, one hears it only over the wall. Water, wood, ropes, shovels, men.

## Area 2: Rivoli, Hôtel de Ville, Bazar
| Sound | Where, when | How | From |
|---|---|---|---|
| Traffic on a long straight street | whole street, thickest 8 to 10 and 17 to 19 | our wheels, hooves and horn; a low bed for what is beyond 60 m | have it |
| Road surface | setts proposed, not proved (docs/M3.md, open questions). The map's surface decides, the sound follows it | have both | |
| Horse tram on rails | line TK in this street, line TC on the upper quay (docs/M3.md): hooves, rumble, rail joints, flange squeal in the bends, no motor | rolling parts only | candidate 1 |
| Clock of the Hôtel de Ville: every quarter | campanile, about 50 m up (**S** for clock, 1882, height and quarters) | our `bell_hour`, tuned to another pitch, one to three double strokes for the quarters. Pitch and pattern **ours**: the melody it plays today is not to be used | have it; candidate 2 |
| Saint-Gervais | hour and angelus, a few seconds late | our bells, another pitch | have it |
| Cab rank on the square | snorts, harness, a nosebag, a whip put away | have it | |
| Pigeons on the square, up at once when ridden through | daylight | have it | |
| Fountains | only if the model has them (docs/M3.md) | our fountain; candidate 3 | |
| Municipal guard changing, a word of command | main door, once or twice a day (**I**) | steps in time from `steps`; one Piper line, plain machine voice | make |
| Bazar, outside | goods on the pavement: tin, crockery, wooden toys handled; a salesman calling prices (**I**) | `coins`, `odds`, `table`; four or five Piper lines | have it, lines to write |
| Bazar, through the open door | murmur of a big room, wooden floor, a shop bell, paper being wrapped | our `few` and `steps` through a room echo of about 1.1 s | candidates 4, 5 |
| Barracks | a drum or bugle heard over the roofs, morning and evening (**I**) | only if a free recording of a French call turns up. No melody written from memory | none found |

New echo: one, for the square. First answers after 150 to 300 ms from the great front, weak and few. The Rue de Rivoli uses today's wide street.

## Area 3: the quays
| Sound | Where, when | How | From |
|---|---|---|---|
| Water against stone and hulls | all along the edge; three moving sources, the nearest points of the bank, never one for the whole river | loop, two pitches | candidates 6, 7 |
| River's breath from the bridge or upper quay | under everything, only below 500 Hz | filtered water | candidate 8 |
| Barges: hulls grinding, ropes pulled tight, planks | at each moored barge, slow and irregular, more after a steamer passes | shots | candidates 9, 10, 11 |
| Steamer's wash | 8 to 15 s after a boat goes by, along the bank | water loop raised, then hull creaks | 6 with 9 |
| Laundry boat | one, on the far bank at the island (docs/M3.md): flat wooden beaters on wet cloth, two to six women out of step, the sound arriving about a third of a second after the arm; brushes and talk only on the wind. 7 to 18, not on Sunday (**I**) | beaters: our carpet stroke made shorter and wetter, or candidate 12; brushes 13; voices have it | |
| Steam tug or chain tug with its barges | twice an hour. Slow double puffs, paddle or screw, chain over the drum for a chain tug. Chain towing on the Seine: **S**; that it still ran through this reach in 1896: **I** | puffs from a small steam engine, slowed | candidates 14, 15 |
| Whistle before a bridge | two notes at most; its echo from the Île Saint-Louis after about half a second (distance to be read from the map) | our train whistle is too shrill | candidate 16 |
| Passenger steamers and their pontoon | short bell, gangplank down, a man calling the stop, chain (**I**) | bell 17, `door`, one Piper line | |
| Sand and stone being landed | shovels in wet sand, barrows on planks, and at the Pont Marie a **steam crane** with a grab (**S**, picture about 1890): puffs, chain, the grab's fall | shovel 18; ratchet made by arithmetic; wheels have it | |
| Casks rolled over setts | near the wine boats | wheel on setts plus hollow wood | candidate 19 |
| Bookstalls | lids propped up in the morning, let down at dusk, pages turned, a low word about a price. Boxes on the parapet were allowed to stay overnight from 1891 (**S**); six sellers on the Quai de l'Hôtel de Ville, none on the Quai des Célestins (**S**, docs/M3.md) | lids: `door` without its latch; `paper` | have it |
| Dog clippers and mattress carders | pictures of 1895 and 1899 on these quays (docs/M3.md) | dog have it; shears and carding made from short brushed noise | make |
| Anglers | silence, and now and then a small plop | `splash`, quiet | have it |
| Under a bridge | wheels overhead go dull, drips, steps ring | one new echo, stone vault, about 1.8 s; a low-pass on the street | make |
| Gulls | **leave out**: May, and we have no source for them here | | |

New echoes: one vault, one for the low quay (a wall on one side only: one strong answer after 10 to 60 ms, nothing from the river).

## What plays now
In `src/sound/seine.ts`, on the dev server with `?m3` only. A sound hangs on something that is there to be seen; where the model stands still, no work is heard that it does not do.
- **Quays and port:** water at the two nearest places of the bank, the river's breath, hulls and ropes at each barge, shovels at the sand, sacks thrown down, stones thrown by the boys, a float now and then, booksellers' pages and lids, beaters of the laundry boat across the arm.
- **Passenger steamer:** a small screw steamer (**S**, docs/M3.md), so an engine and no paddles. Bell at the landing stage; short whistle before a bridge and its echo half a second later (**I**); wash along the bank some 7 to 23 s after it has gone by.
- **Steam crane:** boiler, a chain, coal. No winch, because the model does not turn.
- **Low quay:** the street above is heard only over the wall. Echoes for one wall and for a bridge's arch.
- **Arsenal basin:** water, barges, casks, two cranes. Behind the gates of the Célestins barracks horses and a farrier (**I**).
- **Rue de Rivoli:** tram on rails (a double knock at each joint, everywhere on the bigger map), the hose, the sentries' rifle butts, the wedding's clapping and the photographer's plate and shutter, goods on the Bazar's tables and the murmur behind its doors.
- **Clock of the Hôtel de Ville:** hours only. It has quarters, but an hour of the game lasts two minutes and no other clock in it strikes them.
- **Rooms:** the market hall (echo of stone under a timber roof, murmur, scales, paper, coins, fowls, leather and wooden clogs) and the dealer (his clock, an old chair; open to the street).
- **Spoken lines:** made with the same two machine voices as the public ones, kept in `src/sound/m3/v` (`tools/audio/voices.py <folder> m3`).
- **Not made:** tug and chain tug, the guard's relief, barracks calls, dog clippers, casks rolled: nobody does it in the picture yet, or no source. Gulls: no source.

## Candidate recordings
Licences read from each item's own page data on archive.org, 23 December 2026. CC0 items are the USC and Sunset Editorial sound effects libraries.

| | Recording | Licence | Watch for |
|---|---|---|---|
| 1 | GOLD_TAPE_50_Trolley: G50-02 Rumbling with Clangs, G50-03 Squeak and Rumbling, G50-07 Passes By | CC0 | electric motor hum; use the squeal and rail joints only |
| 2 | aporee_47237_53676, church bells in Ménilmontant, Paris (Felix Blume) | Public Domain Mark | a full peal, for Sundays |
| 3 | SSE_Library_WATER: Water fountain, decorative, courtyard | CC0 | |
| 4 | SSE_Library_AMBIENCE: Large hotel lobby; Hotel lobby, bg walla | CC0 | English words, telephones |
| 5 | Red_Library_Foley_Props_1: R04-33 Wrapping Paper | CC0 | |
| 6 | GOLD_TAPE_53_54_Water: G54-31 Water Lapping, G54-04 Pier Lap | CC0 | sea swell: too slow for a river |
| 7 | aporee_33675_38745, a boat passing on the Seine near Notre-Dame (Vincent Duseigne) | CC BY 3.0 | motor and modern traffic; perhaps only the wash |
| 8 | GOLD_TAPE_53_54_Water: G53-21 River Water | CC0 | |
| 9 | aporee_38887_44415, mooring ropes of barges groaning, Saône, Lyon (desartsonnants) | Public Domain Mark | the best find: the right thing in the right country |
| 10 | SSE_Library_BOATS: Boat creaking, moving against dock | CC0 | 9 s only |
| 11 | Red_Library_Creaks: R28-03 Large Wood Ship Creaking | CC0 | too large a ship if used often |
| 12 | Red_Library_Foley_Props_5: R27-44 Wood Paddles Pounding | CC0 | dry; needs water under it |
| 13 | Red_Library_Foley_Props_2: R18-29 Scrub with Brush and Water | CC0 | |
| 14 | aporee_66849_77327, the steam boat VIC 32 at Banavie, Scotland (Simon Opit) | Public Domain Mark | moored, not under way; a true small steam vessel |
| 15 | GOLD_TAPE_22_Boats: G22-24 Steam Boat or Barge; GOLD_TAPE_23_Riverboat: G23-04 Very Slow Riverboat | CC0 | an American paddle steamer is far bigger |
| 16 | Red_Library_Bells_Horns_Whistles: R20-36 Boat Steam Whistle | CC0 | |
| 17 | GOLD_TAPE_19_20_Bells_Buzzers: G20-17 Ship's Bell | CC0 | |
| 18 | Red_Library_Tools: R08-57 Digging with Shovel, R17-56 Metal Shovel | CC0 | |
| 19 | SSE_Library_WOOD: Wooden barrel drop, several | CC0 | falls, not rolling |

Link of each: `https://archive.org/details/` and the item's name. Looked at and refused: many quay and harbour recordings on radio aporee under NC, ND or SA licences.

## What became of the candidates
Looked at as spectrograms and measured, not heard. Cut by `tools/audio/m3.py` into `src/sound/m3` (outside `public/`, and not in the public build). All but one CC0; `ropes` is public domain.

| Sound | From | |
|---|---|---|
| `lap` 16 s loop, `river` 13 s loop | 6 (Water Lapping), 8 | `river` holds only 190 to 900 Hz: a tape hum at about 80 Hz had to go |
| `hull` 8 pieces | 10, 11 | knocks and two long groans from the dock; four slow creaks of a ship, use seldom |
| `ropes` 5 pieces | 9 | weaker than hoped: town rumble covers all under 450 Hz, so only the dry ticks and knocks of the ropes are left |
| `beetle` 8 blows, `scrub` 4 pieces | 12, 13 | for the laundry boat |
| `steamer` 6.9 s loop, `tug` 5.1 s loop | 15 | cut to whole engine strokes, 8 a second and 1.4 a second |
| `whistle` 1 long, 3 short; `shipbell` 2 | 16, 17 | |
| `shovel` 6, `cask` 6, `wrap` 4 | 18, 19, 5 | `shovel` and `cask` already serve the streets |
| `bighall` 18 s loop | 4 (Large hotel lobby) | no words found by a speech recogniser; the murmur of the Blancs-Manteaux market now, of the Bazar later |

Refused: 1, the trolleys (electric motor under everything; what is left of rails is not worth it, so rail joints and squeal must be made); 7, the boat at Notre-Dame (motor, modern town); 14, the steam boat VIC 32 (a steady whine, no strokes); Pier Lap (sea swell every four seconds); the metal shovel (rings on concrete). GOLD_TAPE_25_Clocks was looked at for the watchmakers and refused: its page states no licence.

## Size and order
- The cut files for both areas come to about 0.65 MB (the trades of area 1 have 0.3 MB of their own); loaded when the rider comes near, so the first load does not grow.
- The computer's limit stays: 28 voices at once, one new loop a frame, echoes worked out in a worker.
- Order: Hôtel de Ville clock and square echo; water and barge ropes; laundry boat; tug with whistle; Bazar door; the rest.

## To settle first
Answered on 23 December in docs/M3.md, "open questions answered". Left: the road surface of the Rue de Rivoli at the Hôtel de Ville, and laundry boats at the Pont Marie and the Célestins.

## Sources
- Clock given in 1882 by Henri Lepeaute (so spelt there), about 50 m up, sounding the quarters: https://www.paris.fr/pages/l-hotel-de-ville-abrite-cinq-lieux-insolites-7659 (tells of today; that it struck quarters in 1896 follows from the clock being the same, I)
- 64 laundry boats in the region in 1880, 23 of them in Paris: https://www.pariszigzag.fr/insolite/histoire-insolite-paris/la-petite-histoire-des-bateaux-lavoirs-parisiens/ (popular history)
- Bookstall boxes allowed to stay overnight from 1891: https://www.paris.fr/pages/les-bouquinistes-et-paris-histoire-d-amour-en-majuscules-7886. It names the Quai de l'Hôtel de Ville only for today, the Quai des Célestins not at all
- Chain towing on the Seine: a chain steamer on the upper river from Paris to Montereau about 1850, a new magnetic drum on the lower river near Paris in November 1892: https://en.wikipedia.org/wiki/Chain_boat (gives no year for the end)
