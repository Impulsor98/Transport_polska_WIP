// Opóźnienia komunikacji miejskiej i regionalnej. Dla każdego miasta: bieżący rozkład GTFS przewoźnika + GTFS-Realtime → mały plik dla mapy.
// Kurs na żywo szukamy w rozkładzie mapy (bus/*-rj.js, tramrj.js) po linii, położeniu przystanków i godzinach, dlatego zmiana rozkładu
// u przewoźnika niczego nie psuje: kurs, którego mapa nie zna, po prostu nie dostaje opóźnienia.
const fs=require('fs'),os=require('os'),path=require('path'),{spawn}=require('child_process'),readline=require('readline');
const G='https://files.girlc.at/gtfs/',C='https://czyprzyjedzie.eu/api/open-data/',A1='https://a1.rozkladnik0.workers.dev/';
// klucz paczki → miasto z tramwajami (nazwa w trams.js) i źródła: [rozkład, na żywo, nazwa kopii lokalnej do testów]
const MIASTA={
  krakow:{tram:'Kraków',src:[['https://gtfs.ztp.krakow.pl/GTFS_KRK_A.zip','https://gtfs.ztp.krakow.pl/TripUpdates_A.pb','krakow_a'],['https://gtfs.ztp.krakow.pl/GTFS_KRK_M.zip','https://gtfs.ztp.krakow.pl/TripUpdates_M.pb','krakow_m'],['https://gtfs.ztp.krakow.pl/GTFS_KRK_T.zip','https://gtfs.ztp.krakow.pl/TripUpdates_T.pb','krakow_t']]},
  lodz:{tram:'Łódź',src:[['https://otwarte.miasto.lodz.pl/wp-content/uploads/2025/06/GTFS.zip','https://otwarte.miasto.lodz.pl/wp-content/uploads/2025/06/trip_updates.bin','lodz_of']]},
  poznan:{tram:'Poznań',src:[['https://www.ztm.poznan.pl/pl/dla-deweloperow/getGTFSFile','https://www.ztm.poznan.pl/pl/dla-deweloperow/getGtfsRtFile/?file=trip_updates.pb','poznan']]},
  szczecin:{tram:'Szczecin',src:[['https://www.zditm.szczecin.pl/storage/gtfs/gtfs.zip','https://www.zditm.szczecin.pl/storage/gtfs/gtfs-rt-trips.pb','szczecin']]},
  gzm:{tram:'Śląsk i Zagłębie',src:[['https://data.odt.org.pl/gtfs/gzm-extend-gtfs.zip','https://gtfsrt.transportgzm.pl:5443/gtfsrt/gzm/tripUpdates','gzm']]},
  olsztyn:{tram:'Olsztyn',src:[['https://gtfs.olsztyn.eu/GTFS.zip','https://gtfs.olsztyn.eu/trip_updates.bin','olsztyn']]},
  gdansk:{tram:'Gdańsk',gdansk:'https://ckan2.multimediagdansk.pl/departures',src:[['https://ckan.multimediagdansk.pl/dataset/c24aa637-3619-4dc2-a171-a23eec8f2172/resource/30e783e4-2bec-4a7d-bb22-ee3e3b26ca96/download/gtfsgoogle.zip',null,'gdansk']]},
  gdynia:{src:[['https://api.zdiz.gdynia.pl/pt/gtfs.zip','https://api.zdiz.gdynia.pl/pt/gdynia-gtfs-rt-tripUpdates','gdynia']]},
  bialystok:{src:[[G+'bialystok.zip',C+'getGTFSRealtime/bialystok/bkm','bialystok']]},
  rzeszow:{src:[['https://kmrzeszow.live/gtfs/latest.zip','https://kmrzeszow.live/gtfs/rt/gtfsrt.pb','rzeszow']]},
  podkarpackie:{src:[['https://kmrzeszow.live/gtfs-pks/latest.zip','https://kmrzeszow.live/gtfs-pks/rt/gtfsrt.pb','pks_rzeszow']]},
  kielce:{src:[['https://ztm.kielce.pl/GTFS/GTFS.zip','https://ztm.kielce.pl/GTFS-RT/trip_updates.bin','kielce']]},
  siedlce:{src:[['https://ftp.mpk.siedlce.pl/GTFS-ST/GTFS.zip','https://ftp.mpk.siedlce.pl/GTFS-RT/trip_updates.bin','siedlce']]},
  krosno:{src:[['https://mks.ekrosno.pl/GTFS-ST/GTFS.zip','https://mks.ekrosno.pl/GTFS-RT/trip_updates.bin','krosno']]},
  jaroslaw:{src:[[A1+'gtfs/jr_urban.zip',A1+'gtfs-rt/jr_urban.pb','jaroslaw']]},
  pksjar:{src:[[C+'getGTFSStatic/jaroslaw/pksjaroslaw',C+'getGTFSRealtime/jaroslaw/pksjaroslaw','pksjaroslaw']]},
  rybnik:{src:[[A1+'gtfs/western_silesia.zip',A1+'gtfs-rt/western_silesia.pb','wsilesia']]},
  grodzisk:{src:[['https://liveride.pl/api/opendata/gpa/static.zip','https://liveride.pl/api/opendata/gpa/realtime.pb','gpa']]},
  malzach:{src:[['https://data.odt.org.pl/gtfs/olkusz-gtfs.zip','https://api.odt.org.pl/feed/rt/5/trip_update/','olkusz']]},
  legnica:{src:[['https://gtfs.legnica.eu/static/GTFS.zip','https://gtfs.legnica.eu/realtime/trip_updates_RG.json','legnica']]},
};
const KX=111.32*Math.cos(52*Math.PI/180),X=lon=>(lon-19.3)*KX,Y=lat=>-(lat-52)*111.32,DAY=864e5;
const iso=t=>new Date(t).toISOString().slice(0,10).replace(/-/g,''),utc=d=>Date.UTC(+d.slice(0,4),d.slice(4,6)-1,+d.slice(6));
const hour=new Map(),off=t=>{const h=Math.floor(t/3600);let o=hour.get(h);if(o==null)hour.set(h,o=3600*+new Intl.DateTimeFormat('en',{timeZone:'Europe/Warsaw',timeZoneName:'longOffset'}).formatToParts(t*1e3).find(p=>p.type==='timeZoneName').value.slice(4,6));return o};
const midnight=d=>{const t=utc(d)/1e3;return t-off(t+43200)}; // początek doby rozkładowej: południe minus 12 godzin
const line=s=>(s||'').replace(/\s*\(PKS\)/,'').trim();

