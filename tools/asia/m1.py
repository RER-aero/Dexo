import sys,collections,re,json;sys.path[:0]=['/tmp/as/py','/tmp/as'];from load import load;from tcg import P,G;from names import en
J=load('jp');by=collections.defaultdict(list)
for c in J:by[c['dir']].append(c)
num=lambda n:re.sub(r'^([A-Za-z]*)0+(?=\d)',r'\1',str(n or ''))
ix={i:{(x['num'],) :x for x in l} for i,l in P.items()};out={}
for d,l in sorted(by.items()):
    best=[]
    for i,l2 in P.items():
        t=ix[i];s=n=0
        for c in l:
            if c['card_type']!='Pokémon' or not c.get('pokedex_number'):continue
            n+=1;x=t.get((num(c.get('number')).replace('DPBP#',''),));
            if x and en[int(re.sub(r'\D','',str(c['pokedex_number']))or 1)].lower() in x['name'].lower():s+=1
        if n and s/n>.12 and s>1:best.append((s,round(s/n,2),i))
    best.sort(reverse=True);out[d]=[b[2] for b in best]
    print(d,len(l),[(b[1],G[b[2]]['name'],len(P[b[2]])) for b in best[:3]])
json.dump(out,open('m1.json','w'))
