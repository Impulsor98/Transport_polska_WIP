import json,sys,subprocess,math,re,unicodedata
src=open('geo.py').read();exec(src[:src.index("t0=time.time()")])
import pickle
pickle.dump((V,adj,G),open('../nie/gr.pkl','wb'))
s=subprocess.run(['node','-e',"const s=require('fs').readFileSync('/home/user/mapa-kolejowa/data.js','utf8');const D=new Function(s+';return DATA')();console.log(JSON.stringify(D))"],capture_output=True,text=True).stdout
D=json.loads(s);json.dump(D,open('../nie/D.json','w'),ensure_ascii=False)
ST=D['stations'];P=lambda i:(ST[i][1],-ST[i][2])
K=[json.loads(l) for l in open('../nie/nodes.jsonl')]
fo=lambda x:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',x.lower().replace('ł','l')).encode('ascii','ignore').decode())
R=[];
for x,y,t in K:
    p=xy((x,y));rw=any('railway' in k and v in('station','halt','stop','yes','site','abandoned','razed','service_station','junction','disused') for k,v in t.items());R.append((fo(t['name']),p,'st' if rw else 'wieś' if 'place' in t else '?',t))
print('skala',P(0),xy((19.947,50.067)))
nb={}
for l,st,n,ids in D['segs']:
    q=[v if v>=0 else -v-1 for v in ids]
    for a,b in zip(q,q[1:]): nb.setdefault(a,set()).add(b);nb.setdefault(b,set()).add(a)
for i,s in enumerate(ST):
    if not s[3]&4: continue
    f=fo(s[0]);c=[]
    for n,p,k,t in R:
        if k=='?': continue
        d=dist(p,P(i))
        if n==f and d<15: c.append((0 if k=='st' else 1,round(d,2),k))
        elif d<8 and len(n)>4 and (f.startswith(n) or n.startswith(f)): c.append((2,round(d,2),k+':'+t['name']))
    c.sort();td=T.query(P(i))[0];print(i,s[0],s[3],'tor',round(td,2),c[:3],end='\n')
