src=open('najkr.py').read().split("# najkrótszy czas na odcinku")[0].replace("AE={(a,b) for a,b,s in act if s=='a'}","AE={(a,b) for a,b,s in act if s!='b'}")
exec(src)
import pickle
STAT={}
for a,b,s in act:STAT[a,b]='a' if s=='a' or STAT.get((a,b))=='a' else s
R=[]
for b in BAD:
    if b[0]<=0:continue
    h=J['hops'][b[1]];L=b[4]
    # tylko okolica zawrotki: od stacji przed nią do stacji za nią, reszta drogi zostaje
    PRE={};nodes=set(h)
    g=GEO
    def best2():
        hp=[(0,h[0],None)];S={}
        while hp:
            x,v,p=heapq.heappop(hp)
            if (v,p) in S:continue
            S[v,p]=x
            if v==h[-1]:return x,(v,p)
            for w in adjN[v]:
                if p is not None and (w==p or ang(GEO[v,w][1],GEO[v,p][1])<.6):continue
                on=any({v,w}=={q,r} for q,r in zip(h,h[1:]))
                y=x+GEO[v,w][0]*(1 if on else 1.6 if STAT[min(v,w),max(v,w)]=='a' else 2.2)
                if y<L*1.3+8 and PRE.get((w,v),(1e9,))[0]>y:PRE[w,v]=(y,v,p);heapq.heappush(hp,(y,w,v))
        return None,None
    x,k=best2()
    if x is None:print('BRAK',b[0],L,b[2][0],b[2][-1]);continue
    o=[h[-1]]
    while k and k[1] is not None:
        _,v,p=PRE[k];o.append(v);k=(v,p) if p is not None else None
    o=o[::-1];r=sum(GEO[a,c][0] for a,c in zip(o,o[1:]))
    print('JEST',b[0],L,'→',round(r,1),b[2][0],'–',b[2][-1],'| było:',[ST[v][0] for v in h if v not in o][:9],'jest:',[ST[v][0] for v in o if v not in h][:9]);R.append((b[1],o,L,r))
pickle.dump(R,open('bezz.pkl','wb'))
