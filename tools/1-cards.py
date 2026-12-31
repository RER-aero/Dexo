# Adds new sets to the card list, and brings the newest ones up to date, from TCGdex (https://tcgdex.dev)
# Sets from before FROM are finished, so they stay exactly as they are in this repository.
import json, re, time, datetime, unicodedata, urllib.request, concurrent.futures as F
FROM = '2025-09-01'
TOPUP = ('svp', 'swshp', 'sve')   # older lists that kept growing: cards that are missing get added, the rest stay as they are
SKIP = ('svp-500',)   # jumbo only
RECENT = 14  # how many sets go in cards-new.json; the same number as RECENT in index.html

def get(path):
    for n in range(4):
        try:
            q = urllib.request.Request('https://api.tcgdex.net/v2/en/' + path, headers={'User-Agent': 'dexo'})
            return json.load(urllib.request.urlopen(q, timeout=30))
        except Exception as e: err = e; time.sleep(1 + 2 * n)
    raise SystemExit(f'TCGdex did not answer for {path}: {err}. Nothing was changed.')

# Saved stock is filed under these ids and numbers, so they must never change once a set is in the app
KNOWN = {'30th': 'me55', '30th-c': 'me55c'}
def set_id(t):
    y = re.match(r'20(\d\d)[a-z]+$', t)   # McDonald's sets: 2026sv -> mcd26
    return KNOWN.get(t) or y and 'mcd' + y[1] or re.sub(r'^([a-z]+)0+(?=\d)', r'\1', t).replace('.5', 'pt5')   # me02.5 -> me2pt5
def number(n): return re.sub(r'^([A-Za-z]*)0+(?=\d)', r'\1', n)                                       # 005 -> 5
def order(n):
    d = re.sub(r'\D', '', n); return (not n.isdigit(), int(d or 0), n)
def plain(s): return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower().replace('&', 'and')))

RARITY = {'None': '', 'Mega Attack Rare': 'MEGA_ATTACK_RARE', 'RGB Rare': 'Rare', 'Illustration rare': 'Illustration Rare',
          'Double rare': 'Double Rare', 'Special illustration rare': 'Special Illustration Rare'}
BASIC = re.compile(r'^(|Common|Uncommon|Rare|Promo)$')

STAGE = {}   # what earlier sets say about each Pokémon, because TCGdex often lists a brand new one as Basic
def species(name): return plain(re.sub(r'^(Mega|M) | (ex|EX|GX|V|VMAX|VSTAR)$', '', name))
def learn(rows):
    for r in rows:
        if r[3] == 'P' and not re.search(r'[ -](EX|V)$', r[2]):   # those were always Basic, whatever the Pokémon
            for k in r[5]:
                if k in ('Basic', 'Stage 1', 'Stage 2'): STAGE.setdefault(species(r[2]), set()).add(k)

def kinds(c):
    if c['category'] == 'Trainer':
        t = c.get('trainerType'); return [{'Tool': 'Pokémon Tool'}.get(t, t)] if t else []
    if c['category'] == 'Energy': return ['Basic'] if c.get('energyType') == 'Normal' and re.search(r'^(Basic )?(Grass|Fire|Water|Lightning|Psychic|Fighting|Darkness|Metal|Fairy) Energy$', c['name']) else ['Special']
    a = [re.sub(r'(\d)', r' \1', c['stage'])] if c.get('stage') else []
    seen = STAGE.get(species(c['name']), ())
    if a == ['Basic'] and len(seen) == 1: a = list(seen)
    if re.match(r'(Mega|Primal) .* ex$', c['name']): a.append('MEGA')
    end = re.search(r' (ex|EX|GX|V)$', c['name'])
    if end: a.append(end[1])
    return a

