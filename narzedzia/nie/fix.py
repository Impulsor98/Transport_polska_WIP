import pickle,json,math,heapq,re
from scipy.spatial import cKDTree
KX=111.32*math.cos(math.radians(52));xy=lambda p:((p[0]-19.3)*KX,(p[1]-52)*111.32);dist=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
V,adj,G=pickle.load(open('/sciezka/robocza/nie/gr.pkl','rb'));T=cKDTree(V)
src=open('/sciezka/robocza/work/geo.py').read()
exec(src[src.index("MUL={"):src.index("def proj")])
D=json.load(open('/sciezka/robocza/nie/D.json'));S=D['stations'];P=lambda i:(S[i][1],-S[i][2])
def along(A,B,mid,name):
    a=A if isinstance(A,tuple) else P(A);b=B if isinstance(B,tuple) else P(B)
    p=route_(a,b,'u',0) or route_(a,b,'u',0,1.6);assert p,name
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
