# python3 -I kursy.py : tablice → kursy → GTFS (../pks/z/sandomierz.zip)
import sys,os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('tabl.py').read())
import pickle,math,zipfile,io,csv
nr=lambda k:k.split('-')[0] if not k.startswith('0756') else k[:7]
nr_=lambda k:'7902' if k.startswith('7902') else nr(k)
B=C.defaultdict(lambda:C.defaultdict(dict)) # tablica → (dzień,linia,cel) → {minuta:znaki}
RECZNE={'029':'4.00 5.08 5.29 6.10 6.28 6.48m 7.08 7.28m 7.42s 7.48f 8.08 8.28sm 8.48 9.08s 9.28 9.48 10.08 10.28Ł 10.48 11.08 11.28 11.48 12.08 12.28m 12.48 13.08 13.28 13.48Ł 14.10 14.28m 14.48 15.08f 15.12s 15.28Ł 15.48 16.08m 16.38 17.08 17.38 18.20Ł 18.38 19.10 19.38 20.25 21.30 22.30'}
RECZNE['030']=' '.join((lambda t:f'{t//60}.{t%60:02}')(int(x.split('.')[0])*60+int(x.split('.')[1][:2])+2)+x.split('.')[1][2:] for x in RECZNE['029'].split())
RECZNE['031']=' '.join((lambda t:f'{t//60}.{t%60:02}')(int(x.split('.')[0])*60+int(x.split('.')[1][:2])+4)+x.split('.')[1][2:] for x in RECZNE['029'].split())
pr=lambda s:{int(h)*60+int(m):z for h,m,z in re.findall(r'(\d+)[.](\d\d)(\S*)',s)}
def poj(s): # „5.36?6.34” – znak zapytania zamiast przecinka
    return pr(re.sub(r'(\.\d\d)\?',r'\1 ',s).replace(',',' '))
for k,rows in T.items():
    n=nr_(k);d=[r[2] for r in rows if r[1]=='dni']
    for (D,l,c),v in R[k].items():
        if c=='ZAJ': continue
        if n in('029','030','031') and D=='S' and l=='6': D='W'
        if n=='018' and c is None: l,c='1','DWA'
        if n=='063': l,c=('1' if D=='W' else '5'),'DWA'
        if n=='048': l,c='4','CHW'
        if n=='075': l,c=('1','SZP') if D=='W' else ('5','MOK')
        if n in('061','062') and D!='W': l,c='5','MOK'
        if (l,c)==('2','DWA'): l='5'
        if l=='6':
            if n in('029','030','031') and c is None: continue
        B[n][D,l,c].update({t:z for t,z in v})
    if n in RECZNE:
        q=B[n]['S','2','SZP']; # wiersz dni roboczych wpadł do soboty
        for t in [t for t,z in q.items() if any(x in z for x in 'mŁf')]+[t for t in pr(RECZNE[n]) if n in RECZNE and t in q and 'k' not in q[t] and t%60 not in ()]:
            q.pop(t,None)
        B[n]['W','2','SZP']=pr(RECZNE[n])
for n in('029','030','031'): # sobota wprost z odczytu ostatniego wiersza „S”
    k=next(k for k in T if k.startswith(n));l=[];s=0;akt=None
    for r in T[k]:
        if r[1]=='dni': s+=1;akt=r[2]
        elif r[1]=='txt' and 'ZAJEZ' in r[2]: akt=None
        elif r[1]=='godz' and akt=='S' and s==4: l+=czas(r[2])
    B[n]['S','2','SZP']=dict(l)
def wiersz(n,key,s): B[n][key]=poj(s)
for k,rows in T.items():
    n=nr_(k)
    if n in('081','082','083','084','085','086','087','088','089','090','091','092'):
        for r in rows:
            if len(re.findall(r'\d[.,]\d\d',r[2]))>3: src=r[2] if n=='081' or r[1]=='godz' else r[2];key=next(x for x in list(B[n]) if x[1]=='6') if any(x[1]=='6' for x in B[n]) else ('W','6','PIA' if n<'087' else 'OST');B[n][key]={t:'' for t in pr(re.sub(r'[,，]',' ',src).replace(' ',' '))} or poj(src)
