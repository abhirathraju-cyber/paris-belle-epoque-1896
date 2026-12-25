# Licences of everything that is not code

The [GNU Affero General Public License, version 3](LICENSE) covers the program code: `src`, `tools` and `tests`, except the data files named below. Everything else is listed here. The full list of items, authors and links is in [docs/CREDITS.md](docs/CREDITS.md).

| What | Where | Licence |
|---|---|---|
| Map data: streets, houses, plots, heights, trees | `data`, `public/world`, `public/stage`, `public/raw/m3/world`, `src/world/areas/*.json`, `src/world/city.json`, and other data made from the map | [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). © OpenStreetMap contributors, Apur, Ville de Paris; changed to 1896 by this project. If you publish a changed version, it must stay under the same licence and name these sources |
| People made from 3D scans | `public/models/near-*`, `public/models/people-s-*`, their textures in `public/tex` and `public/raw`, and other people's models that credit HSRD-100 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). HSRD-100, Digital Reality Lab; faces, hair and clothes changed. See the note below |
| Movements of the people | clips in `public/models` | CC BY 4.0. The 100STYLE Dataset, Ian Mason and others; retargeted and cleaned |
| Spoken lines | `public/audio` | Made with Piper voices trained on CC BY 4.0 recordings (Multilingual LibriSpeech, SIWIS, Hi-Fi TTS) |
| Sparrows, swifts, schoolyard | `public/audio` | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Vincent Duseigne; georgescastagne |
| Other recordings, surface textures, base bodies | `public/audio`, `public/tex`, `public/models` | CC0 or public domain, item by item in the credits |
| Posters and prints of before June 1896 | `public/tex` | The works are in the public domain; the pictures come from Paris Musées (CC0), the Library of Congress, the Bibliothèque nationale de France and others. **The Bibliothèque nationale asks for a fee when its pictures are used commercially**: see its [terms](https://www.bnf.fr/fr/faire-une-utilisation-commerciale-dune-reproduction). Those pictures are the ones from Gallica (18 posters) and two rows of prints in the credits |
| Lettering | baked into pictures in `public/tex` | Drawn with fonts under the SIL Open Font Licence 1.1. No font file is included |
| Our own models, textures, sounds, pictures and texts | the rest of `public`, `docs`, and the words spoken and shown in the game | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/): name "the Paris, 1896 project" and link here |

**The people in the scans.** They agreed to be scanned, and their faces have been changed here so that nobody should be recognisable. Please don't try to identify them, and don't undo those changes.

**Libraries.** three.js and meshoptimizer are under the MIT licence. The tools that `npm install` fetches keep their own licences.

If something here is yours and is credited wrongly, please open an issue and it will be put right.
