import json,re,unicodedata,math,glob,sys,pickle
from rozklad import T
KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
fo=lambda x:re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFD',x.lower().replace('ł','l')).encode('ascii','ignore').decode()).strip()
A='/home/user/mapa-kolejowa/'
F=json.loads(re.search(r'self\.FLIX=(\{.*\})',open(A+'flix.js').read())[1])
packs=re.findall(r'"k":"([a-z0-9]+)"',open(A+'packs.js').read());B=[]
for i,k in enumerate(packs):
    try:s=open(A+f'bus/{k}.js').read()
    except FileNotFoundError:continue
    st,_=json.JSONDecoder().raw_decode(s[s.index('"st":')+5:])
    for n,q in enumerate(st):
        if len(q)<=4:B.append((fo(q[0]),q[1],q[2],'P',f'{i}:{n}',q[0]))
O=[];PL={}
for l in open('../bus.jsonl'):
    x,y,t=json.loads(l);p=xy(x,y)
    if 'place' in t:PL.setdefault(fo(t['name']),[]).append((p,t['place']))
    else:O.append((fo(t['name']),*p,'O',t.get('amenity') or '',t['name']+(' '+t['ref'] if t.get('ref') else '')))
FX=[(fo(s[0]),s[1],s[2],'F',str(i),s[0]) for i,s in enumerate(F['st']) if not s[3]&32]
print(len(B),len(O),len(FX))
town=lambda n:'Warszawa' if n.startswith('Warszawa') else n.split(',')[0]
W={'city':0,'town':0,'suburb':9,'village':3,'hamlet':6}
pos={}
for kod,k,d,l in T: # miejscowości: najkrótsza łamana po kandydatach
    q=[]
    for r in l:
        t=town(r[0])
        if not q or q[-1]!=t:q.append(t)
    best=None
    for t in q:
        c=PL.get(fo(t),[])
        if not c:print('BRAK miejscowości',t);continue
        if best is None:best=[(W[w],[(t,p)]) for p,w in c]
        else:best=[min(((b+math.dist(h[-1][1],p)+W[w],h+[(t,p)]) for b,h in best),key=lambda e:e[0]) for p,w in c]
    for t,p in min(best,key=lambda e:e[0])[1]:
        if t in pos and math.dist(pos[t],p)>1:print('ROZBIEŻNE',t,kod,k,round(math.dist(pos[t],p)))
        pos.setdefault(t,p)
al=FX+B+O;S=[]
for *_,l in T:
    for r in l:
        if r[0] not in S:S.append(r[0])
stop={'autobusowy','dworzec','ulica','plac'}
for n in S:
    t=town(n);p=pos[t];rest=fo(n[len(t):]);w=[x for x in rest.split() if len(x)>2];dw='dworzec' in w or 'wezel' in w;R=18 if t=='Warszawa' else 7;c=[]
    for f,x,y,src,i,nm in al:
        d=math.dist(p,(x,y))
        if d>R:continue
        g=f.split();s=sum(any(a[:5]==b[:5] for b in g) for a in w)/max(1,len(w))*10
        if dw and (i=='bus_station' or re.search(r'dworz|\bd a\b|\bdw\b|\bpks\b|\bmda\b|przesiad',f)):s=10
        if not w:s=6-d*2
        c.append((-(s+{'F':1.5,'P':.6,'O':0}[src]),round(d,1),src+i,nm,round(x,2),round(y,2)))
    c.sort();print(f'{n} [{p[0]:.1f},{p[1]:.1f}]:',' ; '.join(f'{-a:.1f} {s} „{m}” {x},{y}' for a,d,s,m,x,y in c[:4]))
pickle.dump((S,pos,al),open('kand.pkl','wb'))