def versions(c, rarity):
    out = []; sold = ((c.get('pricing') or {}).get('tcgplayer') or {}); foil_only = 'holofoil' in sold and 'normal' not in sold and not any(v['type'] == 'holo' for v in c.get('variants_detailed') or [])
    for v in c.get('variants_detailed') or []:
        stamp = v.get('stamp') or []
        if v.get('size') == 'jumbo' or v['type'] not in ('normal', 'holo', 'reverse') or stamp not in ([], ['30th-anniversary']): continue
        kind = 'h' if v['type'] == 'normal' and foil_only else v['type'][0]   # TCGdex sometimes calls an all-foil set plain
        k = kind + (':' + v['foil'] if v.get('foil') else '')
        if k not in out: out.append(k)
    if len(out) == 1 and out[0][0] == 'h': out = ['h']   # one lone foil finish is simply that card's holo
    if not out: out = ['n' if BASIC.match(rarity) and rarity != 'Promo' else 'h']
    return merge(','.join(out))

def merge(*lists):
    return ','.join(sorted(dict.fromkeys(k for l in lists for k in l.split(',')), key=lambda k: ('nhr'.index(k[0]), ':' in k)))

def row(c):
    r = c.get('rarity') or ''; r = RARITY.get(r, r)
    return [0, number(c['localId']), c['name'], c['category'][0], (c.get('types') or []) if c['category'] == 'Pokemon' else [], kinds(c), str(c.get('hp') or ''), r,
            re.sub(r'\s+', ' ', c.get('illustrator') or '').strip(' —'),
            [[a.get('name', ''), str(a.get('damage') or '')] for a in c.get('attacks') or []],
            c['image'].split('/en/', 1)[1] if c.get('image') else '', versions(c, r)]

def update():
    sets = json.load(open('sets.json')); cards = {s[0]: [] for s in sets}
    for r in json.load(open('cards-new.json')) + json.load(open('cards-old.json')): cards[sets[r[0]][0]].append(r)
    for l in cards.values(): learn(l)
    have = {s[0]: s for s in sets}; today = datetime.date.today().isoformat()
    phone_game = {s['id'] for s in get('series/tcgp')['sets']}   # Pokémon TCG Pocket has no real cards
    with F.ThreadPoolExecutor(8) as pool:
        every = list(pool.map(lambda s: get('sets/' + s['id']), [s for s in get('sets') if s['id'] not in phone_game]))
        for t in every:
            i = set_id(t['id']); topup = i in TOPUP
            if not (topup or FROM <= t['releaseDate'] <= today) or not t['cards']: continue
            if topup: t['cards'] = [c for c in t['cards'] if c['id'] not in SKIP and not any(number(r[1]) == number(c['localId']) for r in cards[i])]   # SWSH001 here is SWSH1 once shortened
            old = cards.setdefault(i, []); added = changed = 0
            complete = not topup and len(old) >= len(t['cards'])   # never add to a full set: the Classic Collection is numbered differently here
            for new in map(row, pool.map(lambda c: get('cards/' + c['id']), t['cards'])):
                same = [r for r in old if r[1] == new[1]]; was = next((r for r in same if plain(r[2]) == plain(new[2])), None)
                if not was:
                    if not same and not complete: old.append(new); added += 1
                    elif not complete: print('  different name, left alone:', i, new[1], same[0][2], '/', new[2])
                    continue
                before = json.dumps(was)
                was[8] = was[8] or new[8]; was[10] = new[10] or was[10]
                was[11] = merge(was[11], new[11])   # versions are only ever added, so counted cards keep theirs
                changed += before != json.dumps(was)
            if i not in have:
                have[i] = [i, t['name'], t['serie']['name'], 0, '', '', 0]; sets.append(have[i]); print('New set:', t['name'])
                have[i][3] = t['cardCount'].get('official') or len(old); have[i][4] = t['releaseDate'].replace('-', '/')
                have[i][5] = (t.get('abbreviation') or {}).get('official', '')
            old.sort(key=lambda r: order(r[1])); have[i][6] = len(old)
            print(f'{have[i][1]}: {added} added, {changed} updated')
    sets.sort(key=lambda s: s[4], reverse=True)
    rows = []
    for n, s in enumerate(sets):
        for r in cards[s[0]]: r[0] = n; rows.append(r)
    def save(path, a):
        with open(path, 'w') as f: f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in a) + '\n]\n')
    save('sets.json', sets); save('cards-new.json', [r for r in rows if r[0] < RECENT]); save('cards-old.json', [r for r in rows if r[0] >= RECENT])

if __name__ == '__main__': update()
