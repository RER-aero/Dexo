import csv,re,json,unicodedata
rows=list(csv.reader(open('/tmp/ja/sp.csv')))[1:];ja={};en={}
for r in rows:
  if r[1]=='1' or r[1]=='11':ja[unicodedata.normalize('NFKC',r[2])]=int(r[0])
  if r[1]=='9':en[int(r[0])]=r[2]
OWN={'オーガポン みどりの':None,'トウホクの':"Tohoku's",'カスミの':"Misty's",'エリカの':"Erika's",'ナンジャモの':"Iono's",'ヒビキの':"Ethan's",'マリィの':"Marnie's",'Nの':"N's",'ヒロシマの':"Hiroshima's",'ロケット団の':"Team Rocket's",'ホップの':"Hop's",'フクオカの':"Fukuoka's",'リーリエの':"Lillie's",'ダイゴの':"Steven's",'ペパーの':"Arven's",'アオキの':"Larry's",'シロナの':"Cynthia's"}
MASK={'オーガポン みどりのめん':'Teal Mask Ogerpon','オーガポン いしずえのめん':'Cornerstone Mask Ogerpon','オーガポン かまどのめん':'Hearthflame Mask Ogerpon','オーガポン いどのめん':'Wellspring Mask Ogerpon'}
REG={'アローラ':'Alolan','ガラル':'Galarian','ヒスイ':'Hisuian','パルデア':'Paldean'}
def split(n):
  n=unicodedata.normalize('NFKC',n).strip();pre='';post=''
  m=re.search(r'\s*(ex|EX|GX|VMAX|VSTAR|V|BREAK|LV\.X)$',n)
  if m:post=(' ' if m[1]!='EX' else '-')+m[1];n=n[:m.start()]
  if post==' GX':post='-GX'
  for k,v in MASK.items():
    if n.startswith(k):return v+post
  for k,v in OWN.items():
    if v and n.startswith(k):pre=v+' ';n=n[len(k):]
  if n.startswith('メガ') and n not in ja:
    pre+='Mega ';n=n[2:]
    for s,t in(('X',' X'),('Y',' Y'),('Z',' Z')):
      if n.endswith(s) and n not in ja:post=t+post;n=n[:-1]
  for k,v in REG.items():
    if n.startswith(k) and n not in ja:pre+=v+' ';n=n[len(k):].strip()
  return pre+en[ja[n]]+post if n in ja else None
if __name__=='__main__':
  D,C=json.load(open('/tmp/ja/cards.json'))
  print(len(ja),sorted({c['name'] for c in C if c['category']=='Pokemon' and not split(c['name'])}))