for x in ['101','103']: B.pop(x,None)
# styczeń: dni robocze = dni nauki szkolnej; kursy tylko w ferie (f), VII–IX (a), wakacyjne (w na 099), sezonowe (o na Działkowców)
for n in B:
    for (D,l,c),v in B[n].items():
        for t,z in list(v.items()):
            if D=='W' and ('f' in z and n!='099' or l=='4' and 'a' in z or n=='099' and 'w' in z or n in('100','102','104') and 'o' in z): del v[t]
q=B['051']['W','4','CHW'];B['051x']['W','4','BLO']={t:z for t,z in q.items() if 'u' in z};B['051p']['W','4','CHW']={t:z for t,z in q.items() if 'p' in z};B['051']['W','4','CHW']={t:z for t,z in q.items() if not set(z)&set('up')}
H=lambda a:int(a.split('.')[0])*60+int(a.split('.')[1])
q=B['004']['W','2','HSO'];[q.pop(t) for t in list(q) if t<200 or t>=H('16.00')];q.update({H(a):'' for a in '16.00 16.20 16.45 17.15 17.45 18.15 18.45 19.15 19.45 20.20 21.00 22.10'.split()}) # „19.1” w odczycie
B['002']['S','2','HSO'][H('19.22')]='';B['028']['N','2','HSO'][H('19.12')]='';B['035']['N','2','HSO'][H('9.58')]=''
B['099']['N','2','HSO'].pop(H('10.16'),None) # jest tylko na tej jednej tablicy
B['020']['W','2','SZP'].pop(H('19.25'),None);B['020']['W','2','SZP'][H('19.27')]='' # na tablicy wcześniej niż na poprzednim przystanku
B['099']['W','2','SZP'].pop(H('8.33'),None) # w dni nauki przez Flisaków
B['090']['W','6','OST']=pr('6.17 7.17 8.17 9.17 13.17 14.17 15.17 16.32')
OSOB=[] # wprost na Szpital: Przemysłowa – Żwirki i Wigury – Szpital
for D in 'WSN':
    for t in [t for t,z in B['034'][D,'2','SZP'].items() if 'd' in z]: B['034'][D,'2','SZP'].pop(t);B['051'][D,'2','SZP'].pop(t-2,None);OSOB.append([D,'2','SZP',[('051',t-2,'d'),('034',t,'d'),('001',t+3,'')]])
for t in (400,440): OSOB.append(['W','1','SZP',[('051',t,''),('034',t+2,''),('012',t+5,''),('013',t+6,''),('001',t+8,'')]])
TR={ # kolejność tablic; po „>” przystanek końcowy
 ('1','SZP'):'038 075 076 077 061 062 007 008 009 010 011 012 013 > 001',
 ('1','DWA'):'001 014 015 016 017 018 019 020 063 064 072 073 074 > 038',
 ('2','HSO'):'0756-02 0756-04 079 053 054 013 001 002 003 004 005 006 007 008 009 010 011 026 027 068 069 099 028 035 > 029',
 ('2','SZP'):'029 030 031 070 071 099 032 033 051 034 016 017 018 019 020 021 022 023 024 025 012 013 001 014 052 078 080 0756-03 0756-01 >',
 ('4','WIE'):'7902 041 042 004 005 006 007 008 038 009 010 011 026 051x 111 112 113 027 068 069 043 044 045 046 >',
 ('4','CHW'):'047 048 049 050 070 071 051p 105 106 107 108 109 066 100 104 102 051 034 016 017 018 038 019 020 021 022 023 >',
 ('5','DWA'):'0756-02 0756-04 079 053 054 013 001 015 016 017 018 019 020 063 064 072 073 074 > 038',
 ('5','MOK'):'038 075 076 077 061 062 007 008 009 010 011 051 034 012 001 014 052 078 080 0756-03 0756-01 >',
 ('6','PIA'):'081 082 083 068 069 028 035 029 084 085 086 > 087',
 ('6','OST'):'087 088 089 090 029 030 031 070 071 091 092 > 081'}
