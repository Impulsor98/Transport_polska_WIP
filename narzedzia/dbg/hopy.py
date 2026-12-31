import sys,json,collections as C;sys.path.insert(0,'../rev');from szpic import bez
exec(open('geo.py').read().split('W=[]')[0])
t=open('trains_przed.js').read();J=json.loads(t[t.index('{'):t.rindex('}')+1]);TR={tuple(map(int,k.split(','))):v for k,v in D['tracks'].items()} if isinstance(D['tracks'],dict) else {tuple(q[:2]):q[2] for q in D['tracks']}
miss=C.Counter()
def eg(u,v):
    k=(min(u,v),max(u,v));q=TR.get(k)
    if q is None:miss[k]+=1;q=[]
    P_=geo('',ST[k[0]],ST[k[1]],q,1000);return P_ if u<v else P_[::-1]
use=C.Counter()
for p in J['poc']:
    for h in J['seq'][p[3]][0] if isinstance(J['seq'][p[3]][0],list) else J['seq'][p[3]]:use[h if h>=0 else -h-1]+=1
BAD=[]
for i,h in enumerate(J['hops']):
    P_=eg(h[0],h[1])
    for a,b in zip(h[1:],h[2:]):P_=P_+eg(a,b)[1:]
    L=sum(map(d,P_,P_[1:]));Z,n=bez(P_,.03,.05,30);L2=sum(map(d,Z,Z[1:]))
    s=d(P_[0],P_[-1])
    if n and len(h)>2 or L>2.2*s+1.5:BAD.append((round(L-L2,2),i,[ST[v][0] or '·' for v in h],round(s,1),round(L,1),use[i]))
if __name__=='__main__':
    print(len(J['hops']),len(BAD),'bez kształtu',len(miss));
    for b in sorted(BAD,reverse=True):print(*b)