// ---- rozkład mapy: linia → kursy
function loadRuns(root,key,tram){
  const read=f=>fs.readFileSync(path.join(root,f),'utf8'),D=new Function(read('data.js')+';return DATA')(),TR=new Function('self',read('trams.js')+';return self.TRAM')({}),out={b:new Map(),t:new Map()};
  const at=v=>v<TR.n?D.stations[v].slice(1,3):TR.st[v-TR.n].slice(1,3);
  const add=(m,Q,pos,ok)=>Q.runs.forEach(([ci,no,,q,pt],i)=>{
    if(!ok(ci))return;const P=q.map(pos);let l=m.get(no);if(!l)m.set(no,l=[]);
    for(const[tm,v]of pt){const c=[0];for(const x of typeof tm==='string'?[...tm].map(c=>'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'.indexOf(c)):tm)c.push(c[c.length-1]+x);let s=0;for(let n=0;n<v.length;n+=2)l.push({i,P,c,s:s+=v[n],mask:Q.masks[v[n+1]]})}
  });
  if(fs.existsSync(path.join(root,'bus',key+'.js'))){let S,Q;new Function('onPack',read(`bus/${key}.js`))((_,g)=>S=g.st);new Function('onPackRJ',read(`bus/${key}-rj.js`))((_,g)=>Q=g);add(out.b,Q,v=>v>=1e5?S[v-1e5].slice(1,3):at(v),()=>true);out.nb=Q.runs.length}
  if(tram){const ci=TR.cities.findIndex(c=>c[0]===tram),Q=new Function('self',read('tramrj.js')+';return self.TRJ')({onTrams(){}});add(out.t,Q,v=>TR.st[v].slice(1,3),c=>c===ci);out.nt=Q.runs.length}
  return out;
}
// kurs przewoźnika M = [[x, y, minuta], …] → kurs mapy i para (miejsce na mapie → miejsce w M)
function match(runs,no,M,bit,exact){
  let best=null,top=0;const l=runs.get(no);if(!l||!M.length)return null;
  for(const r of l)for(const sh of[0,1440]){
    const day=bit-(sh?-1:0);if(day<0||day>30||!(r.mask>>>day&1))continue;const s=r.s+sh,N=r.c.length;
    if(exact!=null?Math.abs(s-exact)>1:s<M[0][2]-1||s+r.c[N-1]>M[M.length-1][2]+2)continue;
    const map=new Array(N).fill(-1);let j=0,ok=0,err=0;
    for(let p=0;p<N;p++){const t=s+r.c[p];for(let k=j;k<M.length&&M[k][2]<=t+1;k++)if(M[k][2]>=t-1){const d=Math.hypot(M[k][0]-r.P[p][0],M[k][1]-r.P[p][1]);if(d<.6){map[p]=k;j=k+1;ok++;err+=d+Math.abs(M[k][2]-t);break}}}
    const need=exact!=null?M.length:N,q=ok/need-err/1e3;if(ok/need>=(exact!=null?.6:.7)&&q>top){top=q;best={r,map,day}}
  }
  return best;
}
// ---- pliki przewoźników
const lines=async(zip,name,f)=>{
  const p=spawn('unzip',['-p',zip,name],{stdio:['ignore','pipe','ignore']}),rl=readline.createInterface({input:p.stdout,crlfDelay:Infinity});let H=null;
  const split=l=>l.includes('"')?(l.match(/("([^"]|"")*"|[^,]*)(,|$)/g)||[]).map(x=>x.replace(/,$/,'').replace(/^"|"$/g,'').replace(/""/g,'"')):l.split(',');
  for await(const l of rl){if(!l)continue;const q=split(l);if(!H){H={};q.forEach((h,i)=>H[h.replace(/^\ufeff/,'').trim()]=i);continue}f(q,H)}
};
async function get(u,ms=60000){const r=await fetch(u,{signal:AbortSignal.timeout(ms),headers:{'User-Agent':'Mozilla/5.0 (compatible; mapa-transportu)'}});if(!r.ok)throw new Error(new URL(u).hostname+' odpowiedział '+r.status);return Buffer.from(await r.arrayBuffer())}
const sec=s=>{const q=s.split(':');return+q[0]*3600+ +q[1]*60+ +(q[2]||0)};
async function loadStatic([url,,local],now,onlyStops){
  const keep=process.env.KOPIE&&path.join(process.env.KOPIE,local+'.zip'),zip=keep&&fs.existsSync(keep)?keep:path.join(os.tmpdir(),'gtfs_'+local+'.zip');if(zip!==keep)fs.writeFileSync(zip,await get(url,180000));
  const S={stops:new Map(),trips:new Map(),days:{}};await lines(zip,'stops.txt',(q,H)=>S.stops.set(q[H.stop_id],[X(+q[H.stop_lon]),Y(+q[H.stop_lat])]));if(onlyStops)return S;
  const days=[-1,0,1].map(d=>iso(now+d*DAY)),act=days.map(()=>new Set()),W=['sunday','monday','tuesday','wednesday','thursday','friday','saturday'],R=new Map();
  await lines(zip,'calendar.txt',(q,H)=>days.forEach((d,i)=>{if(q[H.start_date]<=d&&d<=q[H.end_date]&&q[H[W[new Date(utc(d)).getUTCDay()]]]==='1')act[i].add(q[H.service_id])}));
  await lines(zip,'calendar_dates.txt',(q,H)=>{const i=days.indexOf(q[H.date]);if(i>=0)act[i][q[H.exception_type]==='1'?'add':'delete'](q[H.service_id])});
  await lines(zip,'routes.txt',(q,H)=>R.set(q[H.route_id],[local==='pksjaroslaw'?'':line(q[H.route_short_name]||(q[H.route_long_name]||'').slice(0,6)),q[H.route_type]==='0'||q[H.route_type]==='900'?'t':'b']));
  await lines(zip,'trips.txt',(q,H)=>{const s=q[H.service_id],on=days.filter((_,i)=>act[i].has(s)),r=R.get(q[H.route_id]);if(on.length&&r)S.trips.set(q[H.trip_id],{no:r[0],k:r[1],on,st:[]})});
  await lines(zip,'stop_times.txt',(q,H)=>{const t=S.trips.get(q[H.trip_id]);if(!t)return;const a=q[H.arrival_time]||q[H.departure_time],d=q[H.departure_time]||a;if(a)t.st.push([+q[H.stop_sequence],q[H.stop_id],sec(a),sec(d)])});
  for(const t of S.trips.values())t.st.sort((a,b)=>a[0]-b[0]);return S;
}
// ---- dane na żywo → [{id, d, x, st:[{seq, stop, a, b}]}], a i b = [opóźnienie w s lub null, godzina lub null]
function readRT(buf,pb){
  if(buf[0]===123){const J=JSON.parse(buf);const e=o=>o?[o.delay??null,o.time==null?null:+o.time]:null;return{t:+J.header.timestamp,l:J.entity.filter(e=>e.trip_update).map(({trip_update:u})=>({id:u.trip.trip_id,d:u.trip.start_date||null,x:u.trip.schedule_relationship==='CANCELED'||u.trip.schedule_relationship===3,st:(u.stop_time_update||[]).map(s=>({seq:s.stop_sequence??null,stop:s.stop_id??null,a:e(s.arrival),b:e(s.departure)}))}))}}
  const F=pb(buf),S=x=>x?x[0].toString():null,neg=v=>v>2**31&&v<2**33?v-2**32:v,e=a=>{if(!a)return null;const o=pb(a[0]);return[o[1]?neg(o[1][0]):null,o[2]?o[2][0]:null]};
  const l=[];for(const x of F[2]||[]){const E=pb(x);if(!E[3])continue;const U=pb(E[3][0]),T=U[1]?pb(U[1][0]):{};if(!T[1])continue;l.push({id:S(T[1]),d:S(T[3]),x:(T[4]||[0])[0]===3,st:(U[2]||[]).map(y=>{const q=pb(y);return{seq:q[1]?q[1][0]:null,stop:S(q[4]),a:e(q[2]),b:e(q[3])}})})}
  return{t:pb(F[1][0])[3]?.[0]||0,l};
}
class Miasto{
  constructor(root,key,od,pb){this.key=key;this.cf=MIASTA[key];this.od=od;this.pb=pb;this.runs=loadRuns(root,key,this.cf.tram);this.S=[];this.St=[];this.hit=new Map()}
  bit(d){return Math.round((utc(d)-this.od)/DAY)}
  put(D,d,k,m,ev){ // ev: miejsce w M → [przyjazd, odjazd] w sekundach
    const v=[],N=m.map.length;let last=0,cur=0;for(let p=0;p<N;p++){const q=m.map[p]<0?null:ev.get(m.map[p]);const g=(e,x)=>{cur=x;let y=Math.floor(Math.max(0,x)/60);if(y<2)y=0;if(y!==last){v.push(e,y);last=y}};if(q&&q[0]!=null&&p)g(2*p-1,q[0]);if(q&&q[1]!=null&&p<N-1)g(2*p,q[1])}
    ((D[k][d]=D[k][d]||{}))[`${m.r.i}|${m.r.s}|${m.r.c[N-1]}`]=v;return v.length>0;
  }
  async pobierz(now){
    const D={b:{},t:{}},n={naZywo:0,naMapie:0,opoznione:0,poza:0};let T=0;if(!this.t0||now-this.t0>6*36e5||iso(now)!==iso(this.t0)&&this.miss>.2){this.St=[];this.hit.clear();this.t0=now}
    for(const[i,s]of this.cf.src.entries()){
      if(!this.St[i])this.St[i]=await loadStatic(s,now,!!this.cf.gdansk);const G=this.St[i];
      if(this.cf.gdansk){T=await this.gdansk(G,D,n);continue}
      const rt=readRT(await get(s[1]),this.pb);if(rt.t<now/1e3-900)throw new Error(this.key+': dane na żywo sprzed '+Math.round((now/1e3-rt.t)/60)+' min');T=Math.max(T,rt.t);
      for(const u of rt.l){
        const t=G.trips.get(u.id);n.naZywo++;if(!t||t.st.length<2){n.poza++;continue}
        let d=u.d&&t.on.includes(u.d)?u.d:null;if(!d){const z=x=>{const b=midnight(x),n_=now/1e3;return Math.max(0,b+t.st[0][2]-n_,n_-b-t.st[t.st.length-1][3])};d=t.on.slice().sort((a,b)=>z(a)-z(b))[0];if(z(d)>7200){n.poza++;continue}}
        const hk=i+'|'+u.id+'|'+d;let m=this.hit.get(hk);if(m===undefined){const M=t.st.map(q=>[...(G.stops.get(q[1])||[1e6,1e6]),Math.floor(q[3]/60)]);M[M.length-1][2]=Math.floor(t.st[t.st.length-1][2]/60);m=match(this.runs[t.k],t.no,M,this.bit(d));if(!m&&t.k==='t')m=null;this.hit.set(hk,m)}
        if(!m){n.poza++;continue}const day=iso(this.od+m.day*DAY);
        if(u.x){(D[t.k][day]=D[t.k][day]||{})[`${m.r.i}|${m.r.s}|${m.r.c[m.r.c.length-1]}`]='x';n.naMapie++;continue}
        const ev=new Map(),b0=midnight(d);let from=0,bad=false,any=false;
        for(const s of u.st){
          let k=s.seq!=null?t.st.findIndex((q,j)=>q[0]===s.seq&&(!s.stop||q[1]===s.stop)):-1;if(k<0&&s.stop)k=t.st.findIndex((q,j)=>j>=from&&q[1]===s.stop);if(k<0&&s.stop==null&&s.seq!=null)k=t.st.findIndex(q=>q[0]===s.seq);if(k<0)continue;from=k;
          const val=(e,p)=>!e?null:e[0]!=null?e[0]:e[1]?e[1]-b0-p:null,a=val(s.a,t.st[k][2]),c=val(s.b,t.st[k][3]);if(a==null&&c==null)continue;if(Math.abs(a??c)>7200)bad=true;any=true;ev.set(k,[a??c,c??a]);
        }
        if(bad||!any){n.poza++;continue}
        // opóźnienie z miejsca, którego mapa nie ma (np. przystanek techniczny), przechodzi na następny znany przystanek
        const known=m.map.filter(k=>k>=0);for(const k of[...ev.keys()].sort((a,b)=>b-a))if(!known.includes(k)){const nx=known.find(x=>x>k);if(nx!=null&&!ev.has(nx))ev.set(nx,ev.get(k))}
        n.naMapie++;if(this.put(D,day,t.k,m,ev))n.opoznione++;
      }
    }
    this.miss=n.naZywo?n.poza/n.naZywo:0;return{plik:{v:1,t:new Date(T*1e3).toISOString(),n:[this.runs.nb||0,this.runs.nt||0],b:D.b,...(this.cf.tram?{r:D.t}:{})},n};
  }
  async gdansk(G,D,n){ // ZTM Gdańsk: tablice odjazdów wszystkich słupków zamiast GTFS-Realtime
    const J=JSON.parse(await get(this.cf.gdansk)),K=new Map();let T=0;
    for(const id in J){const q=G.stops.get(id);T=Math.max(T,Date.parse(J[id].lastUpdate)/1e3||0);if(q)for(const e of J[id].departures){if(e.status!=='REALTIME'||e.delayInSeconds==null)continue;const k=`${e.routeId}|${e.tripId}|${e.scheduledTripStartTime}|${e.vehicleService}`;let l=K.get(k);if(!l)K.set(k,l=[]);l.push([...q,Date.parse(e.theoreticalTime)/1e3,e.delayInSeconds,e.routeShortName,Date.parse(e.scheduledTripStartTime)/1e3])}}
    if(T<Date.now()/1e3-900)throw new Error('gdansk: stare dane');
    for(const l of K.values()){
      n.naZywo++;l.sort((a,b)=>a[2]-b[2]);const s0=l[0][5],d=iso((s0+off(s0))*1e3),b0=midnight(d),M=l.map(q=>[q[0],q[1],Math.floor((q[2]-b0)/60)]),no=line(l[0][4]);let hit=null,k=null;
      for(const x of['b','t']){const m=match(this.runs[x],no,M,this.bit(d),Math.floor((s0-b0)/60));if(m){hit=m;k=x;break}}
      if(!hit){n.poza++;continue}if(l.some(q=>Math.abs(q[3])>7200)){n.poza++;continue}
      n.naMapie++;if(this.put(D,iso(this.od+hit.day*DAY),k,hit,new Map(l.map((q,i)=>[i,[q[3],q[3]]]))))n.opoznione++;
    }
    return T;
  }
}
module.exports={MIASTA,Miasto};
if(require.main===module)(async()=>{ // próba: node miasta.js katalog-mapy klucz [klucz…]
  const{pb}=require('./pobierz.js'),root=process.argv[2],od=JSON.parse(/od["']?\s*:\s*("[0-9]+")/.exec(fs.readFileSync(path.join(root,'trains.js'),'utf8'))[1]);
  for(const k of process.argv.slice(3)){const t=Date.now();try{const m=new Miasto(root,k,utc(od),pb),q=await m.pobierz(Date.now());const s=JSON.stringify(q.plik);if(process.env.WYNIK)fs.writeFileSync(path.join(process.env.WYNIK,k+'.json'),s);console.log(k,q.plik.t,JSON.stringify(q.n),(s.length/1024).toFixed(0)+' kB',((Date.now()-t)/1e3).toFixed(1)+' s')}catch(e){console.log(k,'BŁĄD',e.message,e.cause?e.cause.message:'',process.env.SLAD?e.stack:'')}}
})();