MAX={('029','084'):6,('090','029'):6,('034','012'):5,('023','7902'):5}
KURSY=[];LUZ=[]
for (l,c),s in TR.items():
    seq=s.split('>')[0].split()
    for D in 'WSN':
        cc={'2':{'SZP':('SZP','MOK')},'4':{'WIE':('WIE','BLO')}}.get(l,{}).get(c,(c,))
        ev=[]
        for i,n in enumerate(seq):
            u={}
            for x in cc: u.update(B[n].get((D,l,x),{}))
            ev.append(u)
        otw=[] # kursy w budowie: [[i,t,z],...]
        for i,u in enumerate(ev):
            wol=dict(u);par=[]
            for q in otw:
                j,t0,z0=q[-1]
                for t in wol:
                    g=t-t0;mx=MAX.get((seq[j],seq[i]),4)+(1 if i-j>2 else 0)+(6 if seq[j]=='038' or seq[i]=='038' or seq[j]=='008' else 0)
                    if 0<=g<=mx or c=='SZP' and l=='2' and seq[j]=='030' and False: par.append((g+.01*(i-j),id(q),t,q))
            uz=set()
            for g,_,t,q in sorted(par,key=lambda p:p[:3]):
                if t in wol and id(q) not in uz: uz.add(id(q));q.append([i,t,wol.pop(t)])
            for t,z in sorted(wol.items()): otw.append([[i,t,z]])
        for q in otw: KURSY.append([D,l,c,[(seq[i],t,z) for i,t,z in q]])
KON={'035':[('029',1)],'025':[('001',2)],'013':[('001',2)],'074':[('038',2)],'046':[('047k',1)],'023':[('7902',4)],'021':[('005',2)],'113':[('114',1),('105',2)],'052':[('053',2)],'0756-01':[('0756-02',1)],'086':[('087',1)],'092':[('081',1)],'068':[('069',1)]}
for q in KURSY:
    n,t,z=q[3][-1]
    for m,d in KON.get(n,[]): q[3].append((m,t+d,''))
KURSY+=OSOB
if __name__=='__main__' and 'druk' in sys.argv:
    for (l,c) in TR:
        for D in 'WSN':
            k=[q[3] for q in KURSY if q[:3]==[D,l,c]]
            w=C.Counter(' '.join(n for n,_,_ in q) for q in k);print('##',l,c,D,len(k))
            for p,n in w.most_common(): ex=next(q for q in k if ' '.join(a for a,_,_ in q)==p);print('  ',n,'x',p,'| od',f'{ex[0][1]//60}.{ex[0][1]%60:02}','do',f'{ex[-1][1]//60}.{ex[-1][1]%60:02}','znaki',''.join(sorted(set(''.join(z for _,_,z in ex)))))

