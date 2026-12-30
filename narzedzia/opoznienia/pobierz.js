// Opóźnienia pociągów: pobiera dane na żywo, porównuje z rozkładem mapy (trains.js) i zapisuje mały plik dla przeglądarki.
// Źródło: PKP PLK, Otwarte Dane Kolejowe; opracowanie Mikołaj Kuranowski (mkuran.pl/gtfs), CC BY 4.0.
// Zapas, gdy powyższe źródło stoi: gtfs.kasznia.net (kasmar00/gtfs-polish-trains), CC BY 4.0.
// FlixBus: FlixMobility Tech GmbH, GTFS-Realtime, licencja ODbL (transport.data.gouv.fr). Kursy rozpoznaje tabela flixkursy.json (narzedzia/flix/kursy.py).
// Użycie: node pobierz.js trains.js wynik.json [plik-pociągów.json [plik-flixbusa.pb]]
const fs=require('fs');
const URL_='https://mkuran.pl/gtfs/polish_trains/updates.json';
const FLIX_='https://global.api.flixbus.com/gis/v1/gtfs-rt/flavour/generic/region/eu/agency/bus_train/trip-update';
const [,,trainsPath,outPath,localPath,localFlix]=process.argv;
const dayMs=864e5,isoDay=s=>s.replace(/-/g,'');
// godzina "2026-12-30T12:05:30+01:00" jako minuty od północy dnia kursu, według czasu lokalnego z zapisu
const localMin=(t,date)=>(Date.parse(t.slice(0,19)+'Z')-Date.parse(date+'T00:00:00Z'))/6e4;

// rozkład mapy: "przewoźnik|numer" -> kursy
function timetable(src){
  const J=new Function('self',src+';return self.RJ')({}),by=new Map(),od=Date.parse(`${J.od.slice(0,4)}-${J.od.slice(4,6)}-${J.od.slice(6)}T00:00:00Z`);
  for(const p of J.poc)p[7].forEach((tm,n)=>{
    const ev=[0];let t=0;for(let i=0;i<tm.length;i++)ev.push(t+=tm[i]); // odjazd, przyjazd, odjazd, ..., przyjazd
    const q=p[9][n];for(let i=0;i<q.length;i+=3){
      const ag=J.ag[p[0]][0],nm=J.naz[q[i+2]],run={key:`${ag}|${nm}|${q[i]}`,st:q[i],mask:q[i+1],ev};
      for(const no of nm.match(/\d{3,}/g)||[]){const k=ag+'|'+no;if(!by.has(k))by.set(k,[]);by.get(k).push(run)}
    }
  });
  return{by,dayNo:date=>(Date.parse(date+'T00:00:00Z')-od)/dayMs};
}

