# Matches the two and writes the files the app loads
import json,re,collections,unicodedata
V=json.load(open('work/var.json'));P='work/'
S=json.load(open(P+'sets.json'));R=[r[:11] for r in json.load(open(P+'cards.json'))]
def nn(s): return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower().replace('&','and')))
def nz(s): return re.sub(r'^([a-z]*)0+(?=\d)',r'\1',s.lower())
SP={'me55':'30th','me55c':'30th-c','zsv10pt5':'sv10.5b','rsv10pt5':'sv10.5w','pgo':'swsh10.5'}
byname={nn(v['name']):k for k,v in V.items()}
norm={}
# card pictures come from TCGdex: [set, number] -> name and path
PIC={(c['id'][:-len(c['localId'])-1],nz(c['localId'])):(c['name'],c['image'].split('/en/',1)[1]) for c in json.load(open('work/tdxcards.json')) if c.get('image')}
for k in V: norm.setdefault(re.sub(r'([a-z])0(\d)',r'\1\2',k.lower()),k)
C={k:{nz(n):x for n,x in v['cards'].items()} for k,v in V.items()}
def cands(s):
  a=[SP.get(s[0]),byname.get(nn(s[1])),norm.get(s[0].replace('pt5','.5').lower()),norm.get(s[0])]
  return [x for x in dict.fromkeys(a) if x]
per=collections.defaultdict(list)
for r in R: per[r[0]].append(r)
def score(si,k): return sum(1 for r in per[si] if (x:=C[k].get(nz(r[1]))) and nn(x[0])==nn(r[2]))
RAR=re.compile(r'^(|Common|Uncommon|Rare|Promo)$')
G=collections.Counter();miss=0;badset=[];lab=collections.Counter()
for si,s in enumerate(S):
  c=cands(s);b=max(c,key=lambda k:score(si,k),default=None)
  if not b or score(si,b)<len(per[si])*.5:
    b=max(V,key=lambda k:score(si,k)); 
  sc=score(si,b)
  if sc<len(per[si])*.9: badset.append((s[1],b,sc,len(per[si])))
  for r in per[si]:
    x=C[b].get(nz(r[1])); v=x and nn(x[0])==nn(r[2]) and x[1]
    r[8]=re.sub(r'\s+',' ',r[8]).strip(' —')
    if not r[8] and x and nn(x[0])==nn(r[2]): r[8]=x[2]  # illustrator missing from the first list
    cs=[]
    if isinstance(v,dict): v=[{'type':t} for t in ('normal','holo','reverse') if v.get(t)]+([{'type':'normal' if v.get('normal') else 'holo','stamp':['1st-edition']}] if v.get('firstEdition') else [])
    for y in v or []:
      if y.get('size')=='jumbo' or ('en' not in y.get('languages',['en'])): continue
      st=y.get('stamp') or []
      if st and st!=['1st-edition'] and st!=['30th-anniversary']: continue
      if y['type'] not in('normal','holo','reverse'): continue
      k=y['type'][0]
      if st==['1st-edition']: k+=':1st'
      elif y.get('foil'): k+=':'+y['foil']
      elif y.get('subtype')=='shadowless': k+=':shadowless'
      if k not in cs: cs.append(k)
    r[10]=PIC.get((b,nz(r[1])),('',''))[1] if nn(PIC.get((b,nz(r[1])),('',''))[0])==nn(r[2]) else ''
    # one lone foil finish on a rare card is simply that card's holo
    if len(cs)==1 and cs[0][0]=='h': cs=['h']
    if not cs: G[S[si][1]]+=1; miss+=1; cs=(['n','r'] if RAR.match(r[7]) and r[7] else ['h','r'] if r[7]=='Rare Holo' else ['h']) if s[2] in('Sun & Moon','XY') and 'Promo' not in s[1] else ['n' if RAR.match(r[7]) else 'h']
    cs.sort(key=lambda k:('nhr'.index(k[0]),':' in k)); r.append(','.join(cs)); lab.update(cs)
print('guessed',miss,'of',len(R));print(badset);print(lab)
for si in range(15): print(S[si][1],collections.Counter(r[11] for r in per[si]).most_common(6))
def dump(p,a): open(p,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in a)+'\n]\n')
dump('cards-new.json',[r for r in R if r[0]<14]);dump('cards-old.json',[r for r in R if r[0]>=14]);dump('sets.json',S)
print([(s[1],G[s[1]],s[6]) for s in S if G[s[1]]])
