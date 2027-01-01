# Dexo

A phone-first app for tracking a Pokémon card collection. Browse any English set, Japanese sets back to 1996, and the Korean and Traditional Chinese sets, count each version you own (plain, holo, reverse holo, ball foils), scan cards with the camera, build your own collections (a Pokémon, an illustrator, or hand-picked), and see how complete each set is and what is missing, star the sets you are working on, note which binder or box each card is in, see stats, fill a Pokédex by region with any card of each Pokémon, swap trade lists with friends by link, find a set by name, sort any set by name, number or rarity, and search your stock by name, set, number, type or version.

It is plain HTML, CSS and JavaScript with no build step. All the app code is in `index.html`.

## Run it on your computer

    python3 -m http.server 8000

Then open http://localhost:8000.

## Files

- `index.html`: the whole app
- `sets.json`, `cards-new.json`, `cards-old.json`: the card list (14 newest sets, then the rest)
- `sets-XX.json`, `cards-XX.json`, `scan-*-XX.*`: the same for Japanese (`ja`), Korean (`ko`) and Traditional Chinese (`zh`) cards, downloaded only by people who use them. `tools/asia` holds the scripts that made them
- `worlds.json`: which cards were in the signed World Championship decks of 2019 to 2025, made by `tools/4-worlds.py`
- `dex.json`: the names of all 1,025 Pokémon in National Pokédex order
- `scan-worker.js`: recognises a card photo, entirely on the phone
- `scan-cards.json`, `scan-cards.bin`, `scan-art.bin`: tiny fingerprints of each card, used for scanning
- `privacy.html`: what the app does with your data
- `sw.js`: makes it open offline. Run `python3 tools/release.py` every time you change the app, or phones keep the old copy. Phones then download only the files that changed
- `tools/refresh.sh`: run it when a new set comes out. It adds the set to the card list and the scanner, and updates `sw.js` for you. It needs Node, and Python with Pillow. Then commit and push the changes

Your stock and photos stay in your browser. Photos are matched on the phone and never uploaded. Use "Save a backup" on the home screen to keep a copy.

## Google Drive backup

Optional. `CLIENT_ID` in `index.html` belongs to this site's address, so a copy hosted elsewhere needs its own (leave it empty to turn the feature off). To make one, in the [Google Cloud console](https://console.cloud.google.com):

1. Create a project and turn on the Google Drive API.
2. Set up the consent screen as External with only the `drive.file` scope, then publish it. Left in testing, only listed test users can connect.
3. Create an OAuth client of type Web application, with the app's exact address as an authorised redirect URI, including the final slash: `https://rer-aero.github.io/Dexo/`

The client ID isn't a secret. The app doesn't need the client secret, so never put that here.

## Licence

You're welcome to read this code, run it and learn from it for noncommercial purposes. You may not redistribute it, publish changed versions or use it commercially. See [LICENSE.md](LICENSE.md) (PolyForm Strict 1.0.0).

## Credits

New sets and pictures come from [TCGdex](https://tcgdex.dev). The Trick or Trade lists and McDonald's 2026 list were checked against [Bulbapedia](https://bulbapedia.bulbagarden.net); Trick or Trade cards show the original card's picture with the owner's pumpkin icon (`pumpkin.png`) on top. So were the Battle Academy deck stamps, which are versions of the original cards. Sets up to Delta Reign (November 2026) were first listed from [Pokémon TCG Data](https://github.com/PokemonTCG/pokemon-tcg-data), which is no longer used. Pictures have [Scrydex](https://scrydex.com) as the backup. See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

Unofficial fan project, not affiliated with Nintendo or The Pokémon Company.
