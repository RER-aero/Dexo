# Korean and Traditional Chinese: official card lists, named in English through the Japanese card with the same code and number
import sys,collections,re,json;sys.path[:0]=['/tmp/as/py','/tmp/as'];from load import load;from names import en
SJ,RJ=json.load(open('jp_built.json'))
num=lambda n:re.sub(r'^([A-Za-z]*)0+(?=\d)',r'\1',str(n or '').strip())
dx=lambda c:int(re.sub(r'\D','',str(c.get('pokedex_number')or''))or 0)
IX={s:{r['n']:r for r in l} for s,l in RJ.items()}
low={k:v.lower().replace('’',"'") for k,v in en.items()}
def fitm(c,r):
    if c['k']!='P':return r['k']==c['k']
    return r['k']=='P' and (r['dex']==c['dex'] or not c['dex'] or low[c['dex']] in r['name'].lower())
def kind(l,c):
    t=c['card_type']
    if c.get('hp') or c.get('stage') or c.get('types'):return 'P',''
    for a,b in {'ko':[('기본 에너지','E Basic'),('특수 에너지','E Special'),('포켓몬의 도구','T Pokémon Tool'),('스타디움','T Stadium'),('서포','T Supporter'),('아이템','T Item')],'zh':[('基本能量','E Basic'),('特殊能量','E Special'),('道具','T Pokémon Tool'),('競技場','T Stadium'),('支援者','T Supporter'),('物品','T Item')]}[l]:
        if a in t:return tuple(b.split(' ',1))
    return ('P','') if 'Pok' in t or '포켓몬' in t or '진화' in t else ('T','Item')
ST={'기본':'Basic','1진화':'Stage 1','2진화':'Stage 2','M진화':'MEGA','BREAK진화':'BREAK','기본 포켓몬/찬란한':'Basic','基礎':'Basic','1階進化':'Stage 1','2階進化':'Stage 2'}
KR={'C':'Common','U':'Uncommon','R':'Rare','SR':'Ultra Rare','RR':'Double Rare','AR':'Illustration Rare','S':'Shiny Rare','SAR':'Special Illustration Rare','RRR':'Triple Rare','UR':'Hyper Rare','HR':'Rainbow Rare','SSR':'Shiny Ultra Rare','CHR':'Character Rare','CSR':'Character Super Rare','TR':'Trainer Rare','ACE':'ACE SPEC Rare','K':'Radiant Rare','MA':'Mega Attack Rare','A':'Amazing Rare','MUR':'Mega Hyper Rare','BWR':'Black White Rare','PR':'Prism Rare','H':'Rare','P':'Promo'}
FIX={'SV2a F':'SV2a','SV3 F':'SV3','SV11BF':'SV11B','SV9aF':'SV9a','AS6Dout':'AS6D','SVP1 F':'SVP1'}
def prep(l,C):
    o=collections.defaultdict(list)
    for c in C:
        d=FIX.get(c['dir'],c['dir'])
        if l=='ko' and d in('promo','dppromo'):
            t=str(c.get('set_total')or'').split('[')[0].strip()
            if not re.fullmatch(r'[A-Za-z]+-P',t):continue
            d=t
        if d in('none',) or c['name']=='':continue
        c['k'],c['typ']=kind(l,c);c['dex']=dx(c);c['n']=num(str(c.get('number')or'').split('[')[0]);o[d].append(c)
    return o
import csv
LOC={'ko':{},'zh':{}}
for r in list(csv.reader(open('/tmp/ja/sp.csv')))[1:]:
    if r[1]=='3':LOC['ko'][r[2]]=int(r[0])
    if r[1]=='4':LOC['zh'][r[2]]=int(r[0])
