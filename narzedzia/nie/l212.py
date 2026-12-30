import json,re,math,heapq
exec(open('fix.py').read().split("V,adj,G=")[0]);src=open('fix.py').read();exec(src[src.index('def simp'):src.index('NEW={}')])
D=json.load(open('D2.json'));S=D['stations'];P=lambda i:(S[i][1],-S[i][2])
import os
W=[json.loads(l) for l in open('w212.part' if os.path.exists('w212.part') else 'w212.jsonl') if l.endswith('\n')]
A={};pt={}
for q in W:
    if q['tags'].get('railway') not in('rail','disused','construction','preserved') or q['tags'].get('ref')=='211' or not q['wkt'].startswith('LINESTRING'):continue
    g=[xy(tuple(map(float,z.split()))) for z in re.findall(r'-?[\d.]+ -?[\d.]+',q['wkt'])]
    if any(z[0]>1e9 for z in g):continue
    d=[g[0]]
    for u,v in zip(g,g[1:]):
        n=max(1,int(dist(u,v)/.1));d+=[(u[0]+(v[0]-u[0])*t/n,u[1]+(v[1]-u[1])*t/n) for t in range(1,n+1)]
    ks=[(round(a,3),round(b,3)) for a,b in d]
    for k in ks:pt[k]=k
    for a,b in zip(ks,ks[1:]):
        if a!=b:A.setdefault(a,[]).append((b,dist(a,b)));A.setdefault(b,[]).append((a,dist(a,b)))
K=list(A);T=cKDTree(K)
for k in K:
    if len(A[k])==1:
        for j in T.query_ball_point(k,.4):
            if K[j]!=k:A[k].append((K[j],dist(k,K[j])*3));A[K[j]].append((k,dist(k,K[j])*3))
def rt(a,b):
    s=K[T.query(a)[1]];e=K[T.query(b)[1]];H=[(0,s)];pr={s:None};D_={s:0}
    while H:
        d,v=heapq.heappop(H)
        if v==e:break
        if d>D_[v]:continue
        for o,w in A[v]:
            if d+w<D_.get(o,1e9):D_[o]=d+w;pr[o]=v;heapq.heappush(H,(d+w,o))
    else:return None
    p=[e]
    while pr[p[-1]]:p.append(pr[p[-1]])
    return p[::-1]
ids=next([v if v>=0 else -v-1 for v in q[3]] for q in D['segs'] if D['lines'][q[0]][0]=='212' and q[1]=='r')
print([(S[i][0],round(T.query(P(i))[0],2)) for i in ids])
p=rt(P(ids[0]),P(ids[-1]))
if not p:
    seen=set()
    for k in K:
        if k in seen:continue
        q=[k];seen.add(k);c=[k]
        while q:
            for o,_ in A[q.pop()]:
                if o not in seen:seen.add(o);q.append(o);c.append(o)
        if len(c)>5:print(len(c),min(c),max(c))
    for i in ids:print(S[i][0],P(i));raise SystemExit
L=sum(dist(a,b) for a,b in zip(p,p[1:]));print('długość',round(L,1));t=cKDTree(p);J=[0]+[int(t.query(P(i))[1]) for i in ids[1:-1]]+[len(p)-1];print(J);assert J==sorted(J)
for (j0,a),(j1,b) in zip(zip(J,ids),zip(J[1:],ids[1:])):
    for j,i in((j0,a),(j1,b)):
        if i not in(ids[0],ids[-1]) and dist(p[j],P(i))<1.5:S[i][1],S[i][2]=round(p[j][0],3),round(-p[j][1],3)
for (j0,a),(j1,b) in zip(zip(J,ids),zip(J[1:],ids[1:])):
    g=p[j0:j1+1]
    if a>b:a,b,g=b,a,g[::-1]
    g=[P(a)]+simp(g)[1:-1];out=[];x0,y0=round(S[a][1]*1000),round(S[a][2]*1000)
    for x,y in g[1:]:
        X,Y=round(x*1000),round(-y*1000);out+=[X-x0,Y-y0];x0,y0=X,Y
    D['tracks'][f'{a},{b}']=out;print(S[a][0],S[b][0],len(out)//2)
json.dump(D,open('D2.json','w'),ensure_ascii=False,separators=(',',':'))
