# pociąg przechodzi między liniami łącznicą: bez dojazdu do sąsiedniej stacji i z powrotem. Uruchamiać po zbudowaniu trains.js.
import sys;sys.path.insert(0,'.');exec(open('hopy.py').read().split("if __name__")[0])
import bisect
if 'skr' in J: sys.exit('już zrobione')
skr={};done=0
def cumu(P_):
    c=[0]
    for a,b in zip(P_,P_[1:]):c.append(c[-1]+d(a,b))
    return c
import pickle
for i_,o,L_,r_ in pickle.load(open('bezz.pkl','rb')): # Kraków – Częstochowa: przez Koniecpol, a nie przez Zawiercie z zawracaniem
    if {ST[o[0]][0],ST[o[-1]][0]}=={'Kraków Główny','Częstochowa'}:J['hops'][i_]=o;print('nowa droga',ST[o[0]][0],ST[o[-1]][0],round(L_),round(r_))
Z1=[1302,1746,208,73,2193,2685,483] # Ulrychów – Piastów: łukiem z Gołąbek, bez wjazdu do Włoch
nz=0
for i_,h in enumerate(J['hops']):
    for z,w in((Z1,[1302,1746,483]),(Z1[::-1],[483,1746,1302])):
        for q in range(len(h)-6):
            if h[q:q+7]==z:h=h[:q]+w+h[q+7:];J['hops'][i_]=h;nz+=1;break
print('Ulrychów',nz)
for e in pickle.load(open('najkr.pkl','rb')): # w ogóle zła droga: jest krótsza po czynnych torach i pasuje do czasu przejazdu
    if (e[5][0],e[5][-1]) in(('Słotwiny','Wykno'),('Zebrzydowice','Pruchna'),('Pabianice','Łódź Chojny')):
        o=e[7];h=J['hops'][e[1]];o=o if o[0]==h[0] else o[::-1];assert o[0]==h[0] and o[-1]==h[-1];print('nowa droga',e[5][0],e[5][-1],[ST[v][0] for v in o]);J['hops'][e[1]]=o
for i,h in enumerate(J['hops']):
    for _ in range(4):
        if len(h)<3:break
        P_=[ST[h[0]][1:3]];at=[0];
        for a,b in zip(h,h[1:]):P_=P_+eg(a,b)[1:];at.append(len(P_)-1)
        P_=[tuple(map(float,p)) for p in P_];cu=cumu(P_);hit=None
        import szpic
        for n in range(1,len(h)-1): # jak daleko przed i za stacją n droga biegnie po tym samym torze
            m=cu[at[n]];x=0;s=.02
            while x+s<=min(m,cu[-1]-m,30):
                q=szpic._pt(P_,cu,m+x+s);lo=szpic._pt(P_,cu,m-x-s)
                # tor równoległy może mieć trochę inną długość: szukamy najbliższego punktu w okolicy
                if d(q,lo)>.03 and min(d(q,szpic._pt(P_,cu,m-x-s+e)) for e in(-.06,-.04,-.02,.02,.04,.06) if 0<=m-x-s+e<=m)>.03:break
                x+=s
            if x>=.1 and(not hit or x>hit[0]):hit=(x,n,m)
        if not hit:break
        x,n,m=hit;lo_=max([cu[at[j]] for j in range(n) if cu[at[j]]<m-x-1e-6] or [0]);hi_=min([cu[at[j]] for j in range(n+1,len(h)) if cu[at[j]]>m+x+1e-6] or [cu[-1]])
        while x+.02<min(m-lo_,hi_-m)-.15 and d(szpic._pt(P_,cu,m+x+.02),szpic._pt(P_,cu,m-x-.02))<.12:x+=.02 # łuk łącznicy zamiast ostrego dzióbka
        a=max(j for j in range(n) if cu[at[j]]<m-x-1e-6) if any(cu[at[j]]<m-x-1e-6 for j in range(n)) else 0
        r=[j for j in range(n+1,len(h)) if cu[at[j]]>m+x+1e-6];b=r[0] if r else len(h)-1
        A_,B_=szpic._pt(P_,cu,m-x),szpic._pt(P_,cu,m+x)
        Z=[p for p,c in zip(P_,cu) if cu[at[a]]<=c<m-x]+[A_]+([B_] if d(A_,B_)>.004 else [])+[p for p,c in zip(P_,cu) if m+x<c<=cu[at[b]]]
        u,v=h[a],h[b];key=(min(u,v),max(u,v))
        if key in TR and key not in skr:
            g_=eg(u,v);L_=sum(map(d,g_,g_[1:]));N_=sum(map(d,Z,Z[1:]))
            if L_>N_*1.1+.2:print('KOLIZJA',ST[u][0],ST[v][0],round(L_,2),round(N_,2));break
            print('istniejąca łącznica',ST[u][0],ST[v][0]);h=h[:a+1]+h[b:];done+=1;continue
        full=h[a:b+1]
        # rozwinięcie wcześniejszych skrótów
        ex=[full[0]]
        for p,q in zip(full,full[1:]):
            k2=(min(p,q),max(p,q));ex+=(skr[k2][1] if p<q else skr[k2][1][::-1])[1:] if k2 in skr else [q]
        if u>v:Z=Z[::-1];ex=ex[::-1]
        px,py=round(ST[key[0]][1]*100),round(ST[key[0]][2]*100);o=[]
        num=lambda z:int(z) if z==int(z) else z
        for p in Z[1:-1]:dx,dy=round(p[0]*100-px,1),round(p[1]*100-py,1);px+=dx;py+=dy;o+=[num(dx),num(dy)]
        skr[key]=[o,ex];px,py=round(ST[key[0]][1]*1000),round(ST[key[0]][2]*1000);t2=[]
        for p in Z[1:-1]:dx,dy=round(p[0]*1000)-px,round(p[1]*1000)-py;px+=dx;py+=dy;t2+=[dx,dy]
        TR[key]=t2;print(round(2*x,2),ST[u][0],'→',ST[v][0],'pomija',[ST[q][0] for q in h[a+1:b]]);h=h[:a+1]+h[b:];done+=1
    J['hops'][i]=h
J['skr']={f'{a},{b}':v for (a,b),v in skr.items()}
print('skróty',done,'różnych',len(skr))
if len(sys.argv)>1:
    open(sys.argv[1],'w').write(t[:t.index('{')]+json.dumps(J,ensure_ascii=False,separators=(',',':'))+t[t.rindex('}')+1:])
