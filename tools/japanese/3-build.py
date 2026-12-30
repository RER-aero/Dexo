# Names the Japanese cards in English and writes sets-ja.json, cards-ja.json and scan-*-ja.*
# Pokémon names come from the National Pokédex; Trainers, Energy and attacks from the English card with the same picture.
import json,sys,re,collections,os
sys.path[:0]=['/tmp/ja','/home/claude/pokemon-card-stock/tools']
from vote import D,C,M,K;from names import split;import importlib;cards=importlib.import_module('1-cards')
R='/home/claude/pokemon-card-stock/'
SETS={'SV-P':'Scarlet & Violet Promos','SV1V':'Violet ex','SV1S':'Scarlet ex','SV1a':'Triplet Beat','SV2P':'Snow Hazard','SV2D':'Clay Burst','SV2a':'Pokémon Card 151','SV3':'Ruler of the Black Flame','SV3a':'Raging Surf','SV4K':'Ancient Roar','SV4M':'Future Flash','SV4a':'Shiny Treasure ex','SV5K':'Wild Force','SV5M':'Cyber Judge','SV5a':'Crimson Haze','SV6':'Mask of Change','SV6a':'Night Wanderer','SV7':'Stellar Miracle','SVK':'Stellar Miracle Deck Build Box','SVLS':'Stellar Ceruledge ex Starter Set','SVLN':'Stellar Sylveon ex Starter Set','SV7a':'Paradise Dragona','SV8':'Super Electric Breaker','SV8a':'Terastal Festival ex','SV9':'Battle Partners','SV9a':'Heat Wave Arena','SV10':'Glory of Team Rocket','SV11W':'White Flare','SV11B':'Black Bolt','M-P':'Mega Promos','M1L':'Mega Brave','M1S':'Mega Symphonia','MBG':'Mega Gengar ex Starter Set','M2':'Inferno X','M2a':'Mega Dream ex','MC':'Start Deck 100 Battle Collection','M3':'Nihil Zero','M4':'Ninja Spinner','M5':'Abyss Eye','M6':'Storm Emeralda','MF':'30th Celebration Premium Deck Set','M6a':'30th Celebration'}
HAND={'カイ':'Irida','キバナ':'Raihan','ツツジ':'Roxanne','デウロ':'Lida','トレーナーズポスト':"Trainers' Mail",'マグネット鋼エネルギー':'Magnetic Metal Energy','ワンダーパッチ':'Wondrous Patch','ボスの指令':"Boss's Orders",'博士の研究':"Professor's Research",
'博士の研究（フトゥー博士）':"Professor's Research (Professor Turo)",'ボスの指令（ゲーチス）':"Boss's Orders (Ghetsis)",'かがやくゲッコウガ':'Radiant Greninja','かがやくフーディン':'Radiant Alakazam','かがやくリザードン':'Radiant Charizard','ひかるセレビィ':'Shining Celebi','わるいバンギラス':'Dark Tyranitar','ウォッシュロトム':'Wash Rotom','カットロトム':'Mow Rotom','スピンロトム':'Fan Rotom','ヒートロトム':'Heat Rotom','ヒートロトムex':'Heat Rotom ex','ガチグマ アカツキ':'Bloodmoon Ursaluna','ガチグマ アカツキex':'Bloodmoon Ursaluna ex','クロバットG':'Crobat G','ダークライ＆クレセリアLEGEND':'Darkrai & Cresselia LEGEND','ピカチュウ&ゼクロムGX':'Pikachu & Zekrom-GX','ブラックキュレムex':'Black Kyurem ex','ポワルン たいようのすがた':'Castform Sunny Form','名探偵ピカチュウ':'Detective Pikachu'}
for t,j in zip('Grass Fire Water Lightning Psychic Fighting Darkness Metal'.split(),'草炎水雷超闘悪鋼'):HAND[f'基本{j}エネルギー']=f'Basic {t} Energy'
votes=collections.defaultdict(collections.Counter);moves=collections.defaultdict(collections.Counter)
dmg=lambda a:re.sub(r'\D','',str(a or ''))
def twin(c):
  a=(M.get(c['id']) or ([],))[0]
  return K.get(a[0][0]) if a and a[0][1]>=.85 else None
