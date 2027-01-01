# Japanese: TCGplayer's catalogue gives sets, English names and numbers; the official card list gives Japanese names, artists and pictures
import sys,collections,re,json;sys.path[:0]=['/tmp/as/py','/tmp/as'];from load import load;from tcg import P,G;import names;from names import en,split
R='/home/claude/pokemon-card-stock/'
num=lambda n:re.sub(r'^([A-Za-z]*)0+(?=\d)',r'\1',str(n or '').strip())
dx=lambda c:int(re.sub(r'\D','',str(c.get('pokedex_number')or''))or 0)
J=load('jp');by=collections.defaultdict(list)
for c in J:by[c['dir']].append(c)
auto=json.load(open('m1.json'));ab={}
D2G=collections.defaultdict(list) # group -> dirs
HAND={'DP1':[23973,24040],'DP2':[23974,25007],'DP3':[23975,24050,24051],'DP4':[23976,23977,24052],'DP5':[23979,23978,24039],'EP08':[24041],'MPS':[24146],'SA':[23857,23858,23860,23861,23862],'SB':[23863],'SCS':[23854,23855],'SC2':[23843],'MG':[23955,23937],'SMB':[23878],'SMF':[23885],'SMG':[23886],'SMN':[23871],'CLF':[23819],'CLK':[23817],'CLL':[23818],'HSPm':[24900],'HSPp':[24900],'HSPt':[24900],'HSm':[24903],'HSp':[24903],'HSt':[24903],'DPtP':[24136],'LP':[24023],'PW':[],'no_set':[],'SM-XY':[],'XY':[23887],'SP4':[23841],'SC':[23911],'XYE':[23962],'MP1':[24607]}
for d in by:
    for g in HAND[d] if d in HAND else auto[d][:1]:D2G[g].append(d)
