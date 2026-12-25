# Place de la Bastille at Rue Saint-Antoine, 26 May 1896

Brief for modellers. Confidence: **C** certain, **L** likely, **I** inferred (our reading or an estimate; change it if a better source turns up). "Seen" means we looked at the photo named. Positions are metres east / north of the July Column (E, N); in three.js, z = -N. Source keys are at the end. Photos are in `reference/` (jpgs are not in git; `node tools/refs.mjs` fetches them).

## 1. Get this right first
- Rue Saint-Antoine opens on the **west** side. Odd numbers are the south side, even the north. (C, W1)
- **South corner: 3 Place de la Bastille / 1 Rue Saint-Antoine**, dark stone, ribbed dome on a rounded corner. **North corner: 5-7 Place de la Bastille / 2 Rue Saint-Antoine / 8 Rue de la Bastille, the clothing store "Aux Phares de la Bastille"**, with two lantern-topped domes. Both are in the 1878 view, so both stand in 1896. (C, P7, W2)
- North from there: Rue de la Bastille (opened 1877), 1 Boulevard Beaumarchais, Boulevard Beaumarchais, Boulevard Richard-Lenoir. South: 1 Place de la Bastille, then Boulevard Henri IV. (C, W2, D)
- **Must not appear:** Metro stairs, lamps or works (line 1 opened 1900); electric or steam trams; overhead wires; motor buses; the Beaumarchais statue at Rue des Tournelles (unveiled May 1897, V). Four of the six best photos show later items: see section 9.

## 2. Buildings
Heights are the city's modern roof data (A: median / maximum above ground). They hold for buildings that survive (L); storey and window counts are from photos.

