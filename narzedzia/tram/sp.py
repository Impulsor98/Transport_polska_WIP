import pickle,math,sys
def sp(f):
    d=pickle.load(open(f,'rb'));o=[]
    for k,L in d['E'].items():
        for a,b,c in zip(L,L[1:],L[2:]):
            u=math.atan2(b[1]-a[1],b[0]-a[0]);v=math.atan2(c[1]-b[1],c[0]-b[0]);t=abs(math.remainder(v-u,2*math.pi))
            if t>2.1:o.append((round(math.degrees(t)),d['G'][k[0]][0],d['G'][k[1]][0],round(min(math.dist(a,b),math.dist(b,c)),3)))
    return o
for f in('old/bus.przed_ul.pkl','out/bus.pkl'):
    o=sp(f);print(f,len(o),sorted(o,key=lambda x:-x[3])[:14])
