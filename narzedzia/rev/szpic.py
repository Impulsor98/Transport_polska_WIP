# wycina ślepe odnogi: droga dojeżdża do punktu i wraca tą samą ulicą, a na jej końcu nie ma przystanku
import math
def _pt(P,cu,x):
    import bisect
    x=max(0,min(cu[-1],x));i=min(len(P)-2,max(0,bisect.bisect_right(cu,x)-1));L=cu[i+1]-cu[i];t=(x-cu[i])/L if L else 0
    return (P[i][0]+(P[i+1][0]-P[i][0])*t,P[i][1]+(P[i+1][1]-P[i][1])*t)
def _sd(q,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];n=dx*dx+dy*dy;t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/n)) if n else 0
    return math.hypot(a[0]+t*dx-q[0],a[1]+t*dy-q[1])
def bez(P,tol=.012,mn=.035,mx=3):
    P=[tuple(p) for p in P];ile=0
    for _ in range(12):
        if len(P)<3:break
        cu=[0]
        for a,b in zip(P,P[1:]):cu.append(cu[-1]+math.dist(a,b))
        hit=None
        for i in range(1,len(P)-1):
            a,b,c=P[i-1],P[i],P[i+1];p,q=math.dist(a,b),math.dist(b,c)
            if not p or not q or ((a[0]-b[0])*(c[0]-b[0])+(a[1]-b[1])*(c[1]-b[1]))/p/q<.9:continue
            x=0;s=.01
            while x+s<=min(cu[i],cu[-1]-cu[i],mx):
                if math.dist(_pt(P,cu,cu[i]-x-s),_pt(P,cu,cu[i]+x+s))>tol*(1 if x>.03 else 1.6):break
                x+=s
            if x>=mn and(not hit or x>hit[0]):hit=(x,i)
        if not hit:break
        x,i=hit;A=_pt(P,cu,cu[i]-x);B=_pt(P,cu,cu[i]+x)
        P=[p for p,c in zip(P,cu) if c<cu[i]-x-1e-9]+[A]+([B] if math.dist(A,B)>.004 else [])+[p for p,c in zip(P,cu) if c>cu[i]+x+1e-9];ile+=1
        if len(P)==1:P=[P[0],P[0]]
    return P,ile
if __name__=='__main__':
    print(bez([(0,0),(1,0),(1,.5),(1.005,0),(2,0)]),bez([(0,0),(1,0),(1,1)]))
