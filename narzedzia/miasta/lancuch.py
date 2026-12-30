# tablice przystankowe bez numerów kursów → kursy: dla jednej linii, kierunku i rodzaju dnia łączy kolejne odjazdy w łańcuchy
import csv,io,zipfile,statistics as st
def dopas(A,B,luz):
    """A: [(przewidywana min, litery, od ilu przystanków milczy)], B: [(min, litery)]; monotoniczne dopasowanie o najmniejszym koszcie"""
    n,m=len(A),len(B);inf=1e9;D=[[inf]*(m+1) for _ in range(n+1)];W=[[0]*(m+1) for _ in range(n+1)];D[0][0]=0
    for i in range(n+1):
        for j in range(m+1):
            d=D[i][j]
            if d>=inf:continue
            if i<n and d+6<D[i+1][j]:D[i+1][j]=d+6;W[i+1][j]=1
            if j<m and d+6<D[i][j+1]:D[i][j+1]=d+6;W[i][j+1]=2
            if i<n and j<m:
                p,l,g=A[i];t,q=B[j];x=abs(t-p)
                if x<=luz(g):
                    c=d+x+.8*(g-1)+(0 if set(l)==set(q) else 1 if set(l)&set(q) or not l or not q else 3)
                    if c<D[i+1][j+1]:D[i+1][j+1]=c;W[i+1][j+1]=3
    i,j=n,m;o=[]
    while i or j:
        w=W[i][j]
        if w==3:i-=1;j-=1;o.append((i,j))
        elif w==1:i-=1
        else:j-=1
    return o[::-1]
def lancuchy(O,E,okr=3):
    """O: [tablica przystanku: [(min, litery)]] w kolejności trasy, E: przewidywane minuty od początku → [[(nr przystanku, min)]]"""
    E=list(E)
    for _ in range(okr):
        K=[]
        for j,B in enumerate(O):
            B=sorted(B);ot=[k for k in K if k[-1][1]+E[j]-E[k[-1][0]]>=(B[0][0]-15 if B else 0)];ot.sort(key=lambda k:k[-1][1]+E[j]-E[k[-1][0]])
            z=dopas([(k[-1][1]+E[j]-E[k[-1][0]],k[-1][2],j-k[-1][0]) for k in ot],B,lambda g:2.5+min(g,6)*.7)
            z=[(a,b) for a,b in z if B[b][0]>=ot[a][-1][1]];w={b for _,b in z}
            for a,b in z:ot[a].append((j,*B[b]))
            K+=[[(j,*x)] for b,x in enumerate(B) if b not in w]
        F=[0]
        for j in range(1,len(O)):
            v=[b[1]-a[1] for k in K for a,b in zip(k,k[1:]) if a[0]==j-1 and b[0]==j];F.append(F[-1]+(st.mean(v) if len(v)>1 else E[j]-E[j-1]))
        E=F
    return K,E
T=lambda t:f'{int(t)//60:02}:{int(t)%60:02}:00'
def gtfs(plik,nazwa,url,R,ST,SV):
    """R: [(linia, sid, [(przystanek, min)])]; ST: {id:(nazwa,lat,lon)}; SV: {sid:[daty]}"""
    z=zipfile.ZipFile(plik,'w',zipfile.ZIP_DEFLATED)
    def zap(f,h,w):b=io.StringIO();c=csv.writer(b);c.writerow(h);c.writerows(w);z.writestr(f,b.getvalue())
    zap('agency.txt',['agency_id','agency_name','agency_url','agency_timezone'],[['1',nazwa,url,'Europe/Warsaw']])
    zap('routes.txt',['route_id','agency_id','route_short_name','route_long_name','route_type'],[[l,'1',l,'','3'] for l in sorted({r[0] for r in R})])
    zap('calendar_dates.txt',['service_id','date','exception_type'],[[s,f'{d:%Y%m%d}',1] for s,D in SV.items() for d in D])
    u={s for *_,q in R for s,_ in q};zap('stops.txt',['stop_id','stop_name','stop_lat','stop_lon'],[[i,*ST[i]] for i in ST if i in u])
    zap('trips.txt',['route_id','service_id','trip_id'],[[l,s,i] for i,(l,s,_) in enumerate(R)])
    zap('stop_times.txt',['trip_id','arrival_time','departure_time','stop_id','stop_sequence'],[[i,T(t),T(t),s,j] for i,(*_,q) in enumerate(R) for j,(s,t) in enumerate(q)]);z.close()
