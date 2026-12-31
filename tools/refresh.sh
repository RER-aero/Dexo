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
python3 tools/release.py # so phones fetch the new list
echo "Done. Commit and push the changed files to put them live."
