#!/usr/bin/env python3
"""Run before every push that changes the app. Writes each file's code into sw.js and raises VERSION, so phones fetch what changed."""
import hashlib, json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FILES = ['index.html', 'sets.json', 'sets-ja.json', 'sets-ko.json', 'sets-zh.json', 'cards-new.json', 'cards-old.json', 'dex.json', 'worlds.json', 'manifest.webmanifest',
         'icon-180.png', 'icon-192.png', 'pumpkin.png', 'pikachu.png', 'fonts/figtree.woff2', 'fonts/figtree-ext.woff2', 'fonts/bagel.woff2',
         'scan-worker.js', 'scan-cards.json', 'scan-cards.bin', 'scan-art.bin']
LATER = [f.replace('#', l) for l in ('ja', 'ko', 'zh') for f in ('cards-#.json', 'scan-cards-#.json', 'scan-cards-#.bin', 'scan-art-#.bin')]
page = open('index.html', encoding='utf-8').read()
sized = re.sub(r"get\('cards-new\.json',\d+\)", f"get('cards-new.json',{os.path.getsize('cards-new.json')})", page)
if sized != page: open('index.html', 'w', encoding='utf-8').write(sized)
table = lambda l: json.dumps({f: hashlib.sha256(open(f, 'rb').read()).hexdigest()[:12] for f in l}, indent=2)
old = open('sw.js', encoding='utf-8').read()
new = re.sub(r'const FILES = \{.*?\};', lambda m: f'const FILES = {table(FILES)};', old, flags=re.S)
new = re.sub(r'const LATER = \{.*?\};', lambda m: f'const LATER = {table(LATER)};', new, flags=re.S)
if new == old: print('Nothing changed.')
else:
    new = re.sub(r"'dexo-(\d+)'", lambda m: f"'dexo-{int(m[1]) + 1}'", new, count=1)
    open('sw.js', 'w', encoding='utf-8').write(new); print('Now', re.search(r'dexo-\d+', new)[0])
