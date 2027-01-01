# English names, numbers and pictures of the Japanese cards, from TCGplayer's catalogue by way of tcgcsv.com
import json,re,html
G={g['groupId']:g for g in json.load(open('/tmp/as/g85.json'))['results']}
def clean(n):
    n=html.unescape(n);n=re.sub(r'\s*-\s*(\w+/[\w-]+|\d+[a-z]?)(?=\s|$)','',n);n=re.sub(r'\s*[\(\[][^)\]]*[\)\]]','',n)
    return re.sub(r'\s+',' ',n).strip()
P={}
for i in G:
    pr={};
    for x in json.load(open(f'/tmp/as/tc/{i}-prices.json'))['results']:pr.setdefault(x['productId'],set()).add(x['subTypeName'])
    l=[]
    for x in json.load(open(f'/tmp/as/tc/{i}-products.json'))['results']:
        e={y['name']:y['value'] for y in x['extendedData']}
        if not('Rarity' in e or 'CardType' in e or 'Number' in e):continue
        at=[]
        for k in range(1,5):
            a=e.get(f'Attack {k}')
            if a:
                a=re.sub(r'<[^>]+>.*','',html.unescape(a),flags=re.S);a=re.sub(r'^(\[[^\]]*\]\s*)+','',a).strip();m=re.match(r'(.*?)\s*\(([^()]*)\)\s*$',a);at.append([m[1],m[2]] if m else [a,''])
        num=e.get('Number','').split('/')[0].strip()
        l.append(dict(id=x['productId'],raw=html.unescape(x['name']),name=clean(x['name']),num=re.sub(r'^([A-Za-z]*)0+(?=\d)',r'\1',num),full=e.get('Number',''),hp=e.get('HP',''),types=e.get('CardType',''),stage=e.get('Stage',''),rarity=e.get('Rarity',''),att=at,sub=pr.get(x['productId'],set())))
    P[i]=l