NAZ={'001':'Dobkiewicza (Szpital)','002':'Kwiatkowskiego (Biedronka)','003':'Kwiatkowskiego (Kaufland)','004':'Ożarowska (wiatła)','005':'Mickiewicza (rondo)','006':'Armii Krajowej (Szkoła nr 4)','007':'Armii Krajowej (Przychodnia)','008':'Koseły (Stadion)','009':'Mickiewicza (Szkoła nr 2)','010':'Mickiewicza (Brama Opatowska)','011':'Zawichojska','012':'Lubelska (Cmentarz Kruków)','013':'Długa','014':'Długa','015':'Kwiatkowskiego (Cmentarz Kruków)','016':'Zawichojska','017':'Mickiewicza (Seminarium)','018':'Mickiewicza (Starostwo)','019':'Koseły (Stadion)','020':'Armii Krajowej (Przychodnia)','021':'Armii Krajowej (Szkoła nr 4)','022':'Ożarowska (Kościół)','023':'Ożarowska (wiatła)','024':'Kwiatkowskiego (Kaufland)','025':'Kwiatkowskiego (Bazarex)','026':'Żwirki i Wigury','027':'Lwowska (most)','028':'Portowa (wiatła)','029':'Huta Szkła (Kino Millenium)','030':'Portowa/Torowa','031':'Portowa (wiatła)','032':'Lwowska (Kościół)','033':'Lwowska (most)','034':'Żwirki i Wigury','035':'Portowa/Torowa','038':'Dworzec Autobusowy','041':'Ożarowska (Warzywna)','042':'Ożarowska (Sadownicza)','043':'Lwowska (Pomoc Drogowa)','044':'Lwowska (Dworzec PKP)','045':'Trześniowska','046':'Wielowiejska (most)','047':'Wielowiejska','047k':'Wielowiejska','048':'Wielowiejska (most)','049':'Trześniowska','050':'Lwowska (Dworzec PKP)','051':'Przemysłowa','051x':'Przemysłowa','051p':'Przemysłowa','052':'Lubelska (Szkoła)','053':'Mokoszyn Pętla','054':'Lubelska (Szkoła)','061':'Maciejowskiego (ZUS)','062':'Cieśli/Zielna','063':'Cieśli (Gimnazjum nr 1)','064':'Maciejowskiego (ZUS)','066':'Błonie','068':'Powiśle (Figurka)','069':'Flisaków (Szkoła nr 3)','070':'Flisaków (Szkoła nr 3)','071':'Powiśle (Figurka)','072':'Asnyka','073':'Kochanowskiego','074':'Grodzisko','075':'Grodzisko','076':'Kochanowskiego','077':'Asnyka','078':'Mściowska/Lubelska','079':'Mściowska','080':'Mściowska','7902':'Chwałki','081':'Powiśle/Ostrówek (pętla)','082':'Powiśle/Ostrówek','083':'Powiśle/Mokra','084':'Koćmierzów/Zarzekowice','085':'Koćmierzów/Strażacka','086':'Koćmierzów/Piaski','087':'Koćmierzów Piaski (pętla)','088':'Koćmierzów/Piaski','089':'Koćmierzów/Strażacka','090':'Zarzekowice','091':'Powiśle/Mokra','092':'Powiśle/Ostrówek','099':'Dworzec PKP','100':'Działkowców (pętla)','102':'Działkowców 2','104':'Działkowców 4','105':'Błonie (pętla)','106':'Błonie/Podmiejska','107':'Błonie/Świetlica','108':'Błonie/Łąkowa','109':'Błonie/Galeria','111':'Błonie/Galeria','112':'Błonie/Łąkowa','113':'Błonie/Świetlica','114':'Błonie/Podmiejska','0756-01':'Kamień Łukawski 3','0756-02':'Kamień Łukawski (pętla)','0756-03':'Kamień Łukawski','0756-04':'Kamień Łukawski'}
NAZ['102']=NAZ['104']='Działkowców'
OSM={'001':(21.75111,50.69669),'003':(21.7239,50.69578),'004':(21.72281,50.69316),'005':(21.72798,50.68918),'006':(21.73219,50.68732),'008':(21.73697,50.68387),'009':(21.74299,50.68462),'010':(21.75029,50.68191),'011':(21.75234,50.68484),'016':(21.75199,50.68463),'017':(21.74837,50.68261),'018':(21.7407,50.68554),'020':(21.73285,50.68305),'022':(21.7253,50.6915),'023':(21.7214,50.69442),'024':(21.72567,50.69605),'025':(21.73954,50.69711),'026':(21.75506,50.68025),'027':(21.76165,50.66762),'029':(21.74966,50.66342),'030':(21.75422,50.66325),'032':(21.76369,50.66578),'033':(21.7606,50.66884),'034':(21.7558,50.68192),'035':(21.75374,50.66303),'038':(21.74192,50.68893),'041':(21.7129,50.70276),'042':(21.71729,50.69858),'043':(21.76497,50.66343),'044':(21.76428,50.65982),'045':(21.77316,50.65693),'049':(21.77088,50.65722),'050':(21.76483,50.66095),'052':(21.7636,50.69597),'053':(21.76891,50.69731),'054':(21.76259,50.6961),'072':(21.72677,50.691),'073':(21.72781,50.69255),'076':(21.72855,50.69278),'077':(21.72664,50.69096),'078':(21.76789,50.69642),'080':(21.77728,50.6917),'079':(21.77429,50.69226),'7902':(21.7123,50.70382),'0756-02':(21.79435,50.68961),'0756-03':(21.78312,50.69),'0756-04':(21.78238,50.69023),'099':(21.76535,50.66107)}
# w przybliżeniu, z nazwy i przebiegu ulic: punkt i kierunek jazdy (stopnie, 0 = wschód, 90 = północ)
PRZ={'002':(21.7397,50.69718,180),'007':(21.73285,50.68305,-70),'019':(21.73697,50.68387,225),'021':(21.73235,50.68725,80),'012':(21.7541,50.6933,35),'015':(21.75275,50.6935,-70),'013':(21.7562,50.6957,95),'014':(21.7562,50.6957,-85),'028':(21.7599,50.66466,190),'031':(21.7599,50.66466,10),'046':(21.7765,50.6548,-80),'047':(21.7715,50.65105,20),'048':(21.7765,50.6548,100),'051':(21.7575,50.6811,180),'063':(21.7301,50.6856,190),'062':(21.7301,50.6856,10),'064':(21.72787,50.6875,95),'061':(21.72787,50.6875,-85),'066':(21.7565,50.6815,230),'068':(21.76565,50.67095,-80),'071':(21.76565,50.67095,100),'069':(21.76655,50.6688,-90),'070':(21.76655,50.6688,90),'074':(21.7364,50.6926,0),'075':(21.7364,50.6926,180),'081':(21.7813,50.67225,190),'082':(21.7755,50.67142,190),'092':(21.7755,50.67142,10),'083':(21.7705,50.671,180),'091':(21.7705,50.671,0),'084':(21.7334,50.6535,-90),'090':(21.7334,50.6535,90),'085':(21.7354,50.6487,-60),'089':(21.7354,50.6487,120),'086':(21.7388,50.6462,-90),'088':(21.7388,50.6462,90),'087':(21.7318,50.6444,90),'100':(21.7731,50.6841,230),'104':(21.7704,50.68275,215),'102':(21.7654,50.6805,220),'105':(21.7737,50.6845,165),'106':(21.7694,50.6855,160),'114':(21.7694,50.6855,-20),'107':(21.7665,50.6865,155),'113':(21.7665,50.6865,-25),'108':(21.7634,50.6869,200),'112':(21.7634,50.6869,20),'109':(21.7586,50.6837,230),'111':(21.7586,50.6837,50),'0756-01':(21.7893,50.6892,0)}
P_={}
for n,(x,y,k) in PRZ.items(): a=math.radians(k-90);P_[n]=(x+6*math.cos(a)/70500,y+6*math.sin(a)/111320)
P_.update(OSM);P_['051x']=P_['051p']=P_['051'];P_['047k']=P_['047'];NAZ['0756-01']='Kamień Łukawski'
zl={'051x':'051','051p':'051','047k':'047'}
if __name__=='__main__':
    KURSY=[q for q in KURSY if len(q[3])>1]
    braki={n for q in KURSY for n,_,_ in q[3]}-set(P_);assert not braki,braki
    z=zipfile.ZipFile('../pks/z/sandomierz.zip','w',zipfile.ZIP_DEFLATED)
    def zap(f,h,w): b=io.StringIO();c=csv.writer(b);c.writerow(h);c.writerows(w);z.writestr(f,b.getvalue())
    zap('agency.txt',['agency_id','agency_name','agency_url','agency_timezone'],[['1','ZKM Sandomierz','https://www.zkm.sandomierz.net','Europe/Warsaw']])
    zap('routes.txt',['route_id','agency_id','route_short_name','route_long_name','route_type'],[[l,'1',l,'','3'] for l in '12456'])
    zap('calendar.txt',['service_id',*'monday tuesday wednesday thursday friday saturday sunday'.split(),'start_date','end_date'],[['W',1,1,1,1,1,0,0,'20261228','20270131'],['S',0,0,0,0,0,1,0,'20261228','20270131'],['N',0,0,0,0,0,0,1,'20261228','20270131']])
    zap('calendar_dates.txt',['service_id','date','exception_type'],[['W','20270101',2],['N','20270101',1],['W','20270106',2],['N','20270106',1]])
    u=sorted({zl.get(n,n) for q in KURSY for n,_,_ in q[3]});zap('stops.txt',['stop_id','stop_name','stop_lat','stop_lon'],[[n,NAZ[n],round(P_[n][1],6),round(P_[n][0],6)] for n in u])
    zap('trips.txt',['route_id','service_id','trip_id'],[[q[1],q[0],i] for i,q in enumerate(KURSY)])
    f=lambda t:f'{t//60:02}:{t%60:02}:00'
    zap('stop_times.txt',['trip_id','arrival_time','departure_time','stop_id','stop_sequence'],[[i,f(t),f(t),zl.get(n,n),j] for i,q in enumerate(KURSY) for j,(n,t,_) in enumerate(q[3])]);z.close()
    print('kursy',len(KURSY),'przystanki',len(u),'nieużyte',sorted(set(B)-{n for q in KURSY for n,_,_ in q[3]}))
