src=open('geo.py').read().split('t0=time.time()')[0].replace('TE.query_ball_point(V[v],2.5)','[]')
exec(src)
bn={}
for i,x in enumerate(nodes): bn.setdefault(x['n'],i)
for a,b in [('Mikołajki','Woźnice'),('Szklarska Poręba Dolna','Górzyniec'),('Kościerzyna','Skorzewo'),('Wyszków','Leszczydół'),('Besko','Zarszyn')]:
    for n in(a,b):
        p=nodes[bn[n]]['p'];d,j=T.query(p);print(n,[round(q,1) for q in p],'najbliższy tor',round(d,2),end=' | ')
    p,q=nodes[bn[a]]['p'],nodes[bn[b]]['p']
    # zasięg składowej
    A=T.query_ball_point(p,.45);seen=set(A);st=list(A)
    while st:
        v=st.pop()
        for o,*_ in adj[v]:
            if o not in seen and dist(V[o],p)<25: seen.add(o);st.append(o)
    m=min(seen,key=lambda v:dist(V[v],q)) if seen else None
    print('dociera na',m and round(dist(V[m],q),2),[round(c,1) for c in V[m]] if m else '', 'tory w środku',round(T.query(((p[0]+q[0])/2,(p[1]+q[1])/2))[0],2))