CODES={23721:'PMCG1',23722:'PMCG2',23723:'PMCG3',23724:'PMCG4',23725:'PMCG5',23726:'PMCG6',23727:'neo1',23728:'neo2',23720:'neo3',23729:'neo4',24180:'VS1',24141:'web1',23730:'E1',23731:'E2',23732:'E3',23733:'E4',23734:'E5',24129:'ADV1',24139:'ADV2',24128:'ADV3',24124:'ADV4',24119:'ADV5',24117:'PCG1',24114:'PCG2',24135:'PCG3',24103:'PCG4',24101:'PCG5',24085:'PCG6',24084:'PCG7',24099:'PCG8',24090:'PCG9',24053:'PCG10',24027:'DPs',24140:'ADV-P',24138:'PCG-P',24137:'DP-P',24136:'DPt-P',24023:'L-P',23608:'SV2D',24025:'L1a',24026:'L1b',23893:'BW1b',23894:'BW1w',23896:'BW3p',23897:'BW3h',23900:'BW5b',23899:'BW5r',23902:'BW6c',23901:'BW6f',23904:'BW8r',23905:'BW8n',23933:'CS1',24863:'HSZ',24900:'HSP',24903:'HS',23944:'BGS',23921:'XY5g',23922:'XY5t',23925:'XY8b',23926:'XY8r',23916:'XY11b',23917:'XY11r',23914:'XY1x',23915:'XY1y',23680:'SM3N',23880:'SM1p',23693:'SM2p',23694:'SM3p',23707:'SM4p',23695:'SM5p',23978:'DP5t',23979:'DP5c',23976:'DP4d',23977:'DP4m',23973:'DP1',23974:'DP2',23975:'DP3',23998:'Pt1',23999:'Pt2',24000:'Pt3',24001:'Pt4',23906:'BW9',23895:'BW2',23898:'BW4',23903:'BW7',23912:'EBB',23910:'DS',23911:'SC',24021:'L2',24022:'LL',24024:'L3',23793:'SVLS',23809:'SVAL',23808:'SVAW',23807:'SVAM',23830:'SO',23829:'SP3',23964:'CP1',23817:'CLK',23818:'CLL',23819:'CLF',23955:'MGg',23937:'MGm',23843:'SC2',23859:'SI',23876:'S-P',23881:'SM-P',23908:'XY-P',24342:'BW-P',23779:'SV-P',24423:'M-P',23857:'SAf',23858:'SAr',23860:'SAg',23861:'SAl',23862:'SAw',23854:'SCc',23855:'SCg',24598:'',24956:'M7',23887:'BOX',24514:'BWX',24152:'PPP',24004:'PtM',24005:'PtR',24006:'PtS'}
RAR={'Super Rare':'Ultra Rare','Holo Rare':'Rare','Art Rare':'Illustration Rare','Ultra Rare':'Hyper Rare','Hyper Rare':'Rainbow Rare','Special Art Rare':'Special Illustration Rare','Shiny Secret Rare':'Shiny Ultra Rare','Mega Ultra Rare':'Mega Hyper Rare','ACE Rare':'ACE SPEC Rare','Super Rare Holo':'Ultra Rare','Kagayaku':'Radiant Rare','None':'','Rare Holo LV.X':'Rare','Rare Holo LEGEND':'Rare','Pikachu Rare':'Rare','Common Holo':'Common','Ultra-Rare Uncommon':'Uncommon','Ultra-Rare Common':'Common','Shining':'Rare','RGB Rare':'Hyper Rare','Character Rare':'Character Rare'}
PAT={'Mirror Holofoil':'r','Mirror Holo':'r','Mirror Foil':'r','Poke Ball Pattern':'r:pokeball','Master Ball Pattern':'r:masterball','Energy Symbol Pattern':'r:energy','Dusk Ball Pattern':'r:duskball','Love Ball Pattern':'r:loveball','Friend Ball Pattern':'r:friendball','Quick Ball Pattern':'r:quickball','Team Rocket Pattern':'r:team-rocket','Terastal Pattern':'r:terastal'}
STAGE={'たね':'Basic','1 進化':'Stage 1','2 進化':'Stage 2','V進化':'VMAX','M進化':'MEGA','レベルアップ':'LEVEL-UP','BREAK進化':'BREAK','復元':'RESTORED','伝説':'LEGEND','V-UNION':'V-UNION','VMAXG':'VMAX','MegaEX':'MEGA','LV.X':'LEVEL-UP','Restored':'RESTORED','Legend':'LEGEND','Baby':'Basic','PrimalEX':'MEGA','Fossil':'Basic'}
CT={'グッズ':['T','Item'],'サポート':['T','Supporter'],'基本エネルギー':['E','Basic'],'ポケモンのどうぐ':['T','Pokémon Tool'],'スタジアム':['T','Stadium'],'特殊エネルギー':['E','Special'],'ワザマシン':['T','Technical Machine'],'トレーナー':['T','Item'],'Trainer - Item':['T','Item'],'Trainer - Supporter':['T','Supporter'],'Trainer':['T',''],'Trainer - Stadium':['T','Stadium'],'Basic Energy':['E','Basic'],'Special Energy':['E','Special'],'Trainer - Pokémon Tool':['T','Pokémon Tool'],'Trainer - Technical Machine':['T','Technical Machine'],'Special':['E','Special'],"Trainer - Rocket's Secret Machine":['T','Item']}
SUF=re.compile(r"[ -](ex|EX|GX|V|VMAX|VSTAR|V-UNION|BREAK|LV\.X)$")
def nice(n):
    n=n.replace('’',"'").replace('Pokemon','Pokémon').replace('Poke Ball','Poké Ball').replace('Poke ','Poké ');n=re.sub(r'\s+(GX|EX)$',r'-\1',n);n=re.sub(r'^Basic (\w+) Energy$',r'\1 Energy',n) if False else n
    return re.sub(r'\s*(♀|♂)',r' \1',n).strip()
def kinds(name,k,stage,typ):
    if k!='P':return [typ] if typ else []
    m=SUF.search(name);s=[stage or 'Basic']
    if m and m[1] not in('BREAK','LV.X') and m[1]!=stage:s.append(m[1])
    return s
def dmg(a):
    d=a.get('damage');
    if isinstance(d,dict):return ('' if d.get('amount')is None else str(d['amount']))+(d.get('suffix')or'').replace('＋','+').replace('−','-').replace('－','-')
    return str(d or '')
