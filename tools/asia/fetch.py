import json,re,io,os,time,hashlib,threading,collections,urllib.request,sys
import concurrent.futures as F
from PIL import Image
os.chdir('/tmp/as')
SJ,RJ=json.load(open('jp_built.json'));SK,RK=json.load(open('ko_built.json'));SZ,RZ=json.load(open('zh_built.json'))
old=json.load(open('oldja/sets-ja.json'));oldrows=json.load(open('oldja/cards-ja.json'));have={(old[r[0]][0],r[1]) for r in oldrows}
T={}
for d in json.load(open('ja_sets.json')):
    for c in d['cards']:
        if c.get('image'):T['ja'+re.sub(r'[^a-z0-9]','',d['id'].lower()),re.sub(r'^([A-Za-z]*)0+(?=\d)',r'\1',c['localId'])]=c['image'].split('tcgdex.net/')[1]
gate=collections.defaultdict(lambda:threading.Semaphore(16));gate['www.pokemon-card.com']=threading.Semaphore(6);gate['cards.image.pokemonkorea.co.kr']=threading.Semaphore(6);gate['images.scrydex.com']=threading.Semaphore(20)
def raw(u):
    h=u.split('/')[2]
    for i in range(3):
        try:
            with gate[h]:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
        except Exception as e:
            if getattr(e,'code',0) in(400,403,404,410):return b''
            time.sleep(1+i)
    return b''
def url(k):
    a,b=k.split(':',1)
    return {'t':f'https://assets.tcgdex.net/{b}/high.webp','s':f'https://images.scrydex.com/pokemon/{b}/small','g':f'https://tcgplayer-cdn.tcgplayer.com/product/{b}_in_1000x1000.jpg','p':f'https://www.pokemon-card.com/assets/images/card_images/large/{b}.jpg','k':'https://cards.image.pokemonkorea.co.kr/data/wmimages/'+b}[a]
bad={hashlib.md5(raw(f'https://images.scrydex.com/pokemon/{x}/small')).hexdigest() for x in('none-0','none_ja-0','sv2a_zh-1','bs1_ko-1','dp1_ja-10','s8_ja-10','xy2_ko-1','sv2a_ja-9999','sm9_ko-9999','bw1b_ja-999')};print('stand-ins',len(bad),flush=True)
def im(k):
    d=raw(url(k))
    if len(d)<1500 or hashlib.md5(d).hexdigest() in bad:return None
    try:i=Image.open(io.BytesIO(d)).convert('RGB')
    except Exception:return None
    if not .6<i.width/i.height<.85:return None if i.width>i.height else i.resize((250,349),Image.LANCZOS)
    return i.resize((250,349),Image.LANCZOS)
def close(a,b):
    q=lambda i:[p for p in i.convert('L').crop((25,42,225,148)).resize((20,11),Image.BOX).getdata()]
    x,y=q(a),q(b);mx,my=sum(x)/220,sum(y)/220;n=sum((u-mx)*(v-my) for u,v in zip(x,y));return n/((sum((u-mx)**2 for u in x)*sum((v-my)**2 for v in y))**.5+1e-6)
got=json.load(open('got.json')) if os.path.exists('got.json') else {}
def save(sid,n,keys):
    k0=sid+'/'+n
    if k0 in got:return
    for k in keys:
        i=im(k)
        if i:i.save('pic/'+k0.replace('/','__')+'.jpg',quality=92);got[k0]=k;return
    got[k0]=''
pool=F.ThreadPoolExecutor(48);t0=time.time()
def dump(m):
    g=got.copy();json.dump(g,open('got.json','w'));c=collections.Counter(v.split(':')[0] for v in g.values());print(m,len(got),dict(c),round(time.time()-t0),flush=True)
def scry(code,lang,l,ref):
    for c in dict.fromkeys(code):
        ok=n=0
        for r in l[2:40:7]:
            a=im(f's:{c}_{lang}-{r["n"]}');
            if not a:continue
            n+=1;b=ref(r)
            if b and close(a,b)>.75:ok+=1
        if n and ok>=max(1,n*.6):return c
def jp(sid):
    s=SJ[sid];l=[r for r in RJ[sid] if (sid,r['n']) not in have]
    if not l:return
    c=re.sub(r'[^a-z0-9]','',s['code'].lower());sc=scry([c],'ja',l,lambda r:im(f"g:{r['g']}") if r['g'] else None) if c and s['total']+(c[-1]=='p') else None
    for r in l:
        k=[];t=T.get((sid,r['n']));
        if t:k.append('t:'+t)
        if sc:k.append(f"s:{sc}_ja-{r['n']}")
        if r['g']:k.append(f"g:{r['g']}")
        if r['pj']:k.append(r['pj'])
        save(sid,r['n'],k)
def ko(sid):
    s=SK[sid];l=RK[sid];c=sid[2:];c2=c.replace('plus','p')
    def ref(r):
        for k in([r['pic']] if r['pic'] else [])+([f"g:{q}"] if r['jr'] and (q:=JG.get(tuple(r['jr']))) else []):
            i=im(k)
            if i:return i
    sc=scry([c,c2],'ko',l,ref)
    for r in l:save(sid,r['n'],([f"s:{sc}_ko-{r['n']}"] if sc else [])+([r['pic']] if r['pic'] else []))
JG={(s,r['n']):r['g'] for s,l in RJ.items() for r in l}
def zh(sid):
    s=SZ[sid];l=RZ[sid];c=s['code'];ser='SV' if c.upper().startswith('SV') else 'SM' if c[0]=='A' else 'M' if c[0]=='M' else 'S';P=lambda r:f"t:zh-tw/{ser}/{c}/{r['n'].zfill(3)}"
    f=[r for r in l[:40:8] if im(P(r))]
    for r in l:save(sid,r['n'],[P(r)] if f else [])
if __name__=='__main__':
    for f,S,nm in((jp,SJ,'ja'),(ko,SK,'ko'),(zh,SZ,'zh')):
        js=[pool.submit(f,s) for s in S];n=0
        for j in F.as_completed(js):
            e=j.exception();n+=1
            if e:print('ERR',repr(e)[:200],flush=True)
            if n%40==0:dump(nm+f' sets {n}/{len(S)}')
        dump(nm+' done')
