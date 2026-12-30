import zipfile,csv,io,math,pickle,collections as C,time,sys
t0=time.time();KX=111.32*math.cos(math.radians(52))
z=zipfile.ZipFile('z/warsaw.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'))
bus={r['route_id'] for r in rd('routes.txt') if r['route_type']=='3'};want={t['shape_id'] for t in rd('trips.txt') if t['route_id'] in bus}
S=C.defaultdict(list)
for r in csv.reader(io.TextIOWrapper(z.open('shapes.txt'),'utf-8-sig')):
    if S or r[0]!='shape_id' : 
        pass
    if r[0]=='shape_id': H=r;ii=[H.index(k) for k in('shape_id','shape_pt_sequence','shape_pt_lon','shape_pt_lat')];continue
    if r[ii[0]] in want:S[r[ii[0]]].append((int(r[ii[1]]),(float(r[ii[2]])-19.3)*KX,-(float(r[ii[3]])-52)*111.32))
R=C.Counter()
for v in S.values():
    v.sort();p=[(round(a,3),round(b,3)) for _,a,b in v]
    for a,b in zip(p,p[1:]):
        if a!=b:R[a,b]+=1
print(len(S),'kształty',len(R),'odcinki',round(time.time()-t0));pickle.dump(dict(R),open('raw.pkl','wb'))
g=C.defaultdict(list);CZ=.05
for a,b in R:
    n=max(1,int(math.dist(a,b)/CZ*2));cs={(int((a[0]+(b[0]-a[0])*i/n)//CZ),int((a[1]+(b[1]-a[1])*i/n)//CZ)) for i in range(n+1)}
    for c in cs:g[c].append((a,b))
def sd(q,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/l));return math.hypot(q[0]-a[0]-dx*t,q[1]-a[1]-dy*t)
def off(q):
    x,y=int(q[0]//CZ),int(q[1]//CZ);return min((sd(q,*s) for i in(-1,0,1) for j in(-1,0,1) for s in g.get((x+i,y+j),())),default=.05)
d=pickle.load(open('out/bus.pkl','rb'));bad=[]
for k,L in d['E'].items():
    for e,(p,q) in((0,(L[0],L[1])),(1,(L[-1],L[-2]))):
        n=max(1,int(math.dist(p,q)/.01));m=max(off((p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n)) for i in range(n+1))
        if m>.018:bad.append((round(m,3),d['G'][k[e]][0],d['G'][k[1-e]][0],round(math.dist(p,q),3)))
print('odcinki',len(d['E']),'zmyślone końcówki',len(bad),sorted(bad)[::-1][:25],round(time.time()-t0))
print(sum(1 for b in bad if b[0]>.03))
