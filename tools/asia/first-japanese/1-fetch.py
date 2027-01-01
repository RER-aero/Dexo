import json,urllib.request,concurrent.futures as F,hashlib,io,time,os
from PIL import Image
def g(u):
    for i in range(5):
        try:return json.load(urllib.request.urlopen(urllib.request.Request('https://api.tcgdex.net/v2/ja/'+u,headers={'User-Agent':'dexo'}),timeout=40))
        except Exception as e:x=e;time.sleep(1+i)
    print('fail',u,x);return None
D=[d for d in json.load(open('/tmp/t/ja.json')) if d['serie']['id'] in('SV','M') and d['id']!='WCS23']
ids=[(d['id'],c['id']) for d in D for c in d['cards']]
with F.ThreadPoolExecutor(14) as p:C=list(p.map(lambda x:g('cards/'+x[1]),ids))
json.dump([D,[c for c in C if c]],open('/tmp/ja/cards.json','w'),ensure_ascii=False);print(len(C),'cards',sum(c is None for c in C),'failed',flush=True)
def raw(u):
    for i in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
        except Exception as e:
            if getattr(e,'code',0)==404:return b''
            time.sleep(1+i)
    return b''
none={hashlib.md5(raw(f'https://images.scrydex.com/pokemon/{x}/small')).hexdigest() for x in('none-0','none_ja-0','xy1_ja-1','svm_ja-1')};print('stand-ins',len(none))
import re
def num(n):return re.sub(r'^([A-Za-z]*)0+(?=\d)',r'\1',n)
def pic(c):
    s=c['set']['id'].lower().replace('-','');d=b'';src=''
    if c.get('image'):d=raw(c['image']+'/high.webp');src='t'
    if not d:
        d=raw(f"https://images.scrydex.com/pokemon/{s}_ja-{num(c['localId'])}/small");src='s'
        if hashlib.md5(d).hexdigest() in none:d=b''
    if not d:return None,''
    try:im=Image.open(io.BytesIO(d)).convert('RGB').resize((250,349),Image.LANCZOS)
    except Exception:return None,''
    b=im.resize((310,433));b.paste(im,(30,42));return b.tobytes(),src
have=[]
with open('/tmp/ja/pics.raw','wb') as o,F.ThreadPoolExecutor(14) as p:
    for c,(b,s) in zip([c for c in C if c],p.map(pic,[c for c in C if c])):
        if b:o.write(b);have.append([c['id'],s])
json.dump(have,open('/tmp/ja/have.json','w'));print('pictures',len(have),flush=True)
