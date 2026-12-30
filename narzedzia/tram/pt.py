import pickle,math,collections as C,zipfile,csv,io
d=pickle.load(open('old/bus.przed_ul.pkl','rb'));e=pickle.load(open('out/bus.pkl','rb'));G=d['G']
ce=[p for n,p in G if n=='Dw. Centralny (końcowy)'];print([(round(x,3),round(y,3)) for x,y in ce])
c=ce[0];box=lambda p:c[0]-.45<p[0]<c[0]+.05 and c[1]-.3<p[1]<c[1]+.3
use=C.defaultdict(C.Counter)
for (no,q,tm),r in d['runs'].items():
    for u,v in zip(q,q[1:]):use[min(u,v),max(u,v)][no]+=sum(bin(x).count('1') for x in r.values())
def turn(L):
    t=0
    for a,b,f in zip(L,L[1:],L[2:]):t+=math.remainder(math.atan2(f[1]-b[1],f[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi)
    return math.degrees(t)
for k,L in d['E'].items():
    if any('Centralny' in G[i][0] for i in k):
        M=e['E'][k];print(G[k[0]][0],k[0],'>',G[k[1]][0],k[1],'skręt surowy',round(turn(L)),'gotowy',round(turn(M)),'km',round(sum(math.dist(a,b) for a,b in zip(L,L[1:])),2),dict(use[k].most_common(4)))
