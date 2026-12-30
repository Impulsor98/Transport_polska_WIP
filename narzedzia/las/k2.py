from wsp import *
from multiprocessing import Pool
D=C.defaultdict(list)
for i in range(4):
    for k,v in pickle.load(open(f'k{i}.pkl','rb'))[0].items(): D[k]+=v
def f(k):
    x,y=k;b=box(x*Q-.05,y*Q-.05,(x+1)*Q+.05,(y+1)*Q+.05);c=b.intersection(KL)
    if c.is_empty: return k,[],[]
    G=np.array(D[k],object);G=G[shapely.intersects(G,b)]
    if not len(G): return k,[],[]
    # luki po drogach i liniach oddziałowych do 30 m znikają, drobne kępy też
    U=[];t=STRtree(G)
    for a in range(6):
        for e in range(6):
            z=box(x*Q-.05+a*10.02,y*Q-.05+e*10.02,x*Q-.05+(a+1)*10.02,y*Q-.05+(e+1)*10.02);l=G[t.query(z.buffer(.05),predicate='intersects')]
            if len(l): l=shapely.intersection(l,z.buffer(.05));U.append(shapely.union_all(shapely.buffer(l,.015,quad_segs=1)).buffer(-.015,quad_segs=1).intersection(z))
    u=shapely.union_all(np.array(U,object),grid_size=.0005).intersection(c) if U else box(0,0,0,0)
    d=[]
    for p in polys(u):
        if p.area<.02: continue
        p=Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>.02]).simplify(.018);d+=[q for q in polys(make_valid(p)) if q.area>.015]
    # zgrubnie na cały kraj
    w=shapely.union_all(shapely.buffer(np.array(d,object),.13,quad_segs=1)).buffer(-.26,quad_segs=1).buffer(.13,quad_segs=1).intersection(box(x*Q,y*Q,(x+1)*Q,(y+1)*Q)) if d else None
    return k,d,polys(w) if w is not None else []
def g_(k):
    t=time.time();r=f(k);print(k,len(D[k]),len(r[1]),round(time.time()-t,1),flush=True);return r
if __name__=='__main__':
    t0=time.time()
    with Pool(4) as p: R=list(p.imap_unordered(g_,sorted(D,key=lambda k:-len(D[k])),chunksize=1))
    W=unary_union([g.buffer(.01,join_style='mitre') for _,_,w in R for g in w]);W=[Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>1.2]).simplify(.22) for p in polys(W) if p.area>1.2];W=[q for p in W for q in polys(make_valid(p)) if q.area>.8]
    pickle.dump(({k:d for k,d,_ in R if d},W),open('mid.pkl','wb'));print('kwadraty',sum(bool(d) for _,d,_ in R),'wielokąty',sum(len(d) for _,d,_ in R),'pkt',sum(len(p.exterior.coords)+sum(len(h.coords) for h in p.interiors) for _,d,_ in R for p in d),'pow',round(sum(p.area for _,d,_ in R for p in d)),'zgrubnie',len(W),sum(len(p.exterior.coords)+sum(len(h.coords) for h in p.interiors) for p in W),round(sum(p.area for p in W)),round(time.time()-t0))