def jpic(u):return 'p:'+u.split('/large/')[1].rsplit('.',1)[0] if '/large/' in u and u.endswith('.jpg') else ''
old=json.load(open('/tmp/as/oldja/sets-ja.json'));oldrows=json.load(open('/tmp/as/oldja/cards-ja.json'));have={s[0]:{r[1] for r in oldrows if r[0]==i} for i,s in enumerate(old)}
votes=collections.defaultdict(collections.Counter);moves=collections.defaultdict(collections.Counter)
for r in oldrows:votes[r[12]][r[2]]+=1
SKIP={23740,24568,24197,24489}
sets={};rows=collections.defaultdict(list);stat=collections.Counter()
def make(n,x,c):
    k,typ=(['P',''] if c['card_type']=='Pokémon' else CT[c['card_type']]) if c else CT.get(x['types'],['P',''])
    name=nice(x['name']) if x else None
    if c and k=='P':
        s=split(c['name'])
        if s and(not x or x['name'].count('&')==0):name=nice(s) if not x or "'s " not in x['name'] else name
    st=STAGE.get((c or {}).get('stage') or (x or {}).get('stage') or 'Basic',(x or {}).get('stage') or 'Basic') if k=='P' else ''
    if name and k=='P':
        for t in('VMAX','VSTAR','V-UNION'):
            if name.endswith(' '+t):st=t
    ra=(x or {}).get('rarity') or '';ra=RAR.get(ra,ra)
    if c and not ra:ra={'rare_c':'Common','rare_u':'Uncommon','rare_r':'Rare','rare_rr':'Double Rare','rare_sr':'Ultra Rare','rare_ar':'Illustration Rare','rare_ur':'Hyper Rare','rare_hr':'Rainbow Rare'}.get((c.get('rarity')or'').replace('_c_c','_c').replace('rare_u_c','rare_u').replace('rare_r_c','rare_r').replace('rare_sr_c','rare_sr').replace('rare_ur_c','rare_ur'),'')
    ja=[[a.get('name')or'',dmg(a)] for a in(c or {}).get('attacks')or[]] if k=='P' else []
    ea=(x or {}).get('att')or[]
    if k!='P':ea=[]
    if ja and len(ja)==len(ea):
        for a,b in zip(ja,ea):moves[a[0]][b[0]]+=1
    att=[list(a) for a in ea] if ea and(not ja or len(ea)==len(ja)) else ja
    ty=(c or {}).get('types_en')or([x['types'].split(';')[0]] if x and k=='P' and x['types'] and not x['types'].startswith('Tr') else [])
    hp=str((c or {}).get('hp')or(x or {}).get('hp')or'') if k=='P' else ''
    if c and name:votes[c['name']][name]+=1
    return dict(n=n,name=name,k=k,types=ty if k=='P' else [],sub=kinds(name or '',k,st,typ),hp=hp,ra=ra,art=', '.join((c or {}).get('author')or[]),att=att,ja=(c or {}).get('name','').strip(),dex=dx(c) if c else 0,pj=jpic(c['img']) if c and c.get('img') else '',g=x['id'] if x else 0,ko=not ea and bool(ja))
def base(xs,ra,k):
    v=[]
    for x in xs:
        p=[PAT[m] for m in re.findall(r'\(([^)]*)\)',x['raw']) if m in PAT]
        if p:v+=p;continue
        s=' '.join(x['sub'])
        if 'Holofoil' in s:v.append('h')
        if re.search(r'Normal|1st Edition(?! Holofoil)|Unlimited(?! Holofoil)',s) or not s:v.append('n' if s or not re.search('Rare',ra) else 'h')
    v=set(v)or{'n'}
    if not v&{'n','h'}:v.add('h' if re.search(r'Double|Ultra|Hyper|Secret',ra) else 'n')
    return ','.join(sorted(v,key=lambda a:('nhr'.index(a[0]),a)))
