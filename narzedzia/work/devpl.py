import json,pickle,collections
from shapely.geometry import LineString
from shapely.strtree import STRtree
from dev import pts
d=json.load(open('dd.json'));S=d['st'];R=pickle.load(open('pl.pkl','rb'));print(collections.Counter(r[0] for r in R))
real=[r for r in R if r[0] not in('unknown','tram','subway','monorail','funicular') and len(r[2])>1];un=[r for r in R if r[0]=='unknown' and len(r[2])>1]
A=[LineString(r[2]) for r in real];B=[LineString(r[2]) for r in un];TA,TB=STRtree(A),STRtree(B)
out=[];N=0
for k,v in d['tr'].items():
    a,b=map(int,k.split(','))
    if a>=len(S) or b>=len(S) or S[a][3]&96 or S[b][3]&96:continue
    N+=1;a,b,p=pts(k,v);L=LineString(p);n=max(2,int(L.length/.04));q=[L.interpolate(i/n,normalized=True) for i in range(n+1)]
    da=[A[TA.nearest(t)].distance(t) for t in q];m=max(da);i=da.index(m);bad=sum(x>.04 for x in da)*.04
    if m>.045:out.append((round(bad,2),round(m*1000),round(B[TB.nearest(q[i])].distance(q[i])*1000),un[TB.nearest(q[i])][1],S[a][0],S[a][3],S[b][0],S[b][3],k,(round(q[i].x,2),round(q[i].y,2)),round(L.length,1)))
print(N,len(out));out.sort(reverse=True);json.dump(out,open('devpl.json','w'))
for o in out[:60]:print(*o)
