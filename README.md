# Pokémon card finder

A phone-first app for tracking a Pokémon card collection. Browse any English set, count each version you own (plain, holo, reverse holo, ball foils), scan cards with the camera, build your own collections (a Pokémon, an illustrator, or hand-picked), and search your stock by name, set, number, type or version.

It is plain HTML, CSS and JavaScript with no build step. All the app code is in `index.html`.

## Run it on your computer

    python3 -m http.server 8000

Then open http://localhost:8000.

## Files

- `index.html`: the whole app
- `sets.json`, `cards-new.json`, `cards-old.json`: the card list (14 newest sets, then the rest)
- `scan-worker.js`: recognises a card photo, entirely on the phone
- `scan-cards.json`, `scan-cards.bin`, `scan-art.bin`: tiny fingerprints of each card from 2023 on, used for scanning
- `sw.js`: makes it open offline. Change `VERSION` in it every time you change the app, or phones keep the old copy
- `tools/refresh.sh`: rebuilds the card list and scanning fingerprints when new sets come out (also needs Python's Pillow, and about 3 GB of free space while it runs)

Your stock and photos stay in your browser. Photos are matched on the phone and never uploaded. Use "Save a backup" on the home screen to keep a copy.

## Licence

You're welcome to read this code, run it and learn from it for noncommercial purposes. You may not redistribute it, publish changed versions or use it commercially. See [LICENSE.md](LICENSE.md) (PolyForm Strict 1.0.0).

## Credits

Card data and pictures come from [TCGdex](https://github.com/tcgdex/cards-database) and [Pokémon TCG Data](https://github.com/PokemonTCG/pokemon-tcg-data), with [Scrydex](https://scrydex.com) as the backup for pictures. See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

Unofficial fan project, not affiliated with Nintendo or The Pokémon Company.
