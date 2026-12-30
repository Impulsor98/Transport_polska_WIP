// Opóźnienia pociągów: pobiera dane na żywo, porównuje z rozkładem mapy (trains.js) i zapisuje mały plik dla przeglądarki.
// Źródło: PKP PLK, Otwarte Dane Kolejowe; opracowanie Mikołaj Kuranowski (mkuran.pl/gtfs), CC BY 4.0.
// Użycie: node pobierz.js trains.js wynik.json [plik-z-danymi.json]
const fs=require('fs');
const URL_='https://mkuran.pl/gtfs/polish_trains/updates.json';
const [,,trainsPath,outPath,localPath]=process.argv;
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
    if(v.length){out[best[0].key]=v;n.opoznione++}
  }
  return{plik:{v:1,t:new Date(live.timestamp).toISOString(),d},n};
}

async function pobierz(tag){
  const r=await fetch(URL_,{headers:tag?{'If-None-Match':tag}:{},signal:AbortSignal.timeout(60000)});if(r.status===304)return{tag};if(!r.ok)throw new Error('Serwer danych odpowiedział '+r.status);
  return{live:await r.json(),tag:r.headers.get('etag')};
}
function zapisz(live,src,outPath){
  if(!Array.isArray(live.trip_updates)||!live.timestamp)throw new Error('Nieznany format danych');
  const{plik,n}=convert(live,src);
  if(n.wszystkie>200&&n.dopasowane<n.wszystkie*.5)throw new Error('Za mało dopasowanych pociągów, rozkład mapy jest pewnie nieaktualny: '+JSON.stringify(n));
  fs.writeFileSync(outPath,JSON.stringify(plik));console.log('stan na',plik.t,JSON.stringify(n),fs.statSync(outPath).size,'B');return plik.t;
}
// Praca ciągła: MINUTY=170 CO=3 WYSLIJ="polecenie" – co kilka minut sprawdza źródło i wysyła plik, gdy są nowe dane.
// Błąd (np. plik ucięty w połowie) nie przerywa pracy: po 30 sekundach próbuje jeszcze raz.
async function ciagle(src,min){
  const co=(+process.env.CO||3)*6e4,end=Date.now()+min*6e4,cmd=process.env.WYSLIJ;let tag=null,was='',ok=0;
  for(;;){
    const t0=Date.now();let zle=0;
    try{const q=await pobierz(tag);if(q.live){const t=zapisz(q.live,src,outPath);if(t!==was){if(cmd)require('child_process').execSync(cmd,{stdio:'inherit',timeout:60000});was=t}}else console.log(new Date().toISOString(),'bez zmian');tag=q.tag;ok++}
    catch(e){tag=null;zle=1;console.log(new Date().toISOString(),'błąd:',e.message)}
    const wait=Math.max(1e3,t0+(zle?Math.min(co,3e4):co)-Date.now());if(Date.now()+wait>end)break;await new Promise(r=>setTimeout(r,wait));
  }
  if(!ok)throw new Error('Ani razu nie udało się pobrać danych');
}
async function main(){
  const src=fs.readFileSync(trainsPath,'utf8'),min=+process.env.MINUTY||0;if(min)return ciagle(src,min);
  zapisz(localPath?JSON.parse(fs.readFileSync(localPath,'utf8')):(await pobierz()).live,src,outPath);
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exit(1)});
module.exports={convert};
