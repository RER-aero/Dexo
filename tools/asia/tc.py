import json,urllib.request,concurrent.futures as F,time
G=[g['groupId'] for g in json.load(open('g85.json'))['results']]
def g(a):
    i,k=a
    for t in range(5):
        try:
            d=urllib.request.urlopen(urllib.request.Request(f'https://tcgcsv.com/tcgplayer/85/{i}/{k}',headers={'User-Agent':'dexo/1.0'}),timeout=60).read();open(f'tc/{i}-{k}.json','wb').write(d);return 0
        except Exception as e:x=e;time.sleep(1+t)
    print(a,x);return 1
with F.ThreadPoolExecutor(6) as p:print(sum(p.map(g,[(i,k) for i in G for k in('products','prices')])))
