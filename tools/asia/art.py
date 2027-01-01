# For Korean and Chinese cards without a Japanese card of the same set and number: a Japanese card with the same art, by what is printed on it
import json,re,collections
SJ,RJ=json.load(open('/tmp/as/jp_built.json'));g=json.load(open('/tmp/as/got.json'))
old=json.load(open('/tmp/as/oldja/sets-ja.json'));have={(old[r[0]][0],r[1]) for r in json.load(open('/tmp/as/oldja/cards-ja.json'))}
d=lambda a:re.sub(r'\D','',str(a));A=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
P={};T={}
full=re.compile('Illustration|Ultra|Hyper|Rainbow|Secret|Character|Shiny')
for s,l in sorted(RJ.items(),key=lambda x:SJ[x[0]]['date'],reverse=True):
    for r in l:
        if not(g.get(s+'/'+r['n']) or (s,r['n']) in have):continue
        e=[s,r['n'],r['ra']]
        if r['k']=='P':P.setdefault((r['name'],r['hp'],A(r['art']),tuple(d(a[1]) for a in r['att'])),[]).append(e)
        else:T.setdefault((r['name'],A(r['art'])),[]).append(e);T.setdefault((r['name'],''),[]).append(e)
def pick(l,era):
    l=[x for x in l if not full.search(x[2])] or l
    return sorted(l,key=lambda x:abs(int(SJ[x[0]]['date'][:4])-era))[0][:2]
for L in('ko','zh'):
    S,W=json.load(open(f'/tmp/as/{L}_built.json'));n=m=0;q=collections.Counter()
    for s,l in W.items():
        c=s[2:];era=2019 if c[:2] in('ac','as') else 2020 if c[:2]=='sc' else int((S[s]['date'] or '2019')[:4])
        for r in l:
            r.pop('same',None)
            if r['jr'] or not r['name']:continue
            m+=1;k=P.get((r['name'],r['hp'],A(r['art']),tuple(d(a[1]) for a in r['att']))) if r['k']=='P' else T.get((r['name'],A(r['art']))) or (T.get((r['name'],'')) if r['sub'] and r['sub'][0]=='Basic' else None)
            if k:r['same']=pick(k,era);n+=1
            else:q[s]+=1
    json.dump([S,W],open(f'/tmp/as/{L}_built.json','w'),ensure_ascii=False);print(L,'unlinked',m,'art found',n,q.most_common(25))
