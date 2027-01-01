import json,urllib.request,concurrent.futures as F,time,collections
from urllib.parse import quote
def g(u):
    for i in range(5):
        try:return json.load(urllib.request.urlopen(urllib.request.Request('https://api.tcgdex.net/v2/'+u,headers={'User-Agent':'dexo'}),timeout=40))
        except Exception as e:x=e;time.sleep(1+i)
    print('fail',u,x)
for l in('ja','ko'):
    S=json.load(open(f'/tmp/sets_{l}.json'))
    with F.ThreadPoolExecutor(14) as p:D=[d for d in p.map(lambda s:g(f'{l}/sets/{quote(s["id"])}'),S) if d]
    json.dump(D,open(l+'_sets.json','w'),ensure_ascii=False)
    print(l,len(D))
    for d in D:
        im=sum('image' in c for c in d['cards']);nm=len({c['name'] for c in d['cards']})
        print(d['id'],d['serie']['id'],d.get('releaseDate'),len(d['cards']),'img',im,'names',nm,end=' | ')
    print()