function convert(live,src){
  const T=timetable(src),now=localMin(live.timestamp,live.timestamp.slice(0,10)),d={},n={wszystkie:0,dopasowane:0,opoznione:0,odwolane:0,bezKursu:0,inneStacje:0};
  for(const u of live.trip_updates){
    const day=T.dayNo(u.start_date);if(!(day>=0&&day<31))continue;
    const L=u.stop_times||[],times=L.flatMap(s=>[s.arrival,s.departure]).filter(Boolean),ends=times.length?localMin(times[times.length-1],live.timestamp.slice(0,10)):null;
    if(!u.cancelled&&(ends==null||ends<now-30))continue; // pociąg już dojechał
    n.wszystkie++;
    const nos=u.numbers.flatMap(x=>x.match(/\d{3,}/g)||[]),runs=[...new Set(nos.flatMap(x=>T.by.get(u.agency_id+'|'+x)||[]))].filter(r=>r.mask>>>day&1);
    if(!runs.length){n.bezKursu++;continue}
    const out=d[isoDay(u.start_date)]||(d[isoDay(u.start_date)]={});
    if(u.cancelled){if(runs.length===1){out[runs[0].key]='x';n.odwolane++}continue}
    const fit=runs.filter(r=>r.ev.length===2*L.length-2);if(!fit.length){n.inneStacje++;continue}
    const t=[];L.forEach((s,i)=>{if(i)t.push(s.arrival||s.departure);if(i<L.length-1)t.push(s.departure||s.arrival)});
    const m=t.map(x=>x?localMin(x,u.start_date):null);for(let i=m.length-2;i>=0;i--)if(m[i]!=null&&m[i+1]!=null&&m[i]>m[i+1])m[i]=m[i+1]; // pociąg nie odjeżdża później, niż przyjeżdża dalej
    const late=r=>{let b=0;return m.map((x,i)=>x==null?b:b=Math.floor(x-r.st-r.ev[i]))},bad=l=>l.reduce((a,x)=>a+(x<-3?1000:Math.abs(x)),0);
    const best=fit.map(r=>[r,late(r)]).sort((a,b)=>bad(a[1])-bad(b[1]))[0],l=best[1];
    if(l.filter(x=>x<-10).length>l.length/4){n.inneStacje++;continue} // to nie ten sam kurs
    n.dopasowane++;const v=[];let last=0;l.forEach((x,i)=>{x=Math.max(0,x);if(x<2)x=0;if(x!==last){v.push(i,x);last=x}}); // tylko miejsca, w których opóźnienie się zmienia
    if(v.length)n.opoznione++;else if(u.pewne===0&&best[0].st<now-localMin(u.start_date+'T00:00:00',live.timestamp.slice(0,10))){n.niepewne=(n.niepewne||0)+1;continue} // powinien już jechać, a źródło nic nie potwierdza
    out[best[0].key]=v; // pusta lista = pociąg jedzie o czasie; brak wpisu = brak danych
  }
  return{plik:{v:1,t:new Date(live.timestamp).toISOString(),d},n};
}

