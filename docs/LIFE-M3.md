# Life in area 2: Rue de Rivoli, Place Baudoyer, the square of the Hôtel de Ville
Plan, 23 December, nothing built yet. **S** source or picture named, **I** inferred, **?** looked for and not found. Traffic, trams and offices: the table in `docs/M3.md`.

## What was asked, and what is right for Tuesday 26 May 1896
| Asked | Answer | Sure |
|---|---|---|
| 42,000 vehicles a day | About 2,500 to 3,000 an hour by day, if four fifths pass between 8 and 20. At 2.6 m a second that is some 30 on every 100 m of street, both ways together: more than we can draw close by. The count's place is not given; ours is the quieter, eastern end | count **S**, the rest **I** |
| Policemen directing traffic | **No white baton**: first in the press on 21 July 1896 (`docs/SOURCES.md`). One or two on foot at the crossings, who step out and stop a cab with a raised hand now and then; no post, no arm signals like a later traffic policeman | baton **S**, hand **I** |
| Crossing-sweepers | **Not as in London**: nothing found for Paris. Instead men of the city: one with a hose on little wheels washing the road, one with a broom at the gutter | hose in this very street **S** (`street-cleaning/1890-arrosage-a-la-lance-rue-de-rivoli-*`), broom **I** |
| Wedding on the steps of the Hôtel de Ville | **Wrong building.** Civil weddings are held at the town hall of the arrondissement. For the 4th that is the Mairie on **Place Baudoyer**, with its Salle des Mariages. The party waits there, with hired carriages at the kerb | hall **S** (Baedeker 1896, about p. 67), carriages **I** |
| Is Tuesday right? | Tuesday was the favourite day in France before Saturday took over. Fixed days at the Paris town halls: **?** So one party in the morning, not a row of them | day **S**, weak (rfgenealogie.com, one researcher's figures and INSEE), hours **I** |
| Sentries at the Napoléon barracks | A sentry of the Garde républicaine at the middle gate. That the Guard lay there is told without dates; who held it in 1896 is **?** | dress **S** (Atget, 1898-1900), post **I** |
| Tables of the GRAND BAZAR on the pavement | Kept. The firm began with street sellers, which is told in several histories; tables outside in 1896 are **?** | **I** |
| Cab stand and kiosks on the square | Kept. Newspaper kiosk, advertising column, cab rank along the garden side | places **I** |
| Clerks of the Hôtel de Ville | In between 9 and 10, out for lunch at noon, out for good from 5: dark coats, bowlers, a few top hats, papers under the arm | **I** |

## What you see in ten seconds
1. **Road, all day.** Two streams, keeping right. By kind, of ten: four cabs, two vans and drays, one omnibus (R and T stop at the Rue du Bourg-Tibourg), one tram TK on its rails, one market or hand cart, one private carriage. Shares **I**. A van unloads at the Bazar and the stream bends round it; every few minutes a jam at the Rue du Temple, drivers shouting, until the policeman steps in.
2. **Bazar.** Five tables under the awnings: pans, lamps, tools, toys, umbrellas. Women turn things over, a shop walker in black watches, a boy demonstrates a toy, a parcel is carried to a cab. The densest pavement in the game.
3. **Square.** Cab rank with nosebags and a driver asleep, kiosk with readers, flower seller, two children and a nurse on a bench, pigeons, clerks crossing in waves.
4. **Place Baudoyer, 10 to 12.** The wedding: bride and groom come down the steps, the guests form up, a photographer lines them up, rice is not thrown (**?**), off in three carriages. In other hours people with papers, a quarrel over a certificate.
5. **Barracks.** Sentry, relief every two hours, a corporal with two men; a girl with a basket stops to talk and is sent on.
6. **Hose.** The spray crosses the road, a cab waits, ladies lift their skirts, the rider gets wet if he does not wait.
Rain clears the tables, opens umbrellas and fills the omnibus; from 19 the lamps, the cafes and the walk home eastwards; after 23 a last cab and the sweeper.

## How it stays under 1,500 draws
What it costs now (parts of the model files counted): a carriage near by is about 30 draws and its horse and driver some 13 more, an omnibus with its team and riders some 90. Beyond about 26 m all carriages and horses together are **two** draws, and the far crowd is one mesh for each level. So the price is what stands close, not how many there are.

| Step | Effect |
|---|---|
| **1. Close carriages in one draw each.** The middle level already puts every wheel and bone in one table; do the same for the close level, one mesh for each material, shared by all carriages | the big one: with six carriages close by, about 300 draws become about 12 |
| **2. No more full carriages than now.** The same pool follows the rider, as in the four streets | no new memory |
| **3. A far stream.** Beyond 60 m, 40 more carriages as copies of the far level that only roll along the lane, in the same two draws. One that comes nearer than 60 m changes places with a real one, or turns off into a side street | the full street, for no draws and little time |
| **4. People** from the same pool of 337. Shoppers and clerks are the ordinary walkers with other errands; crowd share up to 1.3 here, down behind the houses | none |
| **5. Tables, kiosks, benches** in one mesh for each material for the whole square | about 15 |
| **6. Limits:** four carriages at the close level, the omnibus and tram first; people at the closest level as today (26 at most) | cap |

Aim: my part under 400 draws and 3 ms, the whole frame under 1,500 at the corner of the Rue du Temple at 17:30. **Step 1 is the condition**: if it fails, the street gets carriages at the middle level from 12 m on instead of 26, which shows on the wheels.

## Order
1. Step 1, measured on the Place de la Bastille; it helps the demo as well. Touches `src/world/{fleet,vehicles}.ts`, shared with the performance work.
2. Lanes, TK, far stream, policeman at the crossing. Then stop and measure.
3. Bazar and square. 4. Wedding, barracks, hose. 5. Rain, evening, night.

**Needed from others:** lanes and pavements of area 2 in `net.json`; a free strip of 1.2 m before the Bazar; the steps and the door of the Mairie as places; the kerb of the cab rank.
