# scan-cards-XX.*: a fingerprint for each card, from its own picture or from the Japanese card with the same art
import json,sys,re
R=sys.argv[1];A='/tmp/as/'
oi=json.load(open(A+'oldja/scan-cards-ja.json'));ob=[open(A+f'oldja/{f}','rb').read() for f in('scan-cards-ja.bin','scan-art-ja.bin')];N=sum(len(x[2]) for x in oi);Z=[len(b)//N for b in ob]
OLD={s+'/'+n:a+i for s,a,l in oi for i,n in enumerate(l)}
def new(l):
    t=json.load(open(A+f'todo-{l}.json'));b=[b''.join(open(A+f'{l}-{k}{p}','rb').read() for p in '01') for k in 'fa'];assert [len(x) for x in b]==[len(t)*z for z in Z],([len(x) for x in b],len(t),Z);return {k:i for i,k in enumerate(t)},b
NW={'ja':new('ja')}
def ja(k):
    if k in OLD:return [ob[j][OLD[k]*Z[j]:(OLD[k]+1)*Z[j]] for j in(0,1)]
    i=NW['ja'][0].get(k);return None if i is None else [NW['ja'][1][j][i*Z[j]:(i+1)*Z[j]] for j in(0,1)]
for l in('ja','ko','zh'):
    jr={}
    if l!='ja':
        NW[l]=new(l);W=json.load(open(A+l+'_built.json'))[1];jr={s+'/'+r['n']:'/'.join(r['jr'] or r['same']) for s,q in W.items() for r in q if r['jr'] or r.get('same')}
    ix=[];o=[[],[]];n=0;bor=0
    for s,ids in json.load(open(A+f'idx-{l}.json')):
        g=[]
        for x in ids:
            k=s+'/'+x
            if l=='ja':f=ja(k)
            else:
                i=NW[l][0].get(k);f=[NW[l][1][j][i*Z[j]:(i+1)*Z[j]] for j in(0,1)] if i is not None else ja(jr[k]) if k in jr else None;bor+=i is None and f is not None
            if f:g.append(x);o[0].append(f[0]);o[1].append(f[1])
        if g:ix.append([s,n,g]);n+=len(g)
    json.dump(ix,open(R+f'scan-cards-{l}.json','w'),ensure_ascii=False,separators=(',',':'))
    for j,f in enumerate((f'scan-cards-{l}.bin',f'scan-art-{l}.bin')):open(R+f,'wb').write(b''.join(o[j]))
    print(l,n,'borrowed',bor)