### 5-7 Place de la Bastille, "Aux Phares de la Bastille" (E -60, N 50)
| Fact | Conf. | Source |
|---|---|---|
| Footprint 678 m2; corners about (-69, 28), (-57, 62), (-81, 57), (-86, 31); so about 36 m of front on the square | C | A |
| Roof 23.4 m median, 27 m maximum; the lanterns may be missing from this data | L | A |
| Building survives. **Front on the square, bottom to top (M1):** (0) tall arched openings about 1.5 storeys high, one per bay, in warm stone; (1) windows under pointed pediments, small iron guards; (2) plain windows with shutters under a small flat hood; (3) the same without pediments; bracketed cornice; (4) set-back plain floor behind one unbroken iron balcony; (5) steep slate mansard, one tall dormer per bay. Tall chimney blocks across the roof | C | M1, P1, P9 |
| **8 bays** between the rounded corners, 2 windows on each corner facing the square | C | M1, P9 |
| Each corner: dome with round windows, then a glazed lantern with a small cap (the "phares") | C | P1, P2, P7, P9 |
| The lanterns are gone today; only an iron ring is left on each slate dome | C | M1 |
| Central arched door on the square | C 1910, L 1896 | P1 |
| Awnings: red-orange canopy round the corner in 1882, striped canvas in 1910 | L | `phares-bastille/1882-*.jpg`, P1 |
| **Signs in 1896**, gold capitals on two dark bands that wrap the corners. Lower band, above the shop: HABILLEMENTS POUR HOMMES ET ENFANTS, corner BONNETERIE. Upper band, at the long balcony: VÊTEMENTS SUR MESURE, VÊTEMENTS DE TRAVAIL, corner DRAPERIE. Smaller shop signs CORDONNERIE and ARTICLES DE VOYAGE. Dark letters AUX PHARES DE LA BASTILLE in a frame on the roof | L (the shop's own 1896 poster, an artist's drawing) | P9 |
| First-floor windows have pointed pediments; floors 1 to 3 pale stone; dark mansard and domes; round windows at the foot of each dome | L | P9 |
| Name in letters round the dome, and the first floor painted dark: seen 1910-12 only, so leave both out | I | P1, P2 |
| Men's ready-made clothing; the women's department opened in 1896 (Pal's poster) | L | W3 |
| Now the Banque de France | C | W2 |

### 3 Place de la Bastille / 1 Rue Saint-Antoine (E -78, N -5)
| Fact | Conf. | Source |
|---|---|---|
| Roof 23.9 / 27.1 m | L | A |
| Building survives. **Bottom to top (M2):** (0) café, awnings; (1) low floor with small guards; (2) long balcony on big carved brackets; (3) tall windows, single balconies, flat columns between them; (4) long balcony; (5) second long balcony, set back; (6) slate mansard | C | M2, P2 |
| Rounded corner 3 windows wide, arched head over the middle one; 5 bays on Rue Saint-Antoine; about 4 on the square before no. 1 | C / L | M2 |
| Dome: grey slate, round-headed dormers, small finial; metal ribs seen about 1900 | C | M2, P3 |
| Stone sooted much darker than the Phares; the clean cream of today is wrong for 1896 | C 1912, L 1896 | P2 |
| Ground-floor café; a terrace pavilion signed **AU CANON** with a model cannon on top | C 1910-12, I 1896 | P1, P2 |
| "SOMNOL" and "INSTITUT DENTAIRE" letters are later: leave them off | L | P2 |

### 1 Place de la Bastille / Boulevard Henri IV (E -81, N -15)
Built 1868 (L, D). Plain Haussmann type, 23.4 / 25 m (L, A).

### 1 Boulevard Beaumarchais / 11 Rue de la Bastille (E -45, N 95)
Rounded corner, five or six floors, continuous balconies, 23.3 / 25.5 m (L, A, P1, P6). **Grande Taverne Gruber**: lunch 2.75 fr, dinner 3 fr with coffee (C, B). No. 3 next door: restaurant **Aux Quatre Sergents** (C, B). Charles Gallot's photograph studio was at no. 1 until about 1900 (L, W4).

### Rue de la Bastille
Bofinger, no. 3, is a **small** brasserie in 1896; its glass dome and big front are 1919-21 (C, M). Heights: 1 = 21, 2 = 24, 3 = 15, 4 and 6 = 22, 5 = 17, 7 = 19.5, 9 = 21.6 (L, A).

### Rue Saint-Antoine
Street 21.5 m wide, 603 m long (C, W1).

| South (odd) | Height m | North (even) | Height m |
|---|---|---|---|
| 3 | 23.7 / 28.5 | 4 | 23.2 |
| 5 | 27.3 / 29.4 | 6 | 23.8 |
| 7-9, low old house | 18.7 / 27.6 | 8 | 23.9 |
| 11 | 17.9 / 22.5 | 10 | 20.4 / 23.6 |
| 13 | 21.8 | 12-14 | 20 |
| 15 | 13.2 | 16 | 23.9 |
| 17, Temple du Marais | dome 36 | 18, 20, 22 | 19.8 |
| 19 | 19.7 | 24 | 20.4 |
| 21, Hôtel de Mayenne | 16.1 / 21.1 | 26 | 18.4 |
| 23, 25, 27 | 18.1, 21, 21.3 | 28 | 23.2 |
| 29, 31 | 21.8, 22.4 | 30 | 21.9 |

- 4 to 8 carry on the Phares line: plain Haussmann, long balconies, mansards (C, P1, P3).
- Beyond, older flat plaster fronts: four or five floors, 2 to 5 bays, white or grey louvred shutters, small iron window guards, uneven rooflines, big bare chimney walls (C 1914, L 1896: `rue-saint-antoine/1914-la-rue-st-antoine-et-l-impasse-guemenee-a13644.jpg`). This colour plate is our best evidence for wall colour: **pale grey to off-white, not honey**.
- Shop fronts there are dark painted wood with gilt letters; plain canvas awnings; hanging signs (same photo). "Café Biard 10c" is later or unproved in 1896: do not copy the name.

### East and north-east side (background)
- Between Rue du Faubourg Saint-Antoine and Rue de Charenton: low 17th and 18th century houses, about three floors over arched entresols, tile roofs; much whiter and lower than the west side (C, D, P4, P5).
- Signs seen about 1890-1900: "E. Binguet" (gas and electrical fitting), "Boll", "Roll", "Change", "Coiffeur", "Optique", "Garde-malades", "Billards", big painted gable adverts (C for the photo dates, P4, P5, P8).
- Gare de Vincennes, SE: two pedimented wings, glazed middle, long canopy, clock, "CHEMIN DE FER DE VINCENNES" on the shed gable, iron-railed forecourt (C, P4). Opened 1859, architect Cendrier (C, W5). Steam trains every quarter of an hour (C, B).

## 3. Ground
- **Carriageway: stone setts in straight courses**, worn and dusty, whole square (C, P1, P5, P8).
- Rue Saint-Antoine: setts too (I). Photos of 1906 and 1914 do not settle it, and many boulevards were wood-paved (B). No source found for wood here.
- Pavements and refuges: smooth asphalt with stone kerbs (L, B, P1). Kerbs stand about 12 to 15 cm (I).
- Column island: smooth, pale, one low kerb, roughly 32 m across (I, scaled from people in P4, +-10%).
- **Fortress outline** in the paving between Boulevard Henri IV and Rue Saint-Antoine: made 1880, so present (C, B). A line of darker setts between about 4 Rue Saint-Antoine and 3 Place de la Bastille (L, W1). Exact width unknown.
- Horse dung, straw and wet patches on the setts are plain in P6 (C for 1904, L for 1896).

## 4. Trees
Rows on the wide pavements in front of no. 3 and the Phares, on both sides of the mouth of Rue Saint-Antoine, and on both boulevards (C, P1, P3, P7). Tops reach about the third floor, 10 to 14 m (I). Planes today in the same places (C, M1, M2), probably planes then (L). In full leaf on 26 May (I). Iron grilles at the feet: not confirmed.

## 5. Lamps
- Gas on the square: cast-iron posts, dark bronze-green, fluted shaft, ornamented collar, round four-legged lantern with a crowned top (type C, P2, P4; colour I).
- Around the column: about 10 posts, one group close outside the railing and one at the island kerb (C, P4). About **5 m** to the top (I, scaled from people in P4).
- Refuges: taller posts on a moulded stone base (C, P1, P8), about 6 m (I). In 1879 some refuges had **three-to-five-lantern** candelabra (C for 1879: `place-bastille/1879-place-de-la-bastille-sous-la-neige-4eme-11eme-et-et-12eme-arrondisseme.jpg`); a large one still shows in P8 (L for 1896).
- Close views of the city's lamp types, posts and lanterns: `lamps/1858-*.jpg` (Marville; the boulevard type is PH1654 and PH1665). (C for the types.)
- Pavement posts in Rue Saint-Antoine: single, at the kerb, about 4 m (L, photos of 1906 and 1914; height I).
- **Electric:** one contemporary book says a row of electric lamps ran from the Bastille to the Madeleine since 1890 (F), but its detailed lists only cover République westwards. Treat the square as gas (I) and leave electric arcs out unless a photo proves them.

## 6. Trams and omnibuses
- Rails: grooved, flush with the setts, several curves crossing on the south and west sides, two tracks into Rue Saint-Antoine (C for 1904, L for 1896: P1, P6). P8 (1895) already shows double tracks in the foreground.
- **All trams here horse-drawn** (L). Steam cars reached line TI only on 23 June 1897 (C, T1). Compressed air ran from 1894 on another line, Cours de Vincennes to Saint-Augustin (C, T2). The guide of 1896 says nearly all were horse-drawn (B). Traction of Louvre-Vincennes is not stated outright.

| Line | Route | Conf. |
|---|---|---|
| Omnibus **E** | Madeleine - Bastille by the Grands Boulevards, 4.6 km; office at the start of Boulevard Bourdon | C, W6, B |
| Omnibus F | Place Wagram - Bastille | C, W6 |
| Omnibus Z | Grenelle - Bastille | C, W6 |
| Tram TI | Bastille - Cimetière de Saint-Ouen; starts on the square and leaves by Boulevard Beaumarchais | C, W6, B |
| Tram TL | Bastille - Porte Rapp | C, W6 |
| Tram TC | Place du Louvre - Vincennes by the quays, Boulevard Henri IV, the square and Rue du Faubourg Saint-Antoine; **not** Rue Saint-Antoine | B (Baedeker 1896, p. 302-304) |
| Tram TK | Quai du Louvre - Charenton by **Rue Saint-Antoine**, then right along the basin to the Pont d'Austerlitz; the only tram of the Louvre in Rue Saint-Antoine | C, B (p. 302-304) |
| Tram TY | République - Charenton, by Boulevard Beaumarchais | C, B |
| Tram Sud | Bastille - Charenton by Avenue Daumesnil | C, B |

- Omnibuses: old type 2 horses and 26 seats, newer 2 or 3 horses and 30 to 40 seats; trams about 50. Fares 30 centimes inside, 15 on top (C, B). Rear platform, stair, seats on the roof.
- **Line E livery.** Yellow lettering "MADELEINE - BASTILLE", smaller "Opéra, Bd Montmartre, Pte St Martin, Pce de la République", and a yellow rear plate "BASTILLE" (C, museum model, K). Each line had its own body colour and lamp colours (C, B). **Yellow body: L, not proved** (P5 shows a yellow omnibus on the square, but its colours were added by the printer). Red lamps: I (a guide of 1850, G).
- **Best model for the omnibus:** `omnibus/1932-omnibus-madeleine-bastille-*.jpg`, a kept line E vehicle in a 1932 parade: three grey horses abreast, six side windows, name board on the roof rail, route board with a square "E", lined panels, pale wheels, big rear wheels (C for form). The body looks dark there; plates of that kind can darken yellow, so it does not settle the colour.
- Second vehicle colour: dark green with cream upper panels (I, tram in P5; the 1882 Phares print also shows dark blue bodies with red seats).
- Cab lamps by district: blue in the north-east, the local colour; yellow, red and green elsewhere (C, B).

## 7. Street furniture
- Omnibus office on the south refuge: wooden hut with panelled sides, arched windows, low zinc roof, cresting (C 1904, L 1896: P6). Other offices at the head of Boulevard Richard-Lenoir (C 1878: P7).
- Domed advertising column with a newspaper stall against it (C 1904: P6). Wooden hut in front of the Phares (C 1910, I 1896: P1). Domed kiosk on the east pavement (C about 1902: P4).
- Large umbrella over a street seller by the column (C about 1902: P4). Telescope man, plan seller, tooth-puller about 1900: `place-bastille/1900-*.jpg`.

## 8. July Column
| Part | Fact | Conf. | Source |
|---|---|---|---|
| Whole | 50.52 m high. Baedeker's 154 ft (47 m) differs, probably without the figure | C / I | W7, B |
| Island and railing | Railing circle about 25 m across, on a low stone kerb; iron, fluted baluster-shaped posts, heavier piers at intervals, spiked crest; rounded stone kerb about 0.5 m, whole thing about **2 to 2.2 m**, taller than a man in a hat. Pavement edge a single granite kerb. Best close view: `police/1900-*ph1096.jpg` | C form, I sizes | P2, P4, PH1096 |
| Floor inside railing | Mosaic: light stars and curved panels on dark | C | P4 |
| Entrance | Gate and small glazed hut on the west side, door in the drum | C | P4 |
| Drum | White marble, 3 m high, 24 lion-head spouts on the cornice; about 16 m across | C; width I | W7, P4 |
| Square base | White marble, 24 bronze medallions, **6 a side**; dark plinth below | C | W7, P4 |
| Pedestal | Bronze; cocks at the corners holding garlands; **walking lion on the west face**, city arms on the east, dates of 27, 28, 29 July | C | W7, B, P4 |
| Shaft | Bronze, 23 m, 21 drums, about 4 m thick; four ornamented bands with lion heads; **fluted only below the lowest band and above the highest**; names between | C | W7, B, `july-column/1890-*ph73797.jpg` |
| Names | 504 (W7) or 615 (B) | uncertain | |
| Capital | Leafy, with lion heads and children; square gallery with railing, about 4.9 m wide | L | W7, S |
| Top | Small round lantern, ball, gilded Génie about 4 m: left foot on the ball, right leg back, torch in the **right** hand, broken chain in the left, star on the brow, wings open | C | W7 |
| Colour | Bronze dark brown-green, near black in shade; marble grey-white with dark runs under the cornice; figure bright gilt | L | P5, P4 |

## 9. The six photos to match
Camera places come from fitting known corners to the picture (`*`) or from reading the view. Errors are 5 to 15 m, more where marked. Direction is the compass bearing of the view centre.

| Key | File | Camera (E, N, height) | WGS84 | Looks | Use for / beware |
|---|---|---|---|---|---|
| P1* | `reference/place-bastille/1910-place-de-la-bastille-vers-1910.jpg` | -8, -20, 2.5 m | 48.85298, 2.36903 | 314° (NW), about 60° wide | Best view of both corners. Later: Metro stair, disc lamps, 1910 dress |
| P2 | `reference/place-bastille/1912-eugene-atget-eclipse-1912.jpg` | -17, -11, 1.5 m (weak, +-10 m) | 48.85307, 2.36891 | about 315° | Stone tones, lamp, railing. 17 April 1912; later signs |
| P3 | `reference/rue-saint-antoine/1900-paris-panorama.jpg` | 0, 0, about 45 m (gallery) | 48.85317, 2.36914 | about 280° | Roofs, trees, street width. After 1900; posted 1924 |
| P4 | `reference/july-column/1900-paris-colonne-de-juillet-place-de-la-bastille-cm-45.jpg` | -65, 30, about 20 m | 48.85343, 2.36825 | about 115° | Column base, island, lamps, station. Later: Metro stair |
| P5 | `reference/place-bastille/1890-place-de-la-bastille-paris-france-ca-1890-1900.jpg` | -95, -60, about 13 m (weak) | 48.85263, 2.36784 | about 55° | Traffic, setts, colours (printer's tints). **1890s, nothing later seen** |
| P6* | `reference/place-bastille/1904-clc-170-paris-place-de-la-bastille.jpg` | 4, -101, 2 m | 48.85225, 2.36919 | 335° | Office, kiosk, rails, skyline. Later: electric trams at left |

Also: **P9** `phares-bastille/1896-aux-phares-de-la-bastille-ouverture-d-un-rayon-de-conf-es-affiche-pal.jpg`, the shop's 1896 poster showing its own front and signs. **M1** `corner-modern/2024-immeuble-5-7-place-bastille-paris-iv-fr75-2024-08-10-4.jpg` and **M2** `corner-modern/2024-immeuble-3-place-bastille-paris-iv-fr75-2024-08-10-1.jpg`, the two corner fronts today, sharp enough to model from. **P7** `place-bastille/1875-place-de-la-bastille-1878.jpg` (print of 1878); **P8** `place-bastille/1895-le-diorama-photographique-publie-par-rueff-editeur-a-paris-a-raison-de.jpg` and `place-bastille/1897-clement-maurice-*.jpg`, the two nearest to our date, both looking east past the column base: use them for crowd, dress and lamp mix.

## 10. Still uncertain
Body colour of line E; café name at no. 3 in 1896; wood or stone in Rue Saint-Antoine; electric light on the square; lamp heights; paving pattern of the fortress outline. 45 Boulevard Henri IV is dated 1905: check before using it.

## Sources
- **A** APUR building heights, city open data, local `data/raw/apur.json`
- **B** Baedeker, *Paris and Environs*, 12th ed., 1896: https://archive.org/details/parisenvironswit02karl
- **D** City of Paris heritage study of the square: https://cdn.paris.fr/paris/2020/09/16/5323005bdfd96b99c244afae43592865.pdf
- **F** Figuier, *Merveilles de la science*, supplement: https://fr.wikisource.org/wiki/Les_Merveilles_de_la_science/L%E2%80%99art_de_l%E2%80%99%C3%89clairage_-_Suppl%C3%A9ment
- **G** https://cgma.wordpress.com/2011/02/24/1850-la-clef-des-omnibus-ou-tout-paris-en-omnibus/
- **K** Carnavalet model: https://www.parismuseescollections.paris.fr/fr/musee-carnavalet/oeuvres/modele-reduit-de-l-omnibus-madeleine-bastille
- **M** https://pop.culture.gouv.fr/notice/merimee/PA00086249
- **S** https://structurae.net/en/structures/july-column
- **T1** https://tramwayinfo.com/trampostcards/Postc95.htm ; **T2** https://tramwayinfo.com/tramways/Articles/Compair8.htm
- **V** https://www.paris.fr/pages/l-histoire-au-coin-de-la-rue-la-revolution-16749
- **W1** https://fr.wikipedia.org/wiki/Rue_Saint-Antoine_(Paris) ; **W2** https://fr.wikipedia.org/wiki/Rue_de_la_Bastille_(Paris) ; **W3** https://commons.wikimedia.org/wiki/Category:Aux_phares_de_la_Bastille ; **W4** https://fr.wikipedia.org/wiki/Boulevard_Beaumarchais ; **W5** https://fr.wikipedia.org/wiki/Gare_de_Paris-Bastille ; **W6** https://fr.wikipedia.org/wiki/Compagnie_g%C3%A9n%C3%A9rale_des_omnibus ; **W7** https://fr.wikipedia.org/wiki/Colonne_de_Juillet
- Photos: source pages are in `reference/index.json`
