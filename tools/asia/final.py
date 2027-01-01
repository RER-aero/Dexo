# Writes sets-XX.json and cards-XX.json, and the lists for the scanner
import json,re,collections,os,sys
os.chdir('/tmp/as');R=os.environ.get('OUT','/home/claude/pokemon-card-stock/')
SJ,RJ=json.load(open('jp_built.json'));SK,RK=json.load(open('ko_built.json'));SZ,RZ=json.load(open('zh_built.json'))
old=json.load(open('oldja/sets-ja.json'));oldrows=json.load(open('oldja/cards-ja.json'));got=json.load(open('got.json'))
O=collections.defaultdict(dict)
for r in oldrows:O[old[r[0]][0]][r[1]]=r
OS={s[0]:s for s in old}
ERAS=[('2025/07/20','Mega Evolution'),('2022/11/20','Scarlet & Violet'),('2019/11/01','Sword & Shield'),('2016/11/01','Sun & Moon'),('2013/08/01','XY'),('2010/12/01','Black & White'),('2009/09/01','HeartGold & SoulSilver'),('2008/10/01','Platinum'),('2006/10/20','Diamond & Pearl'),('2003/01/01','EX'),('2001/12/01','E-Card'),('1999/12/01','Neo'),('1900','Base')]
FORCE={'jabwx':'Black & White','jabox':'XY','jag24420':'Scarlet & Violet','jag24862':'HeartGold & SoulSilver','jabwp':'Black & White','jaxyp':'XY','jam7':'Mega Evolution'}
MAIN={'ja':r'(pmcg\d|neo\d|vs1|web1|e\d|adv\d|pcg\d+|dp[123]|dp4[dm]|dp5[tc]|dps|pt\d|l1a|l1b|l2|l3|ll|bw\d[a-z]?|ds|sc|ebb|box|xy\d+[a-z]?|cp\d|sm\d+[a-z]?|s\d+[a-z]?|sv\d+[a-z]?|m\d[a-z]?)$','ko':r'(bs\d+|bw\d[a-z]?|dc|sc|ebb|cp\d|smxy|xy\d+[a-z]?|sm\d+(plus|[a-b])?|s\d+[a-z]?|sv\d+[a-z]?|m\d[a-z]?|sd)$','zh':r'(ac\d[ab]|as\d[ab]|sc\d[ab]|s\d+[a-z]?|sv\d+[a-z]?|m\d[a-z]?)$'}
def num(n):return (bool(re.match(r'\D',n)),re.sub(r'\d.*','',n),int((re.findall(r'\d+',n)or[0])[0]),n)
KD={'ko':{'bs1':'2010/08/01','bs2':'2010/09/01','bs3':'2010/10/01','bs4':'2010/11/01','bs5':'2010/12/01','bs6':'2011/01/01','bs7':'2011/02/01','bs8':'2011/03/01','bs9':'2011/04/01','bs10':'2011/05/01'},'zh':{'ac1':'2019/10/01','ac2':'2019/12/01','as5':'2020/02/01','as6':'2020/05/01','sc1':'2020/10/01','sc2':'2020/12/01'}}
SER={'ko':[(r'st|bs|dpp','Diamond & Pearl','2010/07/01'),(r'fxy|xy|x30|y30|cp|rbd|ubd','XY','2014/01/01'),(r'smp$','Sun & Moon','2017/01/01'),(r'svp|noset','Scarlet & Violet','2023/01/01'),(r'sm','Sun & Moon','2018/06/01'),(r'sp$|s','Sword & Shield','2020/06/01'),(r'mp$','Mega Evolution','2025/08/01'),(r'mg$','Black & White','2013/07/13'),(r'.','Black & White','2012/01/01')],'zh':[(r'ac|as|smp','Sun & Moon','2019/09/01'),(r'sv','Scarlet & Violet','2023/06/01'),(r's','Sword & Shield','2021/06/01'),(r'm','Mega Evolution','2025/09/01')]}
def dump(p,a):open(R+p,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in a)+'\n]\n')
KT={v:k for k,v in ()}
def img(sid,r,l):
    k=got.get(sid+'/'+r['n'],'')
    if not k and l!='ja' and (r.get('jr') or r.get('same')):
        j=tuple(r['jr'] or r['same']);k=got.get('/'.join(j),'')
        if not k and j[1] in O.get(j[0],{}):
            o=O[j[0]][j[1]];k='t:'+o[10] if o[10] else 's:%s-%s'%(OS[j[0]][7],j[1])
    return '-' if not k else k[2:] if k[0]=='t' else k
stats={}
for l,S,W in(('ja',SJ,RJ),('ko',SK,RK),('zh',SZ,RZ)):
    out=[]
    for sid,s in S.items():
        c=sid[2:];os_=OS.get(sid);d=s['date'].replace('-','/');ser=next((e for a,e in ERAS if d>=a),None) if d else None
        if l!='ja':
            m=next((x for x in SER[l] if re.match(x[0],c)),None)
            if not d or l=='ko' and c.startswith(('bs','st')):ser,d=m[1],m[2]
            for k,v in KD[l].items():
                if c==k or l=='zh' and c.startswith(k):d=v
        ser=FORCE.get(sid,ser);code=re.sub('PLUS$','+',s['code'] or '');
        if l=='ko' and code.isupper() and re.match('(XY|BW|SM)',code):code=code
        extra=0 if re.match(MAIN[l],c) and c not in('sm30a','sm60a','sm60b') else 1
        if os_:row=[sid,os_[1].replace(' (Japanese)',''),os_[2],os_[3],os_[4],os_[5],0,os_[7],extra]
        else:row=[sid,s['name'],ser,s['total'],d,code,0,'',extra]
        out.append((row,W[sid]))
    out.sort(key=lambda x:(x[0][4],x[0][8]==0,x[0][0]),reverse=True)
    rows=[];sets=[];idx=[]
    for i,(row,w) in enumerate(out):
        L={}
        for r in w:
            v=r['v'];st=','.join(dict.fromkeys(r.get('x')or[]))
            x=[i,r['n'],r['name'] or r.get('loc') or r.get('ja'),r['k'],r['types'],[a for a in r['sub'] if a],r['hp'],r['ra'],r['art'],r['att'],img(row[0],r,l),v,r.get('loc') or r.get('ja') or '']
            if st:x+=['',st]
            if r['n'] in L:continue
            L[r['n']]=x
        for n,o in O.get(row[0],{}).items():L[n]=[i]+o[1:]
        z=sorted(L.values(),key=lambda x:num(x[1]));row[6]=len(z);sets.append(row);rows+=z;idx.append([row[0],[x[1] for x in z]])
    dump(f'sets-{l}.json',sets);dump(f'cards-{l}.json',rows);json.dump(idx,open(f'idx-{l}.json','w'))
    print(l,len(sets),len(rows),'no picture',sum(x[10]=='-' for x in rows),'KB',os.path.getsize(R+f'cards-{l}.json')//1024,collections.Counter(x[10][:2] for x in rows if x[10][1:2]==':'),collections.Counter(s[2] for s in sets if not s[8]))
    print(collections.Counter(x[11] for x in rows).most_common(9),collections.Counter(x[7] for x in rows).most_common(40)[-14:])
    print('no-pic sets',collections.Counter(sets[x[0]][0] for x in rows if x[10]=='-').most_common(14))
