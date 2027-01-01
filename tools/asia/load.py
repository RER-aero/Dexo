import json,glob,os,re
B='/tmp/as/PTCG-database/data_'
def load(l):
    p=f'/tmp/as/{l}.json'
    if os.path.exists(p):return json.load(open(p))
    o=[]
    for f in sorted(glob.glob(B+l+'/*/*.json')):
        c=json.load(open(f));c['dir']=f.split('/')[-2];c['file']=f.split('/')[-1][:-5]
        for k in('flavor_text','weakness','resistance','pokemon_category','height','weight','set_img','rarity_img'):c.pop(k,None)
        o.append(c)
    json.dump(o,open(p,'w'),ensure_ascii=False);return o
