# How to help

## You know the history

You don't need to code, but GitHub asks for a free account. Open the [Historical correction form](../../issues/new?template=historical-correction.yml) and tell us:

1. where it is (a street, a building, or a picture of the screen),
2. what the game shows,
3. what was there in May 1896,
4. how you know: a book and page, a photograph with its date, an archive number or a link.

A dated photograph or a document from 1890 to 1900 is the best help. If you are unsure, say so: "probably" is useful too. You can write in English or French.

We would be glad of help with the names of real shops from the almanac of 1896, photographs of the Hôtel de Sully around 1900, the street cries, the wood paving of the boulevards, and Yiddish shop signs around the Rue des Rosiers, which need a reader of Yiddish before we put any up.

## You write code or make models

1. For anything larger than a small fix, open an issue first, so that nobody works for nothing.
2. Fork, make a branch, and keep each pull request to one thing.
3. Run `npm run typecheck` and `npm run build`, then ride through the place you changed in Chrome.
4. Add a picture from before and after if it can be seen.

A few rules:

- **History:** every claim about 1896 gets a line in `docs/SOURCES.md` with its source, or is marked inferred. The game's page "What is true here" must stay true.
- **Not in 1896:** Metro entrances, road markings, modern signs, brands that still trade.
- **People:** no caricature. No racist, antisemitic or colonial imagery, even where it is of the period.
- **Things made by others:** only CC0, public domain or CC BY. Add each one to `docs/credits.d` and run `npm run credits`. Say so if an AI tool made it.
- **Speed:** the whole frame stays under 1,500 draw calls.

By sending a contribution you say that it is yours to give, and you agree that code is shared under the GNU Affero General Public License, version 3, and other work under the licences in [LICENSE-ASSETS.md](LICENSE-ASSETS.md). You keep your rights. You also allow the project to use your contribution under other terms, for example to pay for running the game. If you don't want that, say so in the pull request.

Please be kind. This is a spare-time project, and answers can take a while.
