import json,sys,collections;sys.path.insert(0,'/tmp/ja');from names import split
R='/home/claude/pokemon-card-stock/';sets=json.load(open(R+'sets.json'));K={}
for r in json.load(open(R+'cards-new.json'))+json.load(open(R+'cards-old.json')):
  s=sets[r[0]][0];k=s+'/'+r[1]
  if k in K:k=s+'/'+(r[12] if len(r)>12 and r[12] else r[1])
  K[k]=r
D,C=json.load(open('/tmp/ja/cards.json'));M={}
for p in '01':
  for i,a,f in json.load(open(f'/tmp/ja/m{p}.json')):M[i]=(a,f)
if __name__=='__main__':
  ok=bad=0;ex=[];votes=collections.defaultdict(collections.Counter);hi=[]
  for c in C:
    a,f=M.get(c['id'],([],[]))
    if not a or a[0][0] not in K:continue
    e=K[a[0][0]];s=a[0][1]
    if c['category']=='Pokemon':
      n=split(c['name'])
      if n and s>=.85:
        same=e[2].lower()==n.lower();ok+=same;bad+=not same
        if not same and len(ex)<40:ex.append((c['id'],n,e[2],s))
    elif s>=.8 and e[3]==c['category'][0]:votes[c['name']][e[2]]+=s
  print(ok,bad,ex);print(collections.Counter(int(m[0][0][1]*10) for m in M.values()))
  names={c['name']for c in C if c['category']!='Pokemon'}
  print('voted',len(votes),'of',len(names))
  for n in sorted(names):print(n,'|',', '.join(f'{k} {v:.1f}' for k,v in votes[n].most_common(3)) if n in votes else '-')