// GTFS-Realtime (protobuf) bez bibliotek: numer pola -> lista wartości
function pb(b){
  const o={};let s=0,c;const vi=()=>{let v=0,k=1;do{if(s>=b.length)throw new Error('Ucięty plik FlixBusa');c=b[s++];v+=(c&127)*k;k*=128}while(c&128);return v>=2**63?v-2**64:v};
  while(s<b.length){const t=vi(),f=Math.floor(t/8),w=t&7;let v;if(w===0)v=vi();else if(w===2){const n=vi();if(s+n>b.length)throw new Error('Ucięty plik FlixBusa');v=b.subarray(s,s+=n)}else if(w===5)s+=4;else if(w===1)s+=8;else throw new Error('Nieznany format danych FlixBusa');(o[f]=o[f]||[]).push(v)}
  return o;
}
const maxInt=2**31;
// --- zapasowe źródło pociągów: GTFS-Realtime z pełnymi godzinami; numery pociągów są w trips.txt wielkiego archiwum, więc pobieramy z niego tylko ten plik
const ZAPAS='https://gtfs.kasznia.net/rt/polish-trains.pb',ZAPAS_ZIP='https://gtfs.kasznia.net/static/polish-trains.zip';
async function kawalek(zakres){const r=await fetch(ZAPAS_ZIP,{headers:{Range:'bytes='+zakres},signal:AbortSignal.timeout(60000)});if(r.status!==206)throw new Error('Zapasowe źródło nie podaje części pliku: '+r.status);return Buffer.from(await r.arrayBuffer())}
async function numery(){
  const b=await kawalek('-65536'),e=b.lastIndexOf(Buffer.from([80,75,5,6]));if(e<0)throw new Error('Nieznany format zapasowego archiwum');
  let p=e-b.readUInt32LE(e+12),at=null;if(p<0)throw new Error('Nieznany format zapasowego archiwum');
  while(b.readUInt32LE(p)===0x02014b50){const n=b.readUInt16LE(p+28),name=b.toString('utf8',p+46,p+46+n);if(name==='trips.txt')at=[b.readUInt32LE(p+42),b.readUInt32LE(p+20)];p+=46+n+b.readUInt16LE(p+30)+b.readUInt16LE(p+32)}
  if(!at)throw new Error('Brak trips.txt w zapasowym archiwum');
  const z=await kawalek(at[0]+'-'+(at[0]+at[1]+1023)),o=30+z.readUInt16LE(26)+z.readUInt16LE(28),L=require('zlib').inflateRawSync(z.subarray(o,o+at[1])).toString('utf8').split(/\r?\n/);
  const H=L[0].replace(/^\ufeff/,'').split(','),i=H.indexOf('trip_id'),j=H.indexOf('trip_short_name');if(i!==0||j<0)throw new Error('Nieznany format trips.txt');
  const m=new Map();for(const l of L.slice(1)){const q=(l.match(/("([^"]|"")*"|[^,]*)(,|$)/g)||[]).map(x=>x.replace(/,$/,'').replace(/^"|"$/g,''));if(q[i])m.set(q[i],q[j]||'')}return m;
}
const przes=new Map(),lokalnie=t=>{const h=Math.floor(t/3600);let o=przes.get(h);if(o==null)przes.set(h,o=+new Intl.DateTimeFormat('en',{timeZone:'Europe/Warsaw',timeZoneName:'longOffset'}).formatToParts(t*1e3).find(p=>p.type==='timeZoneName').value.slice(4,6));return new Date((t+o*3600)*1e3).toISOString().slice(0,19)+'+0'+o+':00'};
function zZapasu(buf,num){ // do postaci głównego źródła
  const F=pb(buf),ts=pb(F[1][0])[3][0],out=[];let bez=0;
  for(const e of F[2]||[]){
    const E=pb(e);if(!E[3])continue;const U=pb(E[3][0]),T=pb(U[1][0]),id=T[1][0].toString(),k=/^PLK_([A-Z]+)_/.exec(id);if(!k||!T[3])continue;const no=num.get(id);if(no==null){bez++;continue}
    const d=T[3][0].toString();let pewne=0;const st=(U[2]||[]).map(x=>{const q=pb(x),t=a=>{if(!a)return null;const o=pb(a[0]);if(!o[2])return null;if(!(o[3]||[0])[0]&&o[2][0]<=ts)pewne=1;return lokalnie(o[2][0])};return{arrival:t(q[2]),departure:t(q[3])}});
    out.push({agency_id:k[1],start_date:d.slice(0,4)+'-'+d.slice(4,6)+'-'+d.slice(6),numbers:[no],cancelled:(T[4]||[0])[0]===3,stop_times:st,pewne});
  }
  return{timestamp:lokalnie(ts),trip_updates:out,bez};
}
let NUM=null,NUMt=0;
async function pobierzZapas(){
  const r=await fetch(ZAPAS,{signal:AbortSignal.timeout(60000)});if(!r.ok)throw new Error('Zapasowe źródło odpowiedziało '+r.status);const b=Buffer.from(await r.arrayBuffer());
  if(!NUM||Date.now()-NUMt>6*36e5){NUM=await numery();NUMt=Date.now()}let l=zZapasu(b,NUM);
  if(l.bez>l.trip_updates.length*.05&&Date.now()-NUMt>6e5){NUM=await numery();NUMt=Date.now();l=zZapasu(b,NUM)}return l;
}
// opóźnienia FlixBusa: "linia|odjazd|czas jazdy" -> jak przy pociągach
function convertFlix(buf,table){
  const F=pb(buf),ts=pb(F[1][0])[3][0]*1e3,d={},n={wszystkie:(F[2]||[]).length,naMapie:0,opoznione:0,odwolane:0};if(!ts)throw new Error('Nieznany format danych FlixBusa');
  for(const e of F[2]||[]){
    const E=pb(e);if(!E[3])continue;const U=pb(E[3][0]),T=pb(U[1][0]),hit=T[1]&&table[T[1][0].toString()];if(!hit||!T[3])continue;
    const[key,shift,pos]=hit,[,st,dur]=key.split('|').map(Number),s=T[3][0].toString();let day=Date.UTC(+s.slice(0,4),s.slice(4,6)-1,+s.slice(6));
    if(day-ts>180*dayMs)day=Date.UTC(+s.slice(0,4)-1,s.slice(4,6)-1,+s.slice(6)); // FlixBus podaje w ostatnich dniach grudnia rok następny
    day+=shift*dayMs;const end=day-36e5+(st+dur)*6e4,D=isoDay(new Date(day).toISOString().slice(0,10)); // przybliżenie: czas zimowy
    if((T[4]||[0])[0]===3){n.naMapie++;n.odwolane++;(d[D]=d[D]||{})[key]='x';continue}
    const by=new Map((U[2]||[]).map(x=>{const q=pb(x),v=a=>{if(!a)return null;const o=pb(a[0])[1];return o?Math.floor((o[0]>maxInt?o[0]-2**32:o[0])/60):null};return[q[1]?q[1][0]:null,[v(q[2]),v(q[3])]]}));
    const l=[];let b=0;pos.forEach((p,i)=>{const[a,c]=by.get(p+1)||[null,null];if(i)l.push(b=a??c??b);if(i<pos.length-1)l.push(b=c??a??b)});
    if(end+Math.max(0,b)*6e4<ts-18e5)continue; // autobus już dojechał
    n.naMapie++;const v=[];let last=0;l.forEach((x,i)=>{x=Math.max(0,x);if(x<2)x=0;if(x!==last){v.push(i,x);last=x}});
    if(v.length){(d[D]=d[D]||{})[key]=v;n.opoznione++}
  }
  return{plik:{t:new Date(ts).toISOString(),d},n};
}

async function pobierz(tag){
  const r=await fetch(URL_,{headers:tag?{'If-None-Match':tag}:{},signal:AbortSignal.timeout(60000)});if(r.status===304)return{tag};if(!r.ok)throw new Error('Serwer danych odpowiedział '+r.status);
  return{live:await r.json(),tag:r.headers.get('etag')};
}
async function pobierzFlix(){const r=await fetch(FLIX_,{signal:AbortSignal.timeout(60000)});if(!r.ok)throw new Error('Serwer FlixBusa odpowiedział '+r.status);return Buffer.from(await r.arrayBuffer())}
function pociagi(live,src){
  if(!Array.isArray(live.trip_updates)||!live.timestamp)throw new Error('Nieznany format danych');
  const{plik,n}=convert(live,src);
  if(n.wszystkie>200&&n.dopasowane<n.wszystkie*.5)throw new Error('Za mało dopasowanych pociągów, rozkład mapy jest pewnie nieaktualny: '+JSON.stringify(n));
  console.log('pociągi, stan na',plik.t,JSON.stringify(n));return plik;
}
const flixbusy=(buf,table)=>{const{plik,n}=convertFlix(buf,table);console.log('FlixBus, stan na',plik.t,JSON.stringify(n));return plik};
const stan={p:null,f:null},miasta={},zapisz=()=>fs.writeFileSync(outPath,JSON.stringify({v:1,...stan.p,...(stan.f?{f:stan.f}:{}),m:Object.keys(miasta).filter(k=>Date.now()-miasta[k]<18e5)}));
// komunikacja miejska: każde miasto to osobny plik m/klucz.json; błąd jednego nie rusza reszty, a po błędzie czekamy 10 minut
const MI={},przerwa={};
async function komunikacja(root){
  const{MIASTA,Miasto}=require('./miasta.js'),path=require('path'),dir=path.join(path.dirname(outPath),'m'),od=/od["']?\s*:\s*"(\d{8})"/.exec(fs.readFileSync(trainsPath,'utf8'))[1],lista=Object.keys(MIASTA).filter(k=>!(przerwa[k]>Date.now())),log=[];fs.mkdirSync(dir,{recursive:true});
  await Promise.all(Array.from({length:5},async()=>{for(let k;k=lista.shift();)try{
    const m=MI[k]||(MI[k]=new Miasto(root,k,Date.UTC(+od.slice(0,4),od.slice(4,6)-1,+od.slice(6)),pb)),{plik,n}=await m.pobierz(Date.now());fs.writeFileSync(path.join(dir,k+'.json'),JSON.stringify(plik));miasta[k]=Date.parse(plik.t);log.push(`${k} ${n.naMapie}/${n.naZywo}, opóźnione ${n.opoznione}`)
  }catch(e){przerwa[k]=Date.now()+6e5;console.log(new Date().toISOString(),k,'błąd:',e.message,e.cause?e.cause.message:'')}}));
  console.log('miasta:',log.join('; '));
}

// Praca ciągła: MINUTY=170 CO=3 WYSLIJ="polecenie" – co kilka minut sprawdza źródła i wysyła plik, gdy są nowe dane.
// Błąd (np. plik ucięty w połowie) nie przerywa pracy: po 30 sekundach próbuje jeszcze raz. Źródła są od siebie niezależne.
const STARE=6*6e4; // po tylu minutach bez nowych danych sięgamy po zapas
async function ciagle(src,table,min){
  const co=(+process.env.CO||3)*6e4,end=Date.now()+min*6e4,cmd=process.env.WYSLIJ;let tag=null,ok=0,nowe=false;
  for(;;){
    const t0=Date.now();let zle=0;const blad=e=>{zle=1;console.log(new Date().toISOString(),'błąd:',e.message)};
    await Promise.all([
      (async()=>{
        const biore=p=>{if(!stan.p||p.t>stan.p.t){stan.p=p;nowe=true}};
        try{const q=await pobierz(tag);if(q.live)biore(pociagi(q.live,src));tag=q.tag;ok++}catch(e){tag=null;blad(e)}
        if(!stan.p||Date.now()-Date.parse(stan.p.t)>STARE)try{console.log('główne źródło stoi, biorę zapasowe');biore(pociagi(await pobierzZapas(),src));ok++}catch(e){blad(e)}
      })(),
      (async()=>{try{const f=flixbusy(await pobierzFlix(),table);if(!stan.f||f.t!==stan.f.t){stan.f=f;nowe=true}ok++}catch(e){blad(e)}})()]);
    const wyslij=()=>{if(nowe)try{zapisz();if(cmd)require('child_process').execSync(cmd,{stdio:'inherit',timeout:60000});nowe=false}catch(e){blad(e)}};if(!Object.keys(miasta).length)wyslij(); // pierwszy raz nie czekamy na miasta
    if(process.env.MAPA)try{await komunikacja(process.env.MAPA);nowe=true}catch(e){blad(e)}wyslij();
    const wait=Math.max(1e3,t0+(zle?Math.min(co,3e4):co)-Date.now());if(Date.now()+wait>end)break;await new Promise(r=>setTimeout(r,wait));
  }
  if(!ok)throw new Error('Ani razu nie udało się pobrać danych');
}
async function main(){
  const src=fs.readFileSync(trainsPath,'utf8'),table=JSON.parse(fs.readFileSync(require('path').join(__dirname,'flixkursy.json'),'utf8')),min=+process.env.MINUTY||0;if(min)return ciagle(src,table,min);
  stan.p=pociagi(localPath?JSON.parse(fs.readFileSync(localPath,'utf8')):(await pobierz()).live,src);stan.f=flixbusy(localFlix?fs.readFileSync(localFlix):await pobierzFlix(),table);zapisz();
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exit(1)});
module.exports={convert,convertFlix,zZapasu,numery,pb};
