# Stargard: tablice przystankowe → pełne kursy (łączone po numerze kursu) → GTFS
import re,glob,json,collections as C,sys,csv,io,zipfile,html,subprocess,os,time
D='/sciezka/robocza/stg/';H=D+'html/'
rd=lambda f:open(f,encoding='utf8',errors='replace').read();cz=lambda t:html.unescape(re.sub(r'<[^>]*>|\s+',' ',t)).replace('  ',' ').strip()
M=json.loads(re.search(r'markers_json = (\{.*?\});',rd(H+'mapa.html'),re.S)[1]);POZ={m['nr']:(float(m['lng']),float(m['lat']),m['name']) for m in M.values()}
TYP={'Od poniedziałku do piątku':'W','Od poniedziałku do piątku - w dni nauki w szkołach':'N','Od poniedziałku do piątku - w dni wolne od nauki w szkołach':'F','Soboty':'S','Niedziele handlowe':'H','Niedziele niehandlowe i święta':'D','Niedziele i święta':'HD'}
K={};SL={};NOT=C.Counter();WAZ={}
for f in sorted(glob.glob(H+'rozklad-*')):
    m=re.search(r'rozklad-(\w+)-(\d+)-(\d+)\.html',f);kat,nr,ki=m[1],int(m[2]),int(m[3]);s=rd(f)
    i=s.find('destination-stop');sl=re.findall(r'kiedyprzyjedzie\.pl/(\d+)',s[:i])[-1];SL[kat,ki,nr]=sl
    a=s.find('class="day_type"');b=s.find('Objaśnienia',a);e=s.find('id="back"',a);T=s[a:b if b>0 else e];L=s[b:e] if b>0 else ''
    WAZ[kat]=re.search(r'ważny od:\s*<b>([\d.]+)',s)[1]
    leg={}
    for x in re.findall(r'<div class="desc">(.*?)</div>\s*(?=<div class="desc">|</div>|<br|$)',L,re.S):
        k=re.search(r'<font color=(#\w+)><strong>&#149',x);t=cz(x.split('&minus;',1)[-1]);leg[k[1].lower() if k else cz(x.split('&minus;',1)[0])]=t
    dni=[TYP[cz(x)] for x in re.findall(r'class="day_type"[^>]*>([^<]*)',T)]
    for tr in re.findall(r'<tr>(.*?)</tr>',T,re.S)[1:] if '<tr>' in T else []:
        kom=re.split(r'<div class="h">',tr)[1:];assert len(kom)==len(dni),(f,len(kom),len(dni))
        for d,x in zip(dni,kom):
            h=int(re.match(r'\s*(\d+)',x)[1]);h+=24*(h<3)
            for k,mi,kod in re.findall(r"kurs\('\w+', \d+, \d+, (\d+)\); return false;\">\s*(\d\d)(.*?)</a>",x,re.S):
                q=K.setdefault((kat,ki,int(k)),dict(d=d,s={},n=set(),z=set()));assert q['d']==d,(f,k,q['d'],d)
                q['s'][nr]=h*60+int(mi)
                for c in re.findall(r'<font color=(#\w+)>',kod): t=leg.get(c.lower(),'?'+c);q['n'].add(t);NOT[t]+=1
                for c in re.sub(r'<[^>]*>|&#149;?|\W','',kod): q['z'].add(leg.get(c,'?'+c))
zle=[k for k,q in K.items() if (l:=[t for _,t in sorted(q['s'].items())])!=sorted(l)]
if __name__=='__main__':
    print('stron',len(SL),'kursów',len(K),'niemonotoniczne',len(zle),zle[:5],'dni',C.Counter(q['d'] for q in K.values()));print('noty',NOT.most_common());print('ważne od',sorted(set(WAZ.values())))
    print('znaki',C.Counter(re.sub(r':.*','',z) for q in K.values() for z in q['z']).most_common());print('słupki bez położenia',sorted(set(SL.values())-set(POZ)))