RG={'ko':[('알로라','Alolan '),('가라르','Galarian '),('히스이','Hisuian '),('팔데아','Paldean ')],'zh':[('阿羅拉','Alolan '),('伽勒爾','Galarian '),('洗翠','Hisuian '),('帕底亞','Paldean ')]}
def local(l,t): # a Pokémon's name put together from its parts: Tag Teams, regions, forms
    t=t.replace('Ｑ','Q').replace('謎擬Q','謎擬Ｑ');m=re.search(r'\s*(V-UNION|VSTAR|VMAX|BREAK|LV\.?X|GX|EX|ex|V)$',t);b=t[:m.start()] if m else t;o=[]
    for p in re.split(r'\s*&\s*',b):
        p=p.strip();pre=''
        for a,e in(('超級','Mega '),('메가','Mega ')):
            if p.startswith(a) and p not in LOC[l]:p=p[len(a):];pre=e if (m and m[1]=='ex') else 'Mega ' if l=='zh' else 'M '
        for a,e in RG[l]:
            if p.startswith(a) and p not in LOC[l]:p=p[len(a):].strip();pre+=e
        if p not in LOC[l]:return None
        o.append(pre+en[LOC[l][p]].replace('’',"'"))
    return ' & '.join(o)+((('-' if m[1] in('GX','EX') else ' ')+m[1]) if m else '')
def attn(c):
    f=lambda a:a.get('damage') if not isinstance(a.get('damage'),dict) else str(a['damage'].get('amount')or'')+(a['damage'].get('suffix')or'')
    return [[(a.get('name')or'').strip(),str(f(a) or '').replace('＋','+').replace('－','-')] for a in c.get('attacks')or[]] if c['k']=='P' else []
