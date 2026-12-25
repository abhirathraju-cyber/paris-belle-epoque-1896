# Paris, 1896

Ride a bicycle through the Marais on Tuesday 26 May 1896: more than 200 streets, from the Bastille and the Place des Vosges to the Seine, the Hôtel de Ville and the Arts et Métiers. There are cafés, churches and workshops to walk into, and the day runs from dawn to gaslight.

**Play it: https://paris-belle-epoque-1896.web.app** (free, no account, nothing is tracked)

It needs a desktop or laptop computer with a good graphics chip and at least 8 GB of memory, and runs best in Chrome. It does not run on phones, and it is slow on computers with weak graphics.

![A cyclist in a cap rides towards a lit café terrace on the Place de la Bastille at dusk](public/og.jpg)

## What is documented and what is guessed

This is a game built on sources. It is not a scholarly reconstruction, and it certainly has mistakes.

- **From sources:** the plan of the streets and the houses that still stand (open data of the city), the lost blocks (Vasserot's plan of 1810 to 1836), many fronts and churches (old photographs and drawings), and the omnibus lines and café prices (Baedeker's guide of 1896).
- **Inferred:** the look and height of the vanished houses, where many trees and kerbs stand, most rooms behind the shops, many prices, and the hours of lamps and shutters.
- **Invented:** most shop names, all the people, and everything they say. The voices are synthetic. No sound is a recording of 1896.
- **Later than our day:** some streets follow photographs by Atget from 1898 to 1910, because we found nothing closer to 1896.
- **Known gaps:** the Hôtel de Sully is shown restored, as it is today. Some street names of 1896 were written from memory and still need checking. Some passages and dead ends are closed. Outside the riding area the city is only a backdrop.

[docs/SOURCES.md](docs/SOURCES.md) lists the claims with their sources, each marked certain, likely or inferred. [docs/DATA.md](docs/DATA.md) explains the map and its doubts.

**If you know better, please tell us.** Use the [Historical correction form](../../issues/new?template=historical-correction.yml). You don't need to know anything about code, only a free GitHub account.

## Run it on your computer

You need [Node.js](https://nodejs.org) 22 or later. The download is about 350 MB.

```bash
git clone https://github.com/abhirathraju-cyber/paris-belle-epoque-1896.git
cd paris-belle-epoque-1896
npm install
npm run dev
```

Then open http://localhost:5196/?play in Chrome. `npm run build` makes the finished game in `dist`, and `npm run preview` serves it.

| Key | |
|---|---|
| W, A, S, D | ride or walk, steer, brake |
| Shift | faster |
| E | get on or off, open a door, order, sit down |
| M | map: click a street to go there |
| Esc | menu: settings, time of day, all the other keys |

A few useful things in the address: `&t=17.5` starts at half past five, `&wet` makes it rain, `&at=x,z,turn` starts somewhere else.

## How it is made

The game is written in TypeScript with [three.js](https://threejs.org) (WebGPU). Most models are made by Python scripts for Blender, in `tools/assets`, from our own shapes and from free models and scans.

The code, the scripts and much of the research were made with Claude, an AI model, directed and play-tested by a person. That is one more reason to check our claims against the sources.

The raw downloads behind the models, sounds and maps are not here, because they are large and belong to their own sites. So the finished files run as they are, but many scripts in `tools` need those downloads before they work again. Some comments and notes mention folders such as `raw` and `reference`: they are those downloads.

## Where this could go

The hope is a public archive of playable cities of the past, corrected by the people who know them. London is next. That is an ambition, not a promise: for now there is one city and one day.

## Thanks

To the makers of the open data, scans, sounds, textures and pictures in [docs/CREDITS.md](docs/CREDITS.md). To the browser game [Ride a bike through New York](https://bikenyc.netlify.app/), which gave the idea of a city to cycle through in the browser. We played it and timed how its bicycle speeds up and brakes, and ours feels similar for that reason. No code, model, texture, sound or text comes from it.

## Licence

The code is under the [GNU Affero General Public License, version 3](LICENSE). The map data, models, sounds and pictures are not: they keep licences of their own. See [LICENSE-ASSETS.md](LICENSE-ASSETS.md) before you reuse them.