def same(c,e):
  A=c.get('attacks')or[];return e and str(c.get('hp')or'')==e[6] and len(A)==len(e[9]) and all(dmg(x.get('damage'))==dmg(y[1]) for x,y in zip(A,e[9]))
for c in C:
  e=twin(c)
  if not e:continue
  if c['category']!='Pokemon' and e[3]==c['category'][0]:votes[c['name']][e[2]]+=1
  if c['category']=='Pokemon' and same(c,e):
    for x,y in zip(c.get('attacks')or[],e[9]):
      if x.get('name'):moves[x['name']][y[0]]+=1
def name(c):
  n=c['name'];e=twin(c)
  if n in HAND:return HAND[n]
  if c['category']!='Pokemon':return votes[n].most_common(1)[0][0]
  s=split(n)
  if e and c['set']['id']=='M6a' and c['localId'].isdigit() and int(c['localId'])>140 and e[2]!=s and s.split(' ')[-1].split('-')[0] in e[2]:return e[2]   # LV.X and M Gardevoir-EX
  return s.replace('’',"'").replace('♀',' ♀').replace('♂',' ♂')
D.sort(key=lambda d:(d['releaseDate'],d['id']),reverse=True);rows=[];sets=[];src=dict(json.load(open('/tmp/ja/have.json')));kept=jap=0
by=collections.defaultdict(list)
for c in C:by[c['set']['id']].append(c)
for i,d in enumerate(D):
  l=by[d['id']];l.sort(key=lambda c:cards.order(cards.number(c['localId'])))
  assert len({c['localId'] for c in l})==len(l),d['id']
  code=d['id'];sets.append(['ja'+code.lower().replace('-',''),SETS[code]+' (Japanese)',{'SV':'Scarlet & Violet','M':'Mega Evolution'}[d['serie']['id']],0 if code.endswith('-P') else d['cardCount'].get('official')or 0,d['releaseDate'].replace('-','/'),code,len(l),code.lower().replace('-','')+'_ja'])
  for c in l:
    x=dict(c);x['name']=name(c);x['image']=None;x['pricing']=None;r=cards.row(x);r[0]=i
    r[7]=r[7].replace(' rare',' Rare')
    if src.get(c['id'])=='t':r[10]=c['image'].split('tcgdex.net/',1)[1]
    for a in r[9]:
      if a[0] in moves:a[0]=moves[a[0]].most_common(1)[0][0];kept+=1
      elif a[0]:jap+=1
    r.append(c['name']);rows.append((r,c['id']))
def save(p,a):open(R+p,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in a)+'\n]\n')
save('sets-ja.json',sets);save('cards-ja.json',[r for r,_ in rows])
at={x[0]:i for i,x in enumerate(json.load(open('/tmp/ja/have.json')))};F=[b''.join(open(f'/tmp/ja/{k}{p}','rb').read() for p in '01') for k in('full','art')];z=[len(f)//len(at) for f in F];print('sizes',z,[len(f)%len(at) for f in F])
idx=[];o=[[],[]];n=0
for i,s in enumerate(sets):
  g=[(r,k) for r,k in rows if r[0]==i and k in at];idx.append([s[0],n,[r[1] for r,_ in g]]);n+=len(g)
  for _,k in g:
    for j in(0,1):o[j].append(F[j][at[k]*z[j]:(at[k]+1)*z[j]])
json.dump(idx,open(R+'scan-cards-ja.json','w'),separators=(',',':'))
for j,f in enumerate(('scan-cards-ja.bin','scan-art-ja.bin')):open(R+f,'wb').write(b''.join(o[j]))
print(len(rows),n,'attacks en/ja',kept,jap);print(collections.Counter(r[7] for r,_ in rows));print(collections.Counter(r[11] for r,_ in rows).most_common(25))
