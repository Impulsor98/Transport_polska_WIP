// Transport Polska: rysowanie na canvasie. Linie biegną prawdziwym przebiegiem torów.
// Stacja: [nazwa, x, y, flagi], kolejność = ważność. Flagi: 1 czynna, 2 granica, 4 położenie przybliżone, 8 w budowie, 16 na żądanie.
// Odcinek: [linia, status, uwaga, [stacje]]; ujemny numer stacji (-n-1) = linia przejeżdża bez postoju.
{
// Tramwaje dokładamy do stacji i linii kolejowych: flaga 128, miasto w s[4], rodzaj linii 't'.
const TM=self.TRAM&&TRAM.n===DATA.stations.length?TRAM:null,CT=TM?TM.cities:[];
if(TM){for(const s of TM.st)DATA.stations.push([s[0],s[1],s[2],129,s[3]]);for(const l of TM.lines)DATA.lines.push([l[0],l[1],CT[l[2]][1],l[3],'t',l[2]]);for(const s of TM.segs)DATA.segs.push([s[0],'a',0,s[1]]);Object.assign(DATA.tracks,TM.tracks);if(self.CENY)CENY.m=TM.fares}
// Autobusy: miasta i regiony leżą w osobnych plikach (bus/*.js). Doczytujemy je dopiero przy zbliżeniu, wyszukaniu przystanku albo na potrzeby trasy.
const BUSC='#7B3FA0',PKSC='#8A4B14',GPAC='#DB001B',busCol=(p,n)=>/^(Gmina|Powiat |KM |MZK|MKS|ZKKM|ZKG|GZK|Kombus|GTV|Komunikacja miejska|Związek|Wodzisławska)/.test(p.ag[n]||'')?BUSC:p.col,NTC=CT.length,PK=(TM&&self.PACKS||[]).map((p,i)=>({...p,i,col:p.k==='grodzisk'?GPAC:p.u?BUSC:PKSC,ct:p.city>=0?p.city:CT.push([p.name,p.u?BUSC:PKSC,0,0])-1,has:new Set(p.cells),ids:[],l0:-1,geo:false,rj:false,bad:false,box:p.box,l:[],near:new Map(),local:null})),PKK=new Map(PK.map(p=>[p.k,p]));
// FlixBus: tylko przystanki, trasy rysujemy dopiero po wybraniu. Flaga 1024, zagraniczne miasta wspólne z koleją mają jej numer.
const FN=DATA.stations.length,FM=self.FLIX&&FLIX.n===FN?FLIX:null,FXC='#4FA800',PLC='#C8102E',NBC='#8E44C9',NEO=new Set(FM&&FM.neo?FM.neo.map(i=>FN+i):[]),POL=new Set(FM&&FM.pol?FM.pol.map(i=>FN+i):[]); // POL: przystanki, z których w tej warstwie jeździ tylko PKS Polonus; NEO: to samo dla Neobusa
const CO=[['FlixBus',FXC,'fx','f'],['Polonus',PLC,'po','p'],['Neobus',NBC,'nb','n']],co=i=>CO[POL.has(i)?1:NEO.has(i)?2:0]; // przewoźnik przystanku: nazwa, kolor, klasa, pole wyboru w legendzie
if(FM){for(const s of FM.st)DATA.stations.push([s[0],s[1],s[2],s[5]?1024:1025|s[3],-1,s[4],s[5]]);DATA.alias=Object.assign(DATA.alias||{},FM.alias)}
const {stations:ST,lines:LN,notes:NT,segs:SG,border:BD,tracks:TR}=DATA;
// PN = pierwszy numer dla przystanków z paczek, NMAX = ile ich będzie, gdy wczytamy wszystkie
const PN=ST.length,NMAX=PN+PK.reduce((a,p)=>a+p.n,0),stZero=ST.length;
const $=id=>document.getElementById(id),cv=$('map');let c=cv.getContext('2d');
const STATUS={a:'Czynna',b:'W budowie',r:'W remoncie',u:'Nieużywana'};
const HINT={a:'',b:'przerywana',r:'gwiazdki',u:'pusta w środku'};
const show={a:true,b:true,r:true,u:true,t:true,o:true,f:true,p:true,n:true,w:true,wn:true,z:true,g:true,lt:true};
const isFx=i=>(ST[i][3]&1056)===1024;
// HUB: przystanek FlixBusa → [1 = dworzec autobusowy, słupki innych przewoźników]; mateOf: taki słupek → przystanek FlixBusa. Na mapie i w karcie to jedno miejsce.
// autobus widziany od przodu: znaczek wspólnego dworca i głównego przystanku
const BUSD='M-2.8-4.9H2.8Q4.1-4.9 4.1-3.6V2.5Q4.1 3.5 3.4 3.5V4.4Q3.4 5 2.8 5H2.2Q1.6 5 1.6 4.4V3.5H-1.6V4.4Q-1.6 5-2.2 5H-2.8Q-3.4 5-3.4 4.4V3.5Q-4.1 3.5-4.1 2.5V-3.6Q-4.1-4.9-2.8-4.9ZM-3-3.5V-.3H3V-3.5ZM-3 1V2.2H-1.4V1ZM1.4 1V2.2H3V1Z',BUSIC=new Path2D(BUSD);
// autokar widziany z boku: przystanek samego FlixBusa
const COACHD='M-4.6-3.6H3.7Q4.8-3.6 5-2.5L5.4.4V2.2Q5.4 2.9 4.8 2.9H4.7A1.7 1.7 0 0 0 1.3 2.9H-1.3A1.7 1.7 0 0 0-4.7 2.9H-4.8Q-5.4 2.9-5.4 2.2V-2.8Q-5.4-3.6-4.6-3.6ZM-4.3-2.4V-.1H-1.9V-2.4ZM-1-2.4V-.1H1.4V-2.4ZM2.3-2.4V-.1H4.4L4-2.4ZM1.95 3A1.05 1.05 0 0 0 4.05 3 1.05 1.05 0 0 0 1.95 3ZM-4.05 3A1.05 1.05 0 0 0-1.95 3 1.05 1.05 0 0 0-4.05 3Z',COACH=new Path2D(COACHD);
const HUB=new Map(),mateOf=new Map(),DWC='#F5B800',miejsce=v=>mateOf.get(v)??v,roots=s=>{if(!mateOf.size)return s;const o=new Set();for(const v of s)o.add(miejsce(v));return o},shared=new Map();
if(FM)for(const i in FM.hub||{}){const h=FM.hub[i],v=FN+ +i;HUB.set(v,[h[0],[]]);for(let n=1;n<h.length;n+=2)shared.set(h[n]*1e5+h[n+1],v)}
const cap=s=>s.charAt(0).toUpperCase()+s.slice(1),isDw=i=>HUB.has(i)&&HUB.get(i)[0]===1;
const town=i=>ST[i][0].split(',')[0];
const fxCnt={},lone=new Uint8Array(NMAX); // 1 = w promieniu 5 km nie ma czynnej stacji kolejowej, 2 = i to jedyny przystanek w miejscowości
{const rail=[],cnt={};for(let i=0;i<ST.length;i++){if(isFx(i))fxCnt[town(i)]=cnt[town(i)]=(cnt[town(i)]||0)+1;else if(ST[i][3]&1&&!(ST[i][3]&(128|32|1024)))rail.push(ST[i])}
  for(let i=0;i<ST.length;i++)if(isFx(i)&&!rail.some(s=>Math.hypot(s[1]-ST[i][1],s[2]-ST[i][2])<5))lone[i]=cnt[town(i)]>1||/lotnisko/.test(ST[i][0])?1:2}
const LV=new Map(),TOWN=new Map(),farK=new Float32Array(NMAX);let farOn=false;if(FM)for(const i in FM.lv||{})LV.set(FN+ +i,FM.lv[i]);
// „Szczecin, dworzec autobusowy” → „Szczecin Dw. autobusowy”: miasto zawsze, reszta skrótem
const skrot=n=>{const c=n.indexOf(',');if(c<0)return n;const m=n.slice(0,c).replace('Gorzów Wielkopolski','Gorzów Wlkp.').replace('Mazowiecka','Maz.').replace('Mazowiecki','Maz.');
  return m+' '+cap(n.slice(c+1).trim().replace(/^ul\. /i,'').replace(/dworzec/i,'Dw.').replace(/osiedle/i,'Os.').replace(/^plac /i,'pl. ').replace(/^Lotnisko Chopina$/,'Lotnisko'))};
const lbl=i=>TOWN.has(i)?TOWN.get(i):LV.has(i)&&HUB.has(i)?LV.get(i)[1]:HUB.has(i)?lone[i]?ST[i][0]:skrot(ST[i][0]):ST[i][3]&1024?POL.has(i)||NEO.has(i)?LV.has(i)?LV.get(i)[1]:ST[i][0]:'FLIXBUS '+(fxCnt[town(i)]===1?town(i):skrot(ST[i][0])):ST[i][0];
const isBus=i=>!!(ST[i][3]&256),busL=l=>LN[l][6]===1,stopWord=i=>isBus(i)?'autobus':stSegs[i].some(s=>busL(s.line))?'tramwaj i autobus':'tramwaj';
const isTram=i=>!!(ST[i][3]&128),full=i=>ST[i][0]+(isTram(i)?', '+(isBus(i)?ST[i][4]?'autobus, '+CT[ST[i][4]][0]:'autobus':CT[ST[i][4]][0].startsWith('Śląsk')?'tramwaj':CT[ST[i][4]][0]):isFx(i)&&!HUB.has(i)?', '+co(i)[0]:''),both=i=>ST[i][0]+(isFx(i)?HUB.has(i)?'':` (${co(i)[0]})`:isTram(i)?' ('+stopWord(i)+')':'');
let W=0,H=0,dpr=1,k=1,tx=0,ty=0,kMin=.3,sel=null,theme={},queued=false,labels=[];
const kMax=1000,FONT='Figtree,"Segoe UI",system-ui,sans-serif';
const at=v=>v<0?-v-1:v;
const esc=s=>String(s).replace(/[&<>"']/g,m=>'&#'+m.charCodeAt(0)+';');
const fold=s=>s.toLowerCase().replace(/ł/g,'l').normalize('NFD').replace(/[\u0300-\u036f]/g,'');

// --- przygotowanie: które linie dzielą ten sam odcinek toru
const segs=[],lineSegs=[],edge=new Map(),adj=[],stSegs=ST.map(()=>[]);for(let i=0;i<ST.length;i++)adj.push([]);
// punkty odcinka prosto z pliku, bez zaokrąglania: f(x, y) dla każdego
function rawPts(key,f){
  const a=Math.floor(key/1e5),b=key%1e5,A=ST[a],B=ST[b],d=TRK.get(key)||TR[a+','+b],sc=A[3]&128?500:1000;f(A[1],A[2]);
  if(d){let x=Math.round(A[1]*sc),y=Math.round(A[2]*sc);for(let i=0;i<d.length;i+=2){x+=d[i];y+=d[i+1];f(x/sc,y/sc)}}f(B[1],B[2]);
}
const TRK=new Map(),ebox=new Map();
function boxOf(key){let b=ebox.get(key);if(!b){b=[1e9,1e9,-1e9,-1e9];rawPts(key,(x,y)=>{if(x<b[0])b[0]=x;if(y<b[1])b[1]=y;if(x>b[2])b[2]=x;if(y>b[3])b[3]=y});ebox.set(key,b)}return b}
const grow=(b,q)=>{if(q[0]<b[0])b[0]=q[0];if(q[1]<b[1])b[1]=q[1];if(q[2]>b[2])b[2]=q[2];if(q[3]>b[3])b[3]=q[3]};
// dokłada odcinki linii; zwraca nowe klucze torów
function addSegs(list){
  const fresh=[],touched=new Set();
  for(const[line,st,note,raw]of list){
    if(raw.length<2)continue;const s={line,st,note,stops:raw.filter(v=>v>=0),path:raw.map(at),box:[1e9,1e9,-1e9,-1e9]};segs.push(s);(lineSegs[line]||(lineSegs[line]=[])).push(s);
    for(let i=1;i<s.path.length;i++){const u=s.path[i-1],v=s.path[i],key=Math.min(u,v)*1e5+Math.max(u,v);let e=edge.get(key);if(!e){edge.set(key,e=[]);fresh.push(key);adj[u].push(key);if(u!==v)adj[v].push(key)}if(!e.includes(line)){e.push(line);touched.add(e)}grow(s.box,boxOf(key))}
    for(const v of s.stops)stSegs[v].push(s);
  }
  for(const e of touched)if(e.length>1)e.sort((a,b)=>a-b);return fresh;
}
// Kształty torów: [x, y, istotność w km] (Douglas-Peucker), żeby przy oddaleniu rysować mniej punktów.
function weigh(p){ // waga trafia wprost do punktu: p[i][2]
  const n=p.length;p[0][2]=p[n-1][2]=1e9;if(n<3)return p;const st=[0,n-1,1e18]; // liczymy na kwadratach odległości
  while(st.length){const top=st.pop(),b=st.pop(),a=st.pop();if(b-a<2)continue;
    const ax=p[a][0],ay=p[a][1],dx=p[b][0]-ax,dy=p[b][1]-ay,l=dx*dx+dy*dy;let m=-1,at=a+1;
    for(let i=a+1;i<b;i++){const q=p[i],ux=q[0]-ax,uy=q[1]-ay;let t=l?(ux*dx+uy*dy)/l:0;t=t<0?0:t>1?1:t;const ex=dx*t-ux,ey=dy*t-uy,d=ex*ex+ey*ey;if(d>m){m=d;at=i}}
    if(m>top)m=top;p[at][2]=Math.sqrt(m);if(at-a>1)st.push(a,at,m);if(b-at>1)st.push(at,b,m)}
  return p;
}
// Zaokrąglamy tylko narożniki, najwyżej o kilka metrów. Proste odcinki zostają idealnie proste.
// Punkty dołożone mają małą wagę, więc przy oddaleniu znikają.
function curve(p){
  const n=p.length;if(n<3)return p;const o=[p[0]];
  for(let i=1;i<n-1;i++){
    const a=p[i-1],b=p[i],d=p[i+1],ax=a[0]-b[0],ay=a[1]-b[1],dx=d[0]-b[0],dy=d[1]-b[1],la=Math.hypot(ax,ay)||1e-9,ld=Math.hypot(dx,dy)||1e-9;
    const w=Math.PI-Math.acos(Math.max(-1,Math.min(1,(ax*dx+ay*dy)/la/ld)));if(w<.015){o.push(b);continue}
    const r=Math.min(la*.5,ld*.5,.012/Math.sin(w/2)),m=Math.min(8,1+Math.ceil(w/.06)),A=[b[0]+ax/la*r,b[1]+ay/la*r],D=[b[0]+dx/ld*r,b[1]+dy/ld*r];
    for(let j=0;j<=m;j++){const s=j/m,u=1-s;o.push([u*u*A[0]+2*u*s*b[0]+s*s*D[0],u*u*A[1]+2*u*s*b[1]+s*s*D[1],0])}
  }
  o.push(p[n-1]);return o;
}
const fine=()=>k>120?.03:.45;
// Dokładny kształt powstaje przy pierwszym użyciu. Na widoku całej Polski wystarcza wersja bez zaokrąglonych narożników (lod 0 i 1).
const shape={m:new Map(),r0:new Map(),r1:new Map(),fx:new Map(),
  has(key){return this.m.has(key)||edge.has(key)||this.fx.has(key)},
  get(key){let p=this.m.get(key);if(p)return p;if(edge.has(key)){p=[];rawPts(key,(x,y)=>p.push([x,y,0]))}else{const d=this.fx.get(key);if(!d)return;const a=Math.floor(key/1e5),b=key%1e5;p=[[ST[a][1],ST[a][2],0]];let x=Math.round(p[0][0]*100),y=Math.round(p[0][1]*100);for(let i=0;i<d.length;i+=2){x+=d[i];y+=d[i+1];p.push([x/100,y/100,0])}p.push([ST[b][1],ST[b][2],0])}
    p=weigh(curve(p));this.m.set(key,p);return p},
  lod(key,z){const M=z?this.r1:this.r0;let p=M.get(key);if(!p){p=[];rawPts(key,(x,y)=>p.push([x,y,0]));p=weigh(p).filter(q=>q[2]>=(z?.015:.05));M.set(key,p)}return p}};
addSegs(SG);const railSegs=segs.filter(s=>LN[s.line][4]!=='z'&&LN[s.line][4]!=='t');
const BW=BD.map(r=>weigh(r.map(q=>[q[0],q[1],0])));
const lineCount=stSegs.map(l=>l.length<2?l.length:new Set(l.map(s=>s.line)).size);
const km={a:0,b:0,r:0,u:0};
for(const s of segs)if(LN[s.line][4]!=='z'&&LN[s.line][4]!=='m'&&LN[s.line][4]!=='t')s.path.forEach((v,i)=>{if(i){const a=ST[s.path[i-1]],b=ST[v];km[s.st]+=Math.hypot(a[1]-b[1],a[2]-b[2])}});

// --- skala
const X=x=>x*k+tx,Y=y=>y*k+ty;
const lineW=()=>Math.max(1.5,Math.min(7,1.15*Math.pow(k,.62)));
// Od jakiego przybliżenia widać stację o danej ważności (im mniej ważna, tym później).
// Poziomy: kolej i metro, potem węzły tramwajowe i FlixBus (HUBK), wszystkie przystanki tramwajowe (TRAMK), na końcu autobusy (165).
const LONEK=7,HUBK=75,TRAMK=115,tramHub=new Uint8Array(NMAX);
{const n=ST.map(()=>0),top={};for(let i=0;i<FN;i++)if(isTram(i)&&!isBus(i)){n[i]=new Set(stSegs[i].filter(s=>!busL(s.line)).map(s=>s.line)).size;top[ST[i][4]]=Math.max(top[ST[i][4]]||0,n[i])}
  for(let i=0;i<ST.length;i++)if(n[i]>=3&&n[i]>=top[ST[i][4]]*.6)tramHub[i]=1}
const twin=new Map();for(let i=0;i<ST.length;i++)if(isFx(i)&&lone[i]&&!ST[i][6]){let d=5;for(let j=0;j<FN;j++)if(ST[j][0]&&!(ST[j][3]&(1|32|64|128|1024))&&(ST[j][0]===town(i)||ST[j][0].startsWith(town(i)+' '))){const q=Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2])+(ST[j][0]===town(i)?0:1);if(q<d){d=q;twin.set(i,j)}}}
const saC=new Float64Array(NMAX).fill(-1);let saK=0;const showAt=i=>{if(saK!==kFit){saK=kFit;saC.fill(-1)}let v=saC[i];if(v<0)v=saC[i]=showAt_(i);return v},showAt_=i=>mateOf.has(i)?Infinity:LV.has(i)?LV.get(i)[0]*kFit:twin.has(i)?showAt(twin.get(i)):isFx(i)?lone[i]?ST[i][6]?HUBK:Math.max(LONEK,5*kFit):ST[i][6]?TRAMK:HUBK:ST[i][3]&256?farK[i]||165:ST[i][3]&128?tramHub[i]?HUBK:TRAMK:i<48||ST[i][3]&32?0:kFit*Math.max(ST[i][3]&2?5:0,1.25*Math.pow((i-13)/48,1/2.15));
let kFit=1;
const EXT=[-360,-325,335,340];
function fit(){
  const wide=W>900,l=wide?150:0,t=wide?16:120,b=wide?16:76;
  k=kFit=Math.min((W-l-24)/(EXT[2]-EXT[0]),(H-t-b)/(EXT[3]-EXT[1]));kMin=k*.7;
  tx=l+(W-l)/2-k*(EXT[0]+EXT[2])/2;ty=t+(H-t-b)/2-k*(EXT[1]+EXT[3])/2;ask();
}
function resize(){
  const first=!W,cx=(W/2-tx)/k,cy=(H/2-ty)/k,ow=W,oh=H;
  W=innerWidth;H=innerHeight;dpr=Math.min(devicePixelRatio||1,2);cv.width=W*dpr;cv.height=H*dpr;
  if(first)fit();else if(ow!==W||oh!==H){tx=W/2-cx*k;ty=H/2-cy*k}
  ask();
}
const root=document.documentElement;
const store=(n,v)=>{try{if(v===undefined)return localStorage.getItem(n);localStorage.setItem(n,v)}catch{return null}};
const THEMES={light:{bg:'#ffffff',water:'#cfe3f1',wname:'#3f7196',las:'#e6f1de',park:'#d2e8c5',np:'#9cc48a',lname:'#4b7440',gr:'#b7a0c8',gname:'#7d6394',plyta:'#e4e8ee',pas:'#b4bbc8',lot:'#3f5f8f',ink:'#1d2433',soft:'#747b8a',glow:'#8b8f98',ring:'#1d2433',gray:'#8d939e'},dark:{bg:'#14161c',water:'#1b3247',wname:'#86b3d3',las:'#17241a',park:'#20351f',np:'#41683f',lname:'#8dbb80',gr:'#604f75',gname:'#ab97c2',plyta:'#262b36',pas:'#4a5263',lot:'#8db0e6',ink:'#eceff6',soft:'#969dae',glow:'#8b93a8',ring:'#f1f3fa',gray:'#7f8796'}};
let bgMode=store('mapa-tlo');const gray=true;
// wybór użytkownika wygrywa; bez wyboru mapa idzie za ustawieniem strony lub systemu
const isDark=()=>(bgMode||root.dataset.theme||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'))==='dark';
function readTheme(){
  const d=isDark();theme=THEMES[d?'dark':'light'];root.dataset.tlo=d?'dark':'light';
  $('mode').textContent=d?'Jasne tło':'Ciemne tło';
  root.style.setProperty('--demo',gray?theme.gray:'#dc241f');ask();
}
function inMode(){return!!sel&&(sel.type==='live'||sel.type==='mine')}
function modeShows(i){const f=ST[i][3];return!(f&1184)&&(sel.type==='live'||!(f&64)&&(MINE.woj<0||wojOf(i)===MINE.woj))&&!!(f&3)}
const colour=l=>inMode()?theme.gray:gray&&!(sel&&sel.type==='line'&&sel.id===l)?theme.gray:LN[l][2];
const ask=()=>{if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;draw();countFrame()})}};

// --- ścieżka odcinka z przesunięciem równoległym
function lane(s,w){
  const P=s.path,o=[],gap=w*1.12,tol=fine()/k,z=k<9?0:k<30?1:2,Q=(s.q||(s.q=[[],[],[]]))[z];
  for(let i=1;i<P.length;i++){
    const a=P[i-1],b=P[i],key=Math.min(a,b)*1e5+Math.max(a,b),e=edge.get(key),q=Q[i]||(Q[i]=z<2?shape.lod(key,z):shape.get(key)),rev=a>b,m=e.length>1&&!gray&&!inMode()?(e.indexOf(s.line)-(e.length-1)/2)*gap:0;
    const pts=[];for(const p of q)if(p[2]>=tol)pts.push([X(p[0]),Y(p[1])]);
    let r=pts;
    if(m)r=pts.map((p,j)=>{ // przesunięcie równoległe, gdy kilka linii dzieli tor
      const u=pts[Math.max(0,j-1)],v=pts[Math.min(pts.length-1,j+1)],d=Math.hypot(v[0]-u[0],v[1]-u[1])||1;return[p[0]-(v[1]-u[1])/d*m,p[1]+(v[0]-u[0])/d*m]});
    if(rev)r.reverse();
    if(o.length){const z=o[o.length-1];z[0]=(z[0]+r[0][0])/2;z[1]=(z[1]+r[0][1])/2;for(let j=1;j<r.length;j++)o.push(r[j])}else for(const p of r)o.push(p);
  }
  return o;
}
function trace(p){c.beginPath();c.moveTo(p[0][0],p[0][1]);for(let i=1;i<p.length;i++)c.lineTo(p[i][0],p[i][1])}
function star(x,y,r){
  c.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,q=i%2?r*.45:r;c.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}c.closePath();
}
function drawSeg(s,w,p){
  const col=colour(s.line);c.lineCap='round';c.lineJoin='round';c.strokeStyle=col;
  if(s.st==='u'){
    c.lineCap='butt';c.lineWidth=Math.max(w*.95,2);trace(p);c.stroke();
    c.strokeStyle=theme.bg;c.lineWidth=Math.max(w*.95,2)*.56;trace(p);c.stroke();
  }else if(s.st==='b'){
    c.lineCap='butt';c.lineWidth=w*1.1;c.setLineDash([Math.max(4,w*1.7),Math.max(2.5,w*1.05)]);trace(p);c.stroke();c.setLineDash([]);
  }else{c.lineWidth=w;trace(p);c.stroke()}
}
function drawStars(s,w,p){
  const R=Math.max(3.6,w*1.25),gap=Math.max(24,R*6);let len=0;
  for(let i=1;i<p.length;i++)len+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);
  const n=Math.max(1,Math.floor(len/gap)),step=len/n;let next=step/2,run=0;
  c.fillStyle=colour(s.line);c.strokeStyle=theme.bg;c.lineWidth=Math.max(1.4,R*.34);c.lineJoin='round';
  for(let i=1;i<p.length;i++){
    const d=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);
    while(next<=run+d&&d){const t=(next-run)/d,x=p[i-1][0]+(p[i][0]-p[i-1][0])*t,y=p[i-1][1]+(p[i][1]-p[i-1][1])*t;
      if(x>-20&&y>-20&&x<W+20&&y<H+20){star(x,y,R);c.stroke();c.fill()}next+=step}
    run+=d;
  }
}
const stationOn=i=>TOWN.has(i)?show.o:isFx(i)?show[co(i)[3]]||show.o&&HUB.has(i):isBus(i)?show.o:isTram(i)?show.t||show.o&&stSegs[i].some(s=>busL(s.line)):stSegs[i].some(s=>show[s.st])||!stSegs[i].length;

// Poświata konturu leży na osobnej warstwie pod mapą. W ruchu przeglądarka tylko ją skaluje, na nowo rysujemy ją po zatrzymaniu.
function netSegs(mx,my,w){
  const o=[],md=inMode(),mine=md&&sel.type==='mine';
  for(const st of md?['r','a']:['u','r','a','b'])if(md||show[st])for(const s of railSegs){
    if(mine&&LN[s.line][4]==='m')continue;
    if(s.st!==st)continue; // połączenia za granicę rysuje tylko wybrana trasa
    if(X(s.box[2])<-30-mx||X(s.box[0])>W+30+mx||Y(s.box[3])<-30-my||Y(s.box[1])>H+30+my)continue;
    o.push([s,lane(s,w)]);
  }
  return o;
}
// Tramwaje: każdy tor raz, cienką kreską w kolorze miasta, dopiero gdy widać miasto z bliska
const tramW=()=>Math.max(1.1,Math.min(3,lineW()*.43)),tramA=()=>show.t?Math.max(0,Math.min(1,(k-14)/10))*(.38+.62*Math.max(0,Math.min(1,(k-60)/50))):0,busA=()=>PK.length&&show.o?Math.max(0,Math.min(1,(k-20)/12))*(.5+.5*Math.max(0,Math.min(1,(k-110)/80))):0,busN=()=>Math.max(0,Math.min(1,(k-230)/200)),busW=()=>Math.max(.9,Math.min(2.2,lineW()*.3))+.8*busN();
// linie regionalne pojawiają się później niż miejskie, żeby nie zasnuwały całego województwa
const farA=()=>PK.length&&show.o?Math.max(0,Math.min(1,(k-8)/6)):0,packA=p=>p.city>=0?busA():busA()*Math.max(0,Math.min(1,(k-32)/18));
class Track{constructor(key){this.key=key;this.box=boxOf(key)}get p(){return this.q||(this.q=shape.get(this.key))}}
const tramE=CT.map(()=>({box:[1e9,1e9,-1e9,-1e9],l:[]})),anyTram=e=>{for(const l of e)if(!busL(l))return true;return false};
for(const[key,e]of edge){const i=Math.floor(key/1e5);if(!isTram(i))continue;const q=tramE[ST[i][4]],t=new Track(key);q.l.push(t);grow(q.box,t.box)}
const inView=(b,mx=0,my=0)=>!(X(b[2])<-30-mx||X(b[0])>W+30+mx||Y(b[3])<-30-my||Y(b[1])>H+30+my);
// Autobusy: najcieńsze i półprzezroczyste. Wszystkie ulice jedną ścieżką, żeby na skrzyżowaniach nie ciemniały.
let sketch=0; // w ruchu: kreska na 1 piksel ekranu, wielokrotnie tańsza od grubszej; krycie wyrównuje grubość
function drawBuses(mx,my,al,line,only=PK){
  const sk=line==null?sketch:0,wd=x=>sk?.99/sk:x,op=(a,x)=>sk?Math.min(1,a*Math.min(1.7,Math.max(1,x*sk))):a;
  for(const q of only){
    if(!q.geo||line!=null&&LN[line][7]!==q.i||!inView(q.box,mx,my))continue;const A=line!=null?1:packA(q)*al*(.42+.43*busN()),F=line==null&&q.far&&k<110?farA()*al*.42:0,far=F>A;if(A<=0&&!far)continue;const d=new Path2D(),e2=far?new Path2D():d,tol=fine()*(sk?2:1);const thin=sk||line==null&&busW()<1.6;c.lineCap=thin?'butt':'round';c.lineJoin=thin?'bevel':'round';
    for(const e of q.l){if(!inView(e.box,mx,my)||line!=null&&!edge.get(e.key).includes(line))continue;if(!e.far&&A<=0)continue;const p=e.p,g=e.far?e2:d;g.moveTo(X(p[0][0]),Y(p[0][1]));for(let i=1;i<p.length;i++)if(p[i][2]*k>=tol)g.lineTo(X(p[i][0]),Y(p[i][1]))}
    if(far){const x=Math.max(1.2,busW());c.globalAlpha=op(F,x);c.strokeStyle=gray?theme.gray:tramCol(q.col);c.lineWidth=wd(x);c.stroke(e2);if(A<=0){c.globalAlpha=1;continue}}
    c.globalAlpha=op(A,busW());c.strokeStyle=gray&&line==null?theme.gray:tramCol(q.col);c.lineWidth=line!=null?Math.max(2.6,busW()*1.9):wd(busW());c.stroke(d);c.globalAlpha=1;
  }
}
function drawTrams(mx,my,al,line){
  if(line!=null&&busL(line))return drawBuses(mx,my,al,line);if(line==null)drawBuses(mx,my,al);
  const A=line!=null?1:tramA()*al;if(A<=0)return;c.lineCap=c.lineJoin='round';
  tramE.forEach((q,n)=>{if(!inView(q.box,mx,my)||line!=null&&LN[line][5]!==n)return;const d=new Path2D();
    for(const e of q.l){if(!inView(e.box,mx,my)||line!=null&&!edge.get(e.key).includes(line))continue;const p=e.p;d.moveTo(X(p[0][0]),Y(p[0][1]));for(let i=1;i<p.length;i++)if(p[i][2]*k>=fine())d.lineTo(X(p[i][0]),Y(p[i][1]))}
    c.globalAlpha=A;c.strokeStyle=gray&&line==null?theme.gray:tramCol(CT[n][1]);c.lineWidth=line!=null?Math.max(3,tramW()*1.5):tramW();c.stroke(d)});
  c.globalAlpha=1;
}
// na ciemnym tle kolory miast rozjaśniamy
const lit=new Map(),tramCol=h=>{if(theme!==THEMES.dark)return h;let v=lit.get(h);if(!v){v='#'+[1,3,5].map(i=>Math.round(parseInt(h.slice(i,i+2),16)*.62+97).toString(16).padStart(2,'0')).join('');lit.set(h,v)}return v};
function drawLines(list,w,faint){
  const byCol=new Map(),al=faint||1;
  for(const[s,p]of list){
    if(s.st==='a'){const col=colour(s.line);if(!byCol.has(col))byCol.set(col,new Path2D());const q=byCol.get(col);q.moveTo(p[0][0],p[0][1]);for(let i=1;i<p.length;i++)q.lineTo(p[i][0],p[i][1])}
    else{c.globalAlpha=al;drawSeg(s,w,p)}
  }
  c.globalAlpha=al;c.lineCap=c.lineJoin='round';c.lineWidth=w;for(const[col,q]of byCol){c.strokeStyle=col;c.stroke(q)}
}
// Lasy, wody i granice leżą na osobnej warstwie pod siecią linii: gdy dochodzi paczka autobusów, tła nie trzeba malować od nowa.
const REST=130;let mvT=-1e9,restT=0; // chwila ostatniego ruchu; między ząbkami kółka myszy nie rysujemy dokładnie
const calmNow=()=>!busy()&&performance.now()-mvT>=REST;
const tlo=$('tlo'),bc=tlo.getContext('2d');let bl=null,blNew=false;
function warp(q){const f=q?k/q.k:0,ox=q?tx-q.tx*f:0,oy=q?ty-q.ty*f:0;return{f,ox,oy,covers:!!q&&(q.whole||ox-q.mx*f<=0&&oy-q.my*f<=0&&ox+(W+q.mx)*f>=W&&oy+(H+q.my)*f>=H)}}
const allIn=(mx,my)=>X(EXT[0])>-mx&&X(EXT[2])<W+mx&&Y(EXT[1])>-my&&Y(EXT[3])<H+my;
function layer(el,ctx,nm,s){const mx=Math.round(W*nm),my=Math.round(H*nm),gw=Math.ceil((W+2*mx)*s),gh=Math.ceil((H+2*my)*s);if(el.width!==gw||el.height!==gh){el.width=gw;el.height=gh}
  el.style.cssText=`left:${-mx}px;top:${-my}px;width:${W+2*mx}px;height:${H+2*my}px;transform-origin:${mx}px ${my}px`;ctx.setTransform(s,0,0,s,mx*s,my*s);ctx.clearRect(-mx,-my,W+2*mx,H+2*my);return[mx,my]}
function drawBack(netDone){
  const nk=[dpr,W,H,show.z,show.w,show.g,show.lt].join(),same=bl&&bl.nk===nk&&bl.th===theme,moving=!calmNow(),q=warp(bl),exact=same&&!blNew&&q.f===1&&!q.ox&&!q.oy&&!bl.rough;
  // w ruchu tło może być dłużej rozciągnięte niż linie; nigdy w tej samej klatce co sieć, jeśli da się poczekać
  let need=!exact&&(!same||!moving||q.f>2.2||q.f<.5||!q.covers);if(need&&netDone&&same&&q.covers&&q.f<3&&q.f>.35){need=false;ask()}
  if(need){const out=bl&&k<bl.k*.999,s=moving?Math.min(dpr,.7):dpr,[mx,my]=layer(tlo,bc,moving&&out?.35:.2,s);
    drawForest(bc,mx,my,s,moving);drawWater(bc,mx,my,s,moving);drawGranice(bc,mx,my,s);bl={k,tx,ty,nk,mx,my,th:theme,rough:moving||s<dpr,whole:allIn(mx,my)};blNew=false;q.f=1;q.ox=q.oy=0}
  tlo.style.transform=`translate(${q.ox}px,${q.oy}px) scale(${q.f})`;
}
// Sieć linii leży na własnej warstwie, większej od ekranu. W ruchu przeglądarka tylko ją przesuwa i skaluje, a rysujemy ją na nowo,
// gdy zabraknie zapasu z boku, zmieni się wyraźnie skala albo mapa stanie.
const rails=$('rails'),rc=rails.getContext('2d'),NM=.2;let nl=null,wasK=0;const nlNew=[];
// świeżo wczytane paczki dorysowujemy pod liniami, które już są na warstwie
function addBuses(){
  const K=[k,tx,ty,c,sketch],l=nlNew.splice(0),{mx,my}=nl;k=nl.k;tx=nl.tx;ty=nl.ty;c=rc;sketch=nl.sk;rc.globalCompositeOperation='destination-over';drawBuses(mx,my,1,null,l);rc.globalCompositeOperation='source-over';[k,tx,ty,c,sketch]=K;
}
function drawNet(faded,focus){
  const outw=busy()&&k<wasK*.9995,nm=outw?.36:NM;wasK=k;const FA=inMode()?.5:.22,nk=[faded,inMode()?sel.type+(sel.type==='mine'?MINE.ver:''):'',reaching()?REACH.key:'',focus,gray,dpr,W,H,...Object.values(show)].join(),moving=!calmNow();
  const q0=warp(nl);let{f,ox,oy}=q0;
  const same=nl&&nl.nk===nk&&nl.th===theme,exact=same&&f===1&&!ox&&!oy&&!nl.rough;let done=false;
  if(!exact&&(!same||!moving||f>1.9||f<.55||!q0.covers)){
    done=true;nlNew.length=0;const s=moving?Math.min(dpr,outw?1:1.25):dpr,[mx,my]=layer(rails,rc,nm,s);sketch=moving&&focus<0?s:0;
    const main=c,w=lineW(),l=netSegs(mx,my,w),al=q=>faded?FA:focus>=0&&q.line!==focus?.16:1;c=rc;
    const tl=focus>=0&&LN[focus][4]==='t';if(!inMode())drawTrams(mx,my,faded?.3:focus>=0?.25:1);
    if(tl){drawLines(l,w,.16);drawTrams(mx,my,1,focus)}
    else if(focus>=0){for(const[q,p]of l){c.globalAlpha=al(q);drawSeg(q,w,p)}c.globalAlpha=1;for(const[q,p]of l)if(q.line===focus)drawSeg(q,w*1.35,p)}
    else drawLines(l,inMode()?w*.8:w,faded?FA:0);
    if(!inMode())for(const[q,p]of l)if(q.st==='r'){c.globalAlpha=al(q);drawStars(q,w,p)}
    c.globalAlpha=1;if(reaching())drawReach(mx,my,w);if(inMode()&&sel.type==='mine'){drawMine(mx,my,w);if(MINE.woj>=0)drawWoj(mx,my)}c=main;
    nl={k,tx,ty,nk,mx,my,th:theme,sk:sketch,rough:s<dpr||!!sketch,whole:allIn(mx,my)};sketch=0;f=1;ox=oy=0;
  }else if(nlNew.length){if(faded||focus>=0||inMode()){nl=null;ask()}else addBuses()}
  rails.style.transform=`translate(${ox}px,${oy}px) scale(${f})`;return done;
}
const WQ=60,WT=[[-360,-240],[-360,-180],[-360,-120],[-360,-60],[-360,0],[-360,60],[-360,120],[-300,-300],[-300,-240],[-300,-180],[-300,-120],[-300,-60],[-300,0],[-300,60],[-300,120],[-240,-300],[-240,-240],[-240,-180],[-240,-120],[-240,-60],[-240,0],[-240,60],[-240,120],[-240,180],[-180,-360],[-180,-300],[-180,-240],[-180,-180],[-180,-120],[-180,-60],[-180,0],[-180,60],[-180,120],[-180,180],[-120,-360],[-120,-300],[-120,-240],[-120,-180],[-120,-120],[-120,-60],[-120,0],[-120,60],[-120,120],[-120,180],[-60,-360],[-60,-300],[-60,-240],[-60,-180],[-60,-120],[-60,-60],[-60,0],[-60,60],[-60,120],[-60,180],[-60,240],[0,-300],[0,-240],[0,-180],[0,-120],[0,-60],[0,0],[0,60],[0,120],[0,180],[0,240],[0,300],[60,-300],[60,-240],[60,-180],[60,-120],[60,-60],[60,0],[60,60],[60,120],[60,180],[60,240],[60,300],[120,-300],[120,-240],[120,-180],[120,-120],[120,-60],[120,0],[120,60],[120,120],[120,180],[120,240],[180,-300],[180,-240],[180,-180],[180,-120],[180,-60],[180,0],[180,60],[180,120],[180,180],[180,240],[180,300],[240,-300],[240,-240],[240,-180],[240,-120],[240,-60],[240,0],[240,60],[240,120],[240,180],[240,240],[240,300],[300,-180],[300,-120],[300,-60],[300,0],[300,60],[300,120],[300,180]],WM=new Map(),WASK=new Set(),WK=14;let W0=null;
// punkty zapisane jako przesunięcia; ścieżki w kilometrach, więc przy zmianie przybliżenia nie trzeba ich liczyć od nowa
function wodaPath(q,a,l,skip){
  const f=new Path2D(),run=(p,d,ring)=>{let x=0,y=0,u=1e9,v=1e9;const n=p.length;if(skip&&ring){let a0=1e9,a1=-1e9,b0=1e9,b1=-1e9;for(let i=0;i<n;i+=2){x+=p[i];y+=p[i+1];if(i){a0=Math.min(a0,x);a1=Math.max(a1,x);b0=Math.min(b0,y);b1=Math.max(b1,y)}}if((a1-a0+b1-b0)/q<skip*12)return;x=y=0}
    for(let i=0;i<n;i+=2){x+=p[i];y+=p[i+1];const X=x/q,Y=y/q;if(i&&skip&&i<n-2&&Math.abs(X-u)+Math.abs(Y-v)<skip)continue;if(i)d.lineTo(X,Y);else d.moveTo(X,Y);u=X;v=Y}if(ring)d.closePath()};
  for(const p of a)run(p,f,true);return{f,l:l.map(z=>{const d=new Path2D();for(const p of z)run(p,d,false);return d})}
}
self.onWoda=(n,[q,a,l])=>{if(n<0){let m=null;W0={far:wodaPath(q,a.filter(p=>p.length>16),l.slice(0,2),.45),get mid(){if(!m){m=wodaPath(q,a,l,0);a=l=null}return m}};idle(()=>idle(()=>W0.mid))}else{WM.set(n,wodaPath(q,a,l,0));if(WM.size>48){const x=(W/2-tx)/k-WQ/2,y=(H/2-ty)/k-WQ/2,d=i=>Math.hypot(WT[i][0]-x,WT[i][1]-y);const o=[...WM.keys()].sort((i,j)=>d(j)-d(i))[0];WM.delete(o);WASK.delete(o)}}blNew=true;ask()};
const WMIN=[0,1.6,5,26],wW=r=>[Math.min(5,1+.3*Math.sqrt(k)),Math.min(4,.45+.26*Math.sqrt(k)),Math.min(3,.3+.2*Math.sqrt(k)),Math.min(2.2,.2+.14*Math.sqrt(k))][r];
const LT=[[-360,-240],[-360,-180],[-360,-120],[-360,-60],[-360,0],[-360,60],[-360,120],[-300,-300],[-300,-240],[-300,-180],[-300,-120],[-300,-60],[-300,0],[-300,60],[-300,120],[-240,-300],[-240,-240],[-240,-180],[-240,-120],[-240,-60],[-240,0],[-240,60],[-240,120],[-240,180],[-180,-360],[-180,-300],[-180,-240],[-180,-180],[-180,-120],[-180,-60],[-180,0],[-180,60],[-180,120],[-180,180],[-120,-360],[-120,-300],[-120,-240],[-120,-180],[-120,-120],[-120,-60],[-120,0],[-120,60],[-120,120],[-120,180],[-60,-360],[-60,-300],[-60,-240],[-60,-180],[-60,-120],[-60,-60],[-60,0],[-60,60],[-60,120],[-60,180],[-60,240],[0,-300],[0,-240],[0,-180],[0,-120],[0,-60],[0,0],[0,60],[0,120],[0,180],[0,240],[0,300],[60,-300],[60,-240],[60,-180],[60,-120],[60,-60],[60,0],[60,60],[60,120],[60,180],[60,240],[60,300],[120,-300],[120,-240],[120,-180],[120,-120],[120,-60],[120,0],[120,60],[120,120],[120,180],[120,240],[180,-300],[180,-240],[180,-180],[180,-120],[180,-60],[180,0],[180,60],[180,120],[180,180],[180,240],[180,300],[240,-300],[240,-240],[240,-180],[240,-120],[240,-60],[240,0],[240,60],[240,120],[240,180],[240,240],[240,300],[300,-180],[300,-120],[300,-60],[300,0],[300,60],[300,120],[300,180]],LM=new Map(),LASK=new Set(),LK=16;let L0=null,NL=null;
self.onLas=(n,D)=>{const q=D[0];if(n<0)L0={c:D[1].map(([x,y,a])=>{let m=null,f=null,z=null;return{x,y,get far(){return f||(f=wodaPath(q,a.filter(p=>p.length>24),[],.8).f)},get mid(){return m||(m=wodaPath(q,a,[],0).f)},get szkic(){return z||(z=wodaPath(q,a,[],.3).f)}}}),p:wodaPath(q,D[2],[],0).f,n:wodaPath(q,D[3],[],0).f};
  else{let a=D[1],m=null,z=null;const o={f:wodaPath(q,a,[],0).f,p:wodaPath(200,D[2],[],0).f,get mid(){return m||(m=wodaPath(q,a,[],.09).f)},get szkic(){return z||(z=wodaPath(q,a,[],.18).f)}};LM.set(n,o);idle(()=>{o.mid;idle(()=>{o.szkic;a=null})});if(LM.size>30){const x=(W/2-tx)/k-WQ/2,y=(H/2-ty)/k-WQ/2,d=i=>Math.hypot(LT[i][0]-x,LT[i][1]-y),o=[...LM.keys()].sort((i,j)=>d(j)-d(i))[0];LM.delete(o);LASK.delete(o)}}blNew=true;ask()};
self.onNazwyLas=J=>{NL=J;nwP=null;ask()};
// granice województw: tylko odcinki wspólne dla dwóch województw, pocięte na kawałki, żeby po zbliżeniu rysować same widoczne
let GR=null;const LOT=[];
function granice(){
  const n=new Map(),K=(x,y)=>(x+60000)*2e5+y+60000,R=[];for(const[,rs]of self.WOJ)for(const d of rs){const p=[];let x=0,y=0;for(let i=0;i<d.length;i+=2){x+=d[i];y+=d[i+1];p.push([x,y,K(x,y)])}const a=p[0],z=p[p.length-1];if(a[2]!==z[2])p.push(a);R.push(p)}
  const id=(a,b)=>a[2]<b[2]?a[2]+'_'+b[2]:b[2]+'_'+a[2],o=[];for(const p of R)for(let i=1;i<p.length;i++){const q=id(p[i-1],p[i]);n.set(q,(n.get(q)||0)+1)}
  for(const p of R){let l=null;const end=()=>{if(l&&l.length>1){const f=new Path2D(),b=[1e9,1e9,-1e9,-1e9];l.forEach(([x,y],i)=>{x/=100;y/=100;i?f.lineTo(x,y):f.moveTo(x,y);b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],y);b[2]=Math.max(b[2],x);b[3]=Math.max(b[3],y)});o.push([f,b])}l=null};
    for(let i=1;i<p.length;i++){const q=id(p[i-1],p[i]);if(n.get(q)!==2||p[i][2]===p[i-1][2]){if(p[i][2]!==p[i-1][2])end();continue}n.set(q,0);if(!l)l=[p[i-1]];l.push(p[i]);if(l.length>40){end()}}end()}
  GR=o;blNew=true;nwP=null;ask();
}
function drawGranice(c,mx,my,s){
  const x0=(-mx-tx)/k,y0=(-my-ty)/k,x1=(W+mx-tx)/k,y1=(H+my-ty)/k,on=b=>b[2]>=x0&&b[0]<=x1&&b[3]>=y0&&b[1]<=y1;
  if(show.lt&&k>=14&&LOT.length){c.save();c.setTransform(s*k,0,0,s*k,(mx+tx)*s,(my+ty)*s);c.lineJoin='round';for(const q of LOT){if(q.x<x0-4||q.x>x1+4||q.y<y0-4||q.y>y1+4)continue;const p=q.p||(q.p=q.d.map((l,i)=>wodaPath(200,i?[]:l,i?[l]:[],0)));c.fillStyle=c.strokeStyle=theme.plyta;c.fill(p[0].f);c.lineWidth=Math.max(.022,.6/k);c.stroke(p[2].l[0]);c.strokeStyle=theme.pas;c.lineWidth=Math.max(.05,1.6/k);c.stroke(p[1].l[0])}c.restore()}
  if(!show.g||!GR)return;c.save();c.setTransform(s*k,0,0,s*k,(mx+tx)*s,(my+ty)*s);c.strokeStyle=theme.gr;c.lineWidth=(k<3?1.1:k<12?1.5:2)/k;c.setLineDash([(k<3?5:9)/k,(k<3?3:5)/k]);c.lineJoin='round';for(const[f,b]of GR)if(on(b))c.stroke(f);c.restore();
}
// lotniska: ikonka z samolotem pod stacjami, więc nigdy nie zasłania kropki
const PLANE=new Path2D('M0-7.2C.8-7.2 1.2-6 1.2-4.8V-2L7 1.9V3.5L1.2 1.7V4.7L3 6.1V7.2L0 6.4-3 7.2V6.1L-1.2 4.7V1.7L-7 3.5V1.9L-1.2-2V-4.8C-1.2-6-.8-7.2 0-7.2Z');
let lotA=0,lotOn=[];
function drawLot(step){
  lotOn=[];const go=show.lt&&LOT.length&&k>=2.2&&!inMode()&&!reaching()?1:0;if(lotA!==go)lotA=go>lotA?Math.min(1,lotA+step):Math.max(0,lotA-step);if(!lotA)return false;
  const r=k<6?8:10.5;for(let i=0;i<LOT.length;i++){const q=LOT[i],x=X(q.x),y=Y(q.y);if(x<-30||y<-30||x>W+30||y>H+30)continue;lotOn.push([i,x,y,r]);
    c.globalAlpha=lotA;c.beginPath();c.arc(x,y,r,0,7);c.fillStyle=theme.lot;c.strokeStyle=theme.bg;c.lineWidth=3;c.stroke();c.fill();if(sel&&sel.type==='port'&&sel.id===i){c.beginPath();c.arc(x,y,r+4.5,0,7);c.strokeStyle='#dc241f';c.stroke()}
    c.save();c.translate(x,y);c.rotate(Math.PI/4);c.scale(r/11,r/11);c.fillStyle=theme.bg;c.fill(PLANE);c.restore()}
  c.globalAlpha=1;return lotA!==go;
}
const lotName=q=>/^Lotnisko/.test(q.n)?q.n:'Lotnisko '+q.n;
// przystanki do 1,2 km od terminalu, kolej najpierw; gdy nic nie ma, najbliższa stacja kolejowa
function lotStops(i){
  const q=LOT[i],o=[],seen=new Set(),runs=v=>ST[v][0]&&ST[v][3]&1&&!mateOf.has(v)&&(!T||T.at[v]&&T.at[v].length||HUB.has(v));for(let v=0;v<ST.length;v++){const s=ST[v],d=Math.hypot(s[1]-q.u,s[2]-q.v);if(d<1.2&&runs(v))o.push([v,d,isTram(v)?1:isFx(v)?2:0])}
  const by=o.filter(q=>q[1]<.45),l=(by.length?by:o).sort((a,b)=>a[2]-b[2]||a[1]-b[1]).filter(([v])=>{const n=ST[v][0].replace(/ \(końcowy\)$/,'');return!seen.has(n)&&seen.add(n)}).slice(0,by.length?6:3);if(l.length)return{l,far:false};
  let b=null;for(const v of low){if(isFx(v)||!runs(v))continue;const d=Math.hypot(ST[v][1]-q.u,ST[v][2]-q.v);if(!b||d<b[1])b=[v,d,0]}return{l:b?[b]:[],far:true};
}
const lotPacks=i=>{const q=LOT[i],a=(Math.floor(q.u/4)+100)*200+Math.floor(q.v/4)+100;return PK.filter(p=>!p.bad&&!(p.geo&&p.rj)&&p.has.has(a))};
function lotCard(q){
  const L=LOT[q.id],miss=lotPacks(q.id);if(miss.length&&!q.asked){q.asked=true;packLoad(miss,true).then(()=>{if(sel===q)again()})}
  const wait=miss.some(p=>!p.bad),{l,far}=lotStops(q.id),going=route.stops.some(v=>v!=null),m=l[0]&&l[0][0];let h=`<h2>${esc(lotName(L))}</h2><p>Lotnisko pasażerskie, kod ${L.c}</p>`;
  if(m!=null&&!(wait&&far))h+=`<div class="act">${going?`<button class="main" data-add="${m}">Dodaj do trasy</button>`:`<button class="main" data-to="${m}">Trasa na lotnisko</button><button data-from="${m}">Trasa z lotniska</button>`}</div>`;
  if(wait)return h+'<p role="status">Wczytuję przystanki…</p>';if(!l.length)return h;
  const ic=d=>`<svg viewBox="-7 -7 14 14" aria-hidden="true"><path fill-rule="evenodd" d="${d}"/></svg>`;
  return h+(far?`<p>Przy terminalu nie znam żadnego przystanku. Najbliższa stacja, ${kmText(l[0][1]*1.2)} km stąd:</p>`:'<h3 class="pkh" id="pkh">Przystanki:</h3>')+`<ul class="pk"${far?'':' aria-labelledby="pkh"'}>${l.map(([v])=>{const f=isFx(v)&&!HUB.has(v),t=isFx(v)?f?co(v)[0]:'autobusy dalekobieżne':isTram(v)?stopWord(v):'kolej';
    return`<li><button data-st="${v}"><i${f?` class="${co(v)[2]}"`:''}>${f?ic(COACHD):isFx(v)||isBus(v)?ic(BUSD):TRI}</i><span>${esc(ST[v][0])}<small>${t}</small></span><b aria-hidden="true">›</b></button></li>`}).join('')}</ul>`;
}
function openLot(i){open({type:'port',id:i});const q=LOT[i];if(k<30||Math.abs(X(q.x)-W/2)>W/2||Math.abs(Y(q.y)-H/2)>H/2)fly(Math.max(k,40),q.x,q.y)}
self.onSzczegoly=()=>{if(LOT.length||!self.LOTN)return;for(const[n,c,x,y,u,v,...d]of self.LOTN)LOT.push({n,c,x,y,u,v,d,key:fold(n+' '+c)});blNew=true;nwP=null;ask()};
function drawForest(c,mx,my,s,mov){
  if(!show.z||!L0)return;c.save();c.setTransform(s*k,0,0,s*k,(mx+tx)*s,(my+ty)*s);
  const x0=(-mx-tx)/k,y0=(-my-ty)/k,x1=(W+mx-tx)/k,y1=(H+my-ty)/k,out=(a,b,q)=>a+q<x0||a>x1||b+q<y0||b>y1,rough=()=>{c.fillStyle=theme.las;for(const o of L0.c)if(!out(o.x,o.y,2*WQ))c.fill(k<3?o.far:mov&&k<11?o.szkic:o.mid);if(k>=LK){c.fillStyle=theme.park;c.fill(L0.p)}};
  if(k<LK)rough();else{const on=[];let miss=false;for(let i=0;i<LT.length;i++){const[a,b]=LT[i];if(out(a,b,WQ))continue;const o=LM.get(i);if(o)on.push([a,b,o]);else miss=true}
    if(miss){c.save();c.beginPath();c.rect(x0,y0,x1-x0,y1-y0);for(const[a,b]of on)c.rect(a,b,WQ,WQ);c.clip('evenodd');rough();c.restore()}
    c.fillStyle=theme.las;for(const q of on)c.fill(mov&&k<34?q[2].szkic:k<(mov?110:34)?q[2].mid:q[2].f);c.fillStyle=theme.park;for(const q of on)c.fill(q[2].p)}
  if(k>=2.5){c.strokeStyle=theme.np;c.lineWidth=(k<12?1:1.6)/k;c.lineJoin='round';c.stroke(L0.n)}c.restore();
}
function askForest(){
  if(!show.z||!L0||k<LK*.75)return;const m=k<30?0:.3,x0=(-W*m-tx)/k,y0=(-H*m-ty)/k,x1=(W*(1+m)-tx)/k,y1=(H*(1+m)-ty)/k;
  for(let i=0;i<LT.length;i++){const[a,b]=LT[i];if(a+WQ<x0||a>x1||b+WQ<y0||b>y1||LASK.has(i))continue;LASK.add(i);const u=`las/${i}.js`;script(u).then(()=>loads.delete(u),()=>setTimeout(()=>LASK.delete(i),15000))}
}
function drawWater(c,mx,my,s,mov){
  if(!show.w||!W0)return;const put=o=>{c.fill(o.f);o.l.forEach((d,r)=>{if(k>=WMIN[r]){c.lineWidth=wW(r)/k;c.stroke(d)}})};
  c.save();c.setTransform(s*k,0,0,s*k,(mx+tx)*s,(my+ty)*s);c.fillStyle=c.strokeStyle=theme.water;c.lineCap=c.lineJoin='round';
  if(k<WK){put(k<3?W0.far:W0.mid);c.restore();return}
  const x0=(-mx-tx)/k,y0=(-my-ty)/k,x1=(W+mx-tx)/k,y1=(H+my-ty)/k,on=[];
  for(let i=0;i<WT.length;i++){const[a,b]=WT[i];if(a+WQ<x0||a>x1||b+WQ<y0||b>y1)continue;const o=WM.get(i);if(o)on.push([a,b,o])}
  c.save();c.beginPath();c.rect(x0,y0,x1-x0,y1-y0);for(const[a,b]of on)c.rect(a,b,WQ,WQ);c.clip('evenodd');put(W0.mid);c.restore();for(const q of on)put(q[2]);c.restore();
}
let NW=null,nwP=null;const nwG=[];const nwA=new Map(),nwW=new Map();self.onNazwy=J=>{NW=J;nwP=null;ask()};
// Układ nazw liczymy z zapasem wokół ekranu i trzymamy, aż mapa odjedzie albo zmieni się przybliżenie; przy zbliżaniu najwyżej 6 razy na sekundę.
function nwPlan(pts){
  const big=W<700?12:13,F=`italic 500 ${big}px ${FONT}`;c.font=F;const width=n=>{const q=n+big+fontVer;let w=nwW.get(q);if(!w)nwW.set(q,w=c.measureText(n).width);return w};
  const G=new Map(),put=(a,b,e,f)=>{const z=[a,b,e,f];for(let x=a>>6;x<=e>>6;x++)for(let y=b>>6;y<=f>>6;y++){const q=x*4096+y,l=G.get(q);l?l.push(z):G.set(q,[z])}},want=[],M=170;
  const hit=(x,y,r)=>{for(let i=(x-r)>>6;i<=(x+r)>>6;i++)for(let j=(y-r)>>6;j<=(y+r)>>6;j++){const l=G.get(i*4096+j);if(l)for(const b of l)if(x+r>b[0]&&x-r<b[2]&&y+r>b[1]&&y-r<b[3])return true}return false};
  for(const[,b]of labels)put(b[0]-3,b[1]-1,b[2]+3,b[3]+1);for(const[,x,y,r]of pts)put(x-r-2,y-r-2,x+r+2,y+r+2);
  const x0=(-M-tx)/k,x1=(W+M-tx)/k,y0=(-40-ty)/k,y1=(H+40-ty)/k;
  const take=(id,n,wx,wy,a,lake,oy=0)=>{if(wx<x0||wx>x1||wy<y0||wy>y1)return;const x=X(wx),y=Y(wy)+oy,w=width(n)*(lake>2?1.12:1),A=a*Math.PI/180,dx=Math.cos(A),dy=Math.sin(A),m=Math.ceil(w/13),R=[];
    for(let i=0;i<=m;i++){const t=(i/m-.5)*w,u=x+dx*t,v=y+dy*t;if(hit(u,v,7))return;R.push(u,v)}
    for(let i=0;i<R.length;i+=2)put(R[i]-16,R[i+1]-16,R[i]+16,R[i+1]+16);want.push([id,n,wx,wy,dx,dy,lake,oy]);return true};for(const[,x,y,r]of lotOn)put(x-r-2,y-r-2,x+r+2,y+r+2);
  if(show.lt&&lotA&&k>=5)LOT.forEach((q,i)=>{const r=k<6?8:10.5;take('p'+i,q.n,q.x,q.y,0,4,r+10)||take('p'+i,q.n,q.x,q.y,0,4,-r-10)});
  if(show.g&&GR&&self.WOJN&&k>=1.3&&k<14)self.WOJN.forEach(([n,p],i)=>{const was=nwG[i]||0;for(let j=-1;j<p.length/2;j++){const q=j<0?was:j;if(take('w'+i,n,p[2*q],p[2*q+1],0,3)){nwG[i]=q;break}}});
  const water=show.wn&&show.w&&NW,parks=show.wn&&show.z&&NL;
  if(water)for(let i=0;i<NW.j.length;i++){const q=NW.j[i];if(k>=q[3]&&(!q[4]||k<q[4]))take('j'+i,q[0],q[1],q[2],0,1)}
  if(parks)for(let i=0;i<NL.length;i++){const q=NL[i];if(k>=q[3])take('l'+i,q[0],q[1],q[2],0,2)}
  let li=-1;while(water&&li+1<NW.lv.length&&NW.lv[li+1]<=k)li++;
  if(li>=0){const r=NW.r[li];for(let i=0;i<r.length;i+=4)take(li+'r'+i,NW.n[r[i]],r[i+1]/20,r[i+2]/20,r[i+3],0)}
  nwP={want,k,tx,ty,W,H,F,t:performance.now(),n:labels.length,q:pts.length};
}
function waterNames(pts,step,now){
  if(!(show.wn&&(NW&&show.w||NL&&show.z)||show.g&&GR||show.lt&&LOT.length)){nwA.clear();nwP=null;return false}
  const p=nwP,far=!p||p.W!==W||p.H!==H,zoomed=!far&&p.k!==k,gone=!far&&(Math.abs(p.tx-tx)>70||Math.abs(p.ty-ty)>30),wait=!far&&now-p.t<160;let mv=false;
  if(far||!wait&&(zoomed||gone||p.n!==labels.length||p.q!==pts.length))nwPlan(pts);else if(wait&&(zoomed||p.n!==labels.length))mv=true;
  c.font=nwP.F;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=3;c.strokeStyle=theme.bg;const old=nwA.size?new Set(nwA.keys()):null;
  const F0=nwP.F,F1=F0.replace('italic 500','600');let F2=F0;for(const[id,n,wx,wy,dx,dy,lake,oy]of nwP.want){const f=lake>2?F1:F0;if(f!==F2)c.font=F2=f;let a=nwA.get(id);if(a==null)a=0;else old.delete(id);if(a<1){a=Math.min(1,a+step);if(a<1)mv=true;nwA.set(id,a)}
    const x=X(wx),y=Y(wy)+oy;if(x<-90||y<-20||x>W+90||y>H+20)continue;
    c.globalAlpha=a;c.setTransform(dpr*dx,dpr*dy,-dpr*dy,dpr*dx,x*dpr,y*dpr);if(!lake)c.strokeText(n,0,0);c.fillStyle=lake===4?theme.lot:lake===3?theme.gname:lake===2?theme.lname:theme.wname;c.fillText(n,0,0)}
  if(old)for(const id of old)nwA.delete(id);
  c.setTransform(dpr,0,0,dpr,0,0);c.textAlign='left';c.globalAlpha=1;return mv;
}
function askWater(){ // w trakcie zbliżania też, żeby brzegi były gotowe na czas
  if(!show.w||!W0||k<WK*.75)return;const m=k<30?0:.3,x0=(-W*m-tx)/k,y0=(-H*m-ty)/k,x1=(W*(1+m)-tx)/k,y1=(H*(1+m)-ty)/k;
  for(let i=0;i<WT.length;i++){const[a,b]=WT[i];if(a+WQ<x0||a>x1||b+WQ<y0||b>y1||WASK.has(i))continue;WASK.add(i);const u=`woda/${i}.js`;script(u).then(()=>loads.delete(u),()=>setTimeout(()=>WASK.delete(i),15000))}
}
const glow=$('glow'),gc=glow.getContext('2d'),GM=.3;let gl=null;
function drawGlow(){
  const mx=W*GM,my=H*GM;let f=gl?k/gl.k:0,ox=gl?tx-gl.tx*f:0,oy=gl?ty-gl.ty*f:0;
  const same=gl&&gl.th===theme&&gl.W===W&&gl.H===H,moving=busy(),still_=same&&f===1&&!ox&&!oy&&!gl.rough;
  const covers=ox-mx*f<=0&&oy-my*f<=0&&ox+(W+mx)*f>=W&&oy+(H+my)*f>=H;
  if(!still_&&(!same||!moving||f>3||f<.45||!covers&&!gl.whole)){
    // w ruchu szkic, po zatrzymaniu dokładnie
    const s=moving?Math.min(dpr,.75):Math.min(dpr,1.5,Math.max(1,Math.sqrt(12e6/((W+2*mx)*(H+2*my))))),gw=Math.ceil((W+2*mx)*s),gh=Math.ceil((H+2*my)*s);
    if(glow.width!==gw||glow.height!==gh){glow.width=gw;glow.height=gh}
    if(!same){glow.style.cssText=`left:${-mx}px;top:${-my}px;width:${W+2*mx}px;height:${H+2*my}px;transform-origin:${mx}px ${my}px`}
    gc.setTransform(s,0,0,s,mx*s,my*s);gc.clearRect(-mx,-my,W+2*mx,H+2*my);gc.lineJoin='round';gc.strokeStyle=theme.glow;
    const bp=new Path2D();
    for(const q of BW){const r=q.filter(p=>p[2]*k>(moving?1.5:.4));r.forEach((p,i)=>i?bp.lineTo(X(p[0]),Y(p[1])):bp.moveTo(X(p[0]),Y(p[1])));bp.closePath()}
    for(const[w,a]of moving?[[16,.09],[6,.17],[1.4,.4]]:[[22,.05],[14,.06],[8,.08],[4,.12],[1.2,.4]]){gc.lineWidth=w;gc.globalAlpha=a;gc.stroke(bp)}
    gc.globalAlpha=1;
    // cała Polska mieści się w obrazku: przy oddalaniu nie ma czego dorysowywać
    gl={k,tx,ty,W,H,th:theme,rough:moving,whole:X(EXT[0])>-mx&&X(EXT[2])<W+mx&&Y(EXT[1])>-my&&Y(EXT[3])<H+my};f=1;ox=oy=0;
  }
  glow.style.transform=`translate(${ox}px,${oy}px) scale(${f})`;
}
// Podpisy: każdy napis z obwódką rysujemy raz na małym obrazku (po kilkanaście na stronę), potem tylko go przesuwamy.
const PW=1024,PH=384;let spr=new Map(),pages=[],ax=0,ay=0,akey='';
// Zapełniona strona już się nie zmieni, więc zamieniamy ją w gotowy obraz: rysuje się szybciej niż z płótna.
function freeze(q){if(!self.createImageBitmap)return;createImageBitmap(q).then(b=>{for(const s of spr.values())if(s[4]===q)s[4]=b}).catch(()=>{})}
// Napisy najbliższych poziomów przybliżenia robimy po kilka, gdy mapa stoi.
const PMAX=36;let ahead=0;const idle=self.requestIdleCallback?f=>requestIdleCallback(f,{timeout:1500}):f=>setTimeout(f,60);
function prepare(){
  if(ahead||!plan)return;const top=k*6,list=[];for(const i of around(W*.5,H*.5))if(ST[i][0]&&plan.at[i]>=0&&plan.at[i]<=top&&!spr.has(i))list.push(i);
  if(!list.length||spr.size>1500||pages.length>=PMAX)return;const cx=W/2,cy=H/2,far=i=>Math.hypot(X(ST[i][1])-cx,Y(ST[i][2])-cy);list.sort((x,y)=>(plan.at[x]-plan.at[y])||far(x)-far(y));
  const step=()=>{ahead=0;if(busy()){return}const t=performance.now();while(list.length&&performance.now()-t<5&&spr.size<=1500&&pages.length<PMAX)sprite(list.shift());if(list.length&&spr.size<=1500&&pages.length<PMAX)ahead=idle(step)||1};
  ahead=idle(step)||1;
}
function sprite(i){
  let s=spr.get(i);if(s)return s;
  const h=Math.ceil((i<21?28:26)*dpr),w=Math.min(PW,Math.ceil((wid(i)+10)*dpr));
  if(ax+w>PW){ax=0;ay+=h+3}
  if(!pages.length||ay+h>PH){if(pages.length)freeze(pages[pages.length-1]);const q=document.createElement('canvas');q.width=PW;q.height=PH;pages.push(q);ax=ay=0}
  const q=pages[pages.length-1],g=q.getContext('2d');
  g.setTransform(dpr,0,0,dpr,ax,ay);g.font=fontOf(i);g.textBaseline='middle';g.lineJoin='round';g.lineWidth=4;
  g.strokeStyle=theme.bg;g.strokeText(lbl(i),5,h/dpr/2);g.fillStyle=LV.has(i)||ST[i][3]&1&&!isTram(i)?theme.ink:theme.soft;g.fillText(lbl(i),5,h/dpr/2);
  s=[ax,ay,w,h,q];spr.set(i,s);ax+=w+2;return s;
}
function freshSprites(){
  const key=[dpr,theme.bg,W<700].join();
  if(key!==akey||!plan.fresh||pages.length>(busy()?PMAX+30:PMAX+8)){akey=key;plan.fresh=true;spr=new Map();pages=[];ax=ay=0}
}
const busy=()=>rolling||flying||gliding||ptr.size>0;
function draw(){
  if(!isFinite(k+tx+ty)){halt();fit()} // zepsute położenie mapy nigdy nie może zostać na ekranie
  c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);c.globalAlpha=1;
  const w=lineW(),focus=sel&&sel.type==='line'?sel.id:-1,R=sel&&sel.hl||null;
  if(busy())mvT=performance.now();drawGlow();drawBack(drawNet(!!R||reaching()||inMode(),focus));c.globalAlpha=1;
  const lotMv=drawLot(still?1:Math.min(60,performance.now()-lastT)/220);
  // stacje i podpisy: o widoczności decyduje tylko przybliżenie, więc przy przesuwaniu nic nie znika
  if(R)drawRoute(R,w);const live=inMode()&&sel.type==='live';if(live&&LIVE.hl)drawRoute(LIVE.hl,w);
  const fkey=R||focus;
  if(!plan||plan.focus!==fkey||plan.kFit!==kFit)plan=!R&&focus<0&&whole&&whole.kFit===kFit?Object.assign(whole,{focus:fkey}):{focus:fkey,kFit,...planLabels(R?roots(R.set):focus>=0?roots((lineSegs[focus]||[]).flatMap(s=>s.stops)):null,R?R.ends.map(miejsce):[])};if(!R&&focus<0)whole=plan;
  const now=performance.now(),dt=Math.min(60,now-lastT),stepA=still?1:dt/220;lastT=now;let moving=lotMv;
  const pts=[],z=k/kFit,ring=new Set(!sel?[]:sel.type==='station'||sel.type==='rel'||sel.type==='reach'?[sel.id]:sel.type==='route'?route.stops.filter(v=>v!=null).map(miejsce):sel.type==='mine'&&MINE.from!=null?[MINE.from]:[]);
  frameNo++;
  for(const i of visible(R,ring)){
    const s=ST[i];if(!s[0])continue;
    const x=X(s[1]),y=Y(s[2]),inPlan=plan.at[i]>=0;
    const must=ring.has(i),on=must||(R?inPlan&&(!R.hub||k>=plan.at[i]||k>=showAt(i)):(inMode()?modeShows(i):stationOn(i))&&inPlan&&k>=plan.dot[i]&&(!reaching()||REACH.t[i]<=REACH.lim)),lab=on&&(must||k>=plan.at[i]);
    if(x<-200||y<-40||x>W+200||y>H+40)continue;
    if(seen_[i]!==frameNo-1){dotA[i]=on?1:0;labA[i]=lab?1:0}seen_[i]=frameNo; // dopiero wchodzi na ekran: bez rozjaśniania
    const go=(A,t)=>{if(A[i]!==t){A[i]=t>A[i]?Math.min(t,A[i]+stepA):Math.max(t,A[i]-stepA);if(A[i]!==t)moving=true}};
    go(dotA,on?1:0);go(labA,lab?1:0);
    if(dotA[i]>0)pts.push([i,x,y,0]);
  }
  if(pts.some(q=>twin.has(q[0])))pts.sort((p,q)=>twin.has(q[0])-twin.has(p[0])); // kwadrat na wierzchu, nad kropką nieczynnej stacji
  for(let j=pts.length-1;j>=0;j--){
    const[i,x,y]=pts[j],f=ST[i][3],hub=isTram(i)?!isBus(i)&&lineCount[i]>5:lineCount[i]>2||i<48;
    const r=isBus(i)?(.8+w*.2)*(.5+.5*dotA[i]):isTram(i)?(1+w*(hub?.4:.3))*(.5+.5*dotA[i]):((hub?1.02:.72)*w+(hub?1.6:.9)+(i<21?Math.max(0,1-z/4):0))*(.5+.5*dotA[i]);
    if(isFx(i)||TOWN.has(i)){const bus_=!!HUB.get(i)||TOWN.has(i),q=Math.max(6.8,3.6+w*.8)*(.5+.5*dotA[i]);c.globalAlpha=dotA[i];c.beginPath();c.roundRect(x-q,y-q,2*q,2*q,q*.45);const hb=HUB.get(i)||TOWN.has(i),po=POL.has(i)||NEO.has(i),fc=hb?DWC:co(i)[1],off=isFx(i)&&!(f&1)&&!(hb&&FM.hub[i-FN].length>1);c.fillStyle=off?theme.bg:fc;c.strokeStyle=theme.bg;c.lineWidth=3;c.stroke();c.fill();c.strokeStyle=off?fc:theme.ring;c.lineWidth=off?2:1.2;c.stroke();c.save();c.translate(x,y);c.scale(q/6.6,q/6.6);c.fillStyle=off?fc:bus_?'#1d2433':po?'#fff':'#10220a';c.fill(bus_?BUSIC:COACH,'evenodd');c.restore();
      if(ring.has(i)){c.globalAlpha=1;c.beginPath();c.arc(x,y,q+6,0,7);c.strokeStyle='#dc241f';c.lineWidth=3;c.stroke()}pts[j][3]=q;continue}
    c.globalAlpha=dotA[i];c.beginPath();c.arc(x,y,live?r*.6:r,0,7);
    c.fillStyle=theme.bg;c.strokeStyle=f&1||f&8?theme.ring:theme.soft;c.lineWidth=Math.max(1.3,r*(hub?.42:.38));c.fill();c.stroke();
    if(ring.has(i)){c.globalAlpha=1;c.beginPath();c.arc(x,y,r+5,0,7);c.strokeStyle='#dc241f';c.lineWidth=3;c.stroke()}
    pts[j][3]=r;
  }
  if(live)drawLive();else hideLive();const mark=!live&&sel&&sel.type==='rel'&&sel.tr?livePos(sel.tr,secNow()):null,mx_=mark&&X(mark[0]),my_=mark&&Y(mark[1]);
  labels=[];const named=pts.filter(q=>labA[q[0]]>0),snap=busy()?v=>v:v=>Math.round(v*dpr)/dpr;freshSprites();
  for(let j=named.length-1;j>=0;j--){
    const[i,x,y,r]=named[j],s=sprite(i);
    let[ox,oy,tw,h]=box(i,plan.side[i]||0,r+4.5);
    if(mark){ // podpis ustępuje miejsca jadącemu pociągowi
      const hits=(a,b,e)=>mx_>x+a-e&&mx_<x+a+tw+e&&my_>y+b-h/2-e&&my_<y+b+h/2+e;
      if(hits(ox,oy,14))for(let o=0;o<8;o++){const q=box(i,o,r+4.5),a=x+q[0],b=y+q[1];if(!hits(q[0],q[1],14)&&!labels.some(([,z])=>z[0]<a+tw+3&&z[2]>a-3&&z[1]<b+h/2&&z[3]>b-h/2)&&!named.some(z=>z[0]!==i&&Math.abs(z[2]-b)<h/2+z[3]&&z[1]>a-z[3]&&z[1]<a+tw+z[3])){[ox,oy]=q;break}}
    }
    const lx=x+ox,ly=y+oy;
    c.globalAlpha=labA[i]*labA[i]*(3-2*labA[i]);c.drawImage(s[4],s[0],s[1],s[2],s[3],snap(lx-5),snap(ly-s[3]/dpr/2),s[2]/dpr,s[3]/dpr);
    labels.push([i,[lx,ly-h/2,lx+tw,ly+h/2]]);
  }
  if(mark){c.globalAlpha=1;trainMark(sel.tr,mark,mx_,my_,true,-1)} // pociąg zawsze na wierzchu, nad stacjami i podpisami
  if(!R&&!inMode()&&!reaching()&&waterNames(pts,stepA,now))moving=true;
  early();askWater();askForest();c.globalAlpha=1;drawn=pts;drawnSegs=null;if(moving)ask();else if(calmNow()){prepare();lookAround()}else if(!busy()&&!restT)restT=setTimeout(()=>{restT=0;ask()},REST+5)
}
// --- stały plan podpisów
// Każda stacja dostaje jedną stronę podpisu i jedno przybliżenie, od którego podpis już zostaje.
let plan=null,lastT=0;
const still=matchMedia('(prefers-reduced-motion:reduce)').matches,dotA=new Float32Array(NMAX),labA=new Float32Array(NMAX),seen_=new Int32Array(NMAX).fill(-9);let frameNo=0;
// Siatka przystanków co 8 km: zamiast przeglądać kilkanaście tysięcy kropek w każdej klatce, bierzemy tylko pola widoczne na ekranie.
const CELL=8,cellOf=(x,y)=>(Math.floor(x/CELL)+100)*400+Math.floor(y/CELL)+100,cells=new Map(),intoCell=i=>{const s=ST[i];if(!s[0])return;const q=cellOf(s[1],s[2]),l=cells.get(q);if(l)l.push(i);else cells.set(q,[i])};
for(let i=0;i<ST.length;i++)intoCell(i);
const N0=TM?TM.n:FN,low=[];for(let i=0;i<PN;i++)if(ST[i][0]&&!isTram(i))low.push(i);
function around(mx,my){const o=[],x0=Math.floor((-mx-tx)/k/CELL),x1=Math.floor((W+mx-tx)/k/CELL),y0=Math.floor((-my-ty)/k/CELL),y1=Math.floor((H+my-ty)/k/CELL);if((x1-x0+1)*(y1-y0+1)>900)return k<HUBK*.5?low:[...low];for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++){const l=cells.get((x+100)*400+y+100);if(l)for(const i of l)o.push(i)}return o.sort((a,b)=>a-b)}
function visible(R,ring){
  if(R){const o=new Set(roots(R.set));for(const v of ring)o.add(v);return[...o].sort((a,b)=>a-b)}
  if(plan.only){const o=new Set(plan.only);for(const v of ring)o.add(v);return[...o].sort((a,b)=>a-b)}
  const o=k<(farOn?12:24)?low:around(200,40);if(!ring.size||o!==low)return o;const add=[...ring].filter(v=>isTram(v));return add.length?[...low,...add]:low;
}
const fontOf=i=>i<21?`600 ${W<700?14:16}px ${FONT}`:i<48?`600 ${W<700?13:14}px ${FONT}`:`500 13px ${FONT}`;
let wkey='';const widths=new Float32Array(NMAX),wid=i=>{const q=(W<700?'m':'d')+fontVer;if(q!==wkey){wkey=q;widths.fill(0)}let w=widths[i];if(!w){c.font=fontOf(i);w=widths[i]=c.measureText(lbl(i)).width}return w};let fontVer=0,planId=0;
// prostokąt podpisu względem kropki: [lewa, środek w pionie, szerokość, wysokość]
function box(i,o,g){
  const w=wid(i),h=i<21?19:i<48?17:16,q=g*.72;
  switch(o){case 0:return[g,0,w,h];case 1:return[-g-w,0,w,h];case 2:return[-w/2,-g-h/2+2,w,h];case 3:return[-w/2,g+h/2-2,w,h];case 4:return[q,-q-h/2+3,w,h];case 5:return[q,q+h/2-3,w,h];case 6:return[-q-w,-q-h/2+3,w,h];default:return[-q-w,q+h/2-3,w,h]}
}
// kierunki torów wychodzących ze stacji (ok. 1,5 km dalej)
const wayS=new Map(),ways=v=>{let o=wayS.get(v);if(!o){o=[];for(const key of adj[v]){const a=Math.floor(key/1e5),p=[];rawPts(key,(x,y)=>p.push([x,y]));if(a!==v)p.reverse();const e=p.find(t=>Math.hypot(t[0]-p[0][0],t[1]-p[0][1])>1.5)||p[p.length-1];o.push(Math.atan2(e[1]-p[0][1],e[0]-p[0][0]))}wayS.set(v,o)}return o};
const SIDE=[0,Math.PI,-Math.PI/2,Math.PI/2,-.7,.7,-Math.PI+.7,Math.PI-.7];
// Ta sama nazwa tuż obok stacji kolei lub metra: przystanek podpisujemy dopiero z bardzo bliska.
const lateK=new Float32Array(NMAX),bareName=s=>s.toLowerCase().replace(/^(warszawa|metro) /,''),railBy=new Map(),stopBy=new Map(),railCell=new Map();
for(let i=0;i<PN;i++)if(ST[i][0]&&ST[i][3]&1&&!isTram(i)&&!(ST[i][3]&1056)){const n=bareName(ST[i][0]),l=railBy.get(n),q=cellOf(ST[i][1],ST[i][2]);if(l)l.push(i);else railBy.set(n,[i]);if(railCell.has(q))railCell.get(q).push(i);else railCell.set(q,[i])}
function setLate(from,to){
  const by=(i,l,m)=>l.some(j=>Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2])<m);
  for(let i=from;i<to;i++){
    if(isTram(i)?by(i,railBy.get(bareName(ST[i][0]))||[],.5):isFx(i)&&(()=>{for(const a of[-.5,.5])for(const b of[-.5,.5])if(by(i,railCell.get(cellOf(ST[i][1]+a,ST[i][2]+b))||[],.5))return true})())lateK[i]=isTram(i)?300:170;
    if(isTram(i)&&ST[i][0]){const l=stopBy.get(ST[i][0]);if(!l){stopBy.set(ST[i][0],[i]);continue}let d=.5;for(const j of l)d=Math.min(d,Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2]));if(d<.5)lateK[i]=Math.max(lateK[i],110/Math.max(d,.02));l.push(i)}
  }
}
setLate(0,PN);
let whole=null;
function planLabels(only,first){layAll();
  const lead=new Set(first),order=[...lead];first=[...order];const lv=[...LV.keys()].filter(i=>ST[i][0]).sort((a,b)=>showAt(a)-showAt(b));
  if(only)order.push(...[...only].filter(i=>ST[i][0]).sort((a,b)=>a-b));else{let u=0;for(let i=0;i<PN;i++)if(!isTram(i)&&!LV.has(i)){while(u<lv.length&&i>=48&&showAt(lv[u])<showAt(i))order.push(lv[u++]);order.push(i)}order.push(...lv.slice(u));for(let i=0;i<PN;i++)if(isTram(i))order.push(i);for(let i=PN;i<ST.length;i++)if(!TOWN.has(i))order.push(i)}
  // at = od jakiego przybliżenia podpis, dot = od jakiego kropka, -1 = nie ma w planie
  const at=new Float64Array(NMAX).fill(-1),dot=new Float64Array(NMAX).fill(Infinity),side=new Uint8Array(NMAX),put=[],PC=6,grid=new Map(),PD=4,GAP=10,DOT=6,mine=only?[...only].sort((a,b)=>a-b):null;
  const gk=(x,y)=>(Math.floor(x/PC)+200)*1000+Math.floor(y/PC)+200;
  const lowS=only?null:[...low].sort((a,b)=>showAt(a)-showAt(b));
  const step=n=>{
    const i=order[n];if(!ST[i][0]||(only?!only.has(i):ST[i][3]&32)||n>=first.length&&lead.has(i))return;
    const si=showAt(i),tw=only||LV.has(i)?null:twin.get(i),k0=only?0:tw!=null&&at[tw]>=0?Math.max(si,Math.min(40,at[tw])):si,sx=ST[i][1],sy=ST[i][2],placed=[];dot[i]=k0;
    const tm=isTram(i),K0=Math.max(k0,kMin),rx=420/K0,ry=60/K0,chk=q=>{const dx=sx-q.x,dy=sy-q.y;if(Math.abs(dx)*K0<420&&Math.abs(dy)*K0<60)placed.push([dx,dy,q])};
    if(rx>250||put.length<60)for(const q of put)chk(q);else for(let x=Math.floor((sx-rx)/PC);x<=Math.floor((sx+rx)/PC);x++)for(let y=Math.floor((sy-ry)/PC);y<=Math.floor((sy+ry)/PC);y++){const l=grid.get((x+200)*1000+y+200);if(l)for(const q of l)chk(q)}
    // kropki mniej ważnych stacji widoczne w tym samym czasie: podpis stara się ich nie zasłaniać
    const K=Math.max(k0,kFit),dots=[];
    const dx_=190/K,dy_=45/K,see=j=>{if(j===i)return;const dx=(ST[j][1]-sx)*K,dy=(ST[j][2]-sy)*K;if(Math.abs(dx)<190&&Math.abs(dy)<45)dots.push([dx,dy])};
    if(only){for(const j of mine)if(j>i)see(j)}
    else if(dx_>90){for(const j of lowS){if(showAt(j)>K*1.15)break;if((j>i||j>=FN)&&!(ST[j][3]&32))see(j)}}
    else for(let x=Math.floor((sx-dx_)/CELL);x<=Math.floor((sx+dx_)/CELL);x++)for(let y=Math.floor((sy-dy_)/CELL);y<=Math.floor((sy+dy_)/CELL);y++)for(const j of cells.get((x+100)*400+y+100)||[])if((j>i||!tm&&i<FN&&j>=FN)&&!(ST[j][3]&32)&&(!isTram(j)||K*1.15>=HUBK)&&showAt(j)<=K*1.15)see(j);
    let best=null;const PAD=!only&&(tm||isFx(i))?14:PD,bu=isBus(i);let AX=!only&&tm?bu?70:44:PAD,AY=!only&&tm?bu?26:18:0; // nazwy przystanków miejskich z większym odstępem, żeby nie zasłaniały mapy; kropki zostają wszystkie
    for(let tight=0;tight<2&&!best;tight++){if(tight){if(!AY)break;AX=PAD;AY=0} // bez miejsca na odstęp: nazwa dopiero z bliska
    for(let o=0;o<8;o++){
      const[ox,oy,w,h]=box(i,o,GAP);let need=tight?Math.max(k0,kMax*.5):k0;
      // zakres przybliżeń, w którym dwa prostokąty na siebie nachodzą
      const clash=(dx,dy,l1,r1,t1,b1,l2,r2,t2,b2)=>{
        let lo=0,hi=Infinity;
        let p=t2-b1,q=b2-t1; // p < d*k < q, najpierw w pionie, bo tam najczęściej się rozmijają
        if(dy<1e-6&&dy>-1e-6){if(p>=0||q<=0)return}else{const u=p/dy,v=q/dy;if(u<v){if(u>lo)lo=u;hi=v}else{if(v>lo)lo=v;hi=u}if(hi<=lo||hi<=need)return}
        p=l2-r1;q=r2-l1;if(dx<1e-6&&dx>-1e-6){if(p>=0||q<=0)return}else{const u=p/dx,v=q/dx;if(u<v){if(u>lo)lo=u;if(v<hi)hi=v}else{if(v>lo)lo=v;if(u<hi)hi=u}}
        if(hi>lo&&hi>need)need=hi;
      };
      for(const[dx,dy,q]of placed){
        const L=ox-PAD,R=ox+w+PAD,T=oy-h/2,B=oy+h/2;
        clash(dx,dy,L,R,T,B,-DOT,DOT,-DOT,DOT);
        if(q.b)clash(dx,dy,ox-AX,ox+w+AX,T-AY,B+AY,q.b[0],q.b[0]+q.b[2],q.b[1]-q.b[3]/2,q.b[1]+q.b[3]/2),clash(dx,dy,-DOT,DOT,-DOT,DOT,q.b[0],q.b[0]+q.b[2],q.b[1]-q.b[3]/2,q.b[1]+q.b[3]/2);
      }
      let cost=[0,.15,.35,.35,.3,.3,.45,.45][o];
      for(const t of ways(i)){const d=Math.abs(Math.atan2(Math.sin(t-SIDE[o]),Math.cos(t-SIDE[o])));cost+=Math.max(0,1-d/(o<2?.75:o<4?1.15:.7))}
      for(const[dx,dy]of dots)if(dx>ox-11&&dx<ox+w+11&&dy>oy-h/2-8&&dy<oy+h/2+8)cost+=1.2;
      if(!k0){const mid=(EXT[0]+EXT[2])/2,l=W/2+(sx-mid)*kFit+ox;if(l<4||l+w>W-4)cost+=4} // nie poza ekran na widoku całej Polski
      if(!k0&&need>kFit)cost+=3; // duże miasta podpisane od razu
      for(const[j,d]of near[i])if(d<.35){const t=Math.atan2(ST[j][2]-sy,ST[j][1]-sx);cost+=1.6*Math.max(0,1-Math.abs(Math.atan2(Math.sin(t-SIDE[o]),Math.cos(t-SIDE[o])))/1.5)}
      cost+=3*Math.log(Math.max(need,kFit)/Math.max(k0,kFit));
      if(need<kMax&&(!best||cost<best.cost))best={cost,need,o,b:[ox,oy,w,h]};
    }}
    if(best){at[i]=only?best.need:Math.max(best.need,lateK[i]);side[i]=best.o}else at[i]=Infinity;
    const e={x:sx,y:sy,b:best&&best.b},g=gk(sx,sy),l=grid.get(g);put.push(e);if(l)l.push(e);else grid.set(g,[e]);
  };
  // od razu tylko to, co widać przy obecnym przybliżeniu; reszta stacji po kawałku, a przystanki miejskie dopiero po zbliżeniu
  let n=0,on=false;const rail=low.length+first.length,id=only?0:++planId;while(n<order.length&&(only||n<rail&&showAt(order[n])<=k*2))step(n++);
  const go=()=>{on=false;if(id!==planId)return;const t=performance.now(),end=k>(farOn?12:30)?order.length:rail;while(n<end&&performance.now()-t<6)step(n++);if(n<end){on=true;setTimeout(go,busy()?60:3)}else ask()};
  const kick=()=>{if(!on&&n<(k>(farOn?12:30)?order.length:rail)){on=true;setTimeout(go,30)}},wait=from=>{for(let i=from;i<order.length;i++){const v=order[i];if(ST[v][0]&&!(ST[v][3]&32)){at[v]=Infinity;dot[v]=showAt(v)}}kick()};
  const more=(from,to)=>{const p=order.length;for(let i=from;i<to;i++)order.push(i);wait(p)};if(!only)wait(n);
  return{at,side,dot,only,more,kick};
}
let drawn=[],drawnSegs=[];

// --- trafienia
function pick(x,y,touch){
  if(reaching())return null;if(inMode()&&sel.type==='live')return pickLive(x,y,touch?22:14);
  let b=null,bd=touch?20:12;
  for(const[i,px,py]of drawn){const d=Math.hypot(px-x,py-y);if(d<bd){bd=d;b={type:'station',id:i}}}
  for(const[i,px,py]of lotOn){const d=Math.hypot(px-x,py-y);if(d<Math.max(b?0:touch?22:14,Math.min(bd,14)))b={type:'port',id:i},bd=d}
  if(b)return b;
  for(const[i,q]of labels)if(x>q[0]&&x<q[2]&&y>q[1]&&y<q[3])return{type:'station',id:i};
  bd=touch?14:7;
  if(inMode())return null;
  for(const[s,p]of drawnSegs||netSegs(0,0,lineW()))for(let i=1;i<p.length;i++){
    const[ax,ay]=p[i-1],[bx,by]=p[i],l=(bx-ax)**2+(by-ay)**2,t=l?Math.max(0,Math.min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/l)):0,d=Math.hypot(ax+(bx-ax)*t-x,ay+(by-ay)*t-y);
    if(d<bd){bd=d;b={type:'line',id:s.line}}
  }
  if(!b)for(const q of [...(tramA()>.3?tramE:[]),...PK.filter(p=>p.geo&&packA(p)>.7)])if(!(b&&q.near)&&inView(q.box))for(const e of q.l){if(!(x>X(e.box[0])-9&&x<X(e.box[2])+9&&y>Y(e.box[1])-9&&y<Y(e.box[3])+9))continue;
    for(let i=1;i<e.p.length;i++){const ax=X(e.p[i-1][0]),ay=Y(e.p[i-1][1]),bx=X(e.p[i][0]),by=Y(e.p[i][1]),l=(bx-ax)**2+(by-ay)**2,t=l?Math.max(0,Math.min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/l)):0,d=Math.hypot(ax+(bx-ax)*t-x,ay+(by-ay)*t-y);if(d<bd){bd=d;const n=edge.get(e.key).filter(l=>busL(l)?show.o:show.t);b=n.length>1?{type:'track',key:e.key}:{type:'line',id:n[0]}}}}
  return b;
}
// --- karta
const badge=l=>{const[no,,h]=LN[l],lt=['#EDB900','#F386A1','#EE7C0E','#84B817','#0098D4','#00A29A'].includes(h);return`<span class="no" style="background:${h};color:${lt?'#111':'#fff'}">${esc(no||(LN[l][4]==='w'?'wąsk.':'–'))}</span>`};
const between=s=>`${esc(ST[s.path[0]][0])} – ${esc(ST[s.path[s.path.length-1]][0])}`;
const near=ST.map(()=>[]),nearG=new Map(),ng=(x,y)=>(Math.floor(x/.6)+2000)*5000+Math.floor(y/.6)+2000; // (między przystankami miejskimi do 300 m)
// stacje tuż obok (do 600 m): na mapie trudno w nie trafić, a w trasie można między nimi przejść
function addNear(list){
  for(const p of list.filter(i=>ST[i][0]&&ST[i][3]&1).sort((p,q)=>ST[p][1]-ST[q][1])){const s=ST[p],gx=Math.floor(s[1]/.6),gy=Math.floor(s[2]/.6),tp=isTram(p);
    for(let x=gx-1;x<=gx+1;x++)for(let y=gy-1;y<=gy+1;y++)for(const q of nearG.get((x+2000)*5000+y+2000)||[]){const z=ST[q],d=Math.max(.001,Math.hypot(s[1]-z[1],s[2]-z[2]));if(d<(tp&&isTram(q)&&s[0]!==z[0]&&!(s[4]>=NTC&&z[4]>=NTC)?.3:.6)){near[p].push([q,d]);near[q].push([p,d])}}
    const g=ng(s[1],s[2]),l=nearG.get(g);if(l)l.push(p);else nearG.set(g,[p])}
}
addNear([...ST.keys()]);
const status=s=>STATUS[s.st]+(s.note?'. '+esc(NT[s.note]):'');
const kmText=d=>d<10?d.toFixed(1).replace('.',','):String(Math.round(d));
const FXB='<span class="fxb">FlixBus</span>',POB='<span class="pob">Polonus</span>',NEB='<span class="pob neb">Neobus</span>',fxB=v=>POL.has(v)?POB:NEO.has(v)?NEB:FXB;
const favShut=()=>{$('fav').open=false}; // lista ulubionych zwija się, gdy wchodzimy gdzie indziej
function open(q){
  layAll();  if(q)favShut();
  if(q&&q.type==='station'&&mateOf.has(q.id))q.id=miejsce(q.id);if(q&&q.type==='station'&&packsAt(q.id).length)packLoad(packsAt(q.id),true).then(()=>{if(sel===q)again()});
  if(sel&&sel.type==='route'&&q&&q.type!=='route')route.view={y:$('card').scrollTop,cam:[k,(W/2-tx)/k,(H/2-ty)/k]}; // żeby strzałka oddała trasę tak, jak była
  sel=q;const el=$('card');side();if(!q){el.hidden=true;ask();return}
  let h='<button id="x" aria-label="Zamknij">×</button>';
  if(q.type==='route'){h=routeCard();q.hl=route.result}
  else if(q.type==='rel')h=relCard(q);
  else if(q.type==='port')h+=lotCard(q);
  else if(q.type==='track')h+=`<h2>${edge.get(q.key).every(busL)?'Trasa autobusów':edge.get(q.key).some(busL)?'Trasa tramwajów i autobusów':'Tory tramwajowe'}, ${esc(CT[ST[q.key%1e5][4]][0])}</h2><p>${esc(ST[Math.floor(q.key/1e5)][0])} – ${esc(ST[q.key%1e5][0])}. Jeżdżą tędy linie:</p><ul>${edge.get(q.key).map(l=>`<li><button data-line="${l}">${badge(l)}<span>${esc(LN[l][1])}</span></button></li>`).join('')}</ul>`;
  else if(q.type==='station'){
    const f=ST[q.id][3],by=new Map();for(const s of stSegs[q.id]){if(LN[s.line][4]==='z')continue;if(!by.has(s.line))by.set(s.line,[]);by.get(s.line).push(s)}
    const kind=f&1024?(f&32?`Zagraniczny przystanek ${FXB}, położenie poglądowe`:isDw(q.id)?'Dworzec autobusowy':HUB.has(q.id)?`Przystanek ${fxB(q.id)} i innych autobusów`:ST[q.id][6]?`Sezonowy przystanek ${FXB}`:`Przystanek ${fxB(q.id)}`):f&128?'Przystanek '+(f&256?'autobusowy':stopWord(q.id)==='tramwaj'?'tramwajowy':'tramwajowy i autobusowy')+(f&512&&CT[ST[q.id][4]][0]==='Warszawa'?', 2. strefa biletowa':'')+', '+(f&256&&!ST[q.id][4]?'ZTM ':'')+esc(CT[ST[q.id][4]][0]):f&64?'Stacja metra':f&32?'Zagraniczna stacja końcowa, położenie poglądowe':f&2?'Przejście graniczne':f&8?'Stacja w budowie':f&1?(T&&T.at[q.id]&&T.at[q.id].length&&departures(q.id,nowMin()-nowMin()%1440,1,1).some(x=>x[0]<nowMin()-nowMin()%1440+1440)?f&16?'Postój na żądanie':'':'Stacja czynna'+(f&16?', postój na żądanie':'')):'Stacja bez pociągów pasażerskich';
    const going=route.stops.some(v=>v!=null);if(q.up)h=`<div class="top"><button class="back" data-up="1" aria-label="Wróć: ${esc(q.up.name)}">←</button><span>${esc(q.up.name)}</span></div>`+h;
    h+=`<h2>${esc(ST[q.id][0])}</h2>${kind||f&4?`<p>${[kind,f&4?'Położenie przybliżone':''].filter(Boolean).join('. ')}</p>`:''}<div class="act">${going?`<button class="main" data-add="${q.id}">Dodaj do trasy</button>`:`<button class="main" data-from="${q.id}">Trasa stąd</button><button data-to="${q.id}">Trasa tutaj</button>`}${T&&!(f&32)&&T.at[q.id]&&T.at[q.id].length?`<button data-reach="${q.id}">Dokąd dojadę <span class="new">nowe</span></button>`:''}</div>`;
    const by1=near[q.id].filter(([i])=>!(f&128&&isTram(i))&&!mateOf.has(i)).sort((p,r)=>p[1]-r[1]).filter(([i],n,l)=>!isTram(i)||l.findIndex(([j])=>isTram(j)&&ST[j][0]===ST[i][0])===n),by2=[...by1.filter(([i])=>!isTram(i)),...by1.filter(([i])=>isTram(i)).slice(0,4)];
    const nb=by2.length?`<h3>Tuż obok</h3><div class="act nb">${by2.map(([i])=>`<button data-st="${i}">${esc(ST[i][0])}${isTram(i)||isFx(i)?`${isFx(i)?HUB.has(i)?'':' '+fxB(i):` <small>${stopWord(i)}</small>`}`:''}</button>`).join('')}</div>`:'',rl=relList(q,nb);
    h+=rl.includes(nb)?rl:rl+nb;
    h+=`<details class="rail"${by.size?'':' hidden'}><summary>${f&256?'Linie autobusowe':f&128?stopWord(q.id)==='tramwaj'?'Linie tramwajowe':'Linie tramwajowe i autobusowe':f&64?'Linie metra':'Tory kolejowe'} (${by.size})</summary><ul>`;
    for(const[l,ss]of by)h+=`<li><button data-line="${l}">${badge(l)}<span>${esc(LN[l][1])}</span></button>${f&128?'':ss.map(s=>`<p>${ss.length>1?between(s)+': '+status(s):status(s)}</p>`).join('')}</li>`;
    h+='</ul></details>';
  }else{
    const ss=lineSegs[q.id]||[],L=LN[q.id];
    h+=`<h2>${L[4]==='t'?(L[6]?'Autobus'+(L[0]?' '+esc(L[0]):''):L[0]?'Tramwaj '+esc(L[0]):'Tramwaje')+', '+esc(CT[L[5]][0]):L[4]==='m'?'Metro '+esc(L[0]):L[0]?(isNaN(L[0])?esc(L[0]):'Linia '+esc(L[0])):L[4]==='l'?'Łączniki torów':L[4]==='z'?'Za granicę':L[4]?'Kolej wąskotorowa':'Linia poza wykazem PLK'}</h2><p>${esc(L[1])}, ok. ${L[3]} km na mapie</p><ul>`;
    if(L[4]==='t')h+=ss.map((s,n)=>`${n?'<li><p>Wariant trasy:</p></li>':''}`+s.path.map(v=>`<li><button data-st="${v}">${esc(ST[v][0])}</button></li>`).join('')).join('');
    else for(const s of ss)h+=`<li><button data-seg="${segs.indexOf(s)}">${between(s)}</button><p>${status(s)}</p></li>`;
    h+='</ul>';
  }
  if(!q.up&&['station','port','line','track'].includes(q.type)&&route.stops.some(v=>v!=null))h='<div class="top"><button class="back" data-back="1" aria-label="Wróć do trasy">←</button><span>Wróć do trasy</span></div>'+h;
  el.innerHTML=h;el.hidden=!h;el.scrollTop=0;ask();
}
const stZoom=i=>isBus(i)?240:isTram(i)?130:isFx(i)?120:kFit*9;
// skąd przyszliśmy, klikając przystanek na karcie: strzałka u góry wraca do tamtej karty, z tym samym przewinięciem i widokiem mapy
function upFrom(){
  if(!sel||!['station','rel','line','track','port'].includes(sel.type))return;let n=0;for(let u=sel.up;u;u=u.up)if(++n>20){u.up=undefined;break}
  const{type,id,key,t,past,all,more,kind,ag,back,up}=sel,h=document.querySelector('#card h2');return{type,id,key,t,past,all,more,kind,ag,back,up,name:type==='station'?ST[id][0]:h?h.textContent:'',scroll:$('card').scrollTop,cam:[k,(W/2-tx)/k,(H/2-ty)/k]};
}
// ze stacji klikniętej przy otwartej trasie: ta sama trasa, przewinięcie i widok mapy
function backToRoute(){const v=route.view;route.view=null;showRoute(!v);if(v){$('card').scrollTop=v.y;fly(...v.cam)}}
// inny wariant trasy: jeśli nie mieści się na ekranie, pokaż go w całości
function relFit(){const b=sel.hl.legs[0].parts.map(p=>p.box),f=[Math.min(...b.map(q=>q[0])),Math.min(...b.map(q=>q[1])),Math.max(...b.map(q=>q[2])),Math.max(...b.map(q=>q[3]))],[l,t,rr,m]=room();if(X(f[0])<l||X(f[2])>W-rr||Y(f[1])<t||Y(f[3])>H-m)frame(f)}
function goUp(){const u=sel.up;if(!u)return;open(u);$('card').scrollTop=u.scroll;fly(...u.cam);const b=document.querySelector('#card .back')||$('x');if(b)b.focus({preventScroll:true})}
const again=()=>{const s=$('card').scrollTop;open(sel);$('card').scrollTop=s}; // odśwież kartę bez przewijania
$('card').addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(b.id==='x'){if(sel&&sel.type!=='route'&&route.result)backToRoute();else{open(null);cv.focus()}}
  else if(d.from!=null||d.to!=null){const s={...sel},y=$('card').scrollTop,cam=[k,(W/2-tx)/k,(H/2-ty)/k];startRoute(d.from!=null?[+d.from,null]:[null,+d.to]);route.home={s,y,cam};homeBtn()}
  else if(d.add!=null){const e=route.stops.indexOf(null);if(e>=0)route.stops[e]=+d.add;else route.stops.push(+d.add);showRoute(true)}
  else if(d.back)backToRoute();
  else if(d.mine){if(!b.disabled){mineFromRoute(route.result);b.disabled=true;b.textContent='Dodano do przejazdów'}}
  else if(d.reach)enterReach(+d.reach);
  else if(d.train){const p=sel.tr&&livePos(sel.tr,secNow());if(sel.near){sel.near=false;frameHl()}else if(p){sel.near=true;toTrain(p)}nearBtn(b)}
  else if(d.rel){const back=sel.type==='station'?{up:sel.up,all:sel.all,more:sel.more,kind:sel.kind,ag:sel.ag,scroll:$('card').scrollTop,cam:[k,(W/2-tx)/k,(H/2-ty)/k]}:null;open({type:'rel',id:+d.of,key:d.rel,t:d.t?+d.t:null,to:d.end?+d.end:null,back});const b=sel.hl.legs[0].parts.map(p=>p.box);frame([Math.min(...b.map(q=>q[0])),Math.min(...b.map(q=>q[1])),Math.max(...b.map(q=>q[2])),Math.max(...b.map(q=>q[3]))])}
  else if(d.home){const f=sel.back||{};open({type:'station',id:+d.home,up:f.up,all:f.all,more:f.more,kind:f.kind,ag:f.ag});$('card').scrollTop=f.scroll||0;const i=+d.home,s=ST[i],q=f.cam;if(q&&Math.abs(s[1]-q[1])*q[0]<W/2&&Math.abs(s[2]-q[2])*q[0]<H/2)fly(...q);else fly(stZoom(i),s[1],s[2])}
  else if(d.kind!=null){sel.kind=d.kind;if(sel.ag!=null&&!relations(sel.id).some(x=>passes(sel,x.runs[0])))sel.ag=null;again();const f=document.querySelector(`[data-kind="${d.kind}"]`);if(f)f.focus()}
  else if(d.pick){const w=sel.hlOf;sel.t=+d.pick;sel.to=+d.end;again();if(sel.near){sel.near=false;again()}if(sel.hlOf!==w)relFit()}
  else if(d.more){sel.more=true;again()}
  else if(d.next){route.at=route.next.at;route.opt='fast';showRoute(true)}
  else if(d.early||d.later){if(d.early){const o=earlier();route.opt=route.result.key;if(o){route.at=route.by?o.arr:o.dep;if(!route.by){const l=options(route.stops,o.dep),q=l&&(choose(l,route.opt)||l[0]);if(!q||q.dep!==o.dep)route.at=o.seek}}else route.late=true}else{const R=route.result;route.opt=R.key;const n=later();if(n==null)route.late='po';else route.at=n}showRoute(false);const g=$('card').querySelector(d.early?'[data-early]':'[data-later]');if(g)g.focus()}
  else if(d.all){sel.all=true;again()}
  else if(d.opt){route.opt=d.opt;showRoute(true)}
  else if(d.rails){route.rails=true;showRoute(true)}
  else if(d.up)goUp();
  else if(d.st!=null){open({type:'station',id:+d.st,up:upFrom()});fly(Math.max(k,isBus(+d.st)?240:isTram(+d.st)?110:60),ST[+d.st][1],ST[+d.st][2])}
  else if(d.line!=null)open({type:'line',id:+d.line});
  else if(d.seg)frame(segs[+d.seg].box);
});

$('card').addEventListener('change',e=>{if(e.target.id==='ag'){sel.ag=e.target.value===''?null:isTram(sel.id)?e.target.value:+e.target.value;again();$('ag').focus()}});

// --- trasa po torach
// Szukamy najkrótszej drogi po torach, po których jeżdżą pociągi. Ostry zawrót na stacji kosztuje jak 12 km, żeby trasa nie skakała tam i z powrotem.
const route={stops:[null,null],result:null,opt:'fast',rails:false,at:null};
const runs=s=>s.st==='a'||s.st==='r'&&/^Pociągi kursują/.test(NT[s.note]);
let net=null;
function buildNet(){
  net=ST.map(()=>[]);const E=new Map();
  for(const s of segs)if(LN[s.line][4]!=='t')s.path.forEach((v,i)=>{if(!i)return;const u=s.path[i-1],key=Math.min(u,v)*1e5+Math.max(u,v);if(!E.has(key))E.set(key,[]);E.get(key).push(s)});
  for(const[key,ss]of E){
    const u=Math.floor(key/1e5),v=key%1e5,p=shape.get(key);let len=0;for(let i=1;i<p.length;i++)len+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);
    const dir=q=>{const e=q.find(t=>Math.hypot(t[0]-q[0][0],t[1]-q[0][1])>.4)||q[q.length-1],d=Math.hypot(e[0]-q[0][0],e[1]-q[0][1])||1;return[(e[0]-q[0][0])/d,(e[1]-q[0][1])/d]};
    const slow=ss.every(s=>LN[s.line][4]==='w'); // wąskotorówki tylko wtedy, gdy nie ma innej drogi
    const a=dir(p),b=dir([...p].reverse()),ok=ss.some(runs),use=ok?ss.filter(runs):ss;
    net[u].push({to:v,len,ok,slow,use,key,out:a,back:b});net[v].push({to:u,len,ok,slow,use,key,out:b,back:a});
  }
  near.forEach((l,u)=>{for(const[v,d]of l)if(!isTram(u)&&!isTram(v))net[u].push({to:v,len:d,ok:true,walk:true,use:[],out:null,back:null})});
}
function find(a,b,all){
  if(!net)buildNet();
  const best=new Map(),heap=[],put=x=>{let i=heap.push(x)-1;while(i){const p=i-1>>1;if(heap[p].c<=x.c)break;heap[i]=heap[p];i=p}heap[i]=x};
  const take=()=>{const r=heap[0],x=heap.pop();if(heap.length){let i=0;for(;;){let m=2*i+1;if(m>=heap.length)break;if(m+1<heap.length&&heap[m+1].c<heap[m].c)m++;if(heap[m].c>=x.c)break;heap[i]=heap[m];i=m}heap[i]=x}return r};
  put({c:0,v:a,e:null,from:null});
  while(heap.length){
    const x=take(),id=x.v+'|'+(x.from?x.from.v:'')+(x.e&&x.e.walk?'w':'');if(best.has(id))continue;best.set(id,1);
    if(x.v===b){const r=[];for(let y=x;y.from;y=y.from)r.push({e:y.e,u:y.from.v,v:y.v});return r.reverse()}
    for(const e of net[x.v]){
      if(!e.ok&&!all)continue;let c=x.c+(e.walk?15+e.len:e.len*(e.ok?1:4)*(e.slow?4:1));
      if(x.e&&x.e.back&&e.out&&x.e.len>.6&&e.len>.6){const t=x.e.back[0]*e.out[0]+x.e.back[1]*e.out[1];if(t>.5)c+=12} // tory wychodzą w tę samą stronę = zawrót
      put({c,v:e.to,e,from:x});
    }
  }
  return null;
}
// łączymy kolejne odcinki w jak najdłuższe fragmenty jednej linii
function group(path){
  const out=[];
  for(let i=0;i<path.length;){
    const p=path[i];if(p.e.walk){out.push({walk:true,km:p.e.len,min:walkMin(p.e.len),ids:[p.u,p.v],edges:[]});i++;continue}
    let pick=null,n=0;for(const s of p.e.use){let j=i;while(j<path.length&&!path[j].e.walk&&path[j].e.ok===p.e.ok&&path[j].e.use.some(t=>t.line===s.line))j++;if(j-i>n){n=j-i;pick=s}}
    const part=path.slice(i,i+n),bad=p.e.ok?null:pick;
    out.push({line:pick.line,bad,ids:[p.u,...part.map(q=>q.v)],col:LN[pick.line][2],edges:part.map(q=>({key:q.e.key,u:q.u,v:q.v})),km:part.reduce((t,q)=>t+q.e.len,0),
      stop:v=>part.some(q=>(q.u===v||q.v===v)&&q.e.use.some(s=>s.line===pick.line&&s.stops.includes(v)))});i+=n;
  }
  return out;
}
function solveRails(){
  const st=route.stops.filter(v=>v!=null);route.result=null;route.fail=null;if(st.length<2||route.stops.includes(null))return;
  const legs=[],set=new Set(st);
  for(let i=1;i<st.length;i++){
    if(st[i]===st[i-1]){legs.push({a:st[i-1],b:st[i],parts:[],km:0});continue}
    let p=find(st[i-1],st[i],false),closed=false;if(!p){p=find(st[i-1],st[i],true);closed=!!p}
    if(!p){route.fail=[st[i-1],st[i]];return}
    const parts=group(p);for(const g of parts)for(const v of g.ids)if(ST[v][0]&&(ST[v][3]&1||g.bad))set.add(v);
    legs.push({a:st[i-1],b:st[i],parts,closed,km:parts.reduce((t,g)=>t+g.km,0)});
  }
  route.result={rails:true,legs,set,ends:[...new Set(st)],km:legs.reduce((t,l)=>t+l.km,0)};
}

// --- połączenia z rozkładu
// Pierwsza wersja nie zna godzin: liczy się sam czas jazdy, a przesiąść się można na każdy pociąg, który staje na danej stacji.
// Połączenia: [przewoźnik, oznaczenie, autobus, przebieg, pociągów w zwykły dzień, dni w okresie, nazwa, [[jazda, postój, jazda, ...] w minutach]]
const COL={IC:'#EE7C0E',PR:'#DC241F',KM:'#0B8A3C',KD:'#EDB900',KS:'#2456E6',KW:'#B0207A',KML:'#0098D4',LKA:'#A08A3C',SKM:'#A30D2E',SKMT:'#00A29A',AR:'#84B817',WKD:'#F386A1',RJ:'#B26300'},METRO={M1:'#1F4FD8',M2:'#D0202E'};
const IC={EIC:'#767676',EIP:'#13265C',EC:'#80601C',TLK:'#B57BEA'}; // pociągi PKP Intercity z własnym kolorem, reszta jak IC
let T=null;
const walkMin=d=>Math.max(1,Math.round(d*15)),colAg=g=>T.ag[g[0]][2]?T.ag[g[0]][2]:T.ag[g[0]][0]==='METRO'?METRO[g[1]]:T.ag[g[0]][0]==='IC'&&IC[g[1]]||COL[T.ag[g[0]][0]]||'#7C8590';
const cssCol=h=>h===IC.EIP?'var(--eip)':h; // granat na ciemnym tle musi być jaśniejszy
const onDark={[IC.EIP]:'#5B78D6','#A30D2E':'#D94A68'};
const pill=(t,h)=>`<span class="no" style="background:${cssCol(h)};color:${['#B57BEA','#EDB900','#F386A1','#EE7C0E','#84B817','#0098D4','#00A29A',FXC].includes(h)?'#111':'#fff'}">${esc(t)}</span>`;
const minText=m=>{m=Math.round(m);return m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+m%60+' min':'')};
const day=s=>+s.slice(6)+'.'+s.slice(4,6)+'.'+s.slice(0,4);
const edgeKey=(u,v)=>Math.min(u,v)*1e5+Math.max(u,v),lens=new Map();
function edgeLen(u,v){
  const key=edgeKey(u,v);let l=lens.get(key);if(l!=null)return l;const far=DATA.far[Math.min(u,v)+','+Math.max(u,v)],p=shape.get(key);l=0;
  if(far)l=far;else if(p)for(let i=1;i<p.length;i++)l+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);else l=1.2*Math.hypot(ST[u][1]-ST[v][1],ST[u][2]-ST[v][2]);
  lens.set(key,l);return l;
}
// dalekobieżne: FlixBus oraz PKP Intercity (IC, TLK, EIC, EIP, EC), Leo Express i RegioJet
const express=g=>['IC','LEO','RJ','FLIX','POLONUS','NEOBUS'].includes(self.RJ.ag[g[0]][0]);
// --- czas. Minuty liczymy od północy pierwszego dnia rozkładu, zawsze według czasu polskiego.
const utcDay=s=>Date.UTC(+s.slice(0,4),+s.slice(4,6)-1,+s.slice(6)),plF=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Warsaw',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',hourCycle:'h23'});
const nowMin=()=>{const p={};for(const x of plF.formatToParts(new Date()))p[x.type]=+x.value;return(Date.UTC(p.year,p.month-1,p.day)-T.utc)/6e4+p.hour*60+p.minute};
// poza okresem rozkładu bierzemy ten sam dzień tygodnia z najbliższego tygodnia, który w nim jest
const realDay=d=>d<0?d+7*Math.ceil(-d/7):d>=T.len?d-7*Math.ceil((d-T.len+1)/7):d;
const dayOf=t=>Math.floor(t/1440),two=n=>String(n).padStart(2,'0'),hm=t=>{const m=((t%1440)+1440)%1440;return two(Math.floor(m/60))+':'+two(m%60)};
const dayName=t=>{const d=dayOf(t)-dayOf(nowMin());if(!d)return'';if(d===1)return'jutro';const x=new Date(T.utc+dayOf(t)*864e5);return x.getUTCDate()+'.'+two(x.getUTCMonth()+1)};
const hmDay=t=>{const n=dayName(t);return hm(t)+(n?` (${n})`:'')};
const isoOf=t=>new Date(T.utc+t*6e4).toISOString().slice(0,16);
// Każda część (kolej, tramwaje jednego miasta, FlixBus, paczka autobusowa) ma własny pas odjazdów (slot). Szukanie trasy zagląda tylko do pasów,
// do których przystanków w ogóle dotarło, a nowa część dokleja się do gotowego rozkładu.
const SLOTS={rail:0,flix:1+NTC,pack:2+NTC,n:2+NTC+PK.length};
// Łącznice między liniami: pociąg omija stację węzłową, więc trasa nie dojeżdża do niej i nie wraca. SKR = przez jakie stacje prowadzą tam odcinki sieci (dla przejazdów).
const SKR=new Map(),via=(u,v)=>{const l=SKR.get(edgeKey(u,v));return!l||edge.has(edgeKey(u,v))?[v]:(l[0]===u?l:[...l].reverse()).slice(1)};
function useTimetable(){
  if(T||!self.RJ)return;const J=self.RJ;
  for(const q in J.skr||{}){const[a,b]=q.split(',').map(Number),key=edgeKey(a,b);shape.fx.set(key,J.skr[q][0]);SKR.set(key,J.skr[q][1])}
  T={ag:J.ag,poc:J.poc,naz:J.naz,seq:[],at:ST.map(()=>[]),sl:new Array(NMAX),path:h=>h>=0?J.hops[h]:[...J.hops[-h-1]].reverse(),trip:{run:[],st:[],mask:[],nm:[]},range:[],runs:[],hopKm:[],ver:0,days:new Map(),od:J.od,do:J.do,rels:new Map(),utc:utcDay(J.od),len:(utcDay(J.do)-utcDay(J.od))/864e5+1};
  addRuns(0,()=>SLOTS.rail);
}
const atOf=v=>{const h=HUB.get(v),o=T.at[v].map(x=>[T.runs[Math.floor(x/1024)],x%1024]);if(h&&h[1].length){const has=new Set(o.map(x=>x[0]));for(const u of h[1])for(const[r,i]of atOf(u))if(!has.has(r)){has.add(r);o.push([r,i])}}return o}; // [przebieg, który to na nim przystanek]
function addRuns(g0,slotOf){
  const J=self.RJ,{seq,trip,at,hopKm}=T;
  for(let i=hopKm.length;i<J.hops.length;i++){const h=J.hops[i];let t=0;for(let n=1;n<h.length;n++)t+=edgeLen(h[n-1],h[n]);hopKm.push(t)}
  for(let i=seq.length;i<J.seq.length;i++){const s=J.seq[i],st=[T.path(s[0])[0]],km=[0];for(const h of s){const p=J.hops[h>=0?h:-h-1];st.push(h>=0?p[p.length-1]:p[0]);km.push(km[km.length-1]+hopKm[h>=0?h:-h-1])}seq.push({hops:s,st,km})}
  for(let g=g0;g<J.poc.length;g++){const p=J.poc[g],S=seq[p[3]],a=J.ag[p[0]][0],slot=slotOf(p),n0=trip.run.length,N=S.hops.length;
    for(let n=0;n<p[7].length;n++){const tm=p[7][n],arr=new Array(N+1),dep=new Array(N+1);arr[0]=dep[0]=0;let stop=0; // przyjazd i odjazd w minutach od startu
      for(let i=0;i<N;i++){arr[i+1]=dep[i]+tm[2*i];const w=tm[2*i+1]||0;stop|=w;dep[i+1]=arr[i+1]+w}
      const r={g,S,arr,dep:stop?dep:arr,slot,fl:0,bus:a==='BUS',fx:a==='FLIX',po:a==='POLONUS'||a==='NEOBUS',nb:a==='NEOBUS',first:!n,ex:express(p),prem:a==='IC'&&(p[1]==='EIP'||p[1]==='EIC'),dear:['LEO','RJ','FLIX','POLONUS','NEOBUS'].includes(a)||a==='IC'&&['EIP','EIC','EC'].includes(p[1]),occ:!!p[8]&&!p[2]&&!!p[6]&&!express(p)&&S.km[S.km.length-1]>200};
      r.fl=(r.ex?1:0)|(r.occ?2:0)|(r.fx?4:0)|(r.dear?8:0);const id=T.runs.push(r)-1;
      const q=p[9][n];if(q.length)r.trips=new Array(q.length/3);for(let i=0;i<q.length;i+=3){r.trips[i/3]=trip.run.length;trip.run.push(r);trip.st.push(q[i]);trip.mask.push(q[i+1]);trip.nm.push(q[i+2])}
      for(let i=0;i<S.st.length;i++)at[S.st[i]].push(id*1024+i)}
    p[7]=p[9]=null;
    for(const v of S.st){const l=T.sl[v];if(!l)T.sl[v]=[slot];else if(!l.includes(slot))l.push(slot)}
    const R=T.range[slot];if(R)R[1]=trip.run.length;else T.range[slot]=[n0,trip.run.length]}
  T.ver++;T.rels.clear();
}
// Rozkład tramwajów przychodzi osobnym plikiem: rozwijamy go do tej samej postaci co kolejowy.
self.onTrams=()=>cityRJ(self.TRJ,'TRAM');
const dig=(()=>{const m=new Uint8Array(128);[...'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'].forEach((c,i)=>m[c.charCodeAt(0)]=i);return m})();
function cityRJ(Q,kind,P){
  const J=self.RJ;if(!J||!Q||!TM||J[kind])return;J[kind]=true;const ag=J.ag.length,hop=new Map(),g0=J.poc.length;(P||MIA).g0=g0;(P||MIA).nr=Q.runs.length;const id=P?v=>v>=1e5?P.ids[v-1e5]:v:v=>v+TM.n;
  if(P)P.ag.forEach((n,i)=>J.ag.push(['BUS',n||'Autobus, '+P.name,busCol(P,i),P.ct,P.sub[i]]));else CT.slice(0,NTC).forEach((q,n)=>J.ag.push(['TRAM','Tramwaj, '+q[0],q[1],n,q[2]]));
  for(const[ci,no,n,q,pt]of Q.runs){
    const s=[];let u=id(q[0]);for(let i=1;i<q.length;i++){const v=id(q[i]),key=u*1e5+v;let h=hop.get(key);if(h==null){h=J.hops.length;J.hops.push([u,v]);hop.set(key,h)}s.push(h);u=v}
    J.seq.push(s);J.poc.push([ag+ci,no,0,J.seq.length-1,n,31,'',pt.map(p=>{const o=[];if(typeof p[0]==='string')for(let i=0;i<p[0].length;i++)o.push(dig[p[0].charCodeAt(i)],0);else for(const v of p[0])o.push(v,0);return o}),0,pt.map(p=>{const o=[];let t=0;for(let i=0;i<p[1].length;i+=2){t+=p[1][i];o.push(t,Q.masks[p[1][i+1]],0)}return o})]);
  }
  if(T)addRuns(g0,P?()=>SLOTS.pack+P.i:p=>1+p[0]-ag);if(!P)self.onRJ();
}
// FlixBus: przebieg tras i rozkład z osobnego pliku. fxL = linie do wyszukiwarki.
const fxL=new Map();
self.onFlix=()=>{
  const J=self.RJ,Q=self.FRJ;if(!J||!Q||!FM||J.FLIX)return;J.FLIX=true;const hop=new Map(),ag=J.ag.length,g0=J.poc.length;J.ag.push(['FLIX','FlixBus',FXC],['POLONUS','PKS Polonus',PLC],['NEOBUS','Neobus',NBC]);
  for(const k in Q.tracks){const[a,b]=k.split(',').map(Number);shape.fx.set(edgeKey(a,b),Q.tracks[k])} // kształt policzymy dopiero dla wybranej trasy
  for(const k in Q.km)DATA.far[k]=Q.km[k];
  for(const[z,l]of[Q.runs,Q.pol||[],Q.neo||[]].entries())for(const[no,n,q,pt]of l){
    const s=[];for(let i=1;i<q.length;i++){const key=q[i-1]*1e5+q[i];let h=hop.get(key);if(h==null){h=J.hops.length;J.hops.push([q[i-1],q[i]]);hop.set(key,h)}s.push(h)}
    J.seq.push(s);J.poc.push([ag+z,no,0,J.seq.length-1,n,31,'',pt.map(p=>p[0]),0,pt.map(p=>{const o=[];for(let i=0;i<p[1].length;i+=2)o.push(p[1][i],p[1][i+1],0);return o})]);
    let c=0;for(const p of pt)for(let i=1;i<p[1].length;i+=2)for(let m=p[1][i];m;m&=m-1)c++;
    const x=q[0],y=q[q.length-1],key=Math.min(x,y)+'|'+Math.max(x,y);if(!fxL.has(no))fxL.set(no,new Map());const m=fxL.get(no),e=m.get(key)||{key:z?[ag+z,no,0,key].join('|'):ag+'|'+no,c:0,q,po:z};e.c+=c;m.set(key,e);
  }
  if(T)addRuns(g0,()=>SLOTS.flix);self.onRJ();
};
self.onRJ=()=>{useTimetable();if(reaching()){solveReach(sel.id);showReach()}if(inMode()){if(sel.type==='live')liveStep();else mineDraw()}if(sel&&(sel.type==='station'||sel.type==='route'||sel.type==='port')){if(sel.type==='route')solve();const s=$('card').scrollTop;open(sel);$('card').scrollTop=s}};
// Odcinki wszystkich pociągów danego dnia, ułożone według minuty odjazdu.
const BIG=48;
// czy przystanek v leży w zasięgu paczki (do 1 km od jej przystanków); przed wczytaniem paczki wystarcza przybliżenie z listy pól
function packNear(p,v){
  if(isTram(v)&&(isBus(v)?ST[v][4]===p.ct:p.city>=0&&ST[v][4]===p.ct))return true;const s=ST[v];if(!s||s[3]&32||!p.has.has((Math.floor(s[1]/4)+100)*200+Math.floor(s[2]/4)+100))return false;if(!p.geo)return true;
  let o=p.near.get(v);if(o==null){o=false;for(const i of p.ids)if(Math.abs(ST[i][1]-s[1])<1&&Math.abs(ST[i][2]-s[2])<1){o=true;break}p.near.set(v,o)}return o;
}
function busUse(p,a,b){ // do kiedy (w minutach od wyjazdu) brać pod uwagę autobusy z tej paczki; 0 = wcale
  const x=packNear(p,a),y=packNear(p,b);if(x&&y)return 1e9;if(y)return b<BIG?0:1e9;return x&&a>=BIG?240:0;
}
const packsAt=v=>PK.filter(p=>!p.bad&&!(p.geo&&p.rj)&&packNear(p,v)),packsFor=st=>PK.filter(p=>!p.bad&&!(p.geo&&p.rj)&&st.some((b,i)=>i&&st[i-1]!==b&&busUse(p,st[i-1],b)>0));
// --- doczytywanie paczek
const loads=new Map(),script=src=>{let q=loads.get(src);if(!q){q=new Promise((ok,no)=>{const e=document.createElement('script');const v=self.V&&(V[src]||src.startsWith('bus/')&&V.bus);e.src=v?src+'?v='+v:src;e.async=true;e.onload=()=>{e.remove();ok()};e.onerror=()=>{e.remove();loads.delete(src);no(new Error(src))};document.head.append(e)});loads.set(src,q)}return q};
const packGeo={},packRJ={};self.onPack=(n,g)=>{packGeo[n]=g};self.onPackRJ=(n,g)=>{packRJ[n]=g};
const SAME=new Map(),DRAWN=new Map(); // DRAWN: ulica wspólna dla kilku paczek rysuje się raz, w sieci miejskiej
const turn=(q,u,v)=>{let x=Math.round(ST[u][1]*500),y=Math.round(ST[u][2]*500);const P=[],o=[];for(let i=0;i<q.length;i+=2)P.push([x+=q[i],y+=q[i+1]]);x=Math.round(ST[v][1]*500);y=Math.round(ST[v][2]*500);for(const[a,b]of P.reverse()){o.push(a-x,b-y);x=a;y=b}return o}; // przebieg zapisany w drugą stronę
// Układanie paczki dzieli się na kroki, żeby duże miasto nie zatrzymywało ruchu mapy; packDraw robi wszystkie naraz.
let laying=null;const layAll=()=>{const q=laying;if(q){while(!q.next().done);laying=null}};
function packDraw(p){layAll();laying=packSteps(p);layAll()}
function* packSteps(p){ // przystanki i trasy na mapę
  const G=packGeo[p.k];if(p.geo||!G)return;delete packGeo[p.k];const b=ST.length,l0=p.l0=LN.length,ids=p.ids=[],id=v=>v>=1e5?ids[v-1e5]:v;
  for(let n=0;n<G.st.length;n++){const s=G.st[n],own=s.length>4,key=own?s[4]*1e5+s[5]:p.i*1e5+n,i=SAME.get(key);if(i!=null){ids.push(i);continue}SAME.set(key,ST.length);ids.push(ST.length);if(shared.has(key)){const v=shared.get(key);mateOf.set(ST.length,v);HUB.get(v)[1].push(ST.length)}ST.push([s[0],s[1],s[2],385+(s[3]?512:0),own?PK[s[4]].ct:p.ct]);stSegs.push([]);adj.push([]);near.push([]);if(T)T.at.push([])}
  yield;const FK=new Set();if(G.fl){const f=new Set(G.fl);for(const[l,t]of G.segs)if(f.has(l))for(let i=1;i<t.length;i++)FK.add(edgeKey(id(t[i-1]),id(t[i])))}
  if(G.far){farOn=true;for(let i=0;i<G.far.length;i+=2)farK[ids[G.far[i]]]=G.far[i+1]}
  for(const l of G.lines)LN.push([l[0],l[1],busCol(p,l[3]),l[2],'t',p.ct,1,p.i]);
  for(const t of G.tracks){const u=id(t[0]),v=id(t[1]),key=edgeKey(u,v);if(edge.has(key))continue;const q=t.slice(2);TRK.set(key,u<v?q:turn(q,u,v))}
  yield;const list=G.segs.map(s=>[s[0]+l0,'a',0,s[1].map(id)]),has=new Set(),lost=new Set();for(let i=0;i<list.length;i+=25){addSegs(list.slice(i,i+25));yield}p.box=[1e9,1e9,-1e9,-1e9];let nn=0;
  for(const[,,,q]of list){if(!(++nn%40))yield;for(let i=1;i<q.length;i++){const key=edgeKey(q[i-1],q[i]);if(has.has(key))continue;has.add(key);const o=DRAWN.get(key);let t=o&&o[1];if(o){grow(p.box,t.box);if(p.city<0||o[0].city>=0)continue;lost.add(t)}else{t=new Track(key);t.far=FK.has(key);grow(p.box,t.box)}DRAWN.set(key,[p,t]);p.l.push(t)}}yield;if(lost.size)for(const x of PK)if(x!==p&&x.l.length)x.l=x.l.filter(t=>!lost.has(t));
  const own=[];for(let i=b;i<ST.length;i++){own.push(i);intoCell(i);lineCount[i]=new Set(stSegs[i].map(s=>s.line)).size}for(const[,,,q]of list)for(const v of q)if(v<b)lineCount[v]=new Set(stSegs[v].map(s=>s.line)).size;
  yield;addNear(own);yield;setLate(b,ST.length);if(G.local)p.local=G.local;p.geo=true;if(whole)whole.more(b,ST.length);nlNew.push(p);if(lost.size&&nl)nl.rough=true;ask();
}
function packTimes(p){if(p.rj||!p.geo||!T||!packRJ[p.k])return;cityRJ(packRJ[p.k],p.k,p);delete packRJ[p.k];p.rj=true;p.near.clear()}
const packLoad=(list,times)=>Promise.all(list.map(p=>Promise.all([p.geo||packGeo[p.k]||script(`bus/${p.k}.js`),times&&!p.rj&&script(`bus/${p.k}-rj.js`)]).then(()=>{packDraw(p);if(times)packTimes(p)},()=>{p.bad=true;setTimeout(()=>{p.bad=false},15000)})));
// po zatrzymaniu mapy: wczytaj to, co właśnie widać
// w trakcie zbliżania: plik miasta pobieramy, gdy tylko pojawi się na ekranie, i układamy na mapie jeszcze przed końcem ruchu
let earlyT=0;// jedna paczka na klatkę, najpierw miasto pod środkiem ekranu
const soonL=[],drawNext=()=>{const x=(W/2-tx)/k,y=(H/2-ty)/k,d=p=>Math.max(0,p.box[0]-x,x-p.box[2],p.box[1]-y,y-p.box[3])+(p.city>=0?0:5);soonL.sort((a,b)=>d(b)-d(a));const p=soonL.pop(),next=()=>{if(soonL.length)setTimeout(drawNext,busy()?70:20)};if(!p)return;p.soon=false;layAll();const g=laying=packSteps(p),go=()=>{if(laying===g){const t=performance.now();while(performance.now()-t<4)if(g.next().done){laying=null;break}if(laying)return void setTimeout(go,8)}next()};go()},drawSoon=p=>{if(p.soon||p.geo||laying&&!packGeo[p.k])return;p.soon=true;soonL.push(p);if(soonL.length===1&&!laying)setTimeout(drawNext,0)};
function early(){
  const n=performance.now();if(n<earlyT||!show.o||inMode())return;earlyT=n+100;
  for(const p of PK){if(p.geo||p.bad||!(k>(p.city>=0?6:p.far?5:15))||!inView(p.box,W*.2,H*.2))continue;if(packGeo[p.k]){if(k>(p.city>=0?10:p.far?7:24))drawSoon(p)}else if(!p.ask){p.ask=true;script(`bus/${p.k}.js`).then(()=>{earlyT=0;ask()},()=>{p.ask=false;p.bad=true;setTimeout(()=>{p.bad=false},15000)})}}
}
// po starcie, w wolnych chwilach: miasta od razu na mapę (najbliższe najpierw), okolice tylko do pamięci podręcznej przeglądarki
async function stock(){ // na wolnym urządzeniu tylko pobieramy, a układamy dopiero przy zbliżeniu
  let slow=0,done=0;  if(navigator.connection&&navigator.connection.saveData)return;const x=(W/2-tx)/k,y=(H/2-ty)/k,far=p=>Math.hypot((p.box[0]+p.box[2])/2-x,(p.box[1]+p.box[3])/2-y),l=[...PK].sort((a,b)=>(b.city>=0)-(a.city>=0)||(k<4?a.i-b.i:far(a)-far(b)));
  for(const p of l){if(p.geo||p.bad)continue;await calm();if(p.city<0||done>5){const e=document.createElement('link');e.rel='prefetch';e.as='script';e.href=`bus/${p.k}.js`;document.head.append(e);continue}
    try{await script(`bus/${p.k}.js`)}catch(e){continue}if(slow>1)continue;do await calm();while(busy());const t=performance.now();packDraw(p);done++;if(performance.now()-t>45)slow++}
}
for(const[n,s,x,y,z,pi,m]of self.MIASTA||[]){const p=PK[pi];if(!p||!TM)continue;const i=ST.length;SAME.set(pi*1e5+m,i);ST.push([s,x,y,385,p.ct]);stSegs.push([]);adj.push([]);near.push([]);lineCount.push(0);TOWN.set(i,n);LV.set(i,[z,n]);low.push(i);intoCell(i)}
addNear([...TOWN.keys()]);setLate(PN,ST.length);
for(const[i,[,n]]of LV)for(let j=0;j<FN;j++)if(ST[j][0]===n&&!(ST[j][3]&(1|128))&&Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2])<5)lateK[j]=110;
function lookAround(){
  if(whole)whole.kick();
  if(!show.o||inMode())return;const l=PK.filter(p=>!p.geo&&!p.bad&&k>(p.city>=0?17:p.far?8:30)&&inView(p.box));if(l.length)packLoad(l,false);
  if(reaching()&&k>=12&&T){const r=PK.filter(p=>!p.rj&&!p.bad&&k>17&&inView(p.box)&&reachNear(p));if(r.length)packLoad(r,true).then(()=>{if(reaching()&&r.some(p=>p.rj)){solveReach(sel.id);showReach()}})}
}
const reachNear=p=>{for(let i=0;i<PN;i++)if(REACH.t[i]<REACH.lim&&!(ST[i][3]&32)&&packNear(p,i))return true;return false};
const LRU=70;
function dayConns(d,slot){
  const rd=realDay(d),key=rd*100+slot;let o=T.days.get(key);if(o){T.days.delete(key);T.days.set(key,o);return o}
  const Q=T.trip,tr=[],MAX=4320,at=new Int32Array(MAX+2),R=T.range[slot];
  for(let i=R[0];i<R[1];i++)if(Q.mask[i]>>>rd&1&&Q.run[i].slot===slot){tr.push(i);const r=Q.run[i],s=Q.st[i],D=r.dep;for(let h=0,N=r.S.hops.length;h<N;h++)at[Math.min(MAX,s+D[h])+1]++}
  for(let m=0;m<=MAX;m++)at[m+1]+=at[m];
  const n=at[MAX+1],lt=new Int32Array(n),hp=new Int16Array(n),fr=new Uint16Array(n),to=new Uint16Array(n),ar=new Int16Array(n),fl=Uint8Array.from(tr,i=>Q.run[i].fl),pos=at.slice();
  tr.forEach((i,l)=>{const r=Q.run[i],s=Q.st[i],V=r.S.st;for(let h=0,N=r.S.hops.length;h<N;h++){const p=pos[Math.min(MAX,s+r.dep[h])]++;lt[p]=l;hp[p]=h;fr[p]=V[h];to[p]=V[h+1];ar[p]=s+r.arr[h+1]}});
  o={tr,at,lt,hp,fr,to,ar,fl,MAX};T.days.set(key,o);if(T.days.size>LRU)T.days.delete(T.days.keys().next().value);return o;
}
// Dłuższe dojścia (między stacjami kolejowymi i przystankami FlixBusa) bierzemy pod uwagę tylko wtedy, gdy bez nich nie ma połączenia.
const REACH={id:-1,lim:120,t:null,edges:[],key:''},reaching=()=>!!sel&&sel.type==='reach';
// Najkrótszy czas od wyjazdu do każdej stacji i każdego odcinka toru, dla wyjazdów w ciągu najbliższej doby.
function solveReach(id){
  farKm=0;const MAXR=480,t0=Math.floor(nowMin()),H=self.RJ.hops.length,x0=new Float32Array(2*H),x1=new Float32Array(2*H).fill(1e9),kd=new Uint8Array(2*H),t=new Float32Array(NMAX).fill(1e9),E=new Map();t[id]=0;for(const[u,d]of near[id])t[u]=walkMin(d);
  const kind=r=>r.fx?1:r.bus?3:T.ag[T.poc[r.g][0]][0]==='TRAM'?2:0;
  profile(id,t0,t0+1440+MAXR,{dur:MAXR,last:t0+1440,hop:(h,a,b,r)=>{const i=h>=0?2*h:-2*h-1;if(b<x1[i]){x1[i]=b;x0[i]=a;kd[i]=kind(r)}},arr:(u,ta,s)=>{if(ta-s<t[u])t[u]=ta-s}});
  for(let i=0;i<2*H;i++){
    if(x1[i]>1e8||x0[i]>MAXR)continue;const p=T.path(i&1?-(i+1)/2:i/2),L=[0];for(let n=1;n<p.length;n++)L.push(L[n-1]+edgeLen(p[n-1],p[n]));const all=L[L.length-1]||1;
    for(let n=1;n<p.length;n++){if((ST[p[n]][3]|ST[p[n-1]][3])&32)continue;const v=x0[i]+(x1[i]-x0[i])*L[n]/all,key=edgeKey(p[n-1],p[n]),e=E.get(key);if(!e)E.set(key,[v,kd[i],key]);else{if(v<e[0])e[0]=v;if(kd[i]<e[1])e[1]=kd[i]}}
  }
  REACH.id=id;REACH.t=t;REACH.edges=[...E.values()].sort((a,b)=>a[0]-b[0]).map(([v,kd,key])=>{const a=Math.floor(key/1e5),b=key%1e5,p=shape.get(key)||[[ST[a][1],ST[a][2],1e9],[ST[b][1],ST[b][2],1e9]],x=[1e9,1e9,-1e9,-1e9];for(const q of p){x[0]=Math.min(x[0],q[0]);x[1]=Math.min(x[1],q[1]);x[2]=Math.max(x[2],q[0]);x[3]=Math.max(x[3],q[1])}return{v,kd,p,box:x}});
}
function drawReach(mx,my,w){
  const P=[0,1,2,3].map(()=>new Path2D()),on=[true,true,k>=6,k>=12];
  for(const e of REACH.edges){if(e.v>REACH.lim)break;if(!on[e.kd]||!inView(e.box,mx,my))continue;const p=e.p,d=P[e.kd];d.moveTo(X(p[0][0]),Y(p[0][1]));for(let i=1;i<p.length;i++)if(i===p.length-1||p[i][2]*k>=fine())d.lineTo(X(p[i][0]),Y(p[i][1]))}
  const W_=[w*1.35,Math.max(2,w*.7),Math.max(1.6,tramW()*1.4),Math.max(1.2,busW()*1.2)];c.lineCap=c.lineJoin='round';c.globalAlpha=1;
  for(const n of[3,2,1,0]){if(!n){c.strokeStyle=theme.bg;c.lineWidth=W_[0]+3;c.stroke(P[0])}c.strokeStyle=theme===THEMES.dark?'#35C6FF':'#00A6E8';c.lineWidth=W_[n];c.globalAlpha=n===3?.75:1;c.stroke(P[n])}
  c.globalAlpha=1;
}
const reachText=m=>minText(m)+' od wyjazdu';
function showReach(){const r=$('rr');REACH.lim=+r.value;REACH.key=REACH.id+'|'+REACH.lim;$('rv').textContent=reachText(REACH.lim);r.setAttribute('aria-valuetext',reachText(REACH.lim));r.style.setProperty('--p',(REACH.lim-r.min)/(r.max-r.min)*100+'%');ask()}
function frameReach(outOnly){
  const b=[1e9,1e9,-1e9,-1e9],add=v=>{b[0]=Math.min(b[0],ST[v][1]);b[1]=Math.min(b[1],ST[v][2]);b[2]=Math.max(b[2],ST[v][1]);b[3]=Math.max(b[3],ST[v][2])};add(REACH.id);for(let i=0;i<ST.length;i++)if(REACH.t[i]<=REACH.lim&&!(ST[i][3]&32))add(i);
  for(const e of REACH.edges){if(e.v>REACH.lim)break;b[0]=Math.min(b[0],e.box[0]);b[1]=Math.min(b[1],e.box[1]);b[2]=Math.max(b[2],e.box[2]);b[3]=Math.max(b[3],e.box[3])}
  const[l,t,r,d]=room(),px=(b[2]-b[0])*.07+.3,py=(b[3]-b[1])*.07+.3;
  if(outOnly&&X(b[0])>l*.8&&X(b[2])<W-r*.8&&Y(b[1])>t*.8&&Y(b[3])<H-d*.8)return;frame([b[0]-px,b[1]-py,b[2]+px,b[3]+py]);
}
function enterReach(id){
  if(!T)return;REACH.cam=[k,(W/2-tx)/k,(H/2-ty)/k];REACH.auto=true;$('rr').value=5;const from=sel;solveReach(id);sel={type:'reach',id,from};document.documentElement.classList.add('reaching');$('reach').hidden=false;$('card').hidden=true;showReach();frameReach();$('rr').focus({preventScroll:true});
}
function leaveReach(){
  const s=sel.from,q=REACH.cam;document.documentElement.classList.remove('reaching');$('reach').hidden=true;open(s);fly(...q);const b=$('card').querySelector('[data-reach]');if(b)b.focus({preventScroll:true});
}
let rrT=0;$('rr').addEventListener('input',()=>{REACH.auto=true;showReach();clearTimeout(rrT);rrT=setTimeout(()=>{if(reaching()&&REACH.auto&&!flying)frameReach(true)},90)});$('rr').addEventListener('change',()=>{if(REACH.auto)frameReach(true)});$('rb').onclick=leaveReach;$('reach').addEventListener('keydown',e=>{if(e.key==='Escape')leaveReach()});
let farKm=0,wideT=null,wideG=null;const wideL=new Map(),wide=v=>{
  if(!farKm||isTram(v)||ST[v][3]&32)return near[v];if(wideT!==T.ver){wideT=T.ver;wideL.clear();wideG=new Map();for(let i=0;i<PN;i++)if(!isTram(i)&&!(ST[i][3]&32)&&T.at[i].length){const q=Math.floor(ST[i][1]/3)*1e4+Math.floor(ST[i][2]/3),l=wideG.get(q);if(l)l.push(i);else wideG.set(q,[i])}}
  const key=v*10+farKm;if(wideL.has(key))return wideL.get(key);const has=new Set(near[v].map(q=>q[0])),o=[...near[v]];
  const gx=Math.floor(ST[v][1]/3),gy=Math.floor(ST[v][2]/3),c=[];for(let x=gx-1;x<=gx+1;x++)for(let y=gy-1;y<=gy+1;y++)for(const i of wideG.get(x*1e4+y)||[])if(i!==v&&!has.has(i))c.push(i);
  for(const i of c.sort((a,b)=>a-b)){const d=Math.hypot(ST[i][1]-ST[v][1],ST[i][2]-ST[v][2]);if(d<farKm)o.push([i,d])}
  wideL.set(key,o);return o;
};
const CHANGE=5,WAIT=.15; // minut na przesiadkę; godzina późniejszego wyjazdu jest warta 9 minut późniejszego przyjazdu
// Przeglądamy odjazdy minuta po minucie. Każda stacja pamięta najtańszy sposób, w jaki można już na niej stać i wsiadać.
const banned=(regio,nofx,onlyfx,noprem)=>Uint8Array.from({length:16},(_,f)=>regio&&f&3||nofx&&f&4||noprem&&f&8||onlyfx&&(f&1&&!(f&4)||f&2)?1:0);
// Koszt = godzina przyjazdu + board za każde wejście do pociągu + dopłaty: perKm za kilometr, pen za kilometr pociągiem dalekobieżnym.
// czego unikamy (3 minuty kary za km), szukając drugiej drogi: rodzaj transportu albo linie z pierwszej propozycji; krótki dojazd nimi jest w porządku
const ALT=7,wayOf=g=>busG(g)?'autobusem':tramG(g)?'tramwajem':T.ag[g[0]][0]==='METRO'?'metrem':'koleją',lineKey=g=>g[0]+'|'+g[1],skips=new Map();
const METROP=[['Warszawa Centralna',18],['Kraków Główny',14],['Łódź Fabryczna',13],['Wrocław Główny',14],['Poznań Główny',13],['Sopot',20],['Katowice',18],['Szczecin Główny',13],['Bydgoszcz Główna',12]].map(([n,r])=>[ST.find(s=>s[0]===n),r]).filter(q=>q[0]);
const bigCity=l=>METROP.some(([c,r])=>l.every(v=>Math.hypot(ST[v][1]-c[1],ST[v][2]-c[2])<=r));
const skipOf=id=>{
  if(skips.T!==T.ver){skips.clear();skips.T=T.ver}let u=skips.get(id);if(u)return u;const L=id.startsWith('L:')?new Set(id.slice(2).split(';')):null;
  u=Uint8Array.from(T.poc,g=>g[0]==null?0:L?L.has(lineKey(g)):id==='bus'?busG(g):id==='city'?tramG(g):wayOf(g)==='koleją');if(skips.size>40)skips.clear();skips.set(id,u);return u;
};
// czynne stacje kolejowe (bez zagranicy i FlixBusa) do 1,3 km od przystanku
const railNearby=a=>{const s=ST[a],q=new Set();for(const x of[-FOOT,FOOT])for(const y of[-FOOT,FOOT])q.add(cellOf(s[1]+x,s[2]+y));const o=[];for(const g of q)for(const i of cells.get(g)||[])if(!isTram(i))o.push(i);return o.sort((x,y)=>x-y)};
// Poza dużymi miastami autobus bywa co kilka godzin, więc na start i do celu można dojść do 1,3 km. Dłuższe dojście ma dopłatę (0,8 km: 7 minut), żeby nie wygrywało o włos.
const footCost=d=>d>.6?3+(d-.6)*20:.5,footL=new Map(),footNear=a=>{
  if(!isTram(a)||bigCity([a]))return[];const key=ST.length*1e5+a;let o=footL.get(key);if(o)return o;const s=ST[a],q=new Set(),has=new Set(near[a].map(z=>z[0]));o=[];
  for(const x of[-FOOT,FOOT])for(const y of[-FOOT,FOOT])q.add(cellOf(s[1]+x,s[2]+y));for(const g of q)for(const i of cells.get(g)||[])if(i!==a&&!has.has(i)&&!(ST[i][3]&(32|1024))&&T.at[i].length){const d=gap(a,i);if(d<=FOOT)o.push([i,d])}
  o.sort((x,y)=>x[0]-y[0]);if(footL.size>60)footL.clear();footL.set(key,o);return o;
};
const FOOT=1.3,SHORT=.75,gap=(u,v)=>u===v?0:Math.max(.001,Math.hypot(ST[u][1]-ST[v][1],ST[u][2]-ST[v][2]));
function straighten(p,b,t0){
  for(let again=true,n=0;again&&n<6;n++){again=false;
    const R=p.map((q,x)=>q.r?x:-1).filter(x=>x>=0),at=(q,h)=>1440*q.d+T.trip.st[q.trip]+h;
    find:for(let e=R.length-1;e>0;e--)for(let s=0;s<e;s++){ // s=0: z domu, dalej: po s-tym przejeździe
      const q=p[R[e]],l=s?p[R[s-1]]:p[0].prev;if(l.stay||q.prev.stay||p[R[s]].prev.stay)continue;let hit=null,feet=0;for(let x=s?R[s-1]+1:0;x<R[e];x++)feet+=p[x].walk||0; // pieszo wokół pomijanych przejazdów
      for(let h=q.i;h<q.j;h++){
        const v=q.r.S.st[h],d=gap(l.v,v);if(d>FOOT||ST[v][3]&32||h===q.i&&e-s<2&&d>feet||s&&d===0&&v!==l.v)continue;
        const on=(s?l.t:t0)+(d?walkMin(d)+(s?2:1):s?ST[v][3]&128?2:CHANGE:0);const go=at(q,q.r.dep[h]);if(go<on||hit&&hit.d<=d)continue;
        if(!s){const old=at(p[R[0]],p[R[0]].r.dep[p[R[0]].i])-(R[0]?walkMin(p[0].walk)+1:0),now_=go-(d?walkMin(d)+1:0);if(now_<old||d>SHORT&&e<2&&now_<old+15)continue}else if(d>SHORT&&e-s<2)continue;hit={h,v,d};
      }
      if(!hit)continue;const w=hit.d?{v:hit.v,t:(s?l.t:t0)+walkMin(hit.d),walk:hit.d,prev:l}:l,z={...q,i:hit.h,prev:w};
      p=[...(s?p.slice(0,R[s-1]+1):[]),...(hit.d?[w]:[]),z,...p.slice(R[e]+1)];again=true;break find;
    }
    if(again)continue;
    // bez cofania: gdy następny pojazd wraca przez przystanki, które już mijaliśmy, przesiadamy się na najdalszym z nich
    for(let e=0;e<R.length-1&&!again;e++){const q=p[R[e]],w=p[R[e+1]];if(q.r===w.r||w.prev.stay)continue;
      for(let h=w.j-1;h>w.i&&!again;h--){const v=w.r.S.st[h];if(ST[v][3]&32)continue;
        for(let x=q.j-1;x>q.i;x--){const u=q.r.S.st[x];if(u!==v&&(gap(u,v)>.3||!isTram(u)||!isTram(v)))continue;const d=gap(u,v),t=at(q,q.r.arr[x]);if(t+(d?walkMin(d)+2:ST[v][3]&128?2:CHANGE)>at(w,w.r.dep[h]))continue;
          const q2={...q,j:x,v:u,t},f=d?{v,t:t+walkMin(d),walk:d,prev:q2}:null;p=[...p.slice(0,R[e]),q2,...(f?[f]:[]),{...w,i:h,prev:f||q2},...p.slice(R[e+1]+1)];again=true;break}}}
    if(again)continue;
    // to samo na końcu: wysiadamy wcześniej, zamiast minąć cel i wracać
    const end=p[p.length-1].t;for(let e=0;e<R.length-1;e++){const q=p[R[e]];let hit=null;
      for(let h=q.i+1;h<q.j;h++){const v=q.r.S.st[h],d=gap(v,b),t=at(q,q.r.arr[h]);if(d>FOOT||ST[v][3]&32||t+(d?walkMin(d):0)>end||hit&&hit.d<=d||d>SHORT&&R.length-1-e<2&&t+walkMin(d)>end-15)continue;hit={h,v,d,t}}
      if(hit){const z={...q,j:hit.h,v:hit.v,t:hit.t};p=[...p.slice(0,R[e]),z,...(hit.d?[{v:b,t:hit.t+walkMin(hit.d),walk:hit.d,prev:z}]:[])];again=true;break}}
  }
  return p;
}
// Najkrótszy możliwy czas dojazdu z każdej stacji do b (same przejazdy i dojścia, bez czekania). To dolna granica: kto jest na stacji u o godzinie t,
// nie dotrze do celu przed t + granica. Dzięki temu szukanie pomija kierunki, które na pewno nie poprawią wyniku, a wynik się nie zmienia.
let HM=null;
function hopMin(){
  if(HM&&HM.ver===T.ver)return HM;const n=2*self.RJ.hops.length,by=[];
  for(const r of T.runs){if(!r.trips)continue;const m=by[r.fl]||(by[r.fl]=new Int16Array(n).fill(32767)),H=r.S.hops;for(let i=0;i<H.length;i++){const e=H[i]>=0?2*H[i]:-2*H[i]-1,w=r.arr[i+1]-r.dep[i];if(w<m[e])m[e]=w}}
  return HM={ver:T.ver,by,g:new Map(),low:new Map()};
}
function revGraph(no){
  const M=hopMin(),key=no.join('');let g=M.g.get(key);if(g)return g;const J=self.RJ.hops,E=2*J.length,n=ST.length,w=new Int16Array(E).fill(32767);
  M.by.forEach((m,f)=>{if(!no[f])for(let e=0;e<E;e++)if(m[e]<w[e])w[e]=m[e]});
  const at=new Int32Array(n+1),end=e=>{const h=J[e>>1];return e&1?[h[h.length-1],h[0]]:[h[0],h[h.length-1]]};for(let e=0;e<E;e++)if(w[e]<32767)at[end(e)[1]+1]++;for(let i=0;i<n;i++)at[i+1]+=at[i];
  const fr=new Uint16Array(at[n]),wt=new Int16Array(at[n]),pos=at.slice();for(let e=0;e<E;e++)if(w[e]<32767){const[u,v]=end(e),p=pos[v]++;fr[p]=u;wt[p]=w[e]}
  M.g.set(key,g={at,fr,wt,key});return g;
}
function lowTo(b,no){
  const g=revGraph(no),key=b+'|'+farKm+'|'+ST.length+'|'+g.key;let D=HM.low.get(key);if(D)return D;const MX=4320;D=new Float32Array(ST.length).fill(1e9);D[b]=0;const B=[[b]];for(const[u,q]of footNear(b)){const x=walkMin(q);if(x<D[u]){D[u]=x;(B[x]||(B[x]=[])).push(u)}}
  for(let d=0;d<B.length;d++){const l=B[d];if(!l)continue;for(let i=0;i<l.length;i++){const v=l[i];if(D[v]!==d)continue;
    const put=(u,x)=>{if(x<D[u]&&x<=MX){D[u]=x;(B[x]||(B[x]=[])).push(u)}};for(let p=g.at[v];p<g.at[v+1];p++)put(g.fr[p],d+g.wt[p]);for(const[u,q]of wide(v))put(u,d+walkMin(q));for(const[u,q]of near[v])put(u,d+walkMin(q))}}
  if(HM.low.size>30)HM.low.clear();HM.low.set(key,D);return D;
}
// Najpierw szybkie szukanie samą koleją i komunikacją miast na końcach trasy. Znaleziony wynik ogranicza potem szukanie pełne.
let capT=Infinity; // najpóźniejszy dopuszczalny przyjazd, gdy szukamy tej samej podróży z późniejszym wyjazdem
function scan(a,b,t0,o={}){
  if(capT<Infinity)o={...o,until:Math.min(o.until??t0+4320,capT)};
  let cap=Infinity;if(T.full&&(o.until==null||o.until>=t0+4320)){const q=scanIn(a,b,t0,o,Infinity,true);if(q!=null)cap=q+1e-6;else if(!o.stay){const w=latest(a,b,t0+4320,o,true);if(w==null||w<t0)return null}} // nie da się dojechać w trzy dni: szybciej widać to od końca
  return scanIn(a,b,t0,o,cap,false);
}
function scanIn(a,b,t0,{skip=null,board=5,perKm=0,pen=0,regio=false,nofx=false,onlyfx=false,noprem=false,until=t0+4320,stay=null},cap,quick){
  const n=ST.length,S=new Float64Array(n).fill(Infinity),lab=new Array(n),pend=new Array(n),slots=[],first=dayOf(t0)-1,hom=new Map(),base=SLOTS.pack,SL=[],lim=new Float64Array(SLOTS.n).fill(Infinity),hit=new Uint8Array(SLOTS.n),live=new Uint8Array(n),rc=new Float64Array(n).fill(Infinity),rt=new Float64Array(n),sk=skip&&skipOf(skip),fast=until<t0+4320&&!(ST[b][3]&32),bx=ST[b][1],by=ST[b][2],no=banned(regio,nofx,onlyfx,noprem),low=lowTo(b,no),ends=quick?[a,b].map(v=>METRO_.get(v)||(METRO_.set(v,cityNear(v)),METRO_.get(v))):null;
  for(let s=0;s<base;s++)if(T.range[s]&&(!quick||s===0||s===SLOTS.flix||ends.some(e=>e.includes(s))))SL.push(s);for(const p of PK)if(p.rj){const u=busUse(p,a,b);if(u>0){SL.push(base+p.i);lim[base+p.i]=t0+u}}
  const nS=SL.length,wake=v=>{const l=T.sl[v];if(l)for(let i=0;i<l.length;i++)hit[l[i]]=1};if(stay)hit[T.trip.run[stay.trip].slot]=1; // pas bez ani jednego osiągniętego przystanku pomijamy w całości
  let best=null,bc=cap;
  const reach=(v,l)=>{
    if(v===b){if(l.t<=until&&l.t-t0+l.c<bc){bc=l.t-t0+l.c;best=l}return}
    if(l.home){hom.set(v,l);live[v]=2;wake(v);return}
    if(v===a||l.c>=S[v]-1e-9||ST[v][3]&32)return;
    const p=pend[v]||(pend[v]=[]);for(const q of p)if(q.on<=l.on&&q.c<=l.c+1e-9)return;p.push(l);if(!live[v]){live[v]=1;wake(v)}
  };
  const walk=(v,l)=>{for(const[u,d]of wide(v)){if(u!==b&&!l.home&&l.c+.5+perKm*d>=S[u])continue;const m=walkMin(d);if(!l.home){const x=l.t+m+low[u];if(x>until||x-t0+l.c>=bc)continue}reach(u,{v:u,t:l.t+m,on:l.t+m+(l.home?1:isFx(u)?5:2),c:l.c+.5+perKm*d,walk:d,prev:l,home:l.home})}};
  const toEnd=new Map(footNear(b));
  const home={v:a,t:t0,on:t0,c:0,home:true};reach(a,home);walk(a,home);for(const[i,d]of footNear(a)){const m=walkMin(d);reach(i,{v:i,t:t0+m,on:t0+m+1,c:footCost(d),walk:d,prev:home,home:true})}
  if(isTram(a)&&!stay){const town=bigCity([a]),no=new Set(near[a].map(q=>q[0]));for(const i of railNearby(a))if(i!==b&&!no.has(i)&&!(ST[i][3]&(32|1024))&&T.at[i].length){const d=gap(a,i);if(d<=FOOT){const m=walkMin(d);reach(i,{v:i,t:t0+m,on:t0+m+1,c:town?m:Math.min(m,footCost(d)),walk:d,prev:home,home:true})}}}
  for(let t=t0;t<=until&&t-t0-WAIT*(t-t0)<bc;t++){
    for(let dn=first,last=dayOf(t),s=0;dn<=last;dn++)for(let z=0;z<nS;z++,s++){
      const sl=SL[z];if(!hit[sl]||t>=lim[sl])continue;const X=slots[s]||(slots[s]={D:dayConns(dn,sl),d:dn,c:null});if(!X.c){const m=X.D.tr.length;X.c=new Float64Array(m).fill(Infinity);X.l=new Array(m);X.i=new Int16Array(m);
        if(stay&&stay.d===X.d&&T.trip.run[stay.trip].slot===sl){const q=X.D.tr.indexOf(stay.trip);if(q>=0){X.c[q]=0;X.l[q]={v:a,t:t0,on:t0,c:0,stay:true};X.i[q]=stay.i}}}
      const D=X.D,m=t-1440*X.d;if(m<0||m>D.MAX)continue;
      for(let x=D.at[m];x<D.at[m+1];x++){
        const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]===Infinity||no[D.fl[q]])continue;
        const h=D.hp[x];if(X.l[q]&&X.l[q].stay&&h<X.i[q])continue;
        const p=pend[v];
        if(p&&p.length){let k=0;for(const l of p)if(l.on<=t){if(l.c<S[v]){S[v]=l.c;lab[v]=l}}else p[k++]=l;p.length=k}
        let l=lab[v],c=S[v]+board;const f=live[v]===2?hom.get(v):null;if(f&&t>=f.on){const e=f.c+board-WAIT*(t-t0);if(e<c){c=e;l=f}} // z domu można wyjść później, więc to liczymy osobno
        if(c<X.c[q]-1e-9){X.c[q]=c;X.l[q]=l;X.i[q]=h}
        if(X.c[q]===Infinity)continue;
        if(perKm||pen){const r=T.trip.run[D.tr[q]];X.c[q]+=(r.S.km[h+1]-r.S.km[h])*(perKm+(r.fx?pen*.4:r.ex?pen:0))}
        if(sk){const r=T.trip.run[D.tr[q]];if(sk[r.g])X.c[q]+=(r.S.km[h+1]-r.S.km[h])*3}
        const u=D.to[x],ta=1440*X.d+D.ar[x],z=X.c[q];const tb=ta+low[u];if(tb-t0+z>=bc||tb>until||rc[u]<=z&&rt[u]<=ta||fast&&!(ST[u][3]&32)&&ta+Math.hypot(ST[u][1]-bx,ST[u][2]-by)/3.6>until)continue;if(z<=rc[u]){rc[u]=z;rt[u]=ta}
        const y={v:u,t:ta,on:ta+(ST[u][3]&128?2:CHANGE),c:z,prev:X.l[q],r:T.trip.run[D.tr[q]],i:X.i[q],j:h+1,d:X.d,trip:D.tr[q]};
        reach(u,y);if(!(ST[u][3]&32))walk(u,y);if(toEnd.size){const d=toEnd.get(u);if(d!=null)reach(b,{v:b,t:ta+walkMin(d),on:0,c:z+footCost(d),walk:d,prev:y})}
      }
    }
  }
  if(quick)return best?bc:null;if(!best)return null;const out=[];for(let l=best;l.prev;l=l.prev)out.push(l);return straighten(out.reverse(),b,t0);
}
// pasy tramwajów i FlixBusa obok danej stacji
const METRO_=new Map(),cityNear=v=>{const o=[];for(const u of[v,...near[v].map(q=>q[0]),...(isTram(v)?[]:railNearby(v))])if(isTram(u)&&ST[u][4]<NTC&&!o.includes(1+ST[u][4]))o.push(1+ST[u][4]);return o};
// Dla każdej stacji i pociągu pamiętamy najpóźniejszą godzinę wyjścia ze stacji a, z którą da się w nim siedzieć.
function profile(a,t0,t1,{regio=false,nofx=false,onlyfx=false,noprem=false,bus=null,dur=1e9,last=1e9,hop=null,arr=null}={}){
  const n=ST.length,S=new Float64Array(n).fill(-1e9),pend=new Array(n),slots=[],first=dayOf(t0)-1,home=new Map([[a,0]]),live=new Uint8Array(n),rs=new Float64Array(n).fill(-1e9),rt=new Float64Array(n);hit=new Uint8Array(SLOTS.n),SL=[],wake=v=>{live[v]=1;const l=T.sl[v];if(l)for(let i=0;i<l.length;i++)hit[l[i]]=1};wake(a);for(const[u,d]of wide(a)){home.set(u,walkMin(d)+1);wake(u)}const no=banned(regio,nofx,onlyfx,noprem);
  for(let s=0;s<SLOTS.pack;s++)if(T.range[s])SL.push(s);for(const p of PK)if(p.rj&&(!bus||bus.includes(p)))SL.push(SLOTS.pack+p.i);const nS=SL.length;
  const put=(u,on,s)=>{if(s<=S[u])return;const p=pend[u]||(pend[u]=[]);for(const q of p)if(q[0]<=on&&q[1]>=s)return;p.push([on,s]);if(!live[u])wake(u)};
  for(let t=t0;t<=t1;t++)for(let dn=first,end=dayOf(t),s=0;dn<=end;dn++)for(let z=0;z<nS;z++,s++){
    if(!hit[SL[z]])continue;const X=slots[s]||(slots[s]={D:dayConns(dn,SL[z]),d:dn,c:null});if(!X.c)X.c=new Float64Array(X.D.tr.length).fill(-1e9);
    const D=X.D,m=t-1440*X.d;if(m<0||m>D.MAX)continue;
    for(let x=D.at[m];x<D.at[m+1];x++){
      const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]<t0||no[D.fl[q]])continue;
      const p=pend[v];if(p&&p.length){let w=0;for(const l of p)if(l[0]<=t){if(l[1]>S[v])S[v]=l[1]}else p[w++]=l;p.length=w}
      let c=S[v];const g=home.get(v);if(g!=null&&t-g>=t0&&t<=last&&t-g>c)c=t-g;if(c>X.c[q])X.c[q]=c;c=X.c[q];if(c<t0||t-c>dur)continue;
      const u=D.to[x],ta=1440*X.d+D.ar[x],far=ST[u][3]&32;if(hop){const r=T.trip.run[D.tr[q]];hop(r.S.hops[D.hp[x]],t-c,ta-c,r)}if(ta>t1||rs[u]>=c&&rt[u]<=ta)continue;if(c>=rs[u]){rs[u]=c;rt[u]=ta}
      if(arr)arr(u,ta,c);if(far)continue;put(u,ta+(ST[u][3]&128?2:CHANGE),c);
      for(const[w,d]of wide(u)){const m=walkMin(d);if(arr)arr(w,ta+m,c);if(!(ST[w][3]&32))put(w,ta+m+(isFx(w)?5:2),c)}
    }
  }
}
// Najpóźniejszy wyjazd z a, z którym jest się w b najpóźniej o D. Idziemy wstecz od D: odjazd jest dobry, gdy z miejsca, do którego dowozi, zdążymy dalej.
function latest(a,b,D,{regio=false,nofx=false,onlyfx=false,noprem=false}={},far=false){
  let best=null;const w=near[a].find(q=>q[0]===b);if(w)best=D-walkMin(w[1]);
  const n=ST.length,no=banned(regio,nofx,onlyfx,noprem),A=new Float64Array(n).fill(-1e9),R=new Uint8Array(n),home=new Map([[a,0]]),hit=new Uint8Array(SLOTS.n),SL=[],t1=D-4320,low=lowTo(b,no);const by=far&&isTram(a)?railNearby(a).map(i=>[i,gap(a,i)]).filter(q=>q[1]<=FOOT):[];if(low[a]>4320&&![...wide(a),...by].some(([u])=>low[u]<=4320))return best;
  for(const[u,d]of by)home.set(u,walkMin(d)+1);
  for(const[u,d]of wide(a))home.set(u,walkMin(d)+1);for(let s=0;s<SLOTS.pack;s++)if(T.range[s])SL.push(s);for(const p of PK)if(p.rj&&busUse(p,a,b)>0)SL.push(SLOTS.pack+p.i);
  // A[u] = najpóźniejszy przyjazd do u, po którym wszystko się jeszcze uda
  const ok=(u,t)=>{if(t>A[u]){A[u]=t;const l=T.sl[u];if(l)for(let i=0;i<l.length;i++)hit[l[i]]=1}};ok(b,D);for(const[u,d]of near[b])if(!(ST[u][3]&32))ok(u,D-walkMin(d));for(const[u,d]of wide(b))if(!(ST[u][3]&32))ok(u,D-walkMin(d));
  const nS=SL.length,slots=[],d1=dayOf(D),d0=dayOf(t1)-1,wk=[];
  for(let t=D;t>=t1&&(best==null||t>best);t--)for(let dn=d1,s=0;dn>=d0;dn--)for(let z=nS-1;z>=0;z--,s++){
    if(!hit[SL[z]])continue;const m=t-1440*dn;if(m<0||m>4320)continue;const X=slots[s]||(slots[s]={D:dayConns(dn,SL[z]),d:dn,c:null}),C=X.D;if(!X.c)X.c=new Uint8Array(C.tr.length);
    for(let x=C.at[m+1]-1;x>=C.at[m];x--){
      const q=C.lt[x];if(!X.c[q]){if(1440*dn+C.ar[x]>A[C.to[x]]||no[C.fl[q]])continue;X.c[q]=1}
      const v=C.fr[x],g=home.get(v);if(g!=null&&(best==null||t-g>best)&&t-g>=t1)best=t-g;
      if(R[v]||ST[v][3]&32)continue;R[v]=1;wk.push(v);
    }
    if(wk.length){for(const v of wk){ok(v,t-(ST[v][3]&128?2:CHANGE));for(const[u,d]of wide(v))if(!(ST[u][3]&32))ok(u,t-walkMin(d)-(isFx(v)?5:2))}wk.length=0}
  }
  return best;
}
function rideParts(p){
  const o=p.map(q=>{
    if(q.walk)return{walk:true,km:q.walk,min:walkMin(q.walk),dep:q.prev.t,arr:q.t,ids:[q.prev.v,q.v],edges:[]};
    const S=q.r.S,g=T.poc[q.r.g],edges=[],ids=[S.st[q.i]],t=1440*q.d+T.trip.st[q.trip];for(let i=q.i;i<q.j;i++)T.path(S.hops[i]).forEach((v,n,l)=>{if(n){edges.push({key:edgeKey(l[n-1],v),u:l[n-1],v});ids.push(v)}});
    return{g,r:q.r,lt:[q.trip,q.d,q.i,q.j],tram:tramG(g),col:colAg(g),no:T.naz[T.trip.nm[q.trip]],stay:!!q.prev.stay,last:{d:q.d,trip:q.trip,i:q.j},stops:S.st.slice(q.i,q.j+1).map((v,n)=>[v,t+(n?q.r.arr[q.i+n]:q.r.dep[q.i])]),end:S.st[S.st.length-1],km:S.km[q.j]-S.km[q.i],dep:t+q.r.dep[q.i],arr:t+q.r.arr[q.j],min:q.r.arr[q.j]-q.r.dep[q.i],ids,edges};
  });
  if(o.length>1&&o[0].walk){o[0].arr=o[1].dep-1;o[0].dep=o[0].arr-o[0].min} // z domu wychodzimy tak, żeby zdążyć na pociąg
  const z=o.filter(g=>!(g.walk&&miejsce(g.ids[0])===miejsce(g.ids[1])));return z.length?z:o;
}
function solve(){
  route.opts=null;if(route.rails){solveRails();return}
  const st=route.stops.filter(v=>v!=null);route.result=null;route.fail=null;if(!T||st.length<2||route.stops.includes(null))return;
  const off=st.find(v=>ST[v][6]);if(off!=null){route.fail=[st[0],st[st.length-1]];route.off=off;return}route.off=null;
  const miss=packsFor(st);route.wait=miss.length>0;if(route.wait){packLoad(miss,true).then(()=>{route.nobus=miss.some(p=>p.bad);if(!route.wait||!sel||sel.type!=='route')return;const m=route.moveTo;route.moveTo=false;showRoute(m)});return}
  route.from=route.at==null?nowMin():route.at;let l=options(st,route.from);route.next=null;if(l&&!route.by&&l[0].dep-route.from>=240){const x=nextRun(st,route.from,l[0].dep),z=x&&x.arr<l[0].arr&&options(st,x.at);if(z)l=z}if(!l){if(!route.by&&!route.off)route.next=nextRun(st,route.from);return}
  route.opts=l;route.result=choose(l,route.opt)||l[0];
}
// Autobusy z okolicy startu liczymy tylko przez kilka godzin od wyjazdu, więc wieczorem poranny kurs mógł zniknąć. Sprawdzamy kolejne godziny, w których coś rusza.
function nextRun(st,from,end=Infinity){
  const fail=route.fail,a=st[0],from_=[a,...near[a].filter(q=>q[1]<=.6).map(q=>q[0])],hours=new Set();
  for(const v of from_)for(const[m]of departures(v,from+1,60,3))hours.add(Math.floor(m/60)*60);
  let last=-1e9,n=0,o=null;for(const h of[...hours].sort((x,y)=>x-y)){if(h>=end)break;if(h<last+180||h<=from)continue;last=h;if(++n>9)break;const l=options(st,h,'fast',false);if(l){o=l[0];break}}
  route.fail=fail;return o&&{dep:o.dep,arr:o.arr,at:Math.max(from,Math.floor((o.dep-1)/60)*60)};
}
const choose=(l,key)=>l.find(o=>o.key===key)||l.find(o=>o.tags.includes(key));
// Wszystkie propozycje od podanej chwili; only = policz tylko tyle, ile trzeba do tej jednej.
function options(st,from,only,by=route.by){
  const feet=o=>o.legs.reduce((t,q)=>t+q.parts.reduce((s,g)=>s+(g.r?0:g.km),0),0);
  // Gdy da się wyjechać wyraźnie później i być na miejscu o tej samej porze bez dodatkowej przesiadki, wcześniejszy wyjazd nie ma sensu.
  const make=(key,find,start=from)=>{
    let o=make1(key,find,start);if(by||!o)return o;const fail=route.fail;
    try{for(let n=0;n<4;n++){capT=o.arr;const p=o.dep+10<o.arr&&make1(key,find,o.dep+(n?1:10));if(!p||p.changes>o.changes||!(key==='fast'&&p.dep-o.dep>=60)&&(p.ex>o.ex+1||p.prem>o.prem+1)||p.dep-o.dep<10+20*Math.max(0,feet(p)-feet(o)))break;o=p}}finally{capT=Infinity;route.fail=fail}
    return o;
  };
  const make1=(key,find,start=from)=>{
    const legs=[],set=new Set(st),ends=[...st];let ex=0,fx=0,prem=0,occ='',km=0,changes=-1,t=start,stay=null;
    for(let i=1;i<st.length;i++){
      if(st[i]===st[i-1])continue;const p=find(st[i-1],st[i],t,stay,i);if(!p){if(key==='fast')route.fail=[st[i-1],st[i]];return null}
      const parts=rideParts(p),d=parts.reduce((s,g)=>s+g.km,0),z=parts[parts.length-1];km+=d;
      for(const g of parts){if(g.r){if(!g.stay)changes++;if(g.r.ex)ex+=g.km;if(g.r.fx)fx+=g.km;if(g.r.prem)prem+=g.km;if(g.r.occ)occ=g.g[6]}ends.push(g.ids[0],g.ids[g.ids.length-1]);for(const s of g.stops||g.ids.map(v=>[v]))set.add(s[0])}
      legs.push({a:st[i-1],b:st[i],parts,km:d,dep:parts[0].dep,arr:z.arr});t=z.arr;stay=z.last||null;
    }
    if(!legs.length)return null;const dep=legs[0].dep,arr=legs[legs.length-1].arr;
    return{key,tags:[key],prem,ex,fx,occ,legs,set,ends:[...new Set(ends)],km,dep,arr,min:arr-dep,changes:Math.max(0,changes)};
  };
  // „Przyjazd o”: od końca trasy liczymy, kiedy najpóźniej trzeba wyruszyć, a potem szukamy jak zwykle, z terminem na każdej stacji
  const plans=new Map(),backs=f=>{const key=JSON.stringify(f)+farKm;if(plans.has(key))return plans.get(key);const lims=[];let d=from;for(let i=st.length-1;i>0&&d!=null;i--){lims[i]=d;if(st[i]!==st[i-1])d=latest(st[i-1],st[i],d,f)}const o=d==null?null:{d,lims};plans.set(key,o);return o};
  const mkBy=(key,flags,{board=5,pen=0,back=0}={})=>{
    const b=backs(flags),lo=from>=nowMin()?nowMin():-1e9;if(!b||b.d<lo)return null;const f=s=>make(key,(x,y,t,stay,i)=>scan(x,y,t,{...flags,board,pen,until:b.lims[i],stay}),Math.max(s,lo));let o=f(b.d-back);
    if(!back){for(const g of[30,90,240])if(!o)o=f(b.d-g);return o}
    for(let n=0;n<8&&o;n++){const p=f(o.dep+1);if(!p||p.changes>o.changes||p.ex>o.ex+1)break;o=p}return o;
  };
  const go=lim=>by?mkBy('fast',{}):make('fast',(a,b,t,stay)=>scan(a,b,t,lim?{stay,until:Math.min(lim,t+4320)}:{stay})),id=st.join(),known=only&&route.far&&route.far.id===id?route.far.km:0;farKm=known;let fast=go();
  for(const km of[1.5,3]){if(fast||only)break;farKm=km;fast=go()}
  if(!fast&&by&&!only)route.fail=[st[0],st[st.length-1]];
  // okrężna droga: dojście do 3 km bierzemy, gdy skraca podróż co najmniej o 2 godziny i o 40%
  if(by&&fast&&!only&&!farKm&&from-fast.dep>=240){const o=(farKm=3,go());if(o&&o.dep>=fast.dep+120&&from-o.dep<=(from-fast.dep)*.6)fast=o;else farKm=0}
  if(!by&&fast&&!only&&!farKm&&fast.arr-from>=240){const fail=route.fail,o=(farKm=3,go(Math.floor(Math.min(fast.arr-120,from+(fast.arr-from)*.6))));route.fail=fail;if(o&&o.arr<=fast.arr-120&&o.arr-from<=(fast.arr-from)*.6)fast=o;else farKm=0}
  if(!fast)return null;route.fail=null;route.far={id,km:farKm};if(only==='fast')return[fast];
  const l=[fast],lim=i=>{const f=fast.legs[i-1]||fast.legs[fast.legs.length-1];return f.arr},same=(x,y)=>x.dep===y.dep&&x.arr===y.arr&&x.ex===y.ex&&Math.abs(x.km-y.km)<.5;
  const add=o=>{if(!o)return;const q=l.find(p=>same(p,o)&&p.changes===o.changes);if(q&&!only)q.tags.push(o.key);else l.push(o)},want=k=>!only||only===k,cont=(stay,ok)=>stay&&ok(T.trip.run[stay.trip])?stay:null;
  // Krótsza podróż inną drogą: rusza później i jest na miejscu o tej samej porze, ale kosztem dodatkowej przesiadki albo dłuższego dojścia
  if(!by&&want('late')&&fast.changes+fast.legs.length>1){const fail=route.fail,ln=o=>o.legs.flatMap(q=>q.parts.filter(g=>g.r).map(g=>lineKey(g.g))),was=new Set(ln(fast));
    capT=fast.arr;let o=null;try{o=make1('late',(a,b,t,stay)=>scan(a,b,t,{stay}),fast.dep+3)}finally{capT=Infinity;route.fail=fail}
    if(o&&o.changes<=fast.changes+2&&o.dep-fast.dep>=(o.changes>fast.changes?3:10)&&ln(o).some(x=>!was.has(x)))add(o)}
  // Najmniej przesiadek: każde wejście do pociągu kosztuje tyle co 2 godziny, ale podróż trwa najwyżej dwa razy dłużej (i do 4 godzin dłużej)
  if(want('few')&&(fast.changes||only)){
    const few=by?mkBy('few',{},{board:120,back:Math.max(45,Math.min(240,fast.min))}):make('few',(a,b,t,stay,i)=>scan(a,b,t,{stay,board:120,until:lim(i)+Math.max(45,Math.min(240,fast.min))}));
    if(few&&(few.changes<fast.changes||only))add(few);
  }
  // gdy najszybciej jest FlixBusem, pokazujemy też najszybszą drogę bez niego
  if(fast.fx&&want('rail'))add(by?mkBy('rail',{nofx:true}):make('rail',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.fx),nofx:true})));
  // Oszczędna: gdy najszybsza korzysta z EIP lub EIC. Bez nich, bez EC (bywa w cenie EIC) i bez przewoźników, których cen nie znamy; musi wychodzić taniej.
  if(fast.prem&&want('eco')||only==='eco'){const o=by?mkBy('eco',{noprem:true}):make('eco',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.dear),noprem:true}));if(o){const p=priceOf(o),q=priceOf(fast);if(only||!(p&&p.p&&q&&q.p)||p.p[1]<q.p[1]-.5)add(o)}}
  if(fast.ex&&want('regio')){const regio=by?mkBy('regio',{regio:true},{board:10}):make('regio',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.ex),regio:true,board:10}));add(regio);route.noRegio=!regio}
  // propozycja dodatkowa nie może zawracać: miejsce przesiadki leży wyraźnie dalej od celu niż poprzednie, a na miejscu jesteśmy później
  const back=o=>o.arr>fast.arr+30&&o.legs.some(q=>{const R=q.parts.filter(g=>g.r);let m=1e9;return R.some((g,n)=>{const d=gap(g.stops[0][0],q.b),z=d>m+25;m=Math.min(m,d);return n&&z})});
  // gdy nic nie prowadzi FlixBusem, sprawdzamy jeszcze autobus razem z pociągami regionalnymi
  if(fast.ex&&want('flix')&&!l.some(o=>o.fx)){const o=by?mkBy('flix',{onlyfx:true}):make('flix',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.ex),onlyfx:true,until:t+Math.max(420,fast.min*3)}));if(o&&o.fx&&(only||!back(o)&&o.min<=fast.min*2)&&(!by||o.dep>=fast.dep-Math.max(420,fast.min*3)))add(o)}
  // Mało kilometrów dalekobieżnymi i najwyżej 40% czasu jazdy później (od 30 do 90 minut). Pokazujemy, tylko gdy cennik potwierdza, że wychodzi najtaniej.
  let low=null;if(fast.ex&&want('cheap')){const cap=fast.arr+Math.max(30,Math.min(90,fast.min*.4));low=by?mkBy('cheap',{},{pen:1,board:20,back:cap-fast.arr}):make('cheap',(a,b,t,stay,i)=>scan(a,b,t,{stay,pen:1,board:20,until:i===st.length-1?cap:lim(i)+(cap-fast.arr)*i/(st.length-1)}))}
  // Po mieście: druga droga innym środkiem transportu, najwyżej 7 minut dłuższa i najwyżej 7 minut później na miejscu
  const rides=o=>o.legs.flatMap(q=>q.parts.filter(g=>g.r)),mode=o=>{const R=rides(o),km=R.reduce((s,g)=>s+g.km,0);return[...new Set(R.filter(g=>g.km>=km*.15).map(g=>wayOf(g.g)))]},inTown=o=>rides(o).some(g=>wayOf(g.g)!=='koleją');
  if(want('alt')&&!fast.fx&&bigCity(st)&&fast.min<=120&&rides(fast).length){
    const m0=mode(fast),L=new Set(rides(fast).map(g=>lineKey(g.g))),last=st.length-1,slack=only?60:ALT,ids=only?[route.result.skip]:[...(m0.includes('autobusem')?['bus']:[]),...(m0.some(m=>m==='autobusem'||m==='tramwajem')?['city']:[]),...(m0.includes('koleją')?['rail']:[]),'L:'+[...L].join(';')];
    let best=null;for(const skip of ids){
      if(!skip)continue;const o=make('alt',(a,b,t,stay,i)=>scan(a,b,t,{skip,regio:true,board:3,until:by&&i===last?from:lim(i)+slack}),by?fast.dep-slack:from);if(!o||!rides(o).length)continue;
      if(!only&&(o.changes>fast.changes+2||o.arr>fast.arr+ALT||by&&o.dep<fast.dep-ALT||o.min>fast.min+ALT||!inTown(o)&&!inTown(fast)))continue;
      const R=rides(o),km=R.reduce((s,g)=>s+g.km,0);if(!only&&R.reduce((s,g)=>s+(L.has(lineKey(g.g))?g.km:0),0)>km*.5)continue; // to wciąż ta sama droga
      const m=mode(o),diff=m.some(x=>!m0.includes(x))||m0.some(x=>!m.includes(x));o.skip=skip;
      if(!only&&(!diff||o.changes>fast.changes&&(o.changes>3||o.changes>fast.changes+1&&o.min>fast.min)))continue; // więcej przesiadek tylko wtedy, gdy to naprawdę inna droga
      o.val=o.arr-fast.arr+Math.max(0,o.min-fast.min)+o.changes*3+(diff?0:8);if(!best||o.val<best.val)best=o;
    }
    if(best){const q=l.find(p=>same(p,best)&&p.changes===best.changes);if(q&&q!==fast)q.skip=best.skip;if(q!==fast)add(best)}
  }
  for(const o of l)o.price=priceOf(o);
  if(low){low.price=priceOf(low);const hi=o=>o.price&&o.price.p?o.price.p[1]:Infinity;if(only||hi(low)<Math.min(...l.map(hi))-.5&&hi(low)<Infinity&&!back(low)&&!l.some(o=>same(o,low)))l.push(low)}
  // pierwsza propozycja ma być najlepsza: gdy inna rusza nie wcześniej, dojeżdża nie później i nie ma więcej przesiadek, zajmuje jej miejsce
  if(!only&&l.length>1){const f=l[0],q=l.slice(1).filter(o=>o.dep>=f.dep&&o.arr<=f.arr&&o.changes<=f.changes&&!same(o,f)&&(feet(o)<=feet(f)+.5||o.arr<=f.arr-5)).sort((x,y)=>x.arr-y.arr||x.changes-y.changes)[0];if(q){l.splice(l.indexOf(q),1);l[0]=q;for(const t of f.tags)if(!q.tags.includes(t))q.tags.push(t)}}
  if(!only&&l.length>1&&!l.some(o=>o.key==='few'||o.tags.includes('few'))){const m=Math.min(...l.map(o=>o.changes));if(l.some(o=>o.changes>m)){const q=l.find(o=>o.changes===m);q.tags.push('few')}}
  return l;
}
// Późniejszy odjazd: następne połączenie, które naprawdę dojeżdża później. Wariant ruszający za chwilę i dojeżdżający o tej samej porze niczego nie daje.
function later(){
  const R=route.result,st=route.stops,no=route.noRegio,by=route.by,t0=R.dep+1;let t=t0,at=t0;
  // z terminem: pełne szukanie, takie samo jak na karcie, musi dać kurs, który naprawdę rusza później
  const ok=c=>{const l=options(st,c),q=l&&(choose(l,R.key)||l[0]);return q&&q.dep>R.dep&&q.arr>R.arr};
  for(let n=0;n<(by?3:10);n++){
    const l=options(st,t,R.key,false),o=l&&(choose(l,R.key)||l[0]);
    if(!o){const x=!by&&nextRun(st,t);if(x)at=x.at;else if(!by)at=null;break} // w ciągu kilku godzin nic nie jedzie: od razu do najbliższego kursu
    if(o.arr>R.arr){
      if(!by){at=t;break}
      if(ok(o.arr)){at=o.arr;break} // z tym terminem wciąż wygrywa obecny kurs: szukamy dalej
    }
    t=o.dep+1;
  }
  if(by&&at<=R.arr)for(const h of[60,180,420,720,1080,1440,2880])if(ok(R.arr+h)){at=R.arr+h;break}
  route.noRegio=no;return by&&at<=R.arr?null:at; // null: w ciągu trzech dni nie ma nic późniejszego
}
// Ostatnie połączenie tego samego rodzaju, które rusza przed obecnym: cofamy się coraz dalej, a potem idziemy do przodu.
function earlier(){
  const R=route.result,st=route.stops,key=R.key,no=route.noRegio;let hit=null;
  if(route.by){let D=R.arr-1;for(let n=0;n<8;n++){const l=options(st,D,key),o=l&&(choose(l,key)||l[0]);if(!o)break;if(o.dep<R.dep){hit=o;break}D=o.arr-1}route.noRegio=no;return hit}
  for(const back of[45,120,300,720,1440]){
    let t=R.dep-back;for(let n=0;n<40;n++){const l=options(st,t,key),o=l&&(choose(l,key)||l[0]);if(!o||o.dep>=R.dep||o.arr>=R.arr)break;hit=o;hit.seek=t;t=o.dep+1}
    if(hit)break;
  }
  route.noRegio=no;return hit;
}
const OPT={fast:'Najszybsza',few:'Najmniej przesiadek',eco:'Oszczędna',regio:'Bez IC',cheap:'Najtańsza'};
function optText(R){
  const fast=route.opts[0],l=[],is=k=>R.tags.includes(k),late=route.by?R.dep<fast.dep?`Wyjeżdżasz ${minText(fast.dep-R.dep)} wcześniej niż w pierwszej propozycji.`:'':R.arr>fast.arr?`Na miejscu ${minText(R.arr-fast.arr)} później niż w pierwszej propozycji.`:'';
  if(is('eco'))l.push('Bez droższych pociągów: EIP, EIC i EC.');
  if(is('regio')&&anyIC())l.push('Bez IC, TLK, EIC, EIP, EC, Leo Express i RegioJet.');
  if(is('flix'))l.push('FlixBusem zamiast pociągów dalekobieżnych.');
  if(is('cheap'))l.push(R.ex?`Pociągami dalekobieżnymi jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi.`:'Cała trasa bez pociągów dalekobieżnych.');
  if(R!==fast){if(late)l.push(late)}
  else if(!fast.ex)l.push(R.legs.every(q=>q.parts.every(g=>!g.r||tramG(g.g)))?'Cała trasa '+(R.legs.some(q=>q.parts.some(g=>g.r&&busG(g.g)))?R.legs.some(q=>q.parts.some(g=>g.r&&g.col===PKSC))?R.legs.every(q=>q.parts.every(g=>!g.r||busG(g.g)))?'autobusem.':'autobusami i tramwajem.':'komunikacją miejską.':'tramwajem.'):'Ta trasa nie korzysta z pociągów dalekobieżnych.');
  else if(route.noRegio)l.push(route.by?'Samymi pociągami regionalnymi nie da się dojechać na tę godzinę.':'O tej porze nie ma tu połączenia samymi pociągami regionalnymi.');
  if(route.far&&route.far.km&&R.legs.some(q=>q.parts.some(g=>g.walk&&g.km>.6)))l.push('Bez dłuższego dojścia pieszo nie ma tu połączenia albo jest dużo dłuższe, dlatego trasa je zawiera.');
  return l.join(' ');
}
// ---- Ceny z cenników (prices.js): bilet normalny, klasa 2. Wynik to widełki [od, do] w złotych.
const Z={};
const band=(t,km)=>{const l=CENY.t[t],k=Math.max(1,Math.round(km));for(let i=0;i<l.length;i+=2)if(k<=l[i])return l[i+1];return null};
const inArea=(k,l)=>{Z.a=Z.a||{};const s=Z.a[k]||(Z.a[k]=new Set(CENY.a[k]));return l.every(v=>s.has(v))};
// miasto z cennika EIC i EIP: „Kraków” obejmuje wszystkie stacje w Krakowie
const cityOf=v=>{const m=Z.c||(Z.c=new Map());if(m.has(v))return m.get(v);const n=ST[v][0].replace(/[()]/g,'');let b=-1;CENY.n.forEach((c,i)=>{if((n===c||n.startsWith(c+' '))&&(b<0||c.length>CENY.n[b].length))b=i});m.set(v,b);return b};
function relFare(kind,g){
  const x=cityOf(g.ids[0]),y=cityOf(g.ids[g.ids.length-1]);if(x<0||y<0||x===y)return null;
  const k=Math.min(x,y)+','+Math.max(x,y),l=CENY.r[kind][k];if(!l)return null;
  const on=new Set(g.ids.map(cityOf)),ok=l.filter(r=>r.slice(1).every(c=>on.has(c))).sort((p,q)=>q.length-p.length),r=ok[0]||[...l].sort((p,q)=>p[0]-q[0])[0],lo=CENY.r[kind+'p'][k];
  return[Math.min(lo&&r.length===1?lo:r[0]*.44,r[0]),r[0]];
}
const abroad=g=>[g.ids[0],g.ids[g.ids.length-1]].some(v=>ST[v][3]&32);
// rodzaj biletu, na który jedzie się tym pociągiem; kolejne odcinki tego samego rodzaju to jeden bilet
function fareKind(g){
  const c=T.ag[g.g[0]][0],n=g.g[1];if(c==='FLIX'||c==='POLONUS'||c==='NEOBUS')return c;
  if(c==='IC')return n==='EIP'||n==='EIC'?n:n==='EC'?'EC':'IC';
  if(honOn&&c==='KM'&&honored(g))return'ZTM';if(c==='PR'&&/^IR/.test(n))return'IR';if(c==='LKA'&&n==='ŁS')return'LS';if(c==='SKM'||c==='METRO')return'ZTM';if(c==='BUS'){const p=PK.find(p=>p.ct===T.ag[g.g[0]][3]);return p.city<0?'P:'+T.ag[g.g[0]][1]:p.name==='Warszawa'?'ZTM':'M:'+p.name}if(c==='TRAM'){const m=CT[T.ag[g.g[0]][3]][0];return m==='Warszawa'?'ZTM':'M:'+m}return c;
}
const flat=t=>t==null?null:[t,t];
function fare(kind,l){
  const km=l.reduce((s,g)=>s+g.km,0),st=[...new Set(l.flatMap(g=>g.stops.map(s=>s[0])))],min=l[l.length-1].arr-l[0].dep;
  const ic=()=>{const p=band('ICp',km),b=band('IC',km);return b==null?null:[p,b]};
  if(kind.startsWith('P:')||kind.startsWith('M:')&&st.some(v=>ST[v][3]&512))return null; // poza strefą miejską i u przewoźników regionalnych cen nie znamy
  if(kind.startsWith('M:')){const t=CENY.m&&CENY.m[kind.slice(2)];if(!t)return null;if(t.one)return flat(t.one*l.length);const x=t.find(q=>min<=q[0]);return flat(x?x[1]:Math.ceil(min/t[t.length-1][0])*t[t.length-1][1])}
  switch(kind){
    case'IC':return ic();
    case'EIC':case'EIP':return relFare(kind,l[0]);
    case'EC':{const p=ic(),e=relFare('EIC',l[0]);return p&&e?[Math.min(p[0],e[0]),Math.max(p[1],e[1])]:p} // kategoria cenowa EC zależy od pociągu
    case'IR':return flat(band('IR',km));
    case'LS':return[band('LSl',km),band('LS',km)];
    case'LKA':return[band('LKAl',km),band('LKA',km)];
    case'KW':{const w=band('KWw',km);return[band('KW',km),w==null?band('KW',km):w]}
    case'KD':case'KM':return flat(band(kind,km));
    case'SKMT':return inArea('POM',st)?flat(band('POM',km)):null;
    case'AR':return flat(inArea('KUA',st)?band('KUJ',km):inArea('POM',st)?band('POM',km):band('PR',km));
    case'KML':if(st.some(v=>ST[v][3]&32))return null; // eslint-disable-line no-fallthrough
    case'PR':{
      if(inArea('MAL',st)){const air=[l[0].ids[0],l[l.length-1].ids.slice(-1)[0]];if(air.some(v=>ST[v][0]==='Kraków Lotnisko'))return flat(air.every(v=>ST[v][0].startsWith('Kraków'))?20:band('LOT',km));return flat(band('MAL',km))}
      if(kind==='KML')return flat(band('KML',km));
      for(const[k,t]of[['POM','POM'],['PODK','PODK'],['KUJ','KUJ']])if(inArea(k,st)){const v=band(t,km);if(v!=null)return flat(v)}
      return flat(band('PR',km));
    }
    case'WKD':return flat(min<=19?4.1:min<=38?6.3:9.2);
    case'ZTM':{const one=st.every(v=>isTram(v)?!(ST[v][3]&512):/^(Warszawa|Metro) /.test(ST[v][0])),full=one?min<=20?3.4:min<=75?4.4:8.8:min<=20?3.4:min<=90?7:14,WL=PK.length&&PK[0].local,L=WL&&l.every(g=>busG(g.g)&&WL[g.g[1]])?l.reduce((s,g)=>s+WL[g.g[1]],0):1e9;return flat(Math.min(full,L))}
  }
  return null;
}
const SHARED=new Set(['IC','EC','EIC','EIP','PR','IR','SKMT','LKA','LS','KM','KD','KS','KW','KML','AR']),EXTRA=new Set(['IC','EC','EIC','EIP','IR','LS']);
const company=k=>({EC:'IC',EIC:'IC',EIP:'IC',IR:'PR',LS:'LKA'})[k]||k;
const cityMax=k=>{const t=CENY.m&&CENY.m[k.slice(2)];return t&&!t.one?t[t.length-1][0]:1e4};
const HON=['S1','S2','S3','S4','S40'],HON_ENDS=[['Pruszków','Otwock'],['Warszawa Lotnisko Chopina','Sulejówek Miłosna'],['Warszawa Lotnisko Chopina','Warszawa Wschodnia'],['Piaseczno','Legionowo Piaski'],['Piaseczno','Legionowo Piaski']];
// odcinki wspólne KM i SKM bierzemy z tras SKM, między stacjami podanymi w komunikacie
function honSets(){
  if(honSets.T===T)return honSets.l;honSets.T=T;const l=HON.map(()=>new Set()),I=n=>ST.findIndex(s=>s[0]===n);
  for(const r of new Set(T.trip.run)){const g=T.poc[r.g];if(g[0]==null||T.ag[g[0]][0]!=='SKM')continue;const k=HON.indexOf(g[1]);if(k<0)continue;const p=[r.S.st[0]];for(const h of r.S.hops)p.push(...T.path(h).slice(1));
    const[a,b]=HON_ENDS[k].map(n=>p.indexOf(I(n))),x=a<0&&b<0?null:[Math.min(a<0?1e9:a,b<0?1e9:b),Math.max(a,b)];if(a>=0&&b>=0)for(const v of p.slice(x[0],x[1]+1))l[k].add(v)}
  return honSets.l=l;
}
const honored=g=>T.ag[g.g[0]][0]==='KM'&&!g.g[2]&&honSets().some(s=>g.stops.every(q=>s.has(q[0])));
let honOn=false;
// liczymy z honorowaniem i bez niego, zostaje tańszy zestaw biletów
function priceOf(o){
  honOn=false;const a=priceRaw(o);if(!a||!o.legs.some(q=>q.parts.some(g=>g.r&&honored(g))))return a;
  honOn=true;const b=priceRaw(o);honOn=false;if(b&&b.p&&(!a.p||b.p[1]<a.p[1]-.01)){b.hon=true;return b}if(b&&!a.p&&b.part&&(!a.part||b.part[1]<a.part[1]-.01)){b.hon=true;return b}return a;
}
function priceRaw(o){
  if(typeof CENY==='undefined'||!T)return null;
  const all=o.legs.flatMap(l=>l.parts),run=all.filter(g=>g.r),tk=[];if(!run.length)return null;
  for(const g of run){const k=fareKind(g);let z=tk[tk.length-1];if(k==='ZTM'){const y=tk.findLast(t=>t.k===k),p=l=>(fare(k,l)||[0,1e9])[1];z=y&&g.arr-y.l[0].dep<=90&&p([...y.l,g])<=p(y.l)+p([g])?y:null}if(z&&z.k===k&&(!['EIC','EIP','EC'].includes(k)||g.stay)&&(k!=='ZTM'&&!k.startsWith('M:')||g.arr-z.l[0].dep<=(k==='ZTM'?90:cityMax(k))))z.l.push(g);else tk.push({k,l:[g]})}
  for(const t of tk){
    const x=t.l[0],y=t.l[t.l.length-1];t.a=x.ids[0];t.b=y.ids[y.ids.length-1];t.km=t.l.reduce((s,g)=>s+g.km,0);
    if(t.k==='FLIX')t.why='cena zmienna';else if(t.k==='POLONUS'||t.k==='NEOBUS')t.why='cena u przewoźnika';else if(t.l.some(abroad))t.why='trasa zagraniczna';else{t.p=['EIC','EIP','EC'].includes(t.k)&&t.l.length>1?fare(t.k,[{...x,ids:t.l.flatMap(g=>g.ids),stops:t.l.flatMap(g=>g.stops),km:t.km,arr:y.arr}]):fare(t.k,t.l);if(!t.p||t.p.some(v=>v==null)){t.p=null;t.why='brak cennika'}}
  }
  const sum=tk.every(t=>t.p)?[0,1].map(i=>tk.reduce((s,t)=>s+t.p[i],0)):null;
  // Wspólny Bilet: jedna opłata za całą drogę plus różnice za pociągi droższe od regionalnych
  let wb=null;const km=tk.reduce((s,t)=>s+t.km,0);
  if(o.legs.length===1&&new Set(tk.map(t=>company(t.k))).size>1&&km<=1400&&tk.every(t=>SHARED.has(t.k)&&t.why!=='trasa zagraniczna'&&(t.p||!EXTRA.has(t.k)))
    &&run.every((g,i)=>!i||g.stay||g.dep-run[i-1].arr>=10)&&all.every(g=>g.r||/^(Warszawa|Częstochowa)/.test(ST[g.ids[0]][0])&&/^(Warszawa|Częstochowa)/.test(ST[g.ids[1]][0]))
    &&!tk.some(t=>[t.a,t.b].some(v=>ST[v][0]==='Kraków Lotnisko')))
    wb=[0,1].map(i=>band('WB',km)+tk.reduce((s,t)=>s+(EXTRA.has(t.k)?Math.max(0,t.p[i]-band('WB',t.km)):0),0));
  // student: 51% ulgi ustawowej w pociągach, 50% w komunikacji miejskiej
  const cutP=(p,k)=>p&&p.map(v=>Math.round(v*(k==='ZTM'||k.startsWith('M:')?50:49))/100);
  if(stud){for(const t of tk)if(t.p)t.p=cutP(t.p,t.k);if(sum)for(const i of[0,1])sum[i]=tk.reduce((s,t)=>s+t.p[i],0);if(wb)wb=cutP(wb,'WB')}
  const best=wb&&(!sum||wb[1]<sum[1]-.01)?wb:sum;
  // part: suma znanych biletów, gdy brakuje tylko ceny autobusów
  const part=!best&&tk.some(t=>t.p)&&tk.every(t=>t.p||t.l.every(g=>g.r.fx||g.r.po||busG(g.g)))?[0,1].map(i=>tk.reduce((s,t)=>s+(t.p?t.p[i]:0),0)):null;
  return{tk,sum,wb,p:best,part,joint:best!=null&&best===wb};
}
let stud=store('bilet')==='student';
const zl=v=>v.toFixed(2).replace('.',',').replace(',00','');
const zlRange=p=>p[1]-p[0]<.01?zl(p[1])+' zł':zl(Math.floor(p[0]))+'–'+zl(p[1])+' zł';
const KIND={ZTM:'ZTM Warszawa',IR:'PolRegio interREGIO',LS:'ŁKA Sprinter',IC:'PKP Intercity IC/TLK',EC:'PKP Intercity EC',EIC:'PKP Intercity EIC',EIP:'PKP Intercity EIP'};
// najtańsza: najniższa cena, za którą bilet kupisz zawsze (bez liczenia na Promo); przy remisie wszystkie
function cheapest(){
  const l=route.opts||[],k=l.filter(o=>o.price&&o.price.p);if(l.length<2||k.length<2)return{on:()=>false};
  const min=Math.min(...k.map(o=>o.price.p[1])),low=k.filter(o=>o.price.p[1]<min+.01),promo=k.filter(o=>!low.includes(o)&&o.price.p[0]<Math.min(...low.map(q=>q.price.p[0]))-.5).sort((x,y)=>x.price.p[0]-y.price.p[0])[0];
  return{on:o=>low.includes(o)&&low.length<l.length,all:k.length===l.length,promo};
}
// przy „Przyjazd o” pierwsza propozycja to najpóźniejszy wyjazd; „Najszybsza” należy się najkrótszej podróży
const pksOf=o=>o.legs.some(q=>q.parts.some(g=>g.r&&g.col===PKSC))?['PKS']:[],fxOf=o=>o.fx?['FlixBus']:[],
  // „Bez IC” mówi coś tylko wtedy, gdy inna propozycja jedzie takim pociągiem
withIC=o=>o.legs.some(q=>q.parts.some(g=>g.r&&g.r.ex&&!g.r.fx)),anyIC=()=>!route.opts||route.opts.some(withIC),
  noTag=k=>k==='regio'&&!anyIC()||!OPT[k]?[]:[OPT[k]],
  tagNames=o=>{if(!route.opts)return[...o.tags.flatMap(k=>OPT[k]||[]),...fxOf(o),...pksOf(o)];const q=route.opts.reduce((x,y)=>y.min<x.min?y:x);const e=route.opts.reduce((x,y)=>(route.by?y.dep>x.dep:y.arr<x.arr)?y:x);return[...(q===o?['Najszybsza']:o===e?[route.by?'Najpóźniejszy wyjazd':'Wcześniej']:[]),...o.tags.flatMap(k=>k==='fast'?[]:k==='alt'||k==='few'?[]:noTag(k)),...fxOf(o),...pksOf(o),...(!o.changes?['Bezpośrednio']:route.opts.every(x=>x.changes>=o.changes)&&route.opts.some(x=>x.changes>o.changes)?[OPT.few]:[])]};
const tagCls={'Bezpośrednio':'dir','Oszczędna':'eco','Najmniej przesiadek':'few',FlixBus:'flx',PKS:'pks'};
const lineOf=g=>g.g[1]||T.ag[g.g[0]][0],optLines=o=>`<span class="lns">${o.legs.flatMap(q=>q.parts.filter(g=>g.r&&!g.stay).map(g=>pill(lineOf(g),g.col)+opoTag(opoTop(g)))).join('')}</span>`;
const optName=o=>!tagNames(o).length?o.legs.flatMap(q=>q.parts.filter(g=>g.r).map(lineOf)).join(', '):tagNames(o).map((n,i)=>i&&n!=='PKS'&&!n.startsWith('Flix')?n[0].toLowerCase()+n.slice(1):n).join(' i ');
const priceLine=o=>o.price&&o.price.p?(o.price.p[1]-o.price.p[0]<.01?'ok. ':'')+zlRange(o.price.p):o.price&&o.price.part?(o.price.part[1]-o.price.part[0]<.01?'ok. ':'')+zlRange(o.price.part)+' + bus':'cena nieznana';
function priceBox(o){
  const q=o.price;if(!q)return'';
  const name=t=>t.k.startsWith('M:')?'bilet miejski, '+t.k.slice(2):KIND[t.k]||T.ag[t.l[0].g[0]][1],has=k=>q.tk.some(t=>k.includes(t.k));
  let h=`<details class="fare"><summary>Bilety: ${esc(priceLine(o))}</summary><ul>`+q.tk.map(t=>`<li><span>${esc(ST[t.a][0])} – ${esc(ST[t.b][0])}<small>${esc(name(t))}</small></span><b>${t.p?zlRange(t.p):t.why}</b></li>`).join('')+'</ul>';
  if(q.part)h+='<p>„+ bus” oznacza, że trzeba doliczyć bilet na autobus, którego ceny nie znamy.</p>';
  if(q.joint)h+=`<p>Osobne bilety${q.sum?' kosztowałyby '+zlRange(q.sum):' trudno wycenić'}. Suma u góry to Wspólny Bilet: jeden bilet na pociągi różnych przewoźników, z przesiadkami co najmniej 10 minut.</p>`;
  h+=(stud?'<p>Bilet studencki, klasa 2: 51% zniżki w pociągach (do 26 lat) i 50% w komunikacji miejskiej, liczone od cenników. Bez innych ofert;':'<p>Bilet normalny, klasa 2, według cenników. Bez ulg i ofert specjalnych;')+' liczba kilometrów jest przybliżona, więc cena może się trochę różnić.</p>';
  if(q.hon)h+='<p>Od 13.12.2026 do 11.12.2027 bilety ZTM, także czasowe i jednorazowe, są ważne w pociągach Kolei Mazowieckich na tym odcinku. Bilet kartonikowy bez skasowania trzeba opisać na odwrocie datą i godziną.</p>';
  if(has(['IC','EC','EIC','EIP']))h+='<p>PKP Intercity: wyższa kwota to cena bazowa, czyli najwyższa. Niższa to najtańsze Promo, dopóki są takie bilety'+(stud?'; nie każda promocja musi łączyć się z ulgą':'')+'.</p>';
  if(has(['NEOBUS']))h+='<p>Cen biletów Neobusa nie znam. Sprawdź je na <a href="https://neobus.pl" target="_blank" rel="noopener">neobus.pl</a>. W Rzeszowie i Niebylcu możliwa jest przesiadka do innego autobusu.</p>';
  if(has(['POLONUS']))h+='<p>Cen biletów Polonusa nie znam. Sprawdź je na <a href="https://pkspolonus.pl" target="_blank" rel="noopener">pkspolonus.pl</a>.</p>';
  if(has(['FLIX']))h+='<p>FlixBus nie ma stałego cennika: cena zależy od dnia i liczby wolnych miejsc. Sprawdź ją na <a href="https://www.flixbus.pl" target="_blank" rel="noopener">flixbus.pl</a>.</p>';
  if(has(['EC']))h+='<p>EC: widełki obejmują cennik IC i EIC, bo cena zależy od pociągu.</p>';
  if(has(['LKA','LS','KW']))h+='<p>Ten przewoźnik ma dwie taryfy, stąd widełki.</p>';
  if(q.tk.some(t=>t.k==='ZTM'||t.k.startsWith('M:')))h+='<p>Bilet miejski: najtańszy papierowy czasowy albo jednorazowy na ten przejazd. W aplikacjach bywa taniej, a mieszkańcy często mają zniżki.</p>';
  return h+'</details>';
}
const changesText=n=>!n?'bez przesiadek':n===1?'1 przesiadka':n+(n%10>1&&n%10<5&&(n%100<10||n%100>20)?' przesiadki':' przesiadek');
const validity=()=>`<p>Rozkład na ${day(T.od)} – ${day(T.do)}${dayOf(Math.max(nowMin(),route.at||0))>=T.len?'. Ten okres już minął: godziny pochodzą z ostatniego tygodnia rozkładu i mogą być nieaktualne':''}.</p>`;
const MON=['stycznia','lutego','marca','kwietnia','maja','czerwca','lipca','sierpnia','września','października','listopada','grudnia'];
const onlyDays=g=>{const d=g[8];if(!d)return'';if(d.length>12)return'kursuje tylko w wybrane dni';const m=new Map();for(const x of [...d].sort((a,b)=>(a<T.od.slice(4))-(b<T.od.slice(4))||a-b)){const k=+x.slice(0,2);if(!m.has(k))m.set(k,[]);m.get(k).push(+x.slice(2))}return'kursuje tylko '+[...m].map(([k,l])=>l.join(', ')+' '+MON[k-1]).join(', ')};
// ten sam pociąg bywa w rozkładzie w kilku wariantach: zbieramy daty wszystkich, które jadą z a do b
const legDays=(g,a,b)=>{const s=new Set(g[8]);for(const[r,i]of atOf(a)){const p=T.poc[r.g];if(p[8]&&p[0]===g[0]&&p[1]===g[1]&&p[6]===g[6]&&r.S.st.indexOf(b,i+1)>0)for(const d of p[8])s.add(d)}return onlyDays({8:[...s]})};
const busG=g=>g[0]!=null&&T.ag[g[0]][0]==='BUS',tramG=g=>g[0]!=null&&(T.ag[g[0]][0]==='TRAM'||busG(g));
const oldOf=ct=>{const p=PK.find(p=>p.ct===ct);return p&&p.old},OLDT=p=>`<p class="warn">Rozkład autobusów i trolejbusów, ${esc(p.name)}, pochodzi ${esc(p.old)}. Nowszego nie udało się pobrać, więc godziny mogą być nieaktualne.</p>`;
const icName=g=>g&&g.r&&!g.g[2]&&T.ag[g.g[0]][0]==='IC'?(g.no||'').replace(/^\S+\s*/,''):'',twoParts=(p,g)=>{const a=icName(p);return a&&!/^Ex/.test(a)&&a===icName(g)&&p.no!==g.no};
const trainName=g=>g[2]?'autobus':g[0]!=null&&T.ag[g[0]][1];
const trainHead=(g,no,sub)=>{const m=/^(\S+)\s*(.*)$/.exec(no||''),nr=m?m[1]:'',name=m&&m[2],who=trainName(g),low=[name?who:'',sub].filter(Boolean).join(', ');
  return`<div class="tn">${pill(g[1]||T.ag[g[0]][0],colAg(g))}<div><b>${esc(name||who)}</b>${nr?` <span>${esc(nr)}</span>`:''}${low?`<small>${esc(low)}</small>`:''}</div></div>`};
const placesText=(g,n)=>tramG(g.g)||g.r.fx||g.r.po?n+' '+(n===1?'przystanek':n%10>1&&n%10<5&&(n%100<10||n%100>20)?'przystanki':'przystanków'):stopsText(n);
const pointRow=(t,v,cls,name)=>`<button class="pt ${cls}" data-st="${v}"><time>${hm(t)}</time><b>${esc(name||ST[v][0])}</b></button>`;
const WALK='<svg role="img" aria-label="pieszo" viewBox="0 0 24 24"><circle cx="13.4" cy="3.7" r="2.2"/><path d="M12.6 8.2 10.6 14l3.6 3 1.2 5M10.6 14l-1.2 3.6L6 21.6M12.6 8.2 8.6 9.8l-1.4 3.6M12.6 8.2l2.4 3.4 3.4 1"/></svg>';
// dojście pieszo wygląda jak odcinek trasy, tylko z kropkami; końce pokazujemy, gdy nie ma ich już sąsiedni kurs
const walkRow=(g,first,last)=>{const[a,b]=g.ids,same=ST[a][0]===ST[b][0],nm=v=>same?both(v):'',m=Math.round(g.km*100)*10;return`<li class="train wk"><div class="ride">${first?pointRow(g.dep,a,'first',nm(a)):''}<div class="mid">${WALK}<span>${g.min} min, ${m<1000?m+' m':kmText(g.km)+' km'}</span></div>${last?pointRow(g.arr,b,'last',nm(b)):''}</div></li>`};
function connCard(){
  if(!T)return'<p>Wczytuję rozkład…</p>';if(route.wait)return'<p role="status">Wczytuję autobusy na tę trasę…</p>';
  if(route.fail&&route.off!=null&&ST[route.off][6])return`<h2>Jeszcze nie kursuje</h2><p>${season(route.off)}</p>`+validity();
  if(route.fail&&route.by&&route.at>=nowMin()&&route.at<nowMin()+4320)return`<h2>Nie zdążysz na tę godzinę</h2><p>Żadne połączenie, które jeszcze nie odjechało, nie dojeżdża do stacji ${esc(ST[route.fail[1]][0])} na wybraną godzinę. Wybierz późniejszą godzinę albo „Wyjazd o”, żeby zobaczyć najbliższe połączenia.</p>`+validity();
  if(route.fail&&route.next){const x=route.next,n=dayOf(x.dep)-dayOf(route.from);return`<h2>Brak kursów</h2><p>Najbliższe połączenie ze stacji ${esc(ST[route.fail[0]][0])} do stacji ${esc(ST[route.fail[1]][0])} rusza o ${hmDay(x.dep)}.</p><div class="act"><button data-next="1" class="go">${n===1?'Przejdź do następnego dnia':n?'Przejdź do najbliższego kursu':'Przejdź do '+hm(x.at)}</button></div>`+validity()}
  if(route.fail)return`<h2>Brak połączenia</h2><p>W ciągu trzech dni ${route.by?'przed wybraną godziną':'od wybranej godziny'} nie da się dojechać ze stacji ${esc(ST[route.fail[0]][0])} do stacji ${esc(ST[route.fail[1]][0])}.</p><div class="act"><button data-rails="1">Pokaż drogę po torach</button></div>`+validity();
  if(!route.opts)return'';
  const R=route.result;
  const low=cheapest();let h='<div class="opts">'+route.opts.map(o=>`<button data-opt="${o.key}" aria-pressed="${o===R}"><strong>${hm(o.dep)} – ${hm(o.arr)}</strong><span>${dayName(o.dep)?'odjazd '+dayName(o.dep)+', ':dayName(o.arr)?'przyjazd '+dayName(o.arr)+', ':''}${minText(o.min)}, ${changesText(o.changes)}, ${kmText(o.km)} km</span>${o.price?`<em>${priceLine(o)}</em>`:''}${optLines(o)}<small>${tagNames(o).filter(n=>n!=='Najtańsza').map(n=>`<i${tagCls[n]?` class="${tagCls[n]}"`:''}>${n}</i>`).join('')}${low.on(o)?`<i>Najtańsza</i>`:''}</small></button>`).join('')+'</div><div class="act"><button data-early="1">Wcześniejszy odjazd</button><button data-later="1">Późniejszy odjazd</button></div>';
  if(route.late)h+=`<p class="warn">${route.late==='po'?'Nie ma późniejszego połączenia w ciągu trzech dni.':route.by?'Nie ma już wcześniejszego połączenia.':'W ciągu poprzedniej doby nie ma wcześniejszego połączenia.'}</p>`;else if(R.dep<nowMin())h+='<p class="warn">Ten odjazd już był.</p>';route.late=false;
  if(low.promo)h+=`<p>Z tanim biletem Promo mniej może kosztować „${optName(low.promo)}”: od ${zl(Math.floor(low.promo.price.p[0]))} zł.</p>`;
  if(route.nobus)h+='<p class="warn">Nie udało się wczytać części autobusów, więc trasa ich nie uwzględnia.</p>';
  const ot=optText(R);h+=priceBox(R)+(ot?`<p>${ot}</p>`:'');
  const w0=R.dep-route.from;if(w0>=90&&!route.by)h+=`<p class="warn">Najlepsze połączenie rusza o ${hmDay(R.dep)}, za ${minText(w0)}.</p>`;
  let prev=null,due=0;
  const opoPart=g=>{const a=opoDep(g),b=opoArr(g);if(a==='x')return`<p>${opoTag(a)}</p>`;const x=opoTag(opoTop(g));return x?`<p>${x}</p><p>Odjazd ok. ${hm(g.dep+a)}, na miejscu ok. ${hm(g.arr+b)}.</p>`:''};
  R.legs.forEach(l=>{
    if(R.legs.length>1)h+=`<h3>${esc(ST[l.a][0])} – ${esc(ST[l.b][0])}, ${hm(l.dep)} – ${hm(l.arr)}</h3>`;
    h+='<ol class="way">';
    l.parts.forEach((g,n)=>{
      const A=ST[g.ids[0]][0],B=ST[g.ids[g.ids.length-1]][0];
      if(prev!=null&&g.r&&!(n===1&&l===R.legs[0]&&l.parts[0].walk)){const w=g.dep-prev;h+=g.stay?`<li class="walk"><b>Zostajesz w tym samym ${busG(g.g)||g.r.fx||g.r.po?'autobusie':tramG(g.g)?'tramwaju':'pociągu'}</b></li>`:w>=90?`<li class="walk"><b>Czekanie ${minText(w)}</b><p class="warn">${night(prev,g.dep)?'Pierwszy kurs rano':'Następny kurs'} o ${hmDay(g.dep)}</p></li>`:`<li class="walk"><b>Przesiadka, ${minText(w)}</b>${n&&ST[l.parts[n-1].ids[l.parts[n-1].ids.length-1]][0]===A?'':`<p>${esc(A)}</p>`}${twoParts(l.parts[n-1],g)?'<p>To dwie części tego samego połączenia, stąd ta sama nazwa. Część wagonów może jechać dalej bez przesiadki, sprawdź przy zakupie biletu.</p>':''}</li>`}
      if(g.r&&!g.stay){const x=opoDep(g);if(due>g.dep+(x==='x'?0:x))h+=`<li class="walk"><p class="warn">Przez opóźnienie możesz nie zdążyć na ten kurs.</p></li>`}
      due=g.walk?(due?due+g.min:0):(x=>x!=='x'&&x>=OPO.min?g.arr+x:0)(opoArr(g));prev=g.arr;
      if(g.walk){h+=walkRow(g,!n,n===l.parts.length-1);return}
      const mid=g.stops.slice(1,-1),len=`${minText(g.min)}, ${kmText(g.km)} km`,Z=g.ids[g.ids.length-1];
      h+=`<li class="train" style="--c:${cssCol(g.col)}">${trainHead(g.g,g.no,'kierunek '+ST[g.end][0]+(tramG(g.g)&&T.ag[g.g[0]][4]>>>realDay(dayOf(g.dep))&1?oldOf(T.ag[g.g[0]][3])?` (rozkład ${oldOf(T.ag[g.g[0]][3])})`:' (rozkład z podobnego dnia)':''))}
        ${opoPart(g)}<div class="ride">${pointRow(g.dep,g.ids[0],'first')}<div class="mid"><span>${len}</span>${mid.length?`<details><summary>${placesText(g,mid.length)} po drodze</summary>${mid.map(([v,m])=>`<button data-st="${v}" class="stop"><time>${hm(m)}</time><span>${esc(ST[v][0])}</span></button>`).join('')}</details>`:''}</div>${pointRow(g.arr,Z,'last')}</div>
        ${T.ag[g.g[0]][0]==='METRO'?'<p>Metro kursuje co kilka minut, godziny są orientacyjne.</p>':''}${g.r.fx&&abroad(g)?'<p>Godziny za granicą także według czasu polskiego.</p>':''}${g.r.occ?`<p>Pociąg okazjonalny, ${legDays(g.g,g.stops[0][0],g.stops[g.stops.length-1][0])}.</p>`:''}</li>`;
    });
    h+='</ol>';
  });
  if(R.legs.some(l=>l.parts.some(railPart)))h+='<div class="act"><button data-mine="1">Dodaj do moich przejazdów</button></div>';
  return h+opoNote(R.legs.flatMap(l=>l.parts.filter(g=>g.r&&T.ag[g.g[0]][0]!=='METRO').map(g=>g.r)))+validity();
}
const stopRows=(l,rel)=>l.map(([v,m])=>`<button data-st="${v}" class="stop"><span>${esc(ST[v][0])}</span><small>${rel?m?minText(m):'start':hm(m)}</small></button>`).join('');
// czy między tymi chwilami mija noc (jest po drodze 3:00)
const night=(a,b)=>(b%1440+1440)%1440<660&&(Math.floor((b-180)/1440)>Math.floor((a-180)/1440)||(a%1440+1440)%1440<240);
// linia z numerem to jedna pozycja, razem z kierunkiem powrotnym i skróconymi kursami; pociągi bez numeru linii (IC, REG) rozróżniamy po stacjach krańcowych
const lineNo=p=>p[1]&&(tramG(p)||/\d|^RL$/.test(p[1]));
const relKey=r=>{const p=T.poc[r.g],x=r.S.st[0],y=r.S.st[r.S.st.length-1];return(lineNo(p)&&!r.po?[p[0],p[1]]:[p[0],p[1],p[2],Math.min(x,y),Math.max(x,y)]).join('|')};
// najbliższe odjazdy ze stacji: [godzina, przejazd, numer postoju, numer pociągu]
function departures(v,from,count,days,ok){
  const o=[],raz=new Set(); // Neobus: ten sam odjazd z kilku miast początkowych pokazujemy raz
  for(let d=dayOf(from)-1;d<=dayOf(from)+days;d++){
    const k=realDay(d);
    for(const[r,i]of atOf(v)){if(i===r.S.st.length-1||!r.trips||ok&&!ok(r))continue;for(const t of r.trips)if(T.trip.mask[t]>>>k&1){const m=1440*d+T.trip.st[t]+r.dep[i];if(m>=from){if(r.nb){const x=m+'|'+r.S.st[r.S.st.length-1];if(raz.has(x))continue;raz.add(x)}o.push([m,r,i,t])}}}
    if(o.length>=count&&d>=dayOf(from)){o.sort((x,y)=>x[0]-y[0]);if(o[count-1][0]<1440*(d+1))break}
  }
  return o.sort((x,y)=>x[0]-y[0]).slice(0,count);
}
// filtr stacji: q.kind = 'ex' dalekobieżne albo 'reg' regionalne, q.ag = numer przewoźnika
const passes=(q,r)=>(!q.kind||q.kind==='ex'===r.ex)&&(q.ag==null||(isTram(q.id)?T.poc[r.g][1]===q.ag:T.poc[r.g][0]===q.ag));
function filters(q,all){
  if(isTram(q.id)){const num=x=>(/^\d/.test(x)?0:1e4)+(parseInt(x.replace(/\D/g,''))||999),l=[...new Set(all.map(x=>x.g[1]))].sort((x,y)=>num(x)-num(y)||x.localeCompare(y));return l.length>1?`<div class="flt"><select id="ag" aria-label="Linia"><option value="">Wszystkie linie</option>${l.map(x=>`<option value="${esc(x)}"${x===q.ag?' selected':''}>Linia ${esc(x)}</option>`).join('')}</select></div>`:''}
  const kinds=new Set(all.map(x=>x.runs[0].ex)),of=all.filter(x=>!q.kind||q.kind==='ex'===x.runs[0].ex),ags=[...new Set(of.map(x=>x.g[0]))].sort((x,y)=>T.ag[x][1].localeCompare(T.ag[y][1],'pl'));
  let h='';if(kinds.size>1)h+=`<div class="seg" role="group" aria-label="Rodzaj pociągów">${[['','Wszystkie'],['ex','Dalekobieżne'],['reg','Regionalne']].map(([v,t])=>`<button data-kind="${v}" aria-pressed="${(q.kind||'')===v}">${t}</button>`).join('')}</div>`;
  if(ags.length>1||q.ag!=null)h+=`<select id="ag" aria-label="Przewoźnik"><option value="">Wszyscy przewoźnicy</option>${ags.map(x=>`<option value="${x}"${x===q.ag?' selected':''}>${esc(T.ag[x][1])}</option>`).join('')}</select>`;
  return h&&`<div class="flt">${h}</div>`;
}
// --- opóźnienia pociągów na żywo. Plik przygotowuje narzedzia/opoznienia/pobierz.js; kurs rozpoznajemy po przewoźniku, numerze i godzinie startu.
// Strona w Claude nie może pobierać danych z zewnątrz, więc tam opóźnień nie ma. Na GitHub Pages plik leży w gałęzi „live” tego samego repozytorium.
const OPO={t:0,d:null,f:{t:0,d:null},min:3,max:90,old:20},opoUrl=(()=>{const h=location.hostname,m=/^([\w-]+)\.github\.io$/.exec(h);if(m)return`https://raw.githubusercontent.com/${m[1]}/${location.pathname.split('/')[1]||h}/live/opoznienia.json`;return h==='localhost'||h==='127.0.0.1'?'live/opoznienia.json':null})();
const opoOn=(o=OPO)=>!!o.d&&Date.now()-o.t<OPO.max*6e4; // OPO = pociągi, OPO.f = FlixBus
// komunikacja miejska: live/m/klucz.json, pobierany dopiero, gdy na ekranie jest kurs z tego miasta. b = autobusy, r = tramwaje, n = liczba przebiegów w rozkładzie, z którego powstał
const MIA={g0:0,nr:0,m:new Map(),keys:new Set(),max:20},opoDay=d=>{let y=opoDays.get(d);if(!y)opoDays.set(d,y=new Date(T.utc+d*864e5).toISOString().slice(0,10).replace(/-/g,''));return y};
const miaOf=r=>r.slot===SLOTS.rail||r.fx?null:(p=>p&&MIA.keys.has(p.k)?p:null)(r.slot>=SLOTS.pack?PK[r.slot-SLOTS.pack]:PK.find(p=>p.city===r.slot-1)),miaOn=p=>(c=>!!c&&!!c.d&&Date.now()-c.t<MIA.max*6e4)(MIA.m.get(p.k));
async function miaAsk(p,c){
  if(!c)MIA.m.set(p.k,c={t:0,d:null,q:0});c.q=Date.now();
  try{const q=await fetch(opoUrl.replace('opoznienia.json',`m/${p.k}.json`),{cache:'no-cache'});if(!q.ok)return;const J=await q.json(),t=Date.parse(J.t);if(J.v===1&&t)opoNew(()=>{c.t=t;c.d=J})}catch{}
}
function miaVec(r,trip,d){
  const p=miaOf(r),today=dayOf(nowMin());if(!p||d<today-1||d>today)return 0;const c=MIA.m.get(p.k);if(!c||Date.now()-c.q>11e4)miaAsk(p,c);if(!c||!miaOn(p))return 0;
  const bus=r.slot>=SLOTS.pack,o=bus?p:MIA,D=c.d[bus?'b':'r'];return c.d.n[bus?0:1]===o.nr&&D&&D[opoDay(d)]&&D[opoDay(d)][`${r.g-o.g0}|${T.trip.st[trip]}|${r.arr[r.arr.length-1]}`]||0;
}
const opoDays=new Map(),opoVec=(trip,d)=>{
  const r=T.trip.run[trip],o=r.fx?OPO.f:OPO;if(!r.fx&&r.slot!==SLOTS.rail)return miaVec(r,trip,d);if(!opoOn(o))return 0;const D=o.d[opoDay(d)];
  return D&&D[r.fx?`${T.poc[r.g][1]}|${T.trip.st[trip]}|${r.arr[r.arr.length-1]}`:`${T.ag[T.poc[T.trip.run[trip].g][0]][0]}|${T.naz[T.trip.nm[trip]]}|${T.trip.st[trip]}`]||0;
};
// opóźnienie kursu (numer kursu, dzień rozkładu) w danym miejscu: 0 = odjazd ze startu, 2i-1 = przyjazd na i-tą stację, 2i = odjazd z niej; 'x' = odwołany
function opo(trip,d,ev){
  const v=opoVec(trip,d);if(!v)return 0;if(v==='x')return v;let o=0;for(let i=0;i<v.length&&v[i]<=ev;i+=2)o=+v[i+1]||0;return o;
}
const opoTag=x=>x==='x'?'<span class="opo">odwołany</span>':x>=OPO.min?`<span class="opo">opóźniony ${minText(x)}</span>`:'';
const depLate=([m,r,i,t])=>opo(t,Math.round((m-T.trip.st[t]-r.dep[i])/1440),2*i),opoDep=g=>g.lt?opo(g.lt[0],g.lt[1],2*g.lt[2]):0,opoArr=g=>g.lt?opo(g.lt[0],g.lt[1],2*g.lt[3]-1):0,opoTop=g=>{const a=opoDep(g),b=opoArr(g);return a==='x'?a:a>=OPO.min?a:b};
// źródło miewa godzinne przerwy: wtedy piszemy, z której godziny są dane, a po 90 minutach ich nie używamy
const opoAge=(o=OPO)=>`stan na ${clockF.format(o.t)}${Date.now()-o.t>OPO.old*6e4?', nowszych danych chwilowo brak':''}`,opoGone=(o=OPO)=>o.t&&!opoOn(o)?`Opóźnień ${o===OPO?'':'FlixBusa '}chwilowo brak, ostatnie dane z ${clockF.format(o.t)}.`:'';
const opoNote=runs=>[runs.some(r=>r.slot===SLOTS.rail)&&OPO,runs.some(r=>r.fx)&&OPO.f,...new Set(runs.map(miaOf))].filter(Boolean).map(o=>o.k?miaOn(o)?`Opóźnienia: ${o.name}, stan na ${clockF.format(MIA.m.get(o.k).t)}.`:'':opoOn(o)?`Opóźnienia: ${o===OPO?'PKP PLK':'FlixBus'}, ${opoAge(o)}.`:opoGone(o)).filter(Boolean).map(t=>`<p>${t}</p>`).join('');
const opoSig=()=>route.opts?route.opts.map(o=>o.legs.map(l=>l.parts.map(g=>g.lt?opoDep(g)+'.'+opoArr(g):'').join()).join()).join('|'):'';
let opoTimer=0;async function opoLoad(){
  clearTimeout(opoTimer);if(!opoUrl)return;opoTimer=setTimeout(opoLoad,12e4);if(document.hidden||!T)return;
  try{const q=await fetch(opoUrl,{cache:'no-cache'});if(!q.ok)return;const J=await q.json();if(J.v!==1)return;opoNew(()=>{for(const[o,x]of[[OPO,J],[OPO.f,J.f]]){const t=x&&Date.parse(x.t);if(t&&x.d&&typeof x.d==='object'){o.t=t;o.d=x.d}}if(Array.isArray(J.m))MIA.keys=new Set(J.m);LIVE.b=null})}catch{}
}
// nowe dane: odświeżamy to, co jest na ekranie; trasę tylko wtedy, gdy coś się w niej zmieniło
function opoNew(set){
  const was=opoSig(),oks=()=>[opoOn(),opoOn(OPO.f),...PK.filter(p=>MIA.m.has(p.k)&&miaOn(p)).map(p=>p.k)].join(),on=oks();set();
    if(sel&&sel.type==='live'){liveInfo();ask()}else if(sel&&sel.type==='rel')relWay();else if(sel&&sel.type==='station'&&$('deps'))$('deps').innerHTML=depBox(sel);else if(sel&&sel.type==='route'&&(was!==opoSig()||on!==oks()))again();
}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)opoLoad()});
function depBox(q){
  const n=q.more?30:6,now=nowMin(),l=departures(q.id,now,n,3,r=>passes(q,r));if(opoOn()||opoOn(OPO.f)){const L=departures(q.id,now-240,1e3,0,r=>(r.slot===SLOTS.rail||r.fx)&&passes(q,r)).filter(x=>x[0]<now&&x[0]+depLate(x)>=now);l.unshift(...L)}if(MIA.keys.size&&l.some(x=>miaOf(x[1])))l.unshift(...departures(q.id,now-40,1e3,0,r=>miaOf(r)&&passes(q,r)).filter(x=>x[0]<now&&x[0]+depLate(x)>=now));l.sort((a,b)=>a[0]-b[0]);q.next=l.length?Math.min(...l.map(x=>x[0]+(x[0]<now?depLate(x):0))):null;if(!l.length)return'<h3>Najbliższe odjazdy</h3><p>Brak odjazdów w najbliższych dniach.</p>';
  return`<h3>Najbliższe odjazdy</h3><ul class="deps">${l.map(x=>{const[t,r]=x,g=T.poc[r.g],y=r.S.st[r.S.st.length-1],dn=dayName(t);return`<li><button data-rel="${esc(relKey(r))}" data-of="${q.id}" data-t="${t}" data-end="${y}"><time>${hm(t)}${dn?`<small>${dn}</small>`:''}</time>${pill(g[1]||T.ag[g[0]][0],colAg(g))}<span>${esc(ST[y][0])} ${opoTag(depLate(x))}</span></button></li>`}).join('')}</ul>${opoNote(l.map(x=>x[1]))}${q.more||l.length<n?'':'<div class="act"><button data-more="1">Więcej odjazdów</button></div>'}`;
}
// wszystkie linie i relacje przez stację, w obu kierunkach; x i y to krańce najczęstszej trasy
function relations(v){
  if(T.rels.has(v))return T.rels.get(v);const m=new Map();
  for(const[r]of atOf(v)){
    if(!r.first)continue;const p=T.poc[r.g],key=relKey(r);
    if(!m.has(key))m.set(key,{key,g:p,n:0,runs:[]});const q=m.get(key);if(!q.runs.includes(r)){q.runs.push(r);q.n+=p[4]}
  }
  const l=[...m.values()];for(const q of l){q.runs.sort((a,b)=>T.poc[b.g][4]-T.poc[a.g][4]);const by=new Map();for(const a of q.runs){const S=a.S.st,x=S[0],y=S[S.length-1],e=Math.min(x,y)+'|'+Math.max(x,y),o=by.get(e)||[0,x,y];o[0]+=T.poc[a.g][4]||0;by.set(e,o)}[,q.x,q.y]=[...by.values()].reduce((a,b)=>b[0]>a[0]?b:a)}
  l.sort((a,b)=>a.g[2]-b.g[2]||b.n-a.n);T.rels.set(v,l);return l;
}
function highlight(id,runs,hub){
  const E=new Map(),set=new Set([id]),abroad=v=>hub&&!(ST[id][3]&32)&&ST[v][3]&32;
  for(const r of runs){for(const v of r.S.st)if(!abroad(v))set.add(v);for(const h of r.S.hops)T.path(h).forEach((v,n,l)=>{if(n&&!abroad(v)&&!abroad(l[n-1])){const key=edgeKey(l[n-1],v);if(!E.has(key))E.set(key,[l[n-1],v,r])}})}
  const parts=[...E].map(([key,[u,v,r]])=>{const p=shape.get(key)||[[ST[u][1],ST[u][2]],[ST[v][1],ST[v][2]]],xs=p.map(q=>q[0]),ys=p.map(q=>q[1]);return{tram:isTram(u),col:hub&&edge.has(key)?LN[edge.get(key)[0]][2]:colAg(T.poc[r.g]),ids:[u,v],edges:[{key,u,v}],box:[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)]}});
  return{hub,set,ends:[id],legs:[{parts}]};
}
const perDay=n=>n?n+' dziennie':'w wybrane dni';
const relRow=(q,id)=>`<li><button data-rel="${esc(q.key)}" data-of="${id}">${pill(q.g[1]||T.ag[q.g[0]][0],colAg(q.g))}<span>${esc(ST[q.x][0])} – ${esc(ST[q.y][0])}</span></button><p>${esc(trainName(q.g))}${q.runs.every(r=>T.poc[r.g][8])?`${q.g[6]?', '+esc(q.g[6]):''}, ${onlyDays({8:[...new Set(q.runs.flatMap(r=>T.poc[r.g][8]))]})}`:', '+perDay(q.n)}</p></li>`;
// Przystanek FlixBusa bez kursów w okresie rozkładu: ST[i][6] = [pierwszy dzień, [[linia, dokąd, godzina, od kiedy], ...]]
const dayWord=s=>+s.slice(8)+' '+MON[+s.slice(5,7)-1]+' '+s.slice(0,4),season=i=>`W rozkładzie na ${day(T.od)} – ${day(T.do)} nic tu nie jeździ. FlixBus podaje kursy z przystanku ${esc(ST[i][0])} dopiero od ${dayWord(ST[i][6][0])}.`;
function relList(q,nb){
  if(T&&ST[q.id][6]&&!relations(q.id).length){const l=ST[q.id][6][1];q.hl=null;return`<p class="warn">${season(q.id)}</p>${l.length?`<h3>Zapowiedziane odjazdy</h3><ul>${l.map(([no,to,h,d])=>`<li><div class="leg">${pill(no,FXC)}<b>${h} ${esc(to)}</b></div><p>od ${dayWord(d)}</p></li>`).join('')}</ul><p>Godzina najczęstszego kursu na danej linii. Mapa nie szuka jeszcze tras na te dni.</p>`:''}`}
  if(!T)return'<p>Wczytuję rozkład…</p>';
  if(isTram(q.id)&&packsAt(q.id).length&&!T.at[q.id].length)return'<p>Wczytuję rozkład autobusów…</p>';const all=relations(q.id),l=all.filter(x=>passes(q,x.runs[0]));if(!all.length)return`<p>W rozkładzie na ${day(T.od)} – ${day(T.do)} ${isTram(q.id)?'nie zatrzymuje się tu żaden '+(isBus(q.id)?'autobus':'tramwaj')+(CT[ST[q.id][4]][3]?'. '+esc(CT[ST[q.id][4]][0])+' nie udostępnia rozkładu tramwajów, więc znamy tylko tory i przystanki':''):'nie zatrzymuje się tu żaden pociąg'}.${near[q.id].some(([i])=>T.at[i].length)?' Sprawdź stacje tuż obok.':''}</p>`;
  q.hl=highlight(q.id,l.flatMap(r=>r.runs),true);const rough=all.some(x=>tramG(x.g))&&all.some(x=>tramG(x.g)&&oldOf(T.ag[x.g[0]][3]))?OLDT(PK.find(p=>p.old&&all.some(x=>tramG(x.g)&&T.ag[x.g[0]][3]===p.ct))):all.some(x=>tramG(x.g))&&all.some(x=>T.ag[x.g[0]][4])?'<p>Przewoźnik nie podał jeszcze rozkładu na wszystkie te dni. W brakujące dni pokazujemy kursy z podobnego dnia.</p>':'';const some=q.all?l:l.slice(0,12);
  return`${filters(q,all)}<div id="deps">${depBox(q)}</div>${nb}<h3>Linie (${l.length})</h3><ul>${some.map(r=>relRow(r,q.id)).join('')}</ul>${some.length<l.length?`<div class="act"><button data-all="1">Pokaż wszystkie linie</button></div>`:''}${rough}${validity()}`;
}
const nice=s=>s&&s===s.toUpperCase()?s.toLowerCase().replace(/(^|[\s-])(\S)/g,(_,a,b)=>a+b.toUpperCase()):s;
function relHead(r,pick,S){
  if(pick)r={...r,g:T.poc[pick[1].g]};const who=trainName(r.g);let no=pick?T.naz[T.trip.nm[pick[3]]]||'':'';
  if(!no){const l=new Set(r.runs.flatMap(x=>(x.trips||[]).map(t=>T.naz[T.trip.nm[t]]||'')));if(l.size===1)no=[...l][0]} // cała relacja to jeden pociąg
  const m=/^(\S+)\s*(.*)$/.exec(no),name=m&&m[2]||nice(r.g[6])||'',x=pick?S.st[0]:r.x,y=pick?S.st[S.st.length-1]:r.y;
  return`<div class="tn rh">${pill(r.g[1]||T.ag[r.g[0]][0],colAg(r.g))}<div><h2>${esc(name||who)}</h2>${m?` <span>${esc(m[1])}</span>`:''}<p>${esc(ST[x][0])} – ${esc(ST[y][0])}</p>${name?`<small>${esc(who)}</small>`:''}</div></div>`;
}
const TRI='<svg viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="M8 4h8a3 3 0 0 1 3 3v8a3 3 0 0 1-2.4 2.9L18.5 21h-2.4l-1.7-3H9.6L7.9 21H5.5l1.9-3.1A3 3 0 0 1 5 15V7a3 3 0 0 1 3-3zM7.5 7v4.5h9V7zM8.7 13.3a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6zM15.3 13.3a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6z"/></svg>';
// przebieg kursu: przystanki po kolei i ikonka pociągu tam, gdzie teraz jest; minięte przystanki zwijamy
function wayRows(q,a,pick,o){
  const S=a.S.st,N=S.length-1,tr=q.tr,t=tr?secNow():0;let on=false,late=0,h='';
  if(tr){const p=livePos(tr,t),x=t-tr.s;on=!tr.off&&x>=0&&x<tr.arr[N];late=tr.off?'x':on?tr.late:depLate(pick);h+=`<div class="now"><p>${[trainAt(tr,t),opoTag(late)].filter(Boolean).join(' ')}</p>${p||q.near?'<button data-train="1" aria-pressed="'+!!q.near+'" aria-label="Przybliż na pociąg" title="'+(q.near?'Pokaż całą trasę':'Przybliż na pociąg')+'"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="1.5"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg></button>':''}</div>`}
  const fd=!tr&&pick&&(a.fx||miaOf(a))?Math.round((o-T.trip.st[pick[3]])/1440):null;if(fd!=null){late=depLate(pick);if(!late)late=opo(pick[3],fd,1e4);const x=opoTag(late);if(x)h+=`<div class="now"><p>${x}</p></div>`}
  const row=i=>{const v=S[i],at=pick?hm(o+(i<N?a.dep[i]:a.arr[i])):i?minText(a.arr[i]):'start',e=tr&&!tr.off?Math.round(i<N?tr.dep[i]-a.dep[i]:tr.arr[i]-a.arr[i]):fd!=null&&late!=='x'?opo(pick[3],fd,i<N?2*i:2*i-1):0,was=on&&(tr.go?i<=tr.h:i<tr.h),here=on&&i===tr.h;
    return`<button class="pt${i?'':' first'}${i===N?' last':''}${v===q.id?' me':''}${was?' was':''}${here?tr.go?' go':' at':''}" data-st="${v}"><time>${at}</time><b>${esc(ST[v][0])}</b>${e>=OPO.min?`<small>ok. ${hm(o+(i<N?a.dep[i]:a.arr[i])+e)}</small>`:''}${here?`<i class="ti${late>=OPO.min?' late':''}">${TRI}</i>`:''}</button>`};
  const cut=on&&tr.h>3?tr.h:1,mid=S.slice(1,cut).map((v,i)=>row(i+1)).join('');
  h+=`<div class="ride line${pick?'':' rel'}" style="--c:${cssCol(colAg(T.poc[a.g]))}">${row(0)}${mid?`<details${q.past?' open':''}><summary>${cut-1} ${cut-1>1&&(cut-1)%10>1&&(cut-1)%10<5&&((cut-1)%100<10||(cut-1)%100>20)?'minięte przystanki':'miniętych przystanków'}</summary>${mid}</details>`:''}${S.slice(cut).map((v,i)=>row(i+cut)).join('')}</div>`;
  return h+(pick&&T.ag[T.poc[a.g][0]][0]!=='METRO'?opoNote([a]):'');
}
let relTimer=0,relMin=null;
function relWay(){const w=$('way');if(!w||!sel||sel.type!=='rel'||!sel.way)return;const d=w.querySelector('details'),f=document.activeElement;if(d)sel.past=d.open;const key=f&&w.contains(f)?f.dataset.st:null;w.innerHTML=sel.way();if(key!=null){const b=w.querySelector(`[data-st="${key}"]`);if(b)b.focus({preventScroll:true})}ask()}
// pociąg z karty przesuwa się po mapie; ikonka na liście co minutę
const nearBtn=b=>{b.setAttribute('aria-pressed',!!sel.near);b.title=sel.near?'Pokaż całą trasę':'Przybliż na pociąg'};
// cała trasa kursu na ekranie
function frameHl(){const b=sel.hl.legs[0].parts.map(p=>p.box);frame([Math.min(...b.map(q=>q[0])),Math.min(...b.map(q=>q[1])),Math.max(...b.map(q=>q[2])),Math.max(...b.map(q=>q[3]))])}
function relStep(){clearTimeout(relTimer);relTimer=setTimeout(()=>{if(!sel||sel.type!=='rel'||!sel.tr)return;if(!document.hidden){const m=nowMin();if(m!==relMin){relMin=m;relWay()}else ask()}relStep()},Math.max(200,Math.min(1000,12500/k)))}
function relCard(q){
  const r=relations(q.id).find(r=>r.key===q.key);if(!r)return'';
  const l=departures(q.id,Math.min(nowMin(),q.t||1e9),12,8,x=>relKey(x)===q.key),pick=l.find(x=>x[0]===q.t&&x[1].S.st[x[1].S.st.length-1]===q.to)||l.find(x=>x[0]===q.t)||l[0],a=pick?pick[1]:r.runs[0],S=a.S,x=S.st.length-1,way=S.st.join(),by=new Map(),o=pick?pick[0]-a.dep[pick[2]]:0;q.next=l.length?l[0][0]:null;
  if(q.hlOf!==way){q.hlOf=way;q.hl=highlight(q.id,[a],false)} // świeci się tylko trasa wybranego kursu, nie wszystkie warianty
  for(const d of l){const y=d[1].S.st[d[1].S.st.length-1];if(!by.has(y))by.set(y,[]);by.get(y).push(d)}
  q.tr=pick&&a.slot===SLOTS.rail?{i:pick[3],d:Math.round((pick[0]-T.trip.st[pick[3]]-a.dep[pick[2]])/1440),s:pick[0]-a.dep[pick[2]],r:a,h:0}:null;q.way=()=>wayRows(q,a,pick,o);relStep();
  let h=`<div class="top"><button class="back" data-home="${q.id}" aria-label="Wróć do stacji ${esc(ST[q.id][0])}">←</button><span>${esc(ST[q.id][0])}</span></div><button id="x" aria-label="Zamknij">×</button>${relHead(r,pick,S)}<div id="way">${q.way()}</div>`;
  if(!l.length)h+='<p>Brak odjazdów w najbliższych dniach.</p>';
  for(const[y,ds]of by)h+=`<h3>Odjazdy, kierunek ${esc(ST[y][0])}</h3><div class="act times">${ds.map(d=>{const n=dayName(d[0]);return`<button data-pick="${d[0]}" data-end="${y}" aria-pressed="${d===pick}">${hm(d[0])}${n?` <small>${n}</small>`:''}${opoTag(depLate(d))}</button>`}).join('')}</div>`;
  return h+`<p>${r.runs.every(q=>T.poc[q.g][8])?onlyDays({8:[...new Set(r.runs.flatMap(q=>T.poc[q.g][8]))]}).replace(/^k/,'K'):r.n?r.n+' dziennie w obu kierunkach':'Kursuje w wybrane dni'}. ${kmText(S.km[x])} km, ${minText(a.arr[x])}.${a.fx&&(ST[r.x][3]|ST[r.y][3])&32?' Za granicą pokazujemy tylko przystanek przy granicy i końcowy, godziny według czasu polskiego.':''}</p>`;
}
// Odcinki tego samego koloru łączymy raz w długie ciągi: mniej kresek do malowania w każdej klatce.
function chains(R){
  if(R.ch)return R.ch;const o=[],pts=q=>shape.get(q.key)||[ST[Math.min(q.u,q.v)],ST[Math.max(q.u,q.v)]].map(s=>[s[1],s[2],1e9]);
  const item=q=>{let p=pts(q);if(q.u>q.v)p=[...p].reverse();let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const t of p){x0=Math.min(x0,t[0]);x1=Math.max(x1,t[0]);y0=Math.min(y0,t[1]);y1=Math.max(y1,t[1])}return[p,x0,y0,x1,y1]};
  const all=R.legs.flatMap(l=>l.parts);
  if(!R.hub)for(const g of all)o.push({g,run:g.walk?null:g.edges.map(item)});
  else{
    const by=new Map();for(const g of all){if(!by.has(g.col))by.set(g.col,[]);by.get(g.col).push(g.edges[0])}
    for(const[col,E]of by){const tram=isTram(E[0].u);
      const at=new Map(),used=new Set(),put=(v,q)=>{if(!at.has(v))at.set(v,[]);at.get(v).push(q)};for(const q of E){put(q.u,q);put(q.v,q)}
      const run=[],walk=v=>{for(;;){const q=at.get(v).find(q=>!used.has(q));if(!q)return;used.add(q);const n=q.u===v?q.v:q.u;run.push(item({key:q.key,u:v,v:n}));v=n}};
      for(const[v,l]of at)if(l.length%2)walk(v);for(const v of at.keys())walk(v);
      o.push({g:{col,tram},run});
    }
  }
  return R.ch=o;
}
function drawRoute(R,w){
  const L=chains(R).map(({g,run})=>{
    const q=new Path2D();if(g.walk){g.ids.forEach((v,i)=>i?q.lineTo(X(ST[v][1]),Y(ST[v][2])):q.moveTo(X(ST[v][1]),Y(ST[v][2])));return[g,q]}
    let end=null;
    for(const[p,x0,y0,x1,y1]of run){
      if(X(x1)<-30||X(x0)>W+30||Y(y1)<-30||Y(y0)>H+30){end=null;continue}
      const a=p[0],z=p[p.length-1];if(!end||end[0]!==a[0]||end[1]!==a[1])q.moveTo(X(a[0]),Y(a[1]));
      for(let i=1;i<p.length;i++)if(p[i][2]*k>=.45)q.lineTo(X(p[i][0]),Y(p[i][1]));end=z;
    }
    return[g,q];
  });
  c.globalAlpha=1;c.lineCap=c.lineJoin='round';const W2=R.hub?Math.max(2.5,w*1.15):Math.max(4,w*1.5);
  const wd=g=>g.col===BUSC||g.col===PKSC||g.col===GPAC?Math.max(2.2,W2*.48):g.tram?Math.max(2.5,W2*.62):W2;c.strokeStyle=theme.bg;if(!R.hub||!busy())for(const[g,q]of L){c.lineWidth=wd(g)+(g.tram?3:4);c.stroke(q)} // w ruchu bez obwódki: przy wielu trasach najwięcej kosztuje
  for(const[g,q]of L){
    c.strokeStyle=g.walk?theme.ring:gray&&(R.hub||R.rails)?(theme===THEMES.dark?'#6f8dff':'#2456E6'):(theme===THEMES.dark&&onDark[g.col]||(g.tram?tramCol(g.col):g.col));c.lineWidth=g.walk?3:wd(g);
    if(g.walk){c.setLineDash([.1,7])}else if(g.bad){c.lineCap='butt';c.setLineDash([W2*1.6,W2])}
    c.stroke(q);c.setLineDash([]);c.lineCap='round';
  }
}
const stopsText=n=>n===1?'1 stacja':n+(n%10>1&&n%10<5&&(n%100<10||n%100>20)?' stacje':' stacji');
function routeCard(){
  if(!route.rails)return connCard();
  if(route.fail)return`<h2>Brak połączenia</h2><p>${esc(ST[route.fail[0]][0])} i ${esc(ST[route.fail[1]][0])} nie są na mapie połączone torami.</p>`;
  const R=route.result;if(!R)return'';
  let h=`<h2>${kmText(R.km)} km</h2><p>Najkrótsza droga po torach. To nie rozkład jazdy: pociąg może jechać inaczej.</p>`;
  R.legs.forEach((l,n)=>{
    if(R.legs.length>1)h+=`<h3>${esc(ST[l.a][0])} – ${esc(ST[l.b][0])}, ${kmText(l.km)} km</h3>`;
    if(l.closed)h+='<p class="warn">Czynnej drogi nie ma. Część trasy prowadzi po torach bez pociągów pasażerskich (kreska przerywana).</p>';
    h+='<ol class="way">';
    l.parts.forEach(g=>{
      if(g.walk){h+=`<li class="walk"><b>Pieszo ok. ${Math.max(50,Math.round(g.km*20)*50)} m</b><p>${esc(ST[g.ids[0]][0])} – ${esc(ST[g.ids[1]][0])}</p></li>`;return}
      const named=g.ids.filter(v=>ST[v][0]),mid=g.ids.filter(v=>ST[v][0]&&(ST[v][3]&1||g.bad)&&g.stop(v));
      h+=`<li style="--c:${gray?'var(--demo)':LN[g.line][2]}"><button data-line="${g.line}">${badge(g.line)}<span>${esc(ST[named[0]][0])} – ${esc(ST[named[named.length-1]][0])}</span></button><p>${kmText(g.km)} km${g.bad?'. '+status(g.bad):''}</p>${mid.length>2?`<details><summary>${stopsText(mid.length)}</summary>${mid.map(v=>`<button data-st="${v}">${esc(ST[v][0])}</button>`).join('')}</details>`:''}</li>`;
    });
    h+='</ol>';
  });
  return h;
}
function startRoute(stops){route.stops=stops;route.rails=false;route.opt='fast';showRoute(true);const e=stops.indexOf(null);if(e>=0){const f=$('stop-'+e);if(f)f.focus()}}
function showRoute(move){solve();if(route.wait)route.moveTo=route.moveTo||move;syncWhen();open({type:'route'});const R=route.result;if(R&&move){const b=[1e9,1e9,-1e9,-1e9];for(const l of R.legs)for(const g of l.parts)for(const v of g.ids){b[0]=Math.min(b[0],ST[v][1]);b[1]=Math.min(b[1],ST[v][2]);b[2]=Math.max(b[2],ST[v][1]);b[3]=Math.max(b[3],ST[v][2])}if(b[0]<1e9)frame(b)}}
const homeBtn=()=>{const h=route.home;$('home').hidden=!h;if(h)$('home').setAttribute('aria-label',h.s.type==='port'?'Wróć: '+lotName(LOT[h.s.id]):'Wróć do stacji '+ST[h.s.id][0])};
function closeRoute(){route.home=route.view=null;homeBtn();route.at=null;route.by=false;route.rails=false;route.opt='fast';route.stops=[null,null];route.result=route.fail=null;route.wait=false;open(null)}
// --- ruch kamery
let anim=0,flying=false,gliding=false;
const halt=()=>{cancelAnimationFrame(anim);flying=gliding=false};
function fly(nk,cx,cy){
  halt();nk=Math.max(kMin,Math.min(kMax,nk));if(!isFinite(nk+cx+cy))return;if(!isFinite(k+tx+ty))fit();
  if(Math.abs(nk/k-1)<1e-4)nk=k; // prawie to samo przybliżenie: samo przesunięcie, bo wzór na lot dzieliłby przez zero
  const k0=k,x0=(W/2-tx)/k,y0=(H/2-ty)/k,out=nk<k0,D=still?1:out?Math.min(1100,520+150*Math.log(k0/nk)):nk>k0*1.01?Math.min(1900,420+400*Math.log(nk/k0)):500;let t0=null;
  const step=t=>{if(t0==null)t0=t-(still?1:16);const u=Math.max(0,Math.min(1,(t-t0)/D)),e=(1-Math.cos(Math.PI*u))/2;k=k0*(nk/k0)**e;const m=nk===k0?e:(1/k0-1/k)/(1/k0-1/nk);tx=W/2-(x0+(cx-x0)*m)*k;ty=H/2-(y0+(cy-y0)*m)*k;flying=u<1;ask();if(u<1)anim=requestAnimationFrame(step)};flying=true;
  anim=requestAnimationFrame(step);
}
// wolne miejsce na mapie: bez panelu po lewej, a na telefonie bez pola u góry i karty u dołu
function room(){if(inMode())return W>700?[380,60,90,60]:[24,$('mbox').offsetHeight+36,24,60];if(reaching())return W>700?[50,110,50,50]:[24,44,24,120];const wide=W>700;return wide?[420,40,110,130]:[24,$('top').offsetHeight+36,24,$('card').hidden?90:Math.min(H*.45,$('card').offsetHeight)+24]}
function frame(b){const isTr=TM&&Math.max(b[2]-b[0],b[3]-b[1])<40&&[...tramE,...PK.filter(p=>p.city>=0&&p.geo)].some(q=>b[0]>=q.box[0]-3&&b[2]<=q.box[2]+3&&b[1]>=q.box[1]-3&&b[3]<=q.box[3]+3);const[l,t,r,d]=room(),n=Math.max(kMin,Math.min((W-l-r)/Math.max(isTr?1:3,b[2]-b[0]),(H-t-d)/Math.max(isTr?1:3,b[3]-b[1]),isTr?90:18));fly(n,(b[0]+b[2])/2-(l-r)/2/n,(b[1]+b[3])/2-(t-d)/2/n)}
function zoomAt(f,x,y){halt();const n=Math.max(kMin,Math.min(kMax,k*f));tx=x-(x-tx)*n/k;ty=y-(y-ty)*n/k;k=n;ask()}
const ptr=new Map();let moved=0,down=null,trail=[];
cv.addEventListener('pointerdown',e=>{REACH.auto=false;halt();rest=0;cv.setPointerCapture(e.pointerId);ptr.set(e.pointerId,[e.clientX,e.clientY]);trail=[];if(ptr.size===1){moved=0;down=[e.clientX,e.clientY]}else moved=99});
cv.addEventListener('pointermove',e=>{
  const p=ptr.get(e.pointerId);
  if(!p){cv.classList.toggle('hit',!!pick(e.clientX,e.clientY));return}
  if(ptr.size===1){trail.push([e.timeStamp,e.clientX,e.clientY]);tx+=e.clientX-p[0];ty+=e.clientY-p[1];moved=Math.max(moved,Math.hypot(e.clientX-down[0],e.clientY-down[1]));if(moved>4)cv.classList.add('drag')}
  else if(ptr.size===2){
    const o=[...ptr].find(q=>q[0]!==e.pointerId)[1],d0=Math.hypot(p[0]-o[0],p[1]-o[1]),d1=Math.hypot(e.clientX-o[0],e.clientY-o[1]);
    tx+=(e.clientX-p[0])/2;ty+=(e.clientY-p[1])/2;if(d0>0)zoomAt(d1/d0,(e.clientX+o[0])/2,(e.clientY+o[1])/2);
  }
  ptr.set(e.pointerId,[e.clientX,e.clientY]);ask();
});
// po puszczeniu mapa jeszcze chwilę sunie
function glide(vx,vy){let t0=performance.now();gliding=true;const step=t=>{const dt=Math.max(0,Math.min(50,t-t0));t0=t;tx+=vx*dt;ty+=vy*dt;const q=Math.exp(-dt/260);vx*=q;vy*=q;gliding=Math.hypot(vx,vy)>.015;ask();if(gliding)anim=requestAnimationFrame(step)};anim=requestAnimationFrame(step)}
function tap(q){
  if(reaching())return;if(inMode()){if(sel.type==='live')chooseLive(q);else if(q)minePoint(q.id);return}
  const inRoute=sel&&sel.type==='route',e=route.stops.indexOf(null);
  if(inRoute&&e>=0){const at=slot>=0&&route.stops[slot]==null?slot:e;if(q&&q.type==='station')setStop(at,q.id);else if(q&&q.type==='port')packLoad(lotPacks(q.id),true).then(()=>{const{l}=lotStops(q.id);if(l.length&&sel&&sel.type==='route'&&route.stops[at]===null)setStop(at,l[0][0])});return} // kliknięta stacja trafia do pustego pola
  if(inRoute&&e<0&&q&&q.type==='port'){openLot(q.id);return}
  if(inRoute&&(!q||q.type==='line'))return;
  if(!q&&route.result){showRoute(false);return}
  open(q);
}
const up=e=>{const had=ptr.delete(e.pointerId);ask();
  if(had&&e.type==='pointerup'&&!ptr.size&&moved>=6&&!still){const r=trail.filter(q=>e.timeStamp-q[0]<120),f=r[0],l=r[r.length-1];if(r.length>1&&l[0]>f[0]&&e.timeStamp-l[0]<60){const vx=(l[1]-f[1])/(l[0]-f[0]),vy=(l[2]-f[2])/(l[0]-f[0]);if(Math.hypot(vx,vy)>.15)glide(vx,vy)}}
  cv.classList.remove('drag');if(had&&e.type==='pointerup'&&!ptr.size&&moved<6)tap(pick(e.clientX,e.clientY,e.pointerType==='touch'))};
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
let rest=0,wx=0,wy=0,rolling=false,rollT=0;
// zbliżanie wygasa w czasie, a nie w klatkach, więc tempo jest równe na każdym ekranie
function roll(t){const d=Math.abs(rest)<.002||still?rest:rest*(1-Math.exp(-Math.min(34,t-rollT)/(rest<0?125:85)));rollT=t;rest-=d;zoomAt(Math.exp(d),wx,wy);if(rest)requestAnimationFrame(roll);else{rolling=false;ask()}}
cv.addEventListener('wheel',e=>{
  e.preventDefault();const u=e.deltaMode===1?18:1;rest-=Math.max(-160,Math.min(160,e.deltaY*u))*(e.ctrlKey?.009:.0026)*(e.deltaY>0?.78:1);
  rest=Math.max(-1.6,Math.min(1.6,rest));wx=e.clientX;wy=e.clientY;if(!rolling){rolling=true;rollT=performance.now();requestAnimationFrame(roll)}
},{passive:false});
cv.addEventListener('dblclick',e=>zoomAt(1.8,e.clientX,e.clientY));
cv.addEventListener('keydown',e=>{
  const m={ArrowLeft:[70,0],ArrowRight:[-70,0],ArrowUp:[0,70],ArrowDown:[0,-70]}[e.key];
  if(m){tx+=m[0];ty+=m[1];ask();e.preventDefault()}else if(e.key==='+'||e.key==='=')zoomAt(1.3,W/2,H/2);else if(e.key==='-')zoomAt(1/1.3,W/2,H/2);else if(e.key==='Escape'){if(reaching())leaveReach();else if(inMode())leaveMode();else if(sel&&sel.type!=='route'&&route.result)backToRoute();else open(null)}
});
$('zi').onclick=()=>fly(k*1.8,(W/2-tx)/k,(H/2-ty)/k);
$('zo').onclick=()=>fly(k/1.65,(W/2-tx)/k,(H/2-ty)/k);
$('mode').onclick=()=>{bgMode=isDark()?'light':'dark';store('mapa-tlo',bgMode);readTheme()};
// --- wyszukiwarka
let IDX=null;const LN0=LN.length,getIdx=()=>{if(!IDX){IDX=[];for(let i=0;i<PN;i++){const s=ST[i];if(s[0])IDX.push([fold(isTram(i)?s[0]+' '+CT[s[4]][0]+' tramwaj':s[3]&1024?s[0]+' flixbus'+(isDw(i)?' dworzec pks d.a.':''):s[0]),i])}for(const i in DATA.alias)if(DATA.alias[i])IDX.push([fold(DATA.alias[i]),+i])}return IDX};
// spis nazw przystanków i linii autobusowych: wczytujemy go, gdy ktoś zaczyna szukać; [tekst, -1, paczka, numer w paczce, nazwa]
let SPIS=null;self.onSpis=d=>{SPIS=[];for(const p of PK){const q=d[p.k];if(!q)continue;p.sl=q.l;const tail=' '+fold(p.name)+' autobus';q.s.split('|').forEach((n,i)=>{if(n)SPIS.push([fold(n)+tail,-1,p,i,n])})}};
const askSpis=()=>{if(PK.length&&!SPIS)script('bus/spis.js').then(()=>{const e=document.activeElement;if(e&&e.id==='q'&&e.value)$('res').innerHTML=suggest(e.value,true);else if(e&&/^stop-/.test(e.id)&&$('res').innerHTML)$('res').innerHTML=suggest(e.value,false)},()=>{})};
let slot=-1; // które pole trasy jest wypełniane; -1 = zwykłe szukanie
let lastQ={v:'',hit:[],of:null};
function suggest(text,lines){
  const h=stSuggest(text,lines),v=fold(text.trim());if(!lines||v.length<2||!LOT.length)return h;const all=/^lotnisk[oa]?$/.test(v),w=v.replace(/^lotnisk[oa]?\s+/,'').split(/\s+/),l=LOT.map((q,i)=>[q,i]).filter(([q])=>all||w.every(t=>q.key.split(/[\s-]+/).some(u=>u.startsWith(t))));
  if(!l.length)return h;const o=l.map(([q,i])=>`<li><button data-port="${i}"><span>${esc(lotName(q))}</span><small>lotnisko</small></button></li>`).join('');return!h.includes('<button')?o:v.startsWith('lotnisk')||l.length===1&&fold(l[0][0].c)===v?o+h:h+o;
}
function stSuggest(text,lines){
  const v=fold(text.trim());if(!v)return'';
  const tw=/^(tramwaj|autobus)\s+/.test(v),bw=/^autobus\s/.test(v),num=v.replace(/^(linia|tramwaj|autobus)\s+/,'').split(/\s+/),inC=n=>{const c=fold(n);return num.slice(1).every(t=>c.includes(t))},all=lines?LN.slice(0,LN0).map((l,i)=>[l,i]).filter(([l])=>l[0]&&fold(l[0])===num[0]&&(num.length<2||l[4]==='t'&&inC(CT[l[5]][0]))):[],ls=[...(tw?[]:all.filter(([l])=>l[4]!=='t').slice(0,2)),...(bw?[]:all.filter(([l])=>l[4]==='t'))];
  const bl=[];if(lines&&SPIS&&(!tw||bw))for(const p of PK)if(p.sl&&(num.length<2||inC(p.name)))p.sl.forEach(([no,t],i)=>{if(no&&bl.length<16&&fold(no)===num[0])bl.push([p,no,t,i])});
  const fv=v.replace(/^(linia\s+)?(flixbus|flix)\s+/,'').replace(/^pks polonus$/,'polonus'),fl=lines&&fxL.size?[...fxL].filter(([no])=>fold(no)===fv).flatMap(([no,m])=>[...m.values()].sort((x,y)=>y.c-x.c).slice(0,no==='Polonus'||no==='Neobus'?20:1).map(e=>[no,e])):[];
  const words=v.split(/\s+/),A=[],B=[],hit=[],idx=getIdx(),nar=lastQ.of===SPIS&&lastQ.v&&v.startsWith(lastQ.v);for(const l of nar?[lastQ.hit]:[idx,SPIS||[]])for(const s of l)if(s[0].startsWith(v)){A.push(s);hit.push(s)}else if(words.every(t=>s[0].includes(t))){B.push(s);hit.push(s)}lastQ={v,hit,of:SPIS};
  const side=s=>s[1]>=0&&!(ST[s[1]][3]&(1|1024))?2:/ [(](pętla|końcowy)[)]$/.test(s[4]||ST[s[1]][0])&&!v.includes('(')?1:0,f=[...A.sort((x,y)=>side(x)-side(y)),...B].slice(0,60).filter(([,i],n,l)=>i<0||!isTram(i)||!l.slice(0,n).some(([,j])=>j>=0&&isTram(j)&&ST[j][0]===ST[i][0]&&ST[j][4]===ST[i][4]&&Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2])<.6)).slice(0,8);
  return fl.map(([no,e])=>`<li><button data-rel="${esc(e.key)}" data-of="${e.q.find(v=>!(ST[v][3]&32))}">${pill(no,CO[e.po][1])}<span>${esc(ST[e.q[0]][0])} – ${esc(ST[e.q[e.q.length-1]][0])}</span>${e.po?'':`<small>${FXB}</small>`}</button></li>`).join('')+ls.map(([l,i])=>`<li><button data-line="${i}">${badge(i)}<span>${esc(l[1])}</span>${l[4]==='t'?`<small>${l[6]?'autobus, ':''}${esc(CT[l[5]][0])}</small>`:''}</button></li>`).join('')+bl.map(([p,no,t,i])=>`<li><button data-busline="${p.k}:${i}">${pill(no,p.col)}<span>${esc(t)}</span><small>autobus, ${esc(p.name)}</small></button></li>`).join('')+f.map(([,i,p,n,name])=>i<0?`<li><button data-bus="${p.k}:${n}"><span>${esc(name)}</span><small>autobus, ${esc(p.name)}</small></button></li>`:`<li><button data-st="${i}"><span>${esc(ST[i][0])}</span>${isTram(i)?`<small>${stopWord(i)}, ${esc(CT[ST[i][4]][0])}</small>`:ST[i][3]&1024?HUB.has(i)?`<small>${co(i)[0]} i inne autobusy</small>`:`<small>${fxB(i)}</small>`:ST[i][3]&1?'':'<small>bez pociągów</small>'}</button></li>`).join('')||`<li><p>Nie ma takiej stacji ani przystanku${lines?' ani linii':''} na mapie.</p></li>`;
}
// panel u góry: szukanie albo lista stacji trasy
let sideKey='';
function side(){
  const on=!!sel&&sel.type==='route',key=on?JSON.stringify(route.stops):'';$('find').hidden=on;$('plan').hidden=!on;favStar();if(!on)favTimes();if(key===sideKey)return;sideKey=key;$('res').innerHTML='';slot=-1;
  if(!on)return;const n=route.stops.length;
  $('stops').innerHTML=route.stops.map((v,i)=>`<li><b>${String.fromCharCode(65+i)}</b><input id="stop-${i}" type="search" autocomplete="off" aria-label="Stacja ${String.fromCharCode(65+i)}" placeholder="${i===0?'Skąd':i===n-1?'Dokąd':'Przez'}${route.stops.indexOf(null)===i?' (albo kliknij na mapie)':''}" value="${v==null?'':esc(full(v))}">${n>2&&i?`<button data-up="${i}" aria-label="Przesuń wyżej">↑</button>`:''}${n>2?`<button data-del="${i}" aria-label="Usuń stację">×</button>`:''}</li>`).join('');
  $('more').hidden=n>=10||route.stops.includes(null);
}
function setStop(i,v){
  route.rails=false;route.opt='fast';
  route.stops[i]=v;const e=route.stops.indexOf(null);showRoute(true);
  if(e>=0){const f=$('stop-'+e);if(f)f.focus()}else if(document.activeElement)document.activeElement.blur();
}
$('stops').addEventListener('focusin',e=>{const m=/^stop-(\d+)$/.exec(e.target.id);if(m){slot=+m[1];e.target.select();askSpis()}});
$('stops').addEventListener('input',e=>{$('res').innerHTML=suggest(e.target.value,false)});
$('stops').addEventListener('focusout',e=>{const i=slot;setTimeout(()=>{if(!$('top').contains(document.activeElement)){$('res').innerHTML='';const f=$('stop-'+i);if(f&&i>=0&&route.stops[i]!=null)f.value=full(route.stops[i])}},200)});
$('stops').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const s=route.stops;if(b.dataset.del)s.splice(+b.dataset.del,1);else{const i=+b.dataset.up;[s[i-1],s[i]]=[s[i],s[i-1]]}showRoute(true)});
$('more').onclick=()=>{route.stops.push(null);showRoute(false);$('stop-'+(route.stops.length-1)).focus()};
// godzina odjazdu: domyślnie teraz i idzie z zegarem, dopóki nikt jej nie zmieni
const syncWhen=()=>{if(!T)return;const e=$('when');if(document.activeElement!==e||route.at==null)e.value=isoOf(route.at==null?nowMin():route.at);$('now').hidden=route.at==null;$('by-d').textContent=route.at==null?'Wyjazd teraz':'Wyjazd o';$('by-d').setAttribute('aria-pressed',!route.by);$('by-a').setAttribute('aria-pressed',!!route.by);e.setAttribute('aria-label',route.by?'Przyjazd najpóźniej o':'Wyjazd od')};
$('when').onchange=()=>{const v=$('when').value;route.at=v?Math.round((Date.parse(v+'Z')-T.utc)/6e4):null;if(route.at==null)route.by=false;showRoute(false)};
$('by-d').onclick=()=>{if(route.by)route.at=route.result?route.result.dep:null;route.by=false;showRoute(false)};
$('by-a').onclick=()=>{if(!T||route.by)return;route.at=route.result?route.result.arr:nowMin()+120;route.by=true;showRoute(false)};
$('bilet').value=stud?'student':'';$('bilet').onchange=()=>{stud=$('bilet').value==='student';store('bilet',stud?'student':'');showRoute(false)};
$('now').onclick=()=>{route.at=null;route.by=false;showRoute(false);$('when').focus()};
self.onMinute=()=>{
  favTimes();
  if(!T)return;syncWhen();if(!sel||inMode())return;const n=nowMin();
  if(sel.type==='station'&&sel.next!=null&&sel.next<n&&$('deps'))$('deps').innerHTML=depBox(sel);
  else if(sel.type==='rel'&&sel.next!=null&&sel.next<n&&!sel.t)again();
  else if(sel.type==='route'&&route.at==null&&!route.rails&&(!route.opts||route.opts.some(o=>o.dep<n))){solve();again()}
};
$('turn').onclick=()=>{route.stops.reverse();showRoute(true)};
$('end').onclick=()=>{closeRoute();cv.focus()};
// --- tryb: pociągi na żywo. Pozycja wynika z rozkładu: między postojami pociąg jedzie równo po torze.
const LIVE={T:null,rail:[],day:new Map(),b:null,list:[],pts:[],pick:null,hl:null,only:null,own:false,fast:false,base:0,p0:0,timer:0,raf:0,min:null};
const secNow=()=>Math.floor(nowMin())+(Date.now()%6e4)/6e4;
const liveNow=()=>LIVE.own?LIVE.base+(performance.now()-LIVE.p0)/(LIVE.fast?1000:6e4):secNow();
const liveKind=g=>{const a=T.ag[g[0]];return a[0]==='IC'?'PKP Intercity '+(IC[g[1]]?g[1]:'IC'):a[0]==='METRO'?'Metro '+g[1]:a[1]};
const hopLines=new Map();
function hopLine(h){
  let o=hopLines.get(h);if(o)return o;const v=T.path(h),p=[],L=[],off=[];let l=0;
  for(let i=1;i<v.length;i++){
    const a=v[i-1],b=v[i],s=shape.get(edgeKey(a,b)),far=!s||!!((ST[a][3]|ST[b][3])&32),q=s?a>b?[...s].reverse():s:[[ST[a][1],ST[a][2]],[ST[b][1],ST[b][2]]];
    q.forEach((t,n)=>{if(n)l+=Math.hypot(t[0]-q[n-1][0],t[1]-q[n-1][1]);else if(p.length)return;p.push(t);L.push(l);off.push(far)});
  }
  hopLines.set(h,o={p,L,off});return o;
}
function liveList(t){
  if(LIVE.T!==T){LIVE.T=T;LIVE.b=null;LIVE.rail=[];const Q=T.trip;for(let i=0;i<Q.run.length;i++){const g=T.poc[Q.run[i].g];if(!g[2]&&!['TRAM','BUS','FLIX','POLONUS','NEOBUS'].includes(T.ag[g[0]][0]))LIVE.rail.push(i)}}
  const ver=liveVer(),b=Math.floor(t/2)+'|'+ver;if(LIVE.b===b)return LIVE.list;LIVE.b=b;LIVE.list=[];const Q=T.trip,t0=2*Math.floor(t/2),t1=t0+2;
  for(let d=dayOf(t)-2;d<=dayOf(t);d++){const rd=realDay(d);for(const i of LIVE.rail){if(!(Q.mask[i]>>>rd&1))continue;const r=Q.run[i],s=1440*d+Q.st[i];if(s>t1||s+r.arr[r.arr.length-1]+(ver?1e3:0)<t0)continue;const q={i,d,s,r,h:0};if(s+liveTimes(q).arr[r.arr.length-1]>=t0)LIVE.list.push(q)}}
  return LIVE.list;
}
// godziny kursu z opóźnieniami; na suwaku i w tempie 60× zostaje sam rozkład
const liveVer=()=>sel&&sel.type==='live'&&LIVE.own||!opoOn()?0:OPO.t;
function liveTimes(q){
  const w=liveVer();if(q.w===w)return q;q.w=w;const r=q.r,v=w?opoVec(q.i,q.d):0;q.off=v==='x';q.arr=r.arr;q.dep=r.dep;if(!v||q.off)return q;
  const n=r.arr.length-1,A=[r.arr[0]],D=[];let z=0,o=0,m=0;const at=e=>{while(z<v.length&&v[z]<=e){o=+v[z+1]||0;z+=2}return o};
  for(let i=0;i<=n;i++){if(i)A[i]=m=Math.max(m,r.arr[i]+at(2*i-1));if(i<n)D[i]=m=Math.max(m,r.dep[i]+at(2*i))}q.arr=A;q.dep=D;return q;
}
const LATE=[3,15],LATEC=['#FFB000','#dc241f'],lateCls=m=>m>=LATE[1]?1:m>=LATE[0]?0:-1; // poniżej 15 minut i od 15 minut
// jaką część odcinka pociąg ma za sobą: przy postojach łagodnie rusza i hamuje
function ride(t,m,go,stop){const b=Math.min(.5,m/4),v=1/(m-(go?b/2:0)-(stop?b/2:0));return go&&t<b?v*t*t/(2*b):stop&&t>m-b?1-v*(m-t)*(m-t)/(2*b):v*(t-(go?b/2:0))}
// gdzie jest pociąg: [x, y, kąt] albo null, gdy nie jedzie lub jest już za granicą; q.h = numer postoju za nim, q.go = czy jedzie
function livePos(q,t){
  const r=q.r,x=t-q.s,n=r.S.hops.length,{arr,dep}=liveTimes(q);q.late=0;if(q.off||x<0||x>=arr[n])return null;
  if(x<arr[q.h])q.h=0;while(q.h<n-1&&x>=arr[q.h+1])q.h++;
  const o=hopLine(r.S.hops[q.h]),L=o.L,all=L[L.length-1],a=dep[q.h],m=arr[q.h+1]-a;q.go=x>=a;q.late=Math.round(q.go?arr[q.h+1]-r.arr[q.h+1]:a-r.dep[q.h]);
  const l=q.go&&m>0?all*ride(x-a,m,q.h===0||a>arr[q.h],q.h===n-1||dep[q.h+1]>arr[q.h+1]):0;let lo=0,hi=L.length-1;while(hi-lo>1){const c=lo+hi>>1;if(L[c]<=l)lo=c;else hi=c}
  if(o.off[hi])return null;const u=o.p[lo],v=o.p[hi],f=L[hi]>L[lo]?(l-L[lo])/(L[hi]-L[lo]):0;
  return[u[0]+(v[0]-u[0])*f,u[1]+(v[1]-u[1])*f,Math.atan2(v[1]-u[1],v[0]-u[0])];
}
const isLive=q=>LIVE.pick&&q.i===LIVE.pick.i&&q.d===LIVE.pick.d;
function trainMark(q,p,x,y,big,late){
  const col=colAg(T.poc[q.r.g]),fill=theme===THEMES.dark&&onDark[col]||col,r=Math.max(3.4,Math.min(6.5,2.6+k*.09))+(big?2:0),l=(k<7?0:Math.min(11,2+k*.12))+(big&&k>=7?2:0),dx=Math.cos(p[2])*l,dy=Math.sin(p[2])*l;
  const lay=(col,e)=>{c.beginPath();if(l){c.lineCap='round';c.moveTo(x-dx,y-dy);c.lineTo(x+dx,y+dy);c.strokeStyle=col;c.lineWidth=2*(r+e);c.stroke()}else{c.arc(x,y,r+e,0,7);c.fillStyle=col;c.fill()}};
  if(late>=0){lay(theme.bg,5);lay(LATEC[late],3.6)}else if(big)lay(theme.bg,3.5);lay(big?theme.ink:theme.bg,1.5);lay(fill,0);
}
// Pociągi mają własną warstwę nad mapą: gdy tylko one się ruszają, stacji, podpisów i tła nie trzeba rysować od nowa.
const pocEl=$('poc'),pc=pocEl.getContext('2d');
const hideLive=()=>{if(!pocEl.hidden){pocEl.hidden=true;pocEl.width=pocEl.height=0}};
function drawLive(){
  const w=Math.round(W*dpr),h=Math.round(H*dpr);pocEl.hidden=false;if(pocEl.width!==w||pocEl.height!==h){pocEl.width=w;pocEl.height=h}
  const main=c;c=pc;c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);try{liveMarks()}finally{c=main}
}
function liveMarks(){
  LIVE.pts=[];if(!T)return;const t=liveNow(),top=[];let own=null;c.globalAlpha=1;
  for(const q of liveList(t)){
    const g=T.poc[q.r.g];if(T.ag[g[0]][0]==='METRO'&&k<14&&!isLive(q)||LIVE.only&&liveKind(g)!==LIVE.only&&!isLive(q))continue;
    const p=livePos(q,t);if(!p)continue;const x=X(p[0]),y=Y(p[1]);if(x<-30||y<-30||x>W+30||y>H+30)continue;
    LIVE.pts.push([q,x,y]);const z=lateCls(q.late);if(isLive(q))own=[q,p,x,y,true,z];else if(z>=0)top.push([q,p,x,y,false,z]);else trainMark(q,p,x,y,false,-1);
  }
  top.sort((a,b)=>a[5]-b[5]);for(const a of top)trainMark(...a);if(own)trainMark(...own); // spóźnione na wierzchu
}
function pickLive(x,y,m){let b=null;for(const[q,px,py]of LIVE.pts){const d=Math.hypot(px-x,py-y);if(d<m){m=d;b={type:'train',i:q.i,d:q.d}}}return b}
function chooseLive(q){
  LIVE.pick=q;LIVE.hl=null;if(!q)$('tq').value='';
  if(q){const r=T.trip.run[q.i],g=T.poc[r.g],edges=[];for(const h of r.S.hops)T.path(h).forEach((v,n,l)=>{if(n)edges.push({key:edgeKey(l[n-1],v),u:l[n-1],v})});LIVE.hl={legs:[{parts:[{g,col:colAg(g),edges,ids:[]}]}]}}
  liveInfo();ask();
}
// co pociąg robi teraz, jednym zdaniem; wcześniej trzeba wywołać livePos
function trainAt(q,t){
  const x=t-q.s,S=q.r.S.st,N=S.length-1;if(q.off)return'';
  return x<q.dep[0]?`Rusza o ${hmDay(q.s+q.dep[0])}`:x>=q.arr[N]?`Dojechał o ${hm(q.s+q.arr[N])}`:q.go?`Następna stacja: ${esc(ST[S[q.h+1]][0])}, ${hm(q.s+q.arr[q.h+1])}`:`Stoi na stacji ${esc(ST[S[q.h]][0])}, odjazd ${hm(q.s+q.dep[q.h])}`;
}
function liveInfo(){
  if(!T){$('ln').textContent='Wczytuję rozkład…';return}
  const t=liveNow(),by=new Map();let n=0;const lt=[0,0];for(const q of liveList(t)){if(!livePos(q,t))continue;const z=lateCls(q.late),g=T.poc[q.r.g],kd=liveKind(g),e=by.get(kd)||{n:0,g};e.n++;by.set(kd,e);if(z>=0&&(!LIVE.only||LIVE.only===kd))lt[z]++;if(T.ag[g[0]][0]!=='METRO')n++}
  $('ln').textContent=`${n} ${n%10>1&&n%10<5&&(n%100<10||n%100>20)?'pociągi':'pociągów'} w trasie. ${liveVer()?`Pozycje z rozkładu i opóźnień PKP PLK, ${opoAge()}.`:'Pozycje z rozkładu'+(LIVE.own||!opoGone()?', bez opóźnień.':'. '+opoGone())}`;
  $('ld').hidden=!liveVer();$('ld').innerHTML=['poniżej 15 min','15 min i więcej'].map((w,i)=>`<span><i style="border-color:${LATEC[i]}"></i>Opóźnione ${w}<b>${lt[i]}</b></span>`).join('');
  const foc=document.activeElement&&document.activeElement.dataset.only;
  $('lk').innerHTML=[...by].sort((a,b)=>b[1].n-a[1].n).map(([kd,e])=>`<button type="button" data-only="${esc(kd)}" aria-pressed="${LIVE.only===kd}"><i style="background:${cssCol(colAg(e.g))}"></i><span>${esc(kd)}</span><small>${e.n}</small></button>`).join('');
  if(foc){const f=[...$('lk').children].find(b=>b.dataset.only===foc);if(f)f.focus()}
  const P=LIVE.pick,el=$('lt');el.hidden=!P;if(!P){el.innerHTML='';return}
  const r=T.trip.run[P.i],g=T.poc[r.g],q={i:P.i,d:P.d,s:1440*P.d+T.trip.st[P.i],r,h:0},x=t-q.s,S=r.S.st,N=S.length-1,no=T.naz[T.trip.nm[P.i]];livePos(q,t);const kn=liveVer()&&opoVec(P.i,P.d),late=!kn||q.off?0:x<0?opo(P.i,P.d,0):x>=q.arr[N]?opo(P.i,P.d,1e4):q.late,z=lateCls(late); // „o czasie” tylko, gdy źródło podaje dane tego pociągu
  const at=trainAt(q,t);
  const open_=el.querySelector('details')&&el.querySelector('details').open,sc=el.querySelector('ol')?el.querySelector('ol').scrollTop:0;
  el.innerHTML=`${trainHead(g,no)}<p class="nx">${esc(ST[S[0]][0])} – ${esc(ST[S[N]][0])}</p><p>${at}</p>${q.off?`<p>${opoTag('x')}</p>`:z>=0?`<p><span class="opo l${z}">opóźniony ${minText(late)}</span></p>`:kn?'<p><span class="opo okt">o czasie</span></p>':''}<details${open_?' open':''}><summary>Wszystkie stacje (${S.length})</summary><ol tabindex="0">${S.map((v,n)=>`<li${x>=q.dep[n]||n===N&&x>=q.arr[n]?' class="was"':''}><span>${esc(ST[v][0])}</span><time>${hm(q.s+(n?q.arr[n]:q.dep[0]))}</time></li>`).join('')}</ol></details>`;
  if(sc)el.querySelector('ol').scrollTop=sc;
}
// w tempie 60× pociągi jadą z każdą klatką ekranu, inaczej tak często, żeby przesunęły się najwyżej o około ćwierć piksela
function liveStep(){
  clearTimeout(LIVE.timer);cancelAnimationFrame(LIVE.raf);if(!sel||sel.type!=='live')return;
  if(!document.hidden){const t=T?liveNow():0,m=Math.floor(t);if(m!==LIVE.min){LIVE.min=m;if(T){$('mc').textContent=(LIVE.own&&dayName(t)?dayName(t)+', ':'')+hm(m);liveHour(m)}if(!LIVE.fast||m%3===0||!LIVE.pick)liveInfo()}if(!queued){if(pocEl.hidden)ask();else drawLive()}}
  if(LIVE.fast&&!still)LIVE.raf=requestAnimationFrame(liveStep);else LIVE.timer=setTimeout(liveStep,Math.max(33,Math.min(1000,(LIVE.fast?200:6000)/k)));
}
// suwak: godzina w ciągu doby, na starcie teraz; „Na żywo” wraca do bieżącej chwili
const liveHour=m=>{const r=$('lh');r.value=((m%1440)+1440)%1440;r.setAttribute('aria-valuetext',hm(m));r.style.setProperty('--p',r.value/14.4+'%')};
const liveSet=(t,fast)=>{if(!T)return;LIVE.own=t!=null;LIVE.fast=t!=null&&fast;if(t!=null){LIVE.base=t;LIVE.p0=performance.now()}liveMark();LIVE.min=null;liveStep()};
const liveMark=()=>{$('l1').setAttribute('aria-pressed',!LIVE.own);$('l60').setAttribute('aria-pressed',LIVE.fast)};
$('l1').onclick=()=>liveSet(null);$('l60').onclick=()=>liveSet(liveNow(),!LIVE.fast);
$('lh').addEventListener('input',()=>{if(T)liveSet(1440*dayOf(liveNow())+ +$('lh').value,LIVE.fast)});
$('lk').onclick=e=>{const b=e.target.closest('button');if(!b)return;LIVE.only=LIVE.only===b.dataset.only?null:b.dataset.only;liveInfo();ask()};
// --- szukanie pociągu po numerze albo nazwie
// 83130/1 znaczy: pociąg ma po drodze numery 83130 i 83131, więc szukamy po obu
let TX=null;
function trainIdx(){
  if(TX&&TX.T===T)return TX.l;liveList(liveNow());const m=new Map(),Q=T.trip;
  for(const i of LIVE.rail){const no=T.naz[Q.nm[i]];if(!no)continue;const g=T.poc[Q.run[i].g],key=g[0]+'|'+g[1]+'|'+no;let e=m.get(key);if(!e){const x=/^(\d+)\/(\d+)/.exec(no),two=x?' '+x[1].slice(0,-x[2].length)+x[2]:'';m.set(key,e={no,g,t:[],f:fold(`${g[1]||''} ${T.ag[g[0]][1]} ${no}${two}`),w:fold(no.replace(/^\S+\s*/,'')),n:[no.split(/[ /]/)[0],two.trim()]})}e.t.push(i)}
  TX={T,l:[...m.values()]};return TX.l;
}
// najbliższy kurs: ten, który właśnie jedzie, a jak żaden, to następny (do 2 tygodni)
function trainNext(e,t){
  let b=null;for(let d=dayOf(t)-2;d<=dayOf(t)+14&&!b;d++){const rd=realDay(d);for(const i of e.t)if(T.trip.mask[i]>>>rd&1){const r=T.trip.run[i],s=1440*d+T.trip.st[i];if(s+r.arr[r.arr.length-1]>t&&(!b||s<b.s))b={i,d,s,r,on:s<=t}}}
  return b;
}
function trainFind(text){
  const v=fold(text.trim()).replace(/\s+/g,' ');if(!v)return[];const w=v.split(' '),t=liveNow(),rank=e=>e.n.includes(w[w.length-1])||e.n.includes(w[0])||e.w===v?0:e.w.startsWith(v)||e.n.some(n=>n.startsWith(v))?1:2;
  return trainIdx().filter(e=>w.every(x=>/^\d+$/.test(x)?e.n.some(n=>n.startsWith(x))||e.f.split(' ').includes(x):e.f.includes(x))).map(e=>[rank(e),e]).sort((a,b)=>a[0]-b[0]).slice(0,60).map(([k,e])=>[k,e,trainNext(e,t)]).filter(q=>q[2]).sort((a,b)=>a[0]-b[0]||b[2].on-a[2].on||a[2].s-b[2].s).slice(0,8);
}
const trainRows=()=>{if(!T)return'<li><p>Wczytuję rozkład…</p></li>';const l=trainFind($('tq').value);if(!l.length)return $('tq').value.trim()?'<li><p>Nie ma takiego pociągu w rozkładzie.</p></li>':'';
  return l.map(([,e,q])=>{const S=q.r.S.st;return`<li><button type="button" data-i="${q.i}" data-d="${q.d}">${pill(e.g[1]||T.ag[e.g[0]][0],colAg(e.g))}<span><b>${esc(e.no)}</b><small>${esc(ST[S[0]][0])} – ${esc(ST[S[S.length-1]][0])}</small><small>${q.on?'jedzie teraz':'rusza '+hmDay(q.s)}</small></span></button></li>`}).join('')};
const toTrain=p=>{const n=Math.max(k,12),[l,t,rr,b]=room();fly(n,p[0]-(l-rr)/2/n,p[1]-(t-b)/2/n)};
function trainGo(b){
  const q={type:'train',i:+b.dataset.i,d:+b.dataset.d},r=T.trip.run[q.i];$('tq').value=T.naz[T.trip.nm[q.i]];$('tr').innerHTML='';$('tq').blur();chooseLive(q);
  const p=livePos({i:q.i,d:q.d,r,s:1440*q.d+T.trip.st[q.i],h:0},liveNow());
  if(p)toTrain(p);
  else{const x=[1e9,1e9,-1e9,-1e9];for(const v of r.S.st)if(!(ST[v][3]&32)){x[0]=Math.min(x[0],ST[v][1]);x[1]=Math.min(x[1],ST[v][2]);x[2]=Math.max(x[2],ST[v][1]);x[3]=Math.max(x[3],ST[v][2])}frame(x)}
}
$('tq').addEventListener('input',()=>{$('tr').innerHTML=trainRows()});$('tq').addEventListener('focus',()=>{$('tq').select();$('tr').innerHTML=trainRows()});
$('tq').addEventListener('blur',()=>setTimeout(()=>{if(document.activeElement!==$('tq'))$('tr').innerHTML=''},200));
$('tr').addEventListener('mousedown',e=>e.preventDefault());$('tr').onclick=e=>{const b=e.target.closest('button');if(b)trainGo(b)};
$('tq').addEventListener('keydown',e=>{
  const l=[...$('tr').querySelectorAll('button')],n=l.findIndex(b=>b.classList.contains('on'));
  if(e.key==='Enter'){if(l.length)trainGo(l[Math.max(0,n)])}
  else if(e.key==='Escape'){e.stopPropagation();if($('tq').value||l.length){$('tq').value='';$('tr').innerHTML=''}else leaveMode()}
  else if((e.key==='ArrowDown'||e.key==='ArrowUp')&&l.length){e.preventDefault();const m=(n+(e.key==='ArrowDown'?1:n<0?0:-1)+l.length)%l.length;l.forEach((b,i)=>b.classList.toggle('on',i===m));l[m].scrollIntoView({block:'nearest'})}
});
// na telefonie pole siedzi w panelu, bo u góry nie ma na nie miejsca
function findPlace(){const s=$('ts'),live=$('live');if(W<=700){if(s.parentNode!==live)live.prepend(s)}else if(s.parentNode===live)$('mbox').after(s)}
addEventListener('resize',findPlace);
function enterMode(type){
  if(route.stops.some(v=>v!=null))closeRoute();open(null);favShut();$('res').innerHTML='';sel={type};root.classList.add('inmode');$('mbox').hidden=false;$('live').hidden=type!=='live';$('mine').hidden=type!=='mine';$('mt').textContent=type==='live'?'Pociągi na żywo':'Moje przejazdy';$('mc').textContent='';
  if(type==='live'){LIVE.pick=LIVE.hl=null;LIVE.only=null;$('lt').hidden=true;$('lw').open=false;LIVE.own=LIVE.fast=false;LIVE.min=null;liveMark();findPlace();$('ts').hidden=false;$('tq').value='';$('tr').innerHTML='';liveStep()}else{MINE.from=null;MINE.woj=-1;$('md').open=$('mo').open=false;mineLoad();mineDraw();if(!WJ.length)script('woj.js').then(()=>{wojInit();if(sel&&sel.type==='mine')mineDraw()},()=>{})}
  $('mb').focus({preventScroll:true});if(k<kFit*1.25)frame(EXT);ask();
}
function leaveMode(){const b=sel.type==='live'?'go-live':'go-mine';clearTimeout(LIVE.timer);cancelAnimationFrame(LIVE.raf);LIVE.hl=null;$('ts').hidden=true;sel=null;root.classList.remove('inmode');$('mbox').hidden=true;$('mr').innerHTML='';open(null);$(b).focus({preventScroll:true})}
$('go-live').onclick=()=>enterMode('live');$('go-mine').onclick=()=>enterMode('mine');$('mb').onclick=leaveMode;
$('mbox').addEventListener('keydown',e=>{if(e.key==='Escape'){if(e.target.id==='mq'&&e.target.value){e.target.value='';$('mr').innerHTML=''}else leaveMode()}});
// --- tryb: moje przejazdy. Przejazd = {id,a,b,p,c}; p to punkty toru w setkach metrów (x,y;x,y|...), żeby przetrwał zmianę numerów stacji.
const MINE={list:[],from:null,ver:0,db:null,col:null,gone:null,ask:false,state:'',dead:new Set(),cache:new Map(),alt:new Map(),total:0,set:new Map(),woj:-1};
{const d=store('mapa-przejazdy');if(d)try{MINE.list=JSON.parse(d).filter(q=>q&&q.id&&typeof q.p==='string')}catch{MINE.list=[]}}
const railPart=g=>!g.walk&&g.g&&!tramG(g.g)&&!g.g[2]&&!['TRAM','BUS','FLIX','POLONUS','NEOBUS','METRO'].includes(T.ag[g.g[0]][0]);
const railNode=i=>!(ST[i][3]&1248),packPath=v=>v.map(i=>Math.round(ST[i][1]*100)+','+Math.round(ST[i][2]*100)).join(';');
let nodes=null;
function nodesAt(x,y){
  if(!nodes){nodes=new Map();for(let i=0;i<ST.length;i++)if(railNode(i)){const key=Math.round(ST[i][1]*100)+','+Math.round(ST[i][2]*100);if(!nodes.has(key))nodes.set(key,[]);nodes.get(key).push(i)}}
  const l=nodes.get(x+','+y);if(l)return l;let b=-1,bd=.5;for(let i=0;i<ST.length;i++)if(railNode(i)){const d=Math.hypot(ST[i][1]-x/100,ST[i][2]-y/100);if(d<bd){bd=d;b=i}}return b<0?[]:[b];
}
// odcinki torów jednego przejazdu: [klucz, km]
function mineEdges(q){
  let o=MINE.cache.get(q.p);if(o)return o;const m=new Map(),pass=[];
  for(const s of q.p.split('|')){let last=null;for(const t of s.split(';')){const[x,y]=t.split(',').map(Number),l=nodesAt(x,y);if(!l.length)continue;let v=l[0];
    if(last!=null&&!l.includes(last)){v=l.find(n=>edge.has(edgeKey(last,n)));if(v!=null)m.set(edgeKey(last,v),edgeLen(last,v));else{v=l[0];for(const e of find(last,v,true)||[])if(!e.e.walk){m.set(e.e.key,edgeLen(e.u,e.v));pass.push(e.v)}}}
    last=v;pass.push(v)}}
  o={m,pass,km:[...m.values()].reduce((a,b)=>a+b,0)};MINE.cache.set(q.p,o);return o;
}
// którędy można było jechać: drogi bezpośrednich pociągów od najczęstszej, na końcu najkrótsza droga po torach
function mineWays(a,b){
  const id=a+'|'+b;if(T&&MINE.alt.has(id))return MINE.alt.get(id);const by=new Map();
  if(T)for(const[x,y,rev]of[[a,b,false],[b,a,true]])for(const[r,i]of atOf(x)){
    if(!r.trips||!railPart({g:T.poc[r.g]}))continue;const j=r.S.st.indexOf(y,i+1);if(j<0)continue;
    const v=[r.S.st[i]];for(let h=i;h<j;h++)T.path(r.S.hops[h]).forEach((q,n,l)=>{if(n)v.push(...via(l[n-1],q))});if(v.some(n=>ST[n][3]&32))continue;if(rev)v.reverse();const s=v.join();const e=by.get(s)||{v,n:0};e.n+=r.trips.length;by.set(s,e);
  }
  const l=[...by.values()].sort((p,q)=>q.n-p.n).map(e=>e.v),f=find(a,b,false)||find(a,b,true);if(f&&!f.some(e=>e.e.walk||e.e.use.every(s=>LN[s.line][4]==='m')))l.push([a,...f.map(e=>e.v)]);
  const out=[];for(const v of l){const m=new Map();v.forEach((n,i)=>{if(i)m.set(edgeKey(v[i-1],n),edgeLen(v[i-1],n))});let km=0;for(const x of m.values())km+=x;
    if(!out.some(o=>{let s=0;for(const[e,x]of m)if(o.m.has(e))s+=x;return s>.93*Math.max(km,o.km)}))out.push({v,m,km,p:packPath(v)})}
  if(T)MINE.alt.set(id,out);return out;
}
const mineVia=q=>{const P=mineEdges(q).pass,A=ST[P[0]],B=ST[P[P.length-1]],D=P.length?Math.hypot(A[1]-B[1],A[2]-B[2])*.17:0,away=v=>Math.hypot(ST[v][1]-A[1],ST[v][2]-A[2])>D&&Math.hypot(ST[v][1]-B[1],ST[v][2]-B[2])>D,n=[...new Set(mineEdges(q).pass)].filter(v=>ST[v][0]&&ST[v][3]&1&&ST[v][0]!==q.a&&ST[v][0]!==q.b&&away(v)).sort((x,y)=>x-y),o=[],all=mineEdges(q).pass;for(const v of n){if(o.length<2&&!o.some(u=>Math.hypot(ST[u][1]-ST[v][1],ST[u][2]-ST[v][2])<15)&&v<400)o.push(v)}return o.sort((x,y)=>all.indexOf(x)-all.indexOf(y)).map(v=>ST[v][0]).join(', ')};
// województwo: wielokąty, przynależność stacji i podział odcinków toru, gdy przecinają granicę
const WJ=[],wojInit=()=>{if(WJ.length||!self.WOJ)return;WJ.push(...self.WOJ.map(([name,rs])=>{const R=rs.map(d=>{const p=[];let x=0,y=0;for(let i=0;i<d.length;i+=2){x+=d[i];y+=d[i+1];p.push([x/100,y/100])}return p}),b=[1e9,1e9,-1e9,-1e9];for(const p of R)for(const q of p){b[0]=Math.min(b[0],q[0]);b[1]=Math.min(b[1],q[1]);b[2]=Math.max(b[2],q[0]);b[3]=Math.max(b[3],q[1])}return{name,R,b}}));MINE.total=0;wojS.clear();wojE.clear();$('wj').innerHTML='<option value="-1">Cała Polska</option>'+WJ.map((w,i)=>`<option value="${i}">${esc(w.name)}</option>`).join('');$('wj').hidden=false};
const inWoj=(w,x,y)=>{if(x<w.b[0]||x>w.b[2]||y<w.b[1]||y>w.b[3])return false;let o=false;for(const p of w.R)for(let i=0,j=p.length-1;i<p.length;j=i++)if(p[i][1]>y!==p[j][1]>y&&x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0])o=!o;return o};
function wojAt(x,y){const i=WJ.findIndex(w=>inWoj(w,x,y));if(i>=0)return i;let b=-1,m=1e9;WJ.forEach((w,n)=>{if(x>w.b[0]-5&&x<w.b[2]+5&&y>w.b[1]-5&&y<w.b[3]+5)for(const p of w.R)for(const q of p){const d=Math.hypot(q[0]-x,q[1]-y);if(d<m){m=d;b=n}}});return b}
const wojS=new Map(),wojOf=i=>{let v=wojS.get(i);if(v==null)wojS.set(i,v=wojAt(ST[i][1],ST[i][2]));return v};
const wojE=new Map();
function edgeWoj(key){ // [[województwo, km], ...]
  let o=wojE.get(key);if(o)return o;const a=Math.floor(key/1e5),b=key%1e5,u=wojOf(a),v=wojOf(b),l=edgeLen(a,b),p=shape.get(key);
  if(u===v||!p)o=[[u,l]];else{const m=new Map();let all=0;for(let i=1;i<p.length;i++){const d=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]),n=Math.max(1,Math.ceil(d));for(let j=0;j<n;j++){const f=(j+.5)/n,w=wojAt(p[i-1][0]+(p[i][0]-p[i-1][0])*f,p[i-1][1]+(p[i][1]-p[i-1][1])*f);m.set(w,(m.get(w)||0)+d/n);all+=d/n}}o=[...m].map(([w,d])=>[w,l*d/(all||1)])}
  wojE.set(key,o);return o;
}
function drawWoj(mx,my){
  const w=WJ[MINE.woj],d=new Path2D();for(const p of w.R){p.forEach((q,i)=>i?d.lineTo(X(q[0]),Y(q[1])):d.moveTo(X(q[0]),Y(q[1])));d.closePath()}
  const out=new Path2D(d);out.rect(-mx-9,-my-9,W+2*mx+18,H+2*my+18);c.globalAlpha=.82;c.fillStyle=theme.bg;c.fill(out,'evenodd');
  c.lineJoin='round';c.strokeStyle=theme.glow;for(const[l,a]of[[22,.05],[14,.06],[8,.08],[4,.12],[1.4,.6]]){c.lineWidth=l;c.globalAlpha=a;c.stroke(d)}c.globalAlpha=1;
}
const wojFrame=()=>{if(MINE.woj>=0){const b=WJ[MINE.woj].b;frame(b)}else frame(EXT)};
$('wj').hidden=true;
$('wj').onchange=()=>{MINE.woj=+$('wj').value;mineDraw();wojFrame()};
function mineSum(){
  if(!MINE.total){if(!net)buildNet();const seen=new Set();for(const l of net)for(const e of l)if(!e.walk&&e.ok&&!seen.has(e.key)&&!e.use.every(s=>['m','z'].includes(LN[s.line][4]))){seen.add(e.key);MINE.total+=edgeLen(Math.floor(e.key/1e5),e.key%1e5)}MINE.on=seen;MINE.wt=WJ.map(()=>0);for(const key of seen)for(const[w,l]of edgeWoj(key))if(w>=0)MINE.wt[w]+=l}
  MINE.set=new Map();let all=0;const st=new Set();for(const q of MINE.list){const e=mineEdges(q);all+=e.km;for(const[key,x]of e.m)MINE.set.set(key,x);for(const v of e.pass)if(ST[v][0]&&ST[v][3]&1)st.add(v)}
  let km=0,on=0;const wk=WJ.map(()=>0),wo=WJ.map(()=>0);for(const[key,x]of MINE.set){km+=x;const q=MINE.on.has(key);if(q)on+=x;for(const[w,l]of edgeWoj(key))if(w>=0){wk[w]+=l;if(q)wo[w]+=l}}MINE.ver++;MINE.wo=wo;MINE.wp=wo.map((v,i)=>MINE.wt[i]?100*v/MINE.wt[i]:0);MINE.tot={all,km,pc:100*on/MINE.total,st:st.size,n:MINE.list.length,wj:wk.filter(v=>v>1).length};const z=MINE.woj;if(z>=0)return{km:wk[z],all:0,pc:MINE.wp[z],st:[...st].filter(v=>wojOf(v)===z).length,of:MINE.wt[z]};return{km,all,pc:100*on/MINE.total,st:st.size};
}
// odznaki: [grupa, [[nazwa, ile jest, ile trzeba, opis postępu], ...]]
function mineGoals(){
  const t=MINE.tot,step=(v,l,u)=>l.map(n=>[`${numPl(n)} ${u(n)}`,v,n,`${numPl(Math.min(v,n))} z ${numPl(n)}`]),pl=(a,b)=>n=>n%10>1&&n%10<5&&(n%100<10||n%100>20)?a:b;
  return[['Przejechane kilometry',step(t.all,[100,500,1000,5000,10000,25000],()=>'km')],['Liczba przejazdów',step(t.n,[10,20,50,100,250],pl('przejazdy','przejazdów'))],['Różne stacje na trasie',step(t.st,[100,500,1000],pl('stacje','stacji'))],
    ['Cała Polska',[['Każde województwo',t.wj,16,`${t.wj} z 16`],...[10,25,50,100].map(n=>[`${n}% sieci kolejowej`,t.pc,n===100?99.5:n,`${t.pc.toFixed(1).replace('.',',')}%`])]],
    ['Wszystkie linie w województwie',WJ.map((w,i)=>[w.name,MINE.wp[i],99.5,`${numPl(MINE.wo[i])} z ${numPl(MINE.wt[i])} km`]).sort((a,b)=>b[1]-a[1])]];
}
const mineGot=()=>new Set(mineGoals().flatMap(([g,l])=>l.filter(b=>b[1]>=b[2]).map(b=>g.startsWith('Wszystkie')?'wszystkie linie, '+b[0]:b[0])));
function mineBadges(){
  const G=mineGoals(),all=G.flatMap(g=>g[1]),got=all.filter(b=>b[1]>=b[2]).length;$('mo').firstElementChild.textContent=`Moje odznaki (${got} z ${all.length})`;if(!$('mo').open){$('mg').innerHTML='';return}
  $('mg').innerHTML=G.map(([g,l])=>`<h3>${g}</h3><ul>${l.map(([n,v,m,t])=>{const ok=v>=m;return`<li${ok?' class="ok"':''}><svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="11"/>${ok?'<path d="M8 13.5l3.5 3.5L18.5 9.5"/>':''}</svg><div><b>${esc(n)}</b><small>${ok?'zdobyta':t}</small><i class="bar"><i style="width:${Math.min(100,100*v/m).toFixed(1)}%"></i></i></div></li>`}).join('')}</ul>`).join('');
}
$('mo').addEventListener('toggle',()=>{if(inMode()&&sel.type==='mine')mineBadges()});
const numPl=v=>Math.round(v).toLocaleString('pl-PL');
function mineDraw(){
  const s=mineSum(),n=MINE.list.length,pcT=v=>v.toFixed(v<10&&v>0?1:0).replace('.',','),pc=pcT(s.pc),z=MINE.woj;
  [...$('wj').options].forEach((o,i)=>{if(i)o.textContent=`${WJ[i-1].name}, ${pcT(MINE.wp[i-1])}%`});$('wj').value=z;
  $('ms').innerHTML=n||z>=0?`${z>=0?`<strong>${pc}%</strong><span>linii kolejowych w woj. ${esc(WJ[z].name.replace(/ie$/,'im'))}: ${numPl(s.km)} z ${numPl(s.of)} km, ${stopsText(s.st)}</span>`:`<strong>${numPl(s.km)} km</strong><span>${pc}% czynnych linii kolejowych, ${stopsText(s.st)}</span>`}<i class="bar"><i style="width:${Math.min(100,s.pc).toFixed(1)}%"></i></i>${s.all>s.km*1.01?`<p>Razem z powtórkami ${numPl(s.all)} km.</p>`:''}`:'<p>Dodaj pierwszy przejazd: wpisz stacje albo kliknij je na mapie, najpierw skąd, potem dokąd.</p>';
  $('mf').hidden=MINE.from==null;if(MINE.from!=null)$('mf').firstElementChild.textContent='Z: '+ST[MINE.from][0];
  $('mq').placeholder=MINE.from==null?'Skąd':'Dokąd';$('mq').setAttribute('aria-label',MINE.from==null?'Stacja, z której jechałeś(-aś)':'Stacja, do której dojechałeś(-aś)');
  mineBadges();$('md').hidden=!n;$('md').firstElementChild.textContent=`Przejazdy (${n})`;
  $('ml').innerHTML=[...MINE.list].sort((a,b)=>b.c-a.c).map(q=>{const e=mineEdges(q),w=q.p.includes('|')||!e.pass.length?[]:mineWays(e.pass[0],e.pass[e.pass.length-1]),via=mineVia(q);return`<li><button type="button" class="mv" data-show="${esc(q.id)}"><b>${esc(q.a)} – ${esc(q.b)}</b><small>${kmText(e.km)} km${via?', przez: '+esc(via):''}</small></button>${w.length>1?`<button type="button" class="mw" data-way="${esc(q.id)}">Inna droga</button>`:''}<button type="button" class="mx" data-rm="${esc(q.id)}" aria-label="Usuń przejazd ${esc(q.a)} – ${esc(q.b)}">×</button></li>`}).join('');
  $('mw').textContent=MINE.state;$('mw').hidden=!MINE.state;ask();
}
const mineSay=(t,undo)=>{$('mn').hidden=!t;$('mn').innerHTML=t?`<span>${esc(t)}</span>${undo?'<button type="button" id="mu">Cofnij</button>':''}`:'';const u=$('mu');if(u)u.onclick=()=>{undo();mineSay('');$('mq').focus()}};
function mineKeep(){let ok=false;try{localStorage.setItem('mapa-przejazdy',JSON.stringify(MINE.list));ok=true}catch{}MINE.local=ok;if(!MINE.col&&MINE.tried)MINE.state=ok?'Zapisane tylko w tej przeglądarce.':'Nie udało się zapisać: po zamknięciu strony lista zniknie.'}
const mineDoc=({pend,...q})=>q;
let mineQ=Promise.resolve();const minePush=q=>mineQ=mineQ.then(()=>mineSend(q)),mineDrop=id=>{if(!MINE.col){MINE.dead.add(id);return}mineQ=mineQ.then(()=>mineErase(id))}; // zapisy idą po kolei
async function mineSend(q){if(!MINE.col||!MINE.list.some(x=>x.id===q.id))return;try{await MINE.db.doc(MINE.col+'/'+q.id).set(mineDoc(q));q.pend=false;if(MINE.err){MINE.err=false;MINE.state=''}mineKeep()}catch{MINE.err=true;MINE.state=MINE.local?'Nie udało się zapisać na koncie. Przejazd jest zapisany w tej przeglądarce.':'Nie udało się zapisać ostatniej zmiany.'}if(sel&&sel.type==='mine'){$('mw').textContent=MINE.state;$('mw').hidden=!MINE.state}}
async function mineErase(id){try{await MINE.db.doc(MINE.col+'/'+id).delete()}catch{MINE.state='Nie udało się usunąć przejazdu z konta.';$('mw').textContent=MINE.state;$('mw').hidden=false}}
function mineAdd(q){q={id:'p'+Date.now().toString(36)+Math.random().toString(36).slice(2,7),c:Date.now(),pend:true,...q};MINE.list.push(q);mineKeep();mineLoad();minePush(q);if(sel&&sel.type==='mine')mineDraw();return q}
function mineRemove(id){const q=MINE.list.find(x=>x.id===id);if(!q)return;MINE.list=MINE.list.filter(x=>x!==q);mineKeep();mineDrop(id);mineDraw();return q}
const mineBox=q=>{const b=[1e9,1e9,-1e9,-1e9];for(const v of mineEdges(q).pass){b[0]=Math.min(b[0],ST[v][1]);b[1]=Math.min(b[1],ST[v][2]);b[2]=Math.max(b[2],ST[v][1]);b[3]=Math.max(b[3],ST[v][2])}return b};
function minePoint(i){
  $('mq').value='';$('mr').innerHTML='';mineSay('');
  if(MINE.from==null||MINE.from===i){MINE.from=MINE.from===i?null:i;mineDraw();return}
  const a=MINE.from,w=mineWays(a,i);if(!w.length){mineSay(`Nie ma drogi po torach ze stacji ${ST[a][0]} do stacji ${ST[i][0]}.`);return}
  MINE.from=null;const had=mineGot(),q=mineAdd({a:ST[a][0],b:ST[i][0],p:w[0].p});const fresh=[...mineGot()].filter(x=>!had.has(x));mineSay(`Dodano: ${q.a} – ${q.b}.${fresh.length?` Nowa odznaka: ${fresh.join('; ')}.`:''}`,()=>mineRemove(q.id));if(MINE.woj<0)frame(mineBox(q));
}
function mineFromRoute(R){
  const l=R.legs.flatMap(l=>l.parts).filter(railPart),p=[],ends=[];for(const g of l){let run=[g.ids[0]];const put=()=>{if(run.length>1){p.push(packPath(run));ends.push(run[0],run[run.length-1])}};for(const e of g.edges){if((ST[e.u][3]|ST[e.v][3])&32){put();run=[e.v]}else run.push(...via(e.u,e.v))}put()}
  if(p.length)mineAdd({a:ST[ends[0]][0]||ST[l[0].ids[0]][0],b:ST[ends[ends.length-1]][0]||'granica',p:p.join('|')});
}
const FAV={list:[],run:0};try{const l=JSON.parse(localStorage.getItem('mapa-ulubione')||'[]');if(Array.isArray(l))FAV.list=l.filter(q=>q&&q.id&&Array.isArray(q.s))}catch{}
const favStop=v=>{const p=v>=PN&&PK.find(p=>p.geo&&p.ids.includes(v)),s=ST[v];return{n:s[0],k:p?p.k:'',x:+s[1].toFixed(2),y:+s[2].toFixed(2)}},favKey=l=>l.map(s=>[s.n,Math.round(s.x),Math.round(s.y)].join()).join('|');
function favKeep(){try{localStorage.setItem('mapa-ulubione',JSON.stringify(FAV.list))}catch{}favDraw();favStar()}
async function favFind(q){const ps=[...new Set(q.s.map(s=>s.k&&PKK.get(s.k)).filter(Boolean))];await packLoad(ps,true);return q.s.map(s=>{const p=s.k&&PKK.get(s.k);let b=null,m=2;const go=v=>{const z=ST[v];if(z&&z[0]===s.n){const d=Math.hypot(z[1]-s.x,z[2]-s.y);if(d<m){m=d;b=v}}};if(s.k){if(p&&p.geo)p.ids.forEach(go)}else for(let v=0;v<PN;v++)go(v);return b==null?null:miejsce(b)})}
const favNow=()=>route.stops.length>1&&!route.stops.includes(null)?FAV.list.find(q=>favKey(q.s)===favKey(route.stops.map(favStop))):null;
function favStar(){const b=$('star'),ok=route.stops.length>1&&!route.stops.includes(null),on=!!(ok&&favNow());b.hidden=!ok;b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',on?'Usuń trasę z ulubionych':'Dodaj trasę do ulubionych')}
function favDraw(){const n=FAV.list.length;$('fav').hidden=!n;$('favn').textContent=`Ulubione trasy (${n})`;$('favl').innerHTML=[...FAV.list].sort((a,b)=>b.c-a.c).map(q=>`<li><button type="button" data-fav="${esc(q.id)}"><b>${esc(q.s[0].n)} – ${esc(q.s[q.s.length-1].n)}</b><small>${q.s.length>2?'przez: '+esc(q.s.slice(1,-1).map(s=>s.n).join(', ')):''}<span>${esc(q.t||'')}</span></small></button></li>`).join('')}
$('q').addEventListener('input',()=>{if($('q').value)favShut()});
// najbliższy odjazd każdej ulubionej trasy: liczony po rozwinięciu listy, po jednej trasie w wolnej chwili
async function favTimes(){
  if(!T||!T.full||!$('fav').open||$('find').hidden)return;const me=++FAV.run;
  for(const q of[...FAV.list].sort((a,b)=>b.c-a.c)){const n=nowMin();if(q.d!=null&&q.d>=n&&q.w===q.s.length)continue;let t='';try{const st=await favFind(q);if(!st.includes(null)){await packLoad(packsFor(st),true);await new Promise(r=>idle(r));if(me!==FAV.run)return;const f=route.fail,by=route.by;route.by=false;let l,x;try{l=options(st,n,'fast',false);if(!l)x=nextRun(st,n)}finally{route.fail=f;route.by=by}if(l&&l[0]){q.d=l[0].dep;t=`najbliższa: ${hmDay(l[0].dep)}, ${minText(l[0].min)}`}else if(x){q.d=x.dep;t=`najbliższa: ${hmDay(x.dep)}, ${minText(x.arr-x.dep)}`}else{q.d=n+60;t='brak połączenia w najbliższych dniach'}}else{q.d=n+60;t='przystanek zniknął z rozkładu'}}catch{q.d=n+5}
    if(me!==FAV.run)return;Object.defineProperty(q,'t',{value:t,writable:true,configurable:true,enumerable:false});q.w=q.s.length;const e=document.querySelector(`[data-fav="${q.id}"] small span`);if(e)e.textContent=t}
}
$('star').onclick=()=>{const q=favNow();if(q){FAV.list=FAV.list.filter(x=>x!==q);mineDrop(q.id)}else{const n={id:'f'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),c:Date.now(),s:route.stops.map(favStop),pend:true};FAV.list.push(n);mineLoad();favPush(n)}favKeep()};
const favPush=q=>mineQ=mineQ.then(async()=>{if(!MINE.col||!FAV.list.includes(q))return;try{await MINE.db.doc(MINE.col+'/'+q.id).set({id:q.id,c:q.c,s:JSON.stringify(q.s)});q.pend=false;favKeep()}catch{}});
$('favl').onclick=async e=>{const b=e.target.closest('[data-fav]'),q=b&&FAV.list.find(x=>x.id===b.dataset.fav);if(!q||FAV.busy)return;FAV.busy=true;try{const st=await favFind(q);if(st.includes(null)){b.querySelector('small span').textContent='Nie ma już przystanku: '+q.s[st.indexOf(null)].n;return}FAV.run++;route.at=null;route.by=false;startRoute(st)}finally{FAV.busy=false}};
$('fav').addEventListener('toggle',()=>favTimes());
const favIn=docs=>{const h=docs.filter(d=>typeof d.s==='string'&&!MINE.dead.has(d.id)).map(d=>{try{const s=JSON.parse(d.s);return Array.isArray(s)&&s.length>1&&s.every(z=>z&&typeof z.n==='string'&&isFinite(z.x)&&isFinite(z.y))?{id:String(d.id),c:+d.c||0,s}:null}catch{return null}}).filter(Boolean),ids=new Set(h.map(q=>q.id)),w=FAV.list.filter(q=>q.pend&&!ids.has(q.id));FAV.list=[...h,...w];favKeep();favTimes();return w};
favDraw();
// Lista leży w prywatnych danych użytkownika na koncie; kopia w przeglądarce ratuje, gdy konta nie ma.
async function mineLoad(){
  if(MINE.ask)return;MINE.ask=true;
  const none=()=>{MINE.tried=true;if(!MINE.col){mineKeep();if(sel&&sel.type==='mine')mineDraw()}},late=setTimeout(none,10000);
  try{
    const cl=self.claude;if(!cl||!cl.use){none();return}const[db,user]=await Promise.all([cl.use('db'),cl.use('user')]),id=db&&user?await user.id():null;if(!id){none();return}
    MINE.db=db;
    db.collection('data/users/'+id).onSnapshot(s=>{
      if(s.metadata&&s.metadata.fromCache&&!s.docs.length)return;clearTimeout(late);const first=!MINE.col;MINE.col='data/users/'+id;if(first)MINE.state='';
      const have=s.docs.map(d=>({...d.data(),id:d.id})).filter(q=>typeof q.p==='string'&&typeof q.a==='string'&&typeof q.b==='string'&&!MINE.dead.has(q.id)),ids=new Set(have.map(q=>q.id)),wait=MINE.list.filter(q=>q.pend&&!ids.has(q.id));
      MINE.list=[...have,...wait];mineKeep();store('mapa-konto','1');const fw=favIn(s.docs.map(d=>({...d.data(),id:d.id})));if(first&&!(s.metadata&&s.metadata.fromCache)){fw.forEach(favPush);wait.forEach(minePush);MINE.dead.forEach(mineDrop)}if(sel&&sel.type==='mine')mineDraw();
    },()=>none());
  }catch{none()}
}
function drawMine(mx,my,w){
  const d=new Path2D();for(const key of MINE.set.keys()){const p=shape.get(key);if(!p)continue;d.moveTo(X(p[0][0]),Y(p[0][1]));for(let i=1;i<p.length;i++)if(i===p.length-1||p[i][2]*k>=fine())d.lineTo(X(p[i][0]),Y(p[i][1]))}
  c.lineCap=c.lineJoin='round';c.globalAlpha=1;c.strokeStyle=theme.bg;c.lineWidth=w*1.4+3;c.stroke(d);c.strokeStyle=theme===THEMES.dark?'#35C6FF':'#00A6E8';c.lineWidth=w*1.4;c.stroke(d);
}
const mineFind=t=>{const v=fold(t.trim());if(!v)return'';const words=v.split(/\s+/),ok=getIdx().filter(s=>railNode(s[1])&&ST[s[1]][3]&3&&words.every(x=>s[0].includes(x))),l=[...ok.filter(s=>s[0].startsWith(v)),...ok.filter(s=>!s[0].startsWith(v))].slice(0,6);return l.map(([,i])=>`<li><button type="button" data-st="${i}">${esc(ST[i][0])}</button></li>`).join('')||'<li><p>Nie ma takiej stacji kolejowej na mapie.</p></li>'};
$('mq').addEventListener('input',()=>{$('mr').innerHTML=mineFind($('mq').value)});
$('mq').addEventListener('keydown',e=>{if(e.key==='Enter'){const b=$('mr').querySelector('button');if(b){minePoint(+b.dataset.st)}}});
$('mr').addEventListener('mousedown',e=>e.preventDefault());
$('mr').onclick=e=>{const b=e.target.closest('button');if(b){minePoint(+b.dataset.st);if(MINE.from!=null)$('mq').focus()}};
$('mf').lastElementChild.onclick=()=>{MINE.from=null;mineDraw();$('mq').focus()};
$('ml').onclick=e=>{
  const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.show){const q=MINE.list.find(x=>x.id===d.show);if(q){MINE.woj=-1;mineDraw();frame(mineBox(q))}}
  else if(d.rm){const q=mineRemove(d.rm);if(q)mineSay(`Usunięto: ${q.a} – ${q.b}.`,()=>{MINE.list.push(q);MINE.dead.delete(q.id);q.pend=true;mineKeep();minePush(q);mineDraw()});$('mq').focus({preventScroll:true})}
  else if(d.way){const q=MINE.list.find(x=>x.id===d.way);if(!q)return;const e=mineEdges(q),w=mineWays(e.pass[0],e.pass[e.pass.length-1]),n=w.findIndex(o=>o.p===q.p);q.p=w[(n+1)%w.length].p;q.pend=true;mineKeep();minePush(q);mineDraw();const f=$('ml').querySelector(`[data-way="${q.id}"]`);if(f)f.focus();if(MINE.woj<0)frame(mineBox(q))}
};
const fsOn=()=>document.fullscreenElement||document.webkitFullscreenElement,fsGo=root.requestFullscreen||root.webkitRequestFullscreen;
// Gdy przeglądarka nie pozwala na prawdziwy pełny ekran (iPhone, strona osadzona w Claude), zostawiamy na ekranie samą mapę.
const fsAll=on=>{document.body.classList.toggle('sama',on);fsText();dispatchEvent(new Event('resize'))},fsAlone=()=>document.body.classList.contains('sama');
const fsText=()=>{const on=!!fsOn()||fsAlone(),t=on?'Zamknij pełny ekran':'Pełny ekran',b=$('zf');b.title=t;b.setAttribute('aria-label',t);b.setAttribute('aria-pressed',on);b.querySelector('path').setAttribute('d',on?'M7 2v5H2M18 7h-5V2M13 18v-5h5M2 13h5v5':'M2 7V2h5M13 2h5v5M18 13v5h-5M7 18H2v-5')};
$('zf').onclick=async()=>{
  if(fsAlone())return fsAll(false);
  try{if(fsOn())return void await(document.exitFullscreen||document.webkitExitFullscreen).call(document);if(fsGo&&(document.fullscreenEnabled||document.webkitFullscreenEnabled)){await Promise.race([fsGo.call(root),new Promise(r=>setTimeout(r,1200))]);if(fsOn())return}}catch{}
  fsAll(true);
};
addEventListener('keydown',e=>{if(e.key==='Escape'&&fsAlone())fsAll(false)});
for(const e of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(e,fsText);
$('home').onclick=()=>{const h=route.home;closeRoute();open(h.s);$('card').scrollTop=h.y;fly(...h.cam);const b=$('card').querySelector('[data-from]');if(b)b.focus({preventScroll:true})};
$('begin').onclick=()=>startRoute([null,null]);
$('q').addEventListener('focus',()=>{slot=-1;askSpis()});
$('q').addEventListener('input',()=>{$('res').innerHTML=suggest($('q').value,true)});
// przystanek albo linia z paczki: najpierw doczytujemy paczkę
function goPack(b){
  const line=b.dataset.busline!=null,[pk,i]=(line?b.dataset.busline:b.dataset.bus).split(':'),p=PKK.get(pk),at=slot,inR=!!sel&&sel.type==='route';$('res').innerHTML='<li><p role="status">Wczytuję autobusy…</p></li>';
  packLoad([p],true).then(()=>{$('res').innerHTML='';if(!p.geo){$('res').innerHTML='<li><p>Nie udało się wczytać autobusów. Spróbuj jeszcze raz.</p></li>';return}
    slot=at;go({dataset:line?{line:p.l0+ +i}:{st:p.ids[+i]+''}},inR)});
}
function go(b){
  if(b.dataset.bus!=null||b.dataset.busline!=null)return goPack(b);
  if(b.dataset.port){openLot(+b.dataset.port);$('q').value='';$('res').innerHTML='';$('q').blur();return}
  if(b.dataset.st&&slot>=0&&sel&&sel.type==='route'){setStop(slot,+b.dataset.st);return}
  if(b.dataset.rel){open({type:'rel',id:+b.dataset.of,key:b.dataset.rel,t:null,back:null});const l=sel.hl.legs[0].parts.map(p=>p.box);frame([Math.min(...l.map(q=>q[0])),Math.min(...l.map(q=>q[1])),Math.max(...l.map(q=>q[2])),Math.max(...l.map(q=>q[3]))])}
  else if(b.dataset.line){const id=+b.dataset.line,bs=(lineSegs[id]||[]).map(s=>s.box);open({type:'line',id});frame([Math.min(...bs.map(q=>q[0])),Math.min(...bs.map(q=>q[1])),Math.max(...bs.map(q=>q[2])),Math.max(...bs.map(q=>q[3]))])}
  else{const i=+b.dataset.st;open({type:'station',id:i});fly(Math.max(k,stZoom(i)),ST[i][1],ST[i][2])}
  $('q').value='';$('res').innerHTML='';$('q').blur();
}
$('res').addEventListener('mousedown',e=>e.preventDefault()); // pole nie traci kursora przed kliknięciem
$('res').addEventListener('click',e=>{const b=e.target.closest('button');if(b)go(b)});
$('top').addEventListener('keydown',e=>{
  if(e.target.tagName!=='INPUT')return;const l=[...$('res').querySelectorAll('button')],n=l.findIndex(b=>b.classList.contains('on'));
  if(e.key==='Enter'){if(l.length)go(l[Math.max(0,n)])}
  else if(e.key==='Escape'){$('res').innerHTML='';if(e.target.id==='q')e.target.value=''}
  else if((e.key==='ArrowDown'||e.key==='ArrowUp')&&l.length){e.preventDefault();const m=(n+(e.key==='ArrowDown'?1:n<0?0:-1)+l.length)%l.length;l.forEach((b,i)=>b.classList.toggle('on',i===m));l[m].scrollIntoView({block:'nearest'})}
});
// --- legenda = filtry
const demo={a:'<path d="M2 9H50" stroke="var(--demo)" stroke-width="6"/>',b:'<path d="M2 9H50" stroke="var(--demo)" stroke-width="6" stroke-dasharray="9 5"/>',
 r:'<path d="M2 9H50" stroke="var(--demo)" stroke-width="5"/>'+[14,38].map(x=>`<path d="${Array.from({length:10},(_,i)=>{const a=-Math.PI/2+i*Math.PI/5,q=i%2?3.4:7.6;return(i?'L':'M')+(x+Math.cos(a)*q).toFixed(1)+' '+(9+Math.sin(a)*q).toFixed(1)}).join('')}Z" fill="var(--demo)" stroke="var(--card)" stroke-width="2" paint-order="stroke"/>`).join(''),
 u:'<path d="M2 9H50" stroke="var(--demo)" stroke-width="6"/><path d="M2 9H50" stroke="var(--card)" stroke-width="3"/>'};
$('rows').innerHTML=Object.keys(STATUS).map(s=>`<label for="s-${s}"><input type="checkbox" id="s-${s}" checked><svg width="52" height="18" aria-hidden="true">${demo[s]}</svg><span>${STATUS[s]}</span><small>${Math.round(km[s]/(km[s]>1000?100:10))*(km[s]>1000?100:10)} km</small></label>`).join('');
if(TM)$('rows').insertAdjacentHTML('beforeend',`<label for="s-t"><input type="checkbox" id="s-t" checked><svg width="52" height="18" aria-hidden="true"><path d="M2 9H50" stroke="var(--demo)" stroke-width="2.4"/><circle cx="26" cy="9" r="3" fill="var(--card)" stroke="var(--ink)" stroke-width="1.4"/></svg><span>Tramwaje</span><small>po zbliżeniu</small></label>`);
if(PK.length){$('rows').insertAdjacentHTML('beforeend',`<label for="s-o"><input type="checkbox" id="s-o" checked><svg width="52" height="18" aria-hidden="true"><path d="M2 9H50" stroke="var(--demo)" stroke-width="1.7" opacity=".5"/><circle cx="26" cy="9" r="2.3" fill="var(--card)" stroke="var(--ink)" stroke-width="1.2"/></svg><span>Autobusy</span><small>po zbliżeniu</small></label>`);$('s-o').onchange=e=>{show.o=e.target.checked;ask()}}
if(FM){$('rows').insertAdjacentHTML('beforeend',`<label for="s-f"><input type="checkbox" id="s-f" checked><svg width="52" height="18" aria-hidden="true"><rect x="17.5" y=".6" width="17" height="17" rx="4" fill="${FXC}" stroke="var(--ink)" stroke-width="1.2"/><path transform="translate(26 9.1) scale(1.22)" fill="#10220a" fill-rule="evenodd" d="${COACHD}"/></svg><span>FlixBus</span><small>pusty: sezonowy</small></label>${POL.size?`<label for="s-p"><input type="checkbox" id="s-p" checked><svg width="52" height="18" aria-hidden="true"><rect x="17.5" y=".6" width="17" height="17" rx="4" fill="${PLC}" stroke="var(--ink)" stroke-width="1.2"/><path transform="translate(26 9.1) scale(1.22)" fill="#fff" fill-rule="evenodd" d="${COACHD}"/></svg><span>Polonus</span></label>`:''}${NEO.size?`<label for="s-n"><input type="checkbox" id="s-n" checked><svg width="52" height="18" aria-hidden="true"><rect x="17.5" y=".6" width="17" height="17" rx="4" fill="${NBC}" stroke="var(--ink)" stroke-width="1.2"/><path transform="translate(26 9.1) scale(1.22)" fill="#fff" fill-rule="evenodd" d="${COACHD}"/></svg><span>Neobus</span></label>`:''}<p class="dwl"><svg width="52" height="18" aria-hidden="true"><rect x="17.5" y=".6" width="17" height="17" rx="4" fill="${DWC}" stroke="var(--ink)" stroke-width="1.2"/><path transform="translate(26 9.1) scale(1.22)" fill="#1d2433" fill-rule="evenodd" d="${BUSD}"/></svg><span>Wspólny dworzec lub główny przystanek</span></p>`);$('s-f').onchange=e=>{show.f=e.target.checked;ask()};if(POL.size)$('s-p').onchange=e=>{show.p=e.target.checked;ask()};if(NEO.size)$('s-n').onchange=e=>{show.n=e.target.checked;ask()}}
if(TM)$('s-t').onchange=e=>{show.t=e.target.checked;ask()};
$('rows').insertAdjacentHTML('afterend',`<details class="sub"><summary>Szczegóły mapy</summary><label for="s-w"><input type="checkbox" id="s-w" checked><svg width="52" height="18" aria-hidden="true"><path d="M2 12C12 2 20 16 30 8S44 6 50 9" fill="none" stroke="#9cc4e0" stroke-width="5" stroke-linecap="round"/></svg><span>Rzeki, jeziora i morze</span></label><label for="s-z"><input type="checkbox" id="s-z" checked><svg width="52" height="18" aria-hidden="true"><rect x="6" y="2" width="40" height="14" rx="4" fill="#a9cf98"/></svg><span>Lasy i parki</span></label><label for="s-g"><input type="checkbox" id="s-g" checked><svg width="52" height="18" aria-hidden="true"><path d="M3 9H50" stroke="#a287b8" stroke-width="2.5" stroke-dasharray="9 5"/></svg><span>Granice województw</span></label><label for="s-lt"><input type="checkbox" id="s-lt" checked><svg width="52" height="22" viewBox="0 -2 52 22" aria-hidden="true"><circle cx="26" cy="9" r="10" fill="#3f5f8f"/><path transform="translate(26 9) rotate(45) scale(.9)" fill="#fff" d="M0-7.2C.8-7.2 1.2-6 1.2-4.8V-2L7 1.9V3.5L1.2 1.7V4.7L3 6.1V7.2L0 6.4-3 7.2V6.1L-1.2 4.7V1.7L-7 3.5V1.9L-1.2-2V-4.8C-1.2-6-.8-7.2 0-7.2Z"/></svg><span>Lotniska</span></label><label for="s-wn"><input type="checkbox" id="s-wn" checked><svg width="52" height="18" aria-hidden="true"><text x="26" y="14" text-anchor="middle" font-size="14" font-style="italic" fill="currentColor">Wisła</text></svg><span>Nazwy wód, lasów i parków</span></label></details>`);const NAT=['w','z','wn','g','lt'],NAT1=['w','z','g','lt'];$('s-g').onchange=e=>{show.g=e.target.checked;natura()};$('s-lt').onchange=e=>{show.lt=e.target.checked;natura()};const natura=()=>{$('s-wn').disabled=!show.w&&!show.z;blNew=true;nwP=null;$('plain').textContent=NAT1.some(n=>show[n])?'Prosta mapa':'Pełna mapa';store('mapa-krajobraz',NAT.map(n=>show[n]?1:0).join(''));krajobraz();ask()};$('s-wn').onchange=e=>{show.wn=e.target.checked;natura()};$('s-z').onchange=e=>{show.z=e.target.checked;natura()};$('s-w').onchange=e=>{show.w=e.target.checked;natura()};
const got=new Set(),grab=async l=>{for(const u of l){if(got.has(u))continue;got.add(u);try{await script(u)}catch{got.delete(u)}await new Promise(r=>idle(r))}},krajobraz=()=>idle(async()=>{if(show.g||show.lt){await grab(['szczegoly.js']);self.onSzczegoly()}if(show.g&&!GR){await grab(['woj.js']);if(self.WOJ&&!GR)granice()}if(show.w)await grab(show.wn?['woda/kraj.js','woda/nazwy.js']:['woda/kraj.js']);if(show.z)await grab(show.wn?['las/kraj.js','las/nazwy.js']:['las/kraj.js'])});
let natOld=null;function natSync(){for(const n of NAT)$('s-'+n).checked=show[n];natura()}
$('plain').onclick=()=>{if(NAT1.some(n=>show[n])){natOld=NAT.map(n=>show[n]);for(const n of NAT)show[n]=false}else NAT.forEach((n,i)=>show[n]=natOld?natOld[i]:true);natSync()};
{const p=store('mapa-krajobraz');if(p!=null&&/^[01]{3}([01]{2})?$/.test(p)){NAT.forEach((n,i)=>show[n]=i<p.length?p[i]==='1':p!=='000');natSync()}else natura()}

for(const s in STATUS)$('s-'+s).onchange=e=>{show[s]=e.target.checked;ask()};
new MutationObserver(readTheme).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
matchMedia('(prefers-color-scheme:dark)').addEventListener('change',readTheme);
// licznik klatek: adres mapy z końcówką #fps
const fpsBox=$('fps'),fpsOn=()=>{fpsBox.hidden=location.hash!=='#fps'};let ft=0,fd=[];
function countFrame(){
  if(fpsBox.hidden)return;const t=performance.now();if(t-ft<250&&busy())fd.push(t-ft);ft=t;
  if(fd.length>=20){const s=[...fd].sort((a,b)=>a-b);fpsBox.textContent=`${Math.round(1000*fd.length/fd.reduce((a,b)=>a+b))} fps, najwolniejsza klatka ${Math.round(s[s.length-1])} ms`;fd=[]}
}
addEventListener('hashchange',fpsOn);fpsOn();
addEventListener('resize',resize);readTheme();resize();
// po wczytaniu kroju pisma napisy mają inną szerokość; gdy nic się nie zmieniło, nie liczymy podpisów drugi raz
{const probe=()=>{c.font=fontOf(0);const a=c.measureText('Bydgoszcz Główna').width;c.font=fontOf(60);return a+c.measureText('Świnoujście').width},w0=probe();if(document.fonts)Promise.all(['500','600'].map(w=>document.fonts.load(w+' 14px Figtree'))).then(()=>{if(Math.abs(probe()-w0)>.01){plan=whole=null;fontVer++;akey='';ask()}},()=>{})}
// nowa wersja strony odtwarza widok i trasę
const hot=self.claude&&self.claude.hot;
if(hot&&hot.snapshot)hot.snapshot(()=>({v:1,names:route.stops.map(v=>{if(v==null)return null;const p=v>=PN&&PK.find(p=>p.geo&&p.ids.includes(v));return p?[p.k,p.ids.indexOf(v),ST[v][0]]:full(v)}),on:!!sel&&sel.type==='route',cam:[k/kFit,(W/2-tx)/k,(H/2-ty)/k],show:{...show},q:$('q').value}));
const restore=d=>{
  if(!d||d.v!==1)return;for(const s in STATUS)if(d.show&&d.show[s]===false){show[s]=false;$('s-'+s).checked=false}if(d.show&&d.show.w===false){show.w=false;$('s-w').checked=false}if(d.show&&d.show.z===false){show.z=false;$('s-z').checked=false}for(const n of['wn','g','lt'])if(d.show&&d.show[n]===false)show[n]=false;natSync();if(PK.length&&d.show&&d.show.o===false){show.o=false;$('s-o').checked=false}if(FM&&d.show&&d.show.f===false){show.f=false;$('s-f').checked=false}if(POL.size&&d.show&&d.show.p===false){show.p=false;$('s-p').checked=false}if(NEO.size&&d.show&&d.show.n===false){show.n=false;$('s-n').checked=false}if(TM&&d.show&&d.show.t===false){show.t=false;$('s-t').checked=false}
  if(d.q)$('q').value=d.q;if(d.on){const names=d.names||[],need=[...new Set(names.filter(Array.isArray).map(n=>PKK.get(n[0])).filter(Boolean))];packLoad(need,false).then(()=>{if(sel)return;route.stops=names.map(n=>{if(n==null)return null;if(Array.isArray(n)){const p=PKK.get(n[0]),i=p&&p.geo?p.ids[n[1]]:-1;return i>=0&&ST[i]&&ST[i][0]===n[2]?i:null}const i=ST.findIndex((s,j)=>full(j)===n);return i<0?null:i});showRoute(false)})}
  if(d.cam){k=Math.max(kMin,Math.min(kMax,d.cam[0]*kFit));tx=W/2-d.cam[1]*k;ty=H/2-d.cam[2]*k}ask();
};
if(hot&&hot.ready)hot.ready(restore);else if(hot)restore(hot.data);
// Najpierw widać mapę, potem dochodzą rozkłady: ceny i kolej od razu, tramwaje i FlixBus, gdy przeglądarka ma wolną chwilę.
const calm=()=>new Promise(ok=>idle(()=>ok())),once_=src=>script(src).catch(()=>new Promise(r=>setTimeout(r,2500)).then(()=>script(src))).catch(()=>{});
requestAnimationFrame(()=>setTimeout(async()=>{let t0_=0;
  const c=once_('prices.js').then(()=>{if(self.CENY&&TM)CENY.m=TM.fares}),t=once_('trains.js');await c;await t;self.onRJ();opoLoad();
  for(const f of['tramrj.js','flixrj.js']){await calm();await once_(f)}T&&(T.full=true);stock();if(store('mapa-konto')==='1')mineLoad();favTimes();await calm();if(T){const d=dayOf(nowMin());for(const q of[d-1,d]){dayConns(q,0);await calm()}hopMin()} // pierwsza trasa nie czeka na przygotowania
  for(const s of railSegs){for(let i=1;i<s.path.length;i++)shape.lod(edgeKey(s.path[i-1],s.path[i]),1);if(performance.now()-t0_>5){await calm();t0_=performance.now()}}
},0));
}

// --- zegar: zawsze czas polski, odświeżany równo z początkiem minuty
const clockF=new Intl.DateTimeFormat('pl-PL',{hour:'2-digit',minute:'2-digit',timeZone:'Europe/Warsaw'});
let clockT=0;function tick(){clearTimeout(clockT);const n=new Date();for(const e of document.querySelectorAll('.clock'))e.textContent=clockF.format(n);if(self.onMinute)self.onMinute();clockT=setTimeout(tick,60050-n%60000)}
tick();document.addEventListener('visibilitychange',()=>{if(!document.hidden)tick()});