LX={v.lower().replace('’',"'"):k for k,v in en.items()};LR=re.compile(r'(?<!\w)('+'|'.join(sorted(map(re.escape,LX),key=len,reverse=True))+r')(?!\w)')
def fill(g,xs,ds):
    code=CODES.get(g)
    if code is None:
        code=(ds[0] if ds else '') or (G[g]['abbreviation'] if len(G[g]['abbreviation'])<6 and G[g]['name'].startswith(G[g]['abbreviation']+':') else '')
    sid='ja'+re.sub(r'[^a-z0-9]','',code.lower()) if code else f'jag{g}'
    if sid in sets:sid=f'jag{g}';code=''
    jr=collections.defaultdict(list)
    for d in ds:
        for c in by[d]:jr[num(c.get('number')).replace('DPBP#','')].append(c)
    grp=collections.OrderedDict();free=[]
    for x in xs:
        if x['num']:grp.setdefault(x['num'],[]).append(x)
        else:free.append(x)
    for l in grp.values():l.sort(key=lambda x:(bool(re.search(r'\((Mirror|.*Pattern)',x['raw'])),x['id']))
    used=set();out=[]
    def pick(x,l):
        for c in l:
            if c['jp_id'] in used:continue
            if c['card_type']!='Pokémon' and x['types'] in CT or c['card_type']=='Pokémon' and x['types'] not in CT and en.get(dx(c),'~').lower().split()[0].replace('’',"'")in x['name'].lower().replace('’',"'"):return c
    for n,l in grp.items():
        c=pick(l[0],jr.get(n,[]))
        for y in jr.get(n,[]):used.add(y['jp_id'])
        r=make(n,l[0],c);r['v']=base(l,r['ra'],r['k']);r['x']=[m.lower() for x in l for m in re.findall(r'\((\w+) Stamped\)',x['raw'])];out.append(r)
    if free: # sets without printed numbers: Pokédex order, then the rest by name
        pool=[c for l in jr.values() for c in l];nm=collections.Counter(x['name'] for x in free)
        def key(x):
            w=[LX[a] for a in LR.findall(x['name'].lower())] if x['types'] not in CT else []
            return (0,max(w),x['name'],x['id']) if w else (1 if x['types'] not in CT else 2,0,x['name'],x['id'])
        i=0
        for x in sorted(free,key=key):
            i+=1
            while str(i) in grp:i+=1
            c=None;kx=key(x)[1]
            for y in pool:
                if y['jp_id'] in used or y['card_type']!='Pokémon':continue
                if x['types'] not in CT and dx(y)==kx and str(y.get('hp'))==str(x['hp']) and len(y.get('attacks')or[])==len(x['att']):c=y;used.add(y['jp_id']);break
            y=dict(x)
            if nm[x['name']]>1:y['name']=re.sub(r'\s*\((?=[^)]*$)',' (',x['raw'])
            r=make(str(i),y,c);r['name']=nice(y['name']) if nm[x['name']]>1 or not r['name'] else r['name'];r['v']=base([x],r['ra'],r['k']);r['x']=[];out.append(r)
    else: # what the catalogue lacks
        seen=set(grp)
        for n,l in jr.items():
            if n in seen or not n or n=='None':continue
            seen.add(n);c=l[0];r=make(n,None,c);r['v']='h' if re.search(r'ex$|EX$|GX$|V$|VMAX|VSTAR',c['name']) else 'n';r['x']=[];out.append(r);stat['extra']+=1
    if not out:return
    nm=re.sub(r"^(\w[\w+-]{0,7}|S0|SS): (?=\S)",'',G[g]['name']) if not re.match(r'(SV|SM|BW|HS|HSP|HSZ|BK\w?): (ex|The|Extra|Beg|Nat|Prem)',G[g]['name']) else re.sub(r'^\w+: ','',G[g]['name'])
    nm=re.sub(r'\bPromotional [Cc]ards\b','Promos',nm.strip().replace('Pokemon','Pokémon'))
    tot=collections.Counter(x['full'].split('/')[1] for x in xs if '/' in x['full']).most_common(1);tot=int(tot[0][0]) if tot and tot[0][0].isdigit() else 0
    sets[sid]=dict(id=sid,name=nm,code=code,date={24206:'1998-07-01',24207:'1998-11-01',24208:'1999-03-01'}.get(g,'1999-01-01') if G[g]['publishedOn'][:10]=='2026-12-31' else G[g]['publishedOn'][:10],total=tot,g=g,ds=ds);rows[sid]=out
for g in sorted(P,key=lambda g:(g not in CODES,G[g]['publishedOn'],g)):
    if g in SKIP or not P[g]:continue
    ds=D2G.get(g,[]);fill(g,P[g],ds)
for r in(r for l in rows.values() for r in l):
    if not r['name']:r['name']=votes[r['ja']].most_common(1)[0][0] if votes[r['ja']] else None;stat['voted']+=1
    if r['ko']:
        for a in r['att']:
            if moves[a[0]]:a[0]=moves[a[0]].most_common(1)[0][0]
no=[(s,r['n'],r['ja']) for s,l in rows.items() for r in l if not r['name']]
json.dump([sets,rows],open('jp_built.json','w'),ensure_ascii=False)
print(len(sets),sum(map(len,rows.values())),stat,'nameless',len(no),no[:60])
print('no JP name',sum(not r['ja'] for l in rows.values() for r in l),'no pic',sum(not r['pj'] and not r['g'] for l in rows.values() for r in l))
print('old sets missing',[s for s in have if s not in sets],{s:sorted(have[s]-{r['n'] for r in rows[s]},key=str)[:9] for s in have if s in rows and have[s]-{r['n'] for r in rows[s]}})
print({s:len({r['n'] for r in rows[s]}-have[s]) for s in have if s in rows})
for s in sets.values():print(s['id'],s['name'],len(rows[s['id']]),s['total'],s['date'][:4],sep='|',end=' ; ')
