#!/bin/sh
# Rebuilds the card list from the two open databases. Needs git, curl, node, and python3 with Pillow.
# Afterwards, change VERSION in sw.js.
set -e
cd "$(dirname "$0")/.."
rm -rf work && mkdir work
git clone -q --depth 1 https://github.com/PokemonTCG/pokemon-tcg-data.git work/ptcg
git clone -q --depth 1 https://github.com/tcgdex/cards-database.git work/tdx
curl -sf https://api.tcgdex.net/v2/en/cards -o work/tdxcards.json
python3 tools/1-cards.py
node tools/2-versions.js
python3 tools/3-join.py
python3 tools/4-pictures.py
node tools/5-fingerprints.js
size=$(wc -c < cards-new.json | tr -d ' ')
sed -i.bak "s/get('cards-new.json',[0-9]*)/get('cards-new.json',$size)/" index.html && rm index.html.bak
rm -rf work
