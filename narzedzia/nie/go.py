import pickle,json,math,heapq,re
from scipy.spatial import cKDTree
KX=111.32*math.cos(math.radians(52));xy=lambda p:((p[0]-19.3)*KX,(p[1]-52)*111.32);dist=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
V,adj,G=pickle.load(open('/sciezka/robocza/nie/gr.pkl','rb'));T=cKDTree(V)
src=open('/sciezka/robocza/work/geo.py').read()
exec(src[src.index("MUL={"):src.index("def proj")])
D=json.load(open('/sciezka/robocza/nie/D.json'));S=D['stations'];P=lambda i:(S[i][1],-S[i][2])
NOGI={'301'}
def along(A,B,mid,name):
    a=A if isinstance(A,tuple) else P(A);b=B if isinstance(B,tuple) else P(B)
    p=[]
    vs=[a]+([V[T.query(xy(g))[1]] for i,g in mid] if name in NOGI else [])+[b]
    for u,w in zip(vs,vs[1:]):
        r=route_(u,w,'u',0) or route_(u,w,'u',0,1.6);assert r,(name,u,w)
        L=sum(dist(x,y) for x,y in zip(r,r[1:]));print('   noga',round(dist(u,w),1),round(L,1)) if name in NOGI else 0
        p+=r
    q=[a]
    for u in p:
        if dist(u,q[-1])>1e-6:q.append(u)
    # gęsto
    d=[q[0]]
    for u,v in zip(q,q[1:]):
        n=max(1,int(dist(u,v)/.05));d+=[(u[0]+(v[0]-u[0])*t/n,u[1]+(v[1]-u[1])*t/n) for t in range(1,n+1)]
    d.append(b);t=cKDTree(d);cum=[0]
    for u,v in zip(d,d[1:]):cum.append(cum[-1]+dist(u,v))
    cut=[]
    for i,g in mid:
        w,j=t.query(xy(g));cut.append((j,i));print(name,S[i][0],'od miejscowości',round(w,2),'km; km linii',round(cum[j],1))
    assert cut==sorted(cut),cut
    pts=[(0,A)]+cut+[(len(d)-1,B)];print(name,'długość',round(cum[-1],1),'w linii prostej',round(dist(a,b),1))
    for (j0,i0),(j1,i1) in zip(pts,pts[1:]):
        put(i0,i1,d[j0:j1+1])
    for j,i in cut: S[i][1],S[i][2]=round(d[j][0],3),round(-d[j][1],3)
    return
def simp(p,e=.012):
    if len(p)<3:return p
    a,b=p[0],p[-1];L=dist(a,b);m,k=0,0
    for i in range(1,len(p)-1):
        q=p[i]
        if L<1e-9:h=dist(q,a)
        else:
            t=max(0,min(1,((q[0]-a[0])*(b[0]-a[0])+(q[1]-a[1])*(b[1]-a[1]))/L/L));h=dist(q,(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        if h>m:m,k=h,i
    return simp(p[:k+1])[:-1]+simp(p[k:]) if m>e else [a,b]
NEW={}
def put(a,b,p):NEW[(a,b)]=p
O=3644;S[O]=['Orzysz',0,0,0];o=xy((21.937613,53.8038125));o=tuple(V[T.query(o)[1]]);S[O][1],S[O][2]=round(o[0],3),round(-o[1],3)
along(3157,O,[(3643,(21.6328,53.8506)),(3439,(21.70,53.856)),(3484,(21.7781,53.8051)),(3645,(21.8618,53.8048))],'223a')if 0 else None
import collections
K=[json.loads(l) for l in open('nodes.jsonl')]
print('Olszewo',[(x,y,t.get('place')) for x,y,t in K if 'Olszewo' in t.get('name','') and 21.5<x<21.95 and 53.75<y<53.95],'Dąbrówka',[(x,y,t['name']) for x,y,t in K if t.get('name','').startswith('Dąbr') and 21.5<x<21.95 and 53.75<y<53.95])
print('301',[(x,y,t['name'],t.get('place')) for x,y,t in K if re.match('Dąbrowa|Pokój|Okoły|Biestrz|Jastrz',t.get('name','')) and 17.6<x<18.1 and 50.8<y<51.08])
ol=[(x,y) for x,y,t in K if t.get('name')=='Olszewo' and 21.5<x<21.95 and 53.75<y<53.95]
along(3157,O,[(3643,(21.6328,53.8506)),(3439,ol[0]),(3484,(21.7781,53.8051)),(3645,(21.8618,53.8048))],'223a')
along(O,3646,[],'223b')
da=[(x,y) for x,y,t in K if t.get('name','').startswith('Dąbrowa') and 17.75<x<17.9 and 50.9<y<51.0][0]
along(892,193,[(3544,(17.9925,50.8336)),(3512,(17.906,50.8668)),(3188,(17.8369,50.9018)),(3526,da),(3696,(17.7549,50.99)),(3697,(17.75314,51.0167405)),(3698,(17.7396,51.0437))],'301')
along(781,3464,[(3725,(17.52637,52.56057)),(3726,(17.47243,52.57841))],'377')
w=V[T.query(xy((23.6511505,53.1081538)))[1]];S[1771][1],S[1771][2]=round(w[0],3),round(-w[1],3);S[1771][3]=1
along(1771,2730,[],'37a');along(1771,3580,[],'37b')
for q in D['segs']:
    if O in q[3]: q[3].remove(O)
    if q[3][0]==3645 and 3646 in q[3]: q[3].insert(1,O)
for k in [k for k in D['tracks'] if O in map(int,k.split(','))]: print('kasuję',k);del D['tracks'][k]
for (a,b),p in NEW.items():
    if a>b:a,b,p=b,a,p[::-1]
    q=[P(a)]+simp(p)[1:-1]
    # ucięcie wierzchołków tuż przy kropkach
    while len(q)>1 and dist(q[1],P(a))<.03:q.pop(1)
    out=[];x0,y0=round(S[a][1]*1000),round(S[a][2]*1000)
    for x,y in q[1:]:
        X,Y=round(x*1000),round(-y*1000);out+=[X-x0,Y-y0];x0,y0=X,Y
    D['tracks'][f'{a},{b}']=out;print(S[a][0],S[b][0],len(out)//2)
    # wierzchołek->stacja: najdłuższy odcinek
json.dump(D,open('D2.json','w'),ensure_ascii=False,separators=(',',':'))
