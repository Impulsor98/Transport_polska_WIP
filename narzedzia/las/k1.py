from wsp import *
i=sys.argv[1];t0=time.time();D=C.defaultdict(list);NM=[]
L=pickle.load(open(f'las{i}.pkl','rb'));G=shapely.from_wkb([x[3] for x in L]);names=[x[2] for x in L];del L
G=transform(G,lambda a:np.column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32]));ok=shapely.intersects(KL,G);G=G[ok];names=[n for n,o in zip(names,ok) if o]
A=shapely.area(G);NM=[(n,g) for n,g,a in zip(names,G,A) if n and a>.15 and KL.contains(g.representative_point())]
G=shapely.simplify(G[A>.0015],.006);bad=~shapely.is_valid(G);G[bad]=shapely.make_valid(G[bad]);B=shapely.bounds(G)
for g,b in zip(G,B):
    for x in range(int(b[0]//Q),int(b[2]//Q)+1):
        for y in range(int(b[1]//Q),int(b[3]//Q)+1): D[x,y].append(g)
pickle.dump((dict(D),NM),open(f'k{i}.pkl','wb'));print(i,len(G),len(D),len(NM),round(time.time()-t0))
