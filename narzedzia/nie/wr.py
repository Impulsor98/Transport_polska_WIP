import json,re,pickle,math
from scipy.spatial import cKDTree
D=json.load(open('D2.json'));old=open('data_przed.js').read();j=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
def rep(s,k):
    i=s.index('"'+k+'":')+len(k)+3;d=json.JSONDecoder();_,e=d.raw_decode(s[i:]);v=D[k]
    return s[:i]+(j(v) if k!='tracks' else '{\n'+',\n'.join(f'"{a}":{j(b)}' for a,b in v.items())+'\n}')+s[i+e:]
s=old
for k in('stations','segs','tracks'):s=rep(s,k)
open('/home/user/mapa-kolejowa/data.js','w').write(s);print(len(old),len(s))
V,adj,G=pickle.load(open('gr.pkl','rb'));T=cKDTree(V);S=D['stations'];seen=set()
for l,st,n,ids in D['segs']:
    if len(D['lines'][l][0])==0:continue
    q=[v if v>=0 else -v-1 for v in ids]
    for a,b in zip(q,q[1:]):
        a,b=min(a,b),max(a,b)
        if (a,b) in seen:continue
        seen.add((a,b));p=[(S[a][1]*1000,S[a][2]*1000)];t=D['tracks'].get(f'{a},{b}',[])
        for x,y in zip(t[::2],t[1::2]):p.append((p[-1][0]+x,p[-1][1]+y))
        p.append((S[b][1]*1000,S[b][2]*1000));w=0
        for u,v in zip(p,p[1:]):
            m=max(1,int(math.hypot(u[0]-v[0],u[1]-v[1])/250))
            for i in range(m+1):w=max(w,T.query(((u[0]+(v[0]-u[0])*i/m)/1000,-(u[1]+(v[1]-u[1])*i/m)/1000))[0])
        if w>.5:print(D['lines'][l][0],st,S[a][0],'–',S[b][0],round(w,2))