def go(l,C,HN,PIC):
    by=prep(l,C);sets={};rows={};votes=collections.defaultdict(collections.Counter);mv=collections.defaultdict(collections.Counter);todo=[]
    clean=lambda n:re.sub(r'\s*\[P\]|\s+','' if False else ' ',n).replace('[P]','').strip()
    for d,cs in sorted(by.items()):
        norm=re.sub(r'[^a-z0-9]','',d.lower());best=[]
        for s,ix in IX.items():
            k=sum(1 for c in cs if c['n'] in ix and c['k']=='P' and c['dex'] and ix[c['n']]['k']=='P' and low[c['dex']] in ix[c['n']]['name'].lower());m=sum(1 for c in cs if c['k']=='P' and c['dex'])
            if m and k/m>.5:best.append((round(k/m,2)+.3*(s[2:]==norm),-abs(len(ix)-len({c['n'] for c in cs})),s))
        if 'ja'+norm in IX and not best:best=[(0,0,'ja'+norm)] if norm in('sb','smn') else []
        b=max(best) if best else None;j=b[2] if b else None
        sid={'ko':'ko','zh':'zh'}[l]+norm
        if sid in sets:sid+='x';print('clash',sid)
        full=next((c.get('set_full_name') for c in cs if c.get('set_full_name')),'')
        g=collections.OrderedDict()
        for c in sorted(cs,key=lambda c:c['file']):
            if d=='no_set':c['n']=c['n'] or 'x'
            g.setdefault(c['n'],[]).append(c)
        out=[]
        for n,q in g.items():
            if not n:continue
            c=q[0];r=IX[j].get(n) if j else None
            if r and not fitm(c,r):r=None
            same=[x for x in q if clean(x['name'])==clean(c['name'])]
            nm=clean(c['name'])
            if r:
                votes[nm][r['name']]+=1
                A=attn(c)
                if len(A)==len(r['att']):
                    for a,b2 in zip(A,r['att']):mv[a[0]][b2[0]]+=1
            v=(r['v'] if r else '')
            out.append(dict(n=n,c=c,r=r,loc=nm,dup=len(same),v=v,j=j))
            if d!='no_set':
                odd=[x for x in q if clean(x['name'])!=nm]
                for i,x in enumerate({clean(x['name']):x for x in odd}.values()):out.append(dict(n=n+'bcdefgh'[min(i,6)],c=x,r=None,loc=clean(x['name']),dup=1,v='',j=j))
        nm=HN.get(d) or (SJ[j]['name'] if j else None)
        if not nm:todo.append((d,len(out),full))
        sets[sid]=dict(id=sid,name=nm,code=d if not d.islower() else d.upper(),full=full,j=j,date=SJ[j]['date'] if j else '',total=int(re.sub(r'\D.*','',str(cs[0].get('set_total')or''))or 0) if 'P' not in str(cs[0].get('set_total')) else 0);rows[sid]=out
    un=collections.Counter();res={}
    SFX=re.compile(r'\s*(V-UNION|VSTAR|VMAX|BREAK|LV\.?X|GX|EX|ex|V)$')
    PRE={'ko':[('알로라','Alolan '),('가라르','Galarian '),('히스이','Hisuian '),('팔데아','Paldean '),('찬란한','Radiant '),('빛나는','Shining '),('메가','Mega '),('M','M ')],'zh':[('阿羅拉','Alolan '),('伽勒爾','Galarian '),('洗翠','Hisuian '),('帕底亞','Paldean '),('光輝','Radiant '),('閃耀','Shining '),('超級','Mega ')]}[l]
    for s,o in rows.items():
        L=[]
        for x in o:
            c,r=x['c'],x['r'];name=r['name'] if r else None
            if not name and votes[x['loc']]:name=votes[x['loc']].most_common(1)[0][0]
            if not name and c['k']=='P' and c['dex']:
                t=x['loc'];m=SFX.search(t);p=''.join(b for a,b in PRE if t.startswith(a))
                name=p+en[c['dex']].replace('’',"'")+((('-' if m[1] in('GX','EX') else ' ')+m[1]) if m else '')
            if not name and c['k']=='P':name=local(l,x['loc'])
            if not name:name=HN.get('names',{}).get(x['loc'])
            if not name:un[(c['k'],x['loc'])]+=1
            A=attn(c)
            if r and len(A)==len(r['att']):A=[[b[0],a[1] or b[1]] for a,b in zip(A,r['att'])]
            else:A=[[mv[a[0]].most_common(1)[0][0] if mv[a[0]] else a[0],a[1]] for a in A]
            if c['k']=='P':
                st=ST.get(c.get('stage'),r['sub'][0] if r and r['sub'] else 'Basic');sub=r['sub'] if r else [st]+([SFX.search(x['loc'])[1]] if SFX.search(x['loc']) and SFX.search(x['loc'])[1] in('ex','EX','GX','V','VMAX','VSTAR') else [])
            else:sub=[c['typ']]
            ra=KR.get(c.get('rarity')or'','') or (r['ra'] if r else '')
            v=x['v'] or ('h' if ra not in('','Common','Uncommon','Promo') or (sub and sub[-1] in('ex','EX','GX','V','VMAX','VSTAR')) else 'n')
            if x['dup']>1 and ',r' not in v and not v.startswith('r'):v+=',r'
            L.append(dict(n=x['n'],name=name,k=c['k'],types=(c.get('types_en')or c.get('types')or[]) if c['k']=='P' else [],sub=sub,hp=str(c.get('hp')or'') if c['k']=='P' else '',ra=ra,art=', '.join(c.get('author')or[]),att=A,v=v,loc=x['loc'],pic=PIC(c),jr=[x['j'],r['n']] if r else None))
        res[s]=L
    return sets,res,todo,un
def kpic(c):
    u=c['img'];return 'k:'+u.split('/wmimages/')[1] if '/wmimages/' in u else ''
def zpic(c):return ''
if __name__=='__main__':
    H=json.load(open('hand.json'));H={k:{**H[k],'names':H['names']} for k in('ko','zh')}
    for l,f,p in(('ko','ko',kpic),('zh','tc',zpic)):
        S,Rw,todo,un=go(l,load(f),H[l],p);print(l,len(S),sum(map(len,Rw.values())),'linked',sum(r['jr'] is not None for q in Rw.values() for r in q));print('SETS TO NAME',todo);print('unnamed kinds',len(un),sum(un.values()));print([k[1]+k[0] for k,n in un.most_common()][:400])
        print('english attack',sum(a[0].isascii() for q in Rw.values() for r in q for a in r['att']),sum(1 for q in Rw.values() for r in q for a in r['att']))
        print([(s['code'],s['name'][:22]) for s in S.values() if s['name'] and s['j'] and s['j'][2:]!=s['id'][2:]])
        json.dump([S,Rw],open(l+'_built.json','w'),ensure_ascii=False)
