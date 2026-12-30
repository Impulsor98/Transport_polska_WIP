from wsp import *
from multiprocessing import Pool
from shapely.ops import polylabel
from shapely.geometry.polygon import orient
import glob
O='/home/user/mapa-kolejowa/las/';J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
def enc(c,q):
    o=[];a=b=0;l=None
    for x,y in c:
        x,y=round(x*q),round(y*q)
        if (x,y)!=l: o+=[x-a,y-b];a,b=x,y;l=(x,y)
    if len(o)>4 and sum(o[0::2])==o[0] and sum(o[1::2])==o[1]: o=o[:-2]
    return o
def rings(p,q,mn):
    p=orient(p);r=[enc(p.exterior.coords,q)]+[enc(i.coords,q) for i in p.interiors if Polygon(i).area>mn];return [t for t in r if len(t)>=6]
def chudsze(a):
    k,d=a;o=[]
    for p in d:
        if p.area<.045: continue
        p=Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>.05]).simplify(.034)
        o+=[q for q in polys(make_valid(p)) if q.area>.04]
    return k,o
def coarse(a):
    k,d=a;C_=2*Q;b=box(k[0]*C_-.1,k[1]*C_-.1,(k[0]+1)*C_+.1,(k[1]+1)*C_+.1)
    u=shapely.union_all(shapely.simplify(shapely.buffer(np.array(d,object),.1,quad_segs=1),.03)).buffer(-.18,quad_segs=1).buffer(.08,quad_segs=1).intersection(b);o=[]
    for p in polys(u):
        if p.area<1.3: continue
        p=Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>1.2]).simplify(.2)
        for g in polys(make_valid(p)):
            if g.area>1.1: o+=rings(g,20,1)
    return k,o
if __name__=='__main__':
    t0=time.time();F,_=pickle.load(open('mid.pkl','rb'));pk,nar,las=pickle.load(open('parki.pkl','rb'));os.makedirs(O,exist_ok=True)
    for f in glob.glob(O+'*.js'): os.remove(f)
    B=C.defaultdict(list)
    for k,d in F.items(): B[k[0]//2,k[1]//2]+=d
    with Pool(4) as p: K=p.map(coarse,list(B.items()),chunksize=1);F=dict(p.map(chudsze,list(F.items()),chunksize=1))
    big=[p.simplify(.05) for _,p in pk if p.area>1]
    np_=[r for g in nar.values() for p in polys(g.simplify(.04)) if p.area>.5 for r in rings(p,20,.5)]
    s='onLas(-1,'+J([20,[[k[0]*2*Q,k[1]*2*Q,o] for k,o in sorted(K) if o],[r for p in big for r in rings(p,20,.3)],np_])+');\n';open(O+'kraj.js','w').write(s);print('kraj',len(s)//1024,'kB pierścienie',sum(len(o) for _,o in K),'park nar',len(np_),round(time.time()-t0))
    pp=[p for _,p in pk];tr=STRtree(pp);tl=[];tot=[]
    for k in sorted(F):
        b=box(k[0]*Q-.03,k[1]*Q-.03,(k[0]+1)*Q+.03,(k[1]+1)*Q+.03);A=[r for p in F[k] for r in rings(p,100,.02)]
        Pk=[r for i in tr.query(b,predicate='intersects') for g in polys(pp[i].intersection(b)) for r in rings(g.simplify(.006),200,.004)]
        s=f'onLas({len(tl)},'+J([100,A,Pk])+');\n';open(O+f'{len(tl)}.js','w').write(s);tl.append([k[0]*Q,k[1]*Q]);tot.append(len(s))
    print('kwadraty',len(tl),sum(tot)//1024,'kB najw',max(tot)//1024)
    # nazwy: [nazwa,x,y,od k,do k,rodzaj 0 las 1 park 2 park narodowy]
    N=[]
    def lab(n,a,g,c,z):
        q=max(polys(g),key=lambda p:p.area);s=q.simplify(max(.005,math.sqrt(q.area)*.03));p=polylabel(s,max(.01,math.sqrt(q.area)*.06));N.append([n,round(p.x,2),round(p.y,2),round(z,1),0,c])
    for n,g in nar.items(): lab(n,g.area,g,2,max(3.2,42/math.sqrt(g.area)))
    for n,a,g in las:
        if a>.4 and not re.search('[а-яА-Я]|Forst|Wald|^Żarno$',n) and not any(g.representative_point().within(h) and h.area<a*1.5 for h in nar.values()): lab(n,a,g,0,max(4.5,46/math.sqrt(a)))
    seen=C.defaultdict(list)
    for n,p in sorted(pk,key=lambda t:-t[1].area):
        if not n or re.search('[а-яА-Я]|^park$',n,re.I) or p.area<.012: continue
        c=(p.centroid.x,p.centroid.y)
        if any(math.dist(c,v)<2 for v in seen[n]): continue
        seen[n].append(c);lab(n,p.area,p,1,max(16,34/math.sqrt(p.area)))
    N.sort(key=lambda t:(-t[5]//2,t[3]));s='onNazwyLas('+J(N)+');\n';open(O+'nazwy.js','w').write(s);print('nazwy',len(N),len(s)//1024,'kB',round(time.time()-t0));open('tl.json','w').write(J(tl))
