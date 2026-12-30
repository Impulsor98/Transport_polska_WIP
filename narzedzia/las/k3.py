# parki miejskie, parki narodowe i nazwy
from wsp import *
P=pickle.load(open('park.pkl','rb'));pk=[];nar={}
for s,c,n,w,t in P:
    if c not in('park','national_park') and not(c=='garden' and n and re.search('ogród botaniczny|arboretum|łazienk',n,re.I)): continue
    g=T(w)
    if not KL.intersects(g): continue
    g=make_valid(g)
    if c=='national_park':
        if n and re.search(r'Park(u)? Narodow',n) and 'tulina' not in n.lower():
            n=re.sub('[„”"]','',n)
            if g.intersection(KL).area>.4*g.area and (n not in nar or g.area>nar[n].area*1.02): nar[n]=g
        continue
    for p in polys(g):
        if p.area>.008 and KL.contains(p.representative_point()): pk.append((n,p))
print(len(pk),round(sum(p.area for _,p in pk)),len(nar),{n:round(g.area) for n,g in nar.items()})
NM=C.defaultdict(list)
for i in range(4):
    for n,g in pickle.load(open(f'k{i}.pkl','rb'))[1]: NM[n].append(g)
las=[(n,sum(g.area for g in l),max(l,key=lambda g:g.area)) for n,l in NM.items()]
print(len(las),sorted([(round(a,1),n) for n,a,_ in las],key=lambda t:-t[0])[:40]);print(sorted(las,key=lambda t:-t[1])[300::40] and [(n,round(a,2)) for n,a,_ in sorted(las,key=lambda t:-t[1])[::45]])
pickle.dump((pk,nar,las),open('parki.pkl','wb'))
