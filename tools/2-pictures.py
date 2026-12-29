# Fetches a small picture of each card that the scanner doesn't know yet, to work out its fingerprint
import json, io, time, urllib.request, concurrent.futures as F
from PIL import Image
S = json.load(open('sets.json'))
C = json.load(open('cards-new.json')) + json.load(open('cards-old.json'))
# McDonald's and Trick or Trade cards that reuse another card's picture (its place is in column 14) would only make
# the scanner unsure, so it knows the original and the app offers the reprint
C = [c for c in C if len(c) < 14 or not c[13]]

def own(c): return c[12] if len(c) > 12 else c[1]   # the picture site's id, when it isn't the number
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
scrydex = 'https://images.scrydex.com/pokemon/{}/small'
CARD_BACK = fetch(scrydex.format('none-0'))   # Scrydex sends this instead of an error when it has no picture

def get(c):
    spare = scrydex.format(urllib.request.quote(f'{S[c[0]][0]}-{own(c)}'))
    for u in ([f"https://assets.tcgdex.net/en/{c[10]}/high.webp"] if c[10] else []) + [spare]:
        for n in range(3):
            try:
                d = fetch(u)
                if d == CARD_BACK: err = 'no picture yet'; break
                im = Image.open(io.BytesIO(d)).convert('RGB').resize((250, 349), Image.LANCZOS)
                # stretch the edge pixels outwards, like the margin round the card in a photo
                big = im.resize((310, 433)); big.paste(im, (30, 42))
                return big.tobytes()
            except Exception as e:
                err = e
                if getattr(e, 'code', 0) == 404: break
                time.sleep(1 + n)
    print('skipped', u, err)

# where each known card's fingerprint is now
old = {}
for s, first, ids in json.load(open('scan-cards.json')):
    for i, n in enumerate(ids): old.setdefault((s, n), first + i)
# the same ids as the app: the number, or the card's own id when an earlier card in the set has that number
keyed = []; used = set()
for c in C:
    s = S[c[0]][0]; k = own(c) if (s, c[1]) in used else c[1]; used.add((s, k)); keyed.append((c, k, old.get((s, k))))
todo = [c for c, k, at in keyed if at is None]
ids = []; plan = []; fresh = 0   # plan: for each card, its old place, or -1 for the next new picture
with open('work/refs.raw', 'wb') as out, F.ThreadPoolExecutor(8) as pool:
    got = pool.map(get, todo)
    for c, k, at in keyed:
        if at is None:
            raw = next(got)
            if not raw: continue
            out.write(raw); fresh += 1
        if not ids or ids[-1][0] != S[c[0]][0]: ids.append([S[c[0]][0], len(plan), []])
        ids[-1][2].append(k); plan.append(-1 if at is None else at)
json.dump(plan, open('work/plan.json', 'w'))
json.dump(ids, open('work/scan-cards.json', 'w'), separators=(',', ':'))
print(len(plan), 'cards the scanner knows,', fresh, 'new')
