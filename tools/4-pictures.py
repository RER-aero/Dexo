# Fetches a small picture of every card from 2023 on, only to work out its scanning fingerprint
import json, io, time, urllib.request, concurrent.futures as F
from PIL import Image
S = json.load(open('sets.json'))
C = json.load(open('cards-new.json')) + json.load(open('cards-old.json'))
C = [c for c in C if S[c[0]][4] >= '2023/01/01' and S[c[0]][2] not in ('Other', 'Sword & Shield')]

def get(c):
    u = (c[10] or f"https://images.pokemontcg.io/{S[c[0]][0]}/{c[1]}_hires.png").replace('_hires.png', '.png').replace('/large', '/small')
    for n in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
            im = Image.open(io.BytesIO(d)).convert('RGB').resize((250, 349), Image.LANCZOS)
            # stretch the edge pixels outwards, like the margin round the card in a photo
            big = im.resize((310, 433)); big.paste(im, (30, 42))
            return big.tobytes()
        except Exception as e: err = e; time.sleep(1 + n)
    print('skipped', u, err)

ids = []; n = 0
with open('work/refs.raw', 'wb') as out, F.ThreadPoolExecutor(8) as pool:
    for i in range(0, len(C), 200):
        for c, raw in zip(C[i:i+200], pool.map(get, C[i:i+200])):
            if not raw: continue
            if not ids or ids[-1][0] != S[c[0]][0]: ids.append([S[c[0]][0], n, []])
            ids[-1][2].append(c[1]); out.write(raw); n += 1
json.dump(ids, open('scan-cards.json', 'w'), separators=(',', ':'))
print(n, 'cards')
