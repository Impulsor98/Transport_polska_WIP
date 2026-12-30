# Grudziądz: PDF-y rozkładów → trasy i odjazdy (rozklad.json)
import sys,re,glob,json,os
sys.path.insert(0,'/sciezka/robocza/gru')
from pdf import words,rows
Q='/sciezka/robocza/gru/';my=lambda w:(w[1]+w[3])/2;mx=lambda w:(w[0]+w[2])/2
def czesc(W,nm):
    H=[(y,r) for y,r in rows(W) if sum(bool(re.fullmatch(r'[012]\d',w[4])) and w[0]>225 for w in r)>=6]
    H=[(y,[w for w in r if re.fullmatch(r'[012]\d',w[4]) and w[0]>225]) for y,r in H]
    H=[(y,r) for y,r in H if all(w[4].isdigit() for w in r) and (lambda v:v==sorted(v) and len(set(v))==len(v) or set(v)<={'22','23','00','02','03','04'})([w[4] for w in r]) and r[0][4] in('04','05','22')]
    x0=H[0][1][0][0]-6;ozn=min((my(w) for w in W if w[4].startswith('OZNACZ')),default=1e9)
    t=next(w for w in W if w[4].lower()=='trasa' and w[0]<100);lit=[w for w in W if abs(my(w)-my(t))<9 and re.fullmatch('[A-FXY]',w[4]) and 120<w[0]<x0];lit.sort()
    st=min((my(w) for w in W if w[0]<x0-60 and re.match(r'Organizator|Operator',w[4])),default=1e9)
    def trasa(L,xv):
        if nm=='08': # w pliku siedzi niewidoczny drugi napis „Miłoleśna / Południowa”
            for y,q in rows(L,4):
                if sum(abs(w[0]-53)<.8 for w in q)>1:
                    for w in q:
                        if w[4]=='Miłoleśna' or w[4]=='b' or w[4]=='Południowa' or w[4]=='/' and abs(w[0]-86)<.7 and any(x[4]=='/' and x is not w for x in q):L.remove(w)
        V=[w for w in L if mx(w)>=xv and re.fullmatch(r'\d+|-|–',w[4])];N=[w for w in L if w[2]<xv+3 and w not in V]
        N=[w for w in N if not re.match(r'\(nż',w[4])];R=rows(V,3);S=[x for x in rows(N,3) if not re.match(r'- przyst|OZNACZ|Trasa|TRASA',' '.join(w[4] for w in x[1]))];o=[]
        if len(R)==len(S):return [(b[0],' '.join(w[4] for w in b[1]),[None if w[4] in '-–' else int(w[4]) for w in a[1]]) for a,b in zip(R,S)],[]
        for y,r in R:
            s=min(S,key=lambda s:abs(s[0]-y));assert abs(s[0]-y)<6,(nm,y,r,s);o.append((s[0],' '.join(w[4] for w in s[1]),[None if w[4] in '-–' else int(w[4]) for w in r]))
        naz=[s for s in S if s[0] not in {a[0] for a in o}];assert len({a[0] for a in o})==len(o),(nm,'podwójne',[a for a in o])
        return o,naz
    n=len(lit)+1
    if 'N' in nm:x0r=x0;x0=240
    L=[w for w in W if w[2]<x0+4 and my(t)+4<my(w)<st-4 and w[4]!='(nż.)' and not(w[4]=='(nż)')]
    nums=sorted(mx(w) for w in L if re.fullmatch(r'\d+|-',w[4]) and w[0]>140);xv=(lit[0][0] if lit else 1e9);xv=min(nums[len(nums)//20],xv)-7
    tr,naz=trasa(L,xv)
    if 'N' in nm:x0=x0r
    if 'N' in nm:
        P=[w for w in W if 255<w[0]<435 and w[4] not in('(nż.)','(nż)') and my(w)>ozn+4]
        k=[w for w in P if 395<w[0] and w[4].isdigit()];y0=min(map(my,k))-7;y1=max(map(my,k))+7;P=[w for w in P if y0<my(w)<y1];p2,nz=trasa(P,396);tr+=p2;naz+=nz
    for j in range(len(tr)): # zbłąkane i sklejone liczby
        c=tr[j][2]
        if len(c)>n:
            if nm=='T2':c[2:]=[int(''.join(map(str,sorted(c[2:]))[-1]) if 0 else 2)]
            else:
                p=next((tr[i][2][0] for i in range(j-1,-1,-1) if tr[i][2][0] is not None),-1);c[:]=[min((v for v in c if v is not None and v>p),default=None)]+c[len(c)-n+1:][:n-1] if n>1 else [min(v for v in c if v is not None and v>p)]
    for k in range(n): # literówki w czasach: wartość, która psuje kolejność, zastępuje środek sąsiadów
        I=[x[2] for x in tr if len(x[2])==n and x[2][k] is not None]
        for i in range(1,len(I)-1):
            a,b,c=I[i-1][k],I[i][k],I[i+1][k]
            if a<=c and not a<=b<=c:print('  poprawka',nm,k,(a,b,c));I[i][k]=(a+c)//2
    zle=[x for x in tr if len(x[2])!=n]
    od=[];DN=[w for w in W if re.match('POWSZ|SOBOTA|NIEDZIELA',w[4]) and w[0]>225]
    for i,(y,r) in enumerate(H):
        g=[d[4] for d in DN if (H[i-1][0] if i else 0)<my(d)<y];dn=('' if g or i else 'W')+''.join(k for k,p in(('W','POWSZ'),('S','SOBOTA'),('N','NIEDZ')) if any(x.startswith(p) for x in g))
        y2=min([H[i+1][0]]+[my(d) for d in DN if my(d)>y] if i+1<len(H) else [ozn])-5;a,b=r[0][0]-5,r[-1][2]+12
        for w in W:
            if y+3<my(w)<y2 and a<w[0]<b and w[2]<b+4:
                mm=re.fullmatch(r'(\d\d[A-Z])(\d\d[A-Z])',w[4])
                if mm:
                    for t,x in((mm[1],w[0]),(mm[2],mx(w))):
                        h=min(r,key=lambda q:abs(q[0]-x));od.append([dn,int(h[4]),int(t[:2]),t[2]])
                    continue
                if not w[4][0].isdigit():continue
                m=re.fullmatch(r'(\d\d)([A-FXY]?)',w[4])
                if not m:print('  ?',nm,w[4],round(w[0]),round(w[1]));continue
                h=min(r,key=lambda q:abs(q[0]-w[0]));od.append([dn,int(h[4]),int(m[1]),m[2]])
    op=[' '.join(w[4] for w in r) for y,r in rows([w for w in W if my(w)>ozn+3 and w[0]>x0-6])]
    return dict(kol=['']+[w[4] for w in lit],trasa=[(b,c) for a,b,c in tr],odj=od,opis=[x for x in op if re.match('[A-FXY] *-',x)]),naz,zle
if __name__=='__main__':
    O={}
    for f in sorted(glob.glob(Q+'pdf/*.pdf')):
        nm=os.path.basename(f).split('-')[0]
        try:P=words(f)
        except Exception as e:print(f,e);continue
        if not P:print('pusty',f);continue
        for pi,W in enumerate(P):
            T=sorted(my(w) for w in W if w[4].lower()=='trasa' and w[0]<100)
            for i,y in enumerate(T):
                q=[w for w in W if y-12<my(w)<(T[i+1]-12 if i+1<len(T) else 1e9)]
                try:d,naz,zle=czesc(q,nm)
                except Exception as e:print('!!',nm,pi,i,type(e).__name__,str(e)[:300]);continue
                O.setdefault(nm,[]).append(d);bad=[]
                for j,k in enumerate(d['kol']):
                    v=[c[j] for _,c in d['trasa'] if len(c)>j and c[j] is not None]
                    if v!=sorted(v) or v[:1]!=[0]:bad.append((k,v))
                print(nm,i,d['trasa'][0][0],'→',d['trasa'][-1][0],d['kol'],len(d['trasa']),{x:sum(o[0]==x for o in d['odj']) for x in {o[0] for o in d['odj']}},'litery',sorted({o[3] for o in d['odj']}),'NIEROSNĄCE' if bad else '',bad,'bez czasu:' if naz else '',[n[0] and ' '.join(w[4] for w in n[1]) for n in naz],'zła liczba:' if zle else '',zle[:3])
    json.dump(O,open(Q+'rozklad.json','w'),ensure_ascii=False)
