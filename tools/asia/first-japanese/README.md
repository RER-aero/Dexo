# Japanese cards

These scripts made `sets-ja.json`, `cards-ja.json` and `scan-*-ja.*` from TCGdex, with Scrydex for missing pictures. They are kept as a record of how it was done and work in `/tmp/ja`, with paths to change at the top of each.

1. `/tmp/t/ja.json`: every Japanese set from TCGdex (`/v2/ja/sets/<id>`). `/tmp/ja/sp.csv`: `pokemon_species_names.csv` from PokeAPI. `/tmp/ja/en/`: a copy of the English `scan-*` files.
2. `1-fetch.py` downloads the cards and pictures (about 2.5 GB of scratch space).
3. `2-match.js 0` and `2-match.js 1` fingerprint each picture and find the English card with the same artwork.
4. `3-build.py` names everything in English and writes the files.

Saved stock is filed under the set ids (`ja` + the Japanese code) and card numbers, so those must never change.
