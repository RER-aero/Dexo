# Pokémon card finder

A phone-first app for tracking a Pokémon card collection. Browse any English set, count each version you own (plain, holo, reverse holo, ball foils), and search your stock by name, set, number, type or version.

It is plain HTML, CSS and JavaScript with no build step. All the app code is in `index.html`.

## Run it on your computer

    python3 -m http.server 8000

Then open http://localhost:8000.

## Files

- `index.html`: the whole app
- `sets.json`, `cards-new.json`, `cards-old.json`: the card list (14 newest sets, then the rest)
- `sw.js`: makes it open offline. Change `VERSION` in it every time you change the app, or phones keep the old copy
- `tools/refresh.sh`: rebuilds the card list when new sets come out

Your stock is stored in your browser, never in this repository. Use "Save a backup" on the home screen to keep a copy.

## Credits

Card data: [Pokémon TCG Data](https://github.com/PokemonTCG/pokemon-tcg-data) and [TCGdex](https://github.com/tcgdex/cards-database) (MIT licence, copyright 2021 TCGdex). Card pictures load from the Pokémon TCG API's image servers and are not stored here.

Unofficial fan project, not affiliated with Nintendo or The Pokémon Company. Pokémon and card artwork belong to their owners.
