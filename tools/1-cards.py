# Condenses the Pokémon TCG Data card list
import json,glob,os,collections
sets=json.load(open('work/ptcg/sets/en.json')); sets.sort(key=lambda s:s['releaseDate'],reverse=True)
print([(s['name'],s['releaseDate']) for s in sets[:5]],len(sets))
ix={s['id']:i for i,s in enumerate(sets)}
os.makedirs('work',exist_ok=True)
rows=[];c=collections.Counter()
for f in glob.glob('work/ptcg/cards/en/*.json'):
  sid=os.path.basename(f)[:-5]
  if sid not in ix: print('noset',sid);continue
  for k in json.load(open(f)):
    u=k['images']['large']; c[u.split('/')[2]]+=1
    img='' if u==f"https://images.pokemontcg.io/{sid}/{k['number']}_hires.png" else u
    rows.append([ix[sid],k['number'],k['name'],k['supertype'][0],k.get('types',[]),k.get('subtypes',[]),k.get('hp',''),k.get('rarity',''),k.get('artist',''),[[a['name'],a.get('damage','')] for a in k.get('attacks',[])],img])
print(len(rows),c,sum(1 for r in rows if r[10]))
def nk(n):
  d=''.join(x for x in n if x.isdigit()); return (not n.isdigit(),int(d or 0),n)
rows.sort(key=lambda r:(r[0],nk(r[1])))
def dump(p,a): open(p,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in a)+'\n]\n')
dump('work/cards.json',rows)
dump('work/sets.json',[[s['id'],s['name'],s['series'],s.get('printedTotal') or s.get('total') or 0,s['releaseDate'],s.get('ptcgoCode',''),sum(r[0]==i for r in rows)] for i,s in enumerate(sets)])
print(collections.Counter(t for r in rows for t in r[4]),collections.Counter(r[3] for r in rows))
print([r for r in rows if r[10]][:2])
