import math,json,re,sys,collections as C
src=open('cmp.py').read().split("far=[]")[0];exec(src)
import numpy as np
H=math.hypot
def turn(a,b,c):
    u=(b[0]-a[0],b[1]-a[1]);v=(c[0]-b[0],c[1]-b[1]);return abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])))
def clean(p):
    q=[p[0]]
    for x in p[1:]:
        if math.dist(x,q[-1])>1e-6: q.append(x)
    p=q
    for _ in range(60):   # uskoki i zawrotki: usuń wierzchołek z otoczeniem ~70 m
        if len(p)<3: break
        w,i=max((turn(p[i-1],p[i],p[i+1]),i) for i in range(1,len(p)-1))
        if w<38: break
        c=p[i];n=[x for j,x in enumerate(p) if j in(0,len(p)-1) or j!=i and (abs(j-i)>12 or math.dist(x,c)>.07)]
        p=n
    return p
def resample(p,st):
    s=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(p,p[1:])])];n=max(2,int(math.ceil(s[-1]/st)));t=np.linspace(0,s[-1],n+1);a=np.array(p);return np.c_[np.interp(t,s,a[:,0]),np.interp(t,s,a[:,1])],s[-1]/n
def gauss(P,h,sg):
    n=len(P);r=int(3*sg/h);
    if r<1 or n<4: return P
    k=np.exp(-.5*(np.arange(-r,r+1)*h/sg)**2);k/=k.sum()
    # odbicie punktowe zachowuje końce i styczną
    i=np.arange(1,r+1);L=2*P[0]-P[np.minimum(i,n-1)][::-1];R=2*P[-1]-P[np.maximum(n-1-i,0)]
    Q=np.vstack([L,P,R]);return np.c_[np.convolve(Q[:,0],k,'valid'),np.convolve(Q[:,1],k,'valid')]
pos=lambda i:(S[i][1],-S[i][2])
ks={tuple(map(int,k.split(','))) for k in D['tracks']}
for q in D['segs']:
    p=[-v-1 if v<0 else v for v in q[3]]
    for a,b in zip(p,p[1:]): ks.add((min(a,b),max(a,b)))
CV={}
for k in sorted(ks):
    p=m.get(k) or (dec(k) if f'{k[0]},{k[1]}' in D['tracks'] else [pos(k[0]),pos(k[1])])
    p=clean([pos(k[0])]+list(map(tuple,p[1:-1]))+[pos(k[1])]);P,h=resample(p,.012);CV[k]=(gauss(P,h,.03),h)
def edge(u,v): # krzywa od u
    P,h=CV[(min(u,v),max(u,v))];return (P if u<v else P[::-1]),h
Lh=lambda P,h:min(.3,.35*h*(len(P)-1))
def out(u,v):
    P,h=edge(u,v);i=max(1,min(len(P)-1,round(Lh(P,h)/h)));d=P[i]-P[0];n=H(*d) or 1;return d/n
# styczna na stacji: wspólna dla pary odcinków, którymi linia przejeżdża na wprost
nbp=C.defaultdict(C.Counter)
for q in D['segs']:
    p=[-v-1 if v<0 else v for v in q[3]]
    for a,b,c in zip(p,p[1:],p[2:]):
        if a!=c: nbp[b][tuple(sorted((a,c)))]+=1
TG={}
for v,cc in nbp.items():
    pr=sorted((float(np.dot(out(v,a),out(v,c))),a,c) for a,c in cc)
    for dt,a,c in pr:
        if dt>-.35: continue
        oa,oc=out(v,a),out(v,c)
        if (v,a) in TG and (v,c) in TG: continue
        if (v,a) in TG: TG[v,c]=-TG[v,a] if np.dot(-TG[v,a],oc)>.6 else oc
        elif (v,c) in TG: TG[v,a]=-TG[v,c] if np.dot(-TG[v,c],oa)>.6 else oa
        else: t=oa-oc;t/=H(*t);TG[v,a]=t;TG[v,c]=-t
def ends(P,h,t):
    L=Lh(P,h);i=max(1,min(len(P)-2,round(L/h)))
    if len(P)<5: return P
    a,b=P[0],P[i];d=P[min(i+2,len(P)-1)]-P[max(i-2,0)];d=d/(H(*d) or 1);l=H(*(b-a))
    u=np.linspace(0,1,i+1)[:,None];A=(2*u**3-3*u**2+1)*a+(u**3-2*u**2+u)*t*l+(3*u**2-2*u**3)*b+(u**3-u**2)*d*l
    return np.vstack([A,P[i+1:]])
from shapely.geometry import LineString
TRK={};n=0;ln=[];mxt=[]
for k in sorted(CV):
    P,h=CV[k];a,b=k
    P=ends(P,h,TG.get((a,b),out(a,b)));P=ends(P[::-1],h,TG.get((b,a),out(b,a)))[::-1];P=gauss(P,h,.02)
    q=list(LineString(P).simplify(.0025).coords);f=[];x0,y0=round(S[a][1]*1000),round(S[a][2]*1000)
    for x,y in q[1:-1]: x,y=round(x*1000),round(-y*1000);f+=[x-x0,y-y0];x0,y0=x,y
    if f: TRK[f'{a},{b}']=f;n+=len(f)//2
    mxt.append((max([turn(*q[i:i+3]) for i in range(len(q)-2)] or [0]),S[a][0],S[b][0]))
print('punkty',n,'było',sum(len(f)//2 for f in D['tracks'].values()),'KB',len(json.dumps(TRK,separators=(',',':')))//1024)
mxt.sort();print('najostrzejsze',[(round(a),b,c) for a,b,c in mxt[-10:]],'mediana',mxt[len(mxt)//2][0])
json.dump(TRK,open('smooth.json','w'),separators=(',',':'))
