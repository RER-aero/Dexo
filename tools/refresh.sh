#!/bin/sh
# Adds new sets to the card list and the scanner. Needs node, and python3 with Pillow. Takes a few minutes.
set -e
cd "$(dirname "$0")/.."
rm -rf work && mkdir work
python3 tools/1-cards.py
python3 tools/2-pictures.py
node tools/3-fingerprints.js
rm -rf work
if git diff --quiet -- sets.json cards-new.json cards-old.json scan-cards.json scan-cards.bin scan-art.bin; then echo 'Nothing new.'; exit; fi
size=$(wc -c < cards-new.json | tr -d ' ')
sed -i.bak "s/get('cards-new.json',[0-9]*)/get('cards-new.json',$size)/" index.html && rm index.html.bak
# a new version number, so phones fetch the new list
v=$(sed -n "s/^const VERSION = 'card-finder-\([0-9]*\)'.*/\1/p" sw.js)
sed -i.bak "s/^const VERSION = 'card-finder-$v'/const VERSION = 'card-finder-$((v + 1))'/" sw.js && rm sw.js.bak
echo "Done. Commit and push the changed files to put them live."
