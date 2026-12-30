P='/home/user/mapa-kolejowa/'
a=open('bak5/app.js').read()
def rep(o,n,cnt=1):
    global a
    assert a.count(o)==cnt,(a.count(o),o[:90]);a=a.replace(o,n)
def cut(x,y,n):
    global a
    assert a.count(x)==1,(a.count(x),x);i=a.index(x);j=a.index(y,i);a=a[:i]+n+a[j:]
# --- dane
rep("const r={g,S,arr,dep,first:!n,ex:express(p)};","const r={g,S,arr,dep,first:!n,ex:express(p),occ:!!p[8]&&!p[2]&&!!p[6]&&!express(p)&&S.km[S.km.length-1]>200};\n    const q=p[9][n];for(let i=0;i<q.length;i+=3){trip.run.push(r);trip.st.push(q[i]);trip.mask.push(q[i+1]);trip.nm.push(q[i+2]);(r.trips||(r.trips=[])).push(trip.run.length-1)}\n    ")
rep("  const at=ST.map(()=>[]),runs=[];","  const at=ST.map(()=>[]),runs=[],trip={run:[],st:[],mask:[],nm:[]};")
rep("T={ag:J.ag,poc:J.poc,seq,at,path,od:J.od,do:J.do,rels:new Map()};","T={ag:J.ag,poc:J.poc,naz:J.naz,seq,at,path,trip,days:new Map(),od:J.od,do:J.do,rels:new Map(),utc:utcDay(J.od),len:(utcDay(J.do)-utcDay(J.od))/864e5+1};")
rep("function useTimetable(){",r"""// --- czas. Minuty liczymy od północy pierwszego dnia rozkładu, zawsze według czasu polskiego.
const utcDay=s=>Date.UTC(+s.slice(0,4),+s.slice(4,6)-1,+s.slice(6)),plF=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Warsaw',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',hourCycle:'h23'});
const nowMin=()=>{const p={};for(const x of plF.formatToParts(new Date()))p[x.type]=+x.value;return(Date.UTC(p.year,p.month-1,p.day)-T.utc)/6e4+p.hour*60+p.minute};
// poza okresem rozkładu bierzemy ten sam dzień tygodnia z najbliższego tygodnia, który w nim jest
const realDay=d=>d<0?d+7*Math.ceil(-d/7):d>=T.len?d-7*Math.ceil((d-T.len+1)/7):d;
const dayOf=t=>Math.floor(t/1440),two=n=>String(n).padStart(2,'0'),hm=t=>{const m=((t%1440)+1440)%1440;return two(Math.floor(m/60))+':'+two(m%60)};
const dayName=t=>{const d=dayOf(t)-dayOf(nowMin());if(!d)return'';if(d===1)return'jutro';const x=new Date(T.utc+dayOf(t)*864e5);return x.getUTCDate()+'.'+two(x.getUTCMonth()+1)};
const hmDay=t=>{const n=dayName(t);return hm(t)+(n?` (${n})`:'')};
const isoOf=t=>new Date(T.utc+t*6e4).toISOString().slice(0,16);
function useTimetable(){""")
# --- wyszukiwarka
cut("// Dijkstra po stacjach:","const changesText=",r"""// Odcinki wszystkich pociągów danego dnia, ułożone według minuty odjazdu.
function dayConns(d){
  const key=realDay(d);if(T.days.has(key))return T.days.get(key);
  const Q=T.trip,tr=[],MAX=4320,at=new Int32Array(MAX+2);
  for(let i=0;i<Q.run.length;i++)if(Q.mask[i]>>>key&1){tr.push(i);const r=Q.run[i],s=Q.st[i];for(let h=0;h<r.S.hops.length;h++)at[Math.min(MAX,s+r.dep[h])+1]++}
  for(let m=0;m<=MAX;m++)at[m+1]+=at[m];
  const n=at[MAX+1],lt=new Int32Array(n),hp=new Int16Array(n),pos=at.slice();
  tr.forEach((i,l)=>{const r=Q.run[i],s=Q.st[i];for(let h=0;h<r.S.hops.length;h++){const p=pos[Math.min(MAX,s+r.dep[h])]++;lt[p]=l;hp[p]=h}});
  const o={tr,at,lt,hp,MAX};T.days.set(key,o);return o;
}
const CHANGE=5,WAIT=.15; // minut na przesiadkę; godzina późniejszego wyjazdu jest warta 9 minut późniejszego przyjazdu
// Przeglądamy odjazdy minuta po minucie. Każda stacja pamięta najtańszy sposób, w jaki można już na niej stać i wsiadać.
// Koszt = godzina przyjazdu + board za każde wejście do pociągu + dopłaty: perKm za kilometr, pen za kilometr pociągiem dalekobieżnym.
function scan(a,b,t0,{board=5,perKm=0,pen=0,regio=false,until=t0+4320,stay=null}={}){
  const n=ST.length,S=new Float64Array(n).fill(Infinity),lab=new Array(n),pend=new Array(n),slots=[],first=dayOf(t0)-1,hom=new Map();
  let best=null,bc=Infinity;
  const reach=(v,l)=>{
    if(v===b){if(l.t<=until&&l.t-t0+l.c<bc){bc=l.t-t0+l.c;best=l}return}
    if(l.home){hom.set(v,l);return}
    if(v===a||l.c>=S[v]-1e-9||ST[v][3]&32)return;
    const p=pend[v]||(pend[v]=[]);for(const q of p)if(q.on<=l.on&&q.c<=l.c+1e-9)return;p.push(l);
  };
  const walk=(v,l)=>{for(const[u,d]of near[v]){const m=walkMin(d);reach(u,{v:u,t:l.t+m,on:l.t+m+(l.home?1:2),c:l.c+.5+perKm*d,walk:d,prev:l,home:l.home})}};
  const home={v:a,t:t0,on:t0,c:0,home:true};reach(a,home);walk(a,home);
  for(let t=t0;t<=until&&t-t0-WAIT*(t-t0)<bc;t++){
    for(let s=0;first+s<=dayOf(t);s++){
      const X=slots[s]||(slots[s]=(d=>({D:dayConns(d),d,c:null}))(first+s));if(!X.c){const m=X.D.tr.length;X.c=new Float64Array(m).fill(Infinity);X.l=new Array(m);X.i=new Int16Array(m);
        if(stay&&stay.d===X.d){const q=X.D.tr.indexOf(stay.trip);if(q>=0){X.c[q]=0;X.l[q]={v:a,t:t0,on:t0,c:0,stay:true};X.i[q]=stay.i}}}
      const D=X.D,m=t-1440*X.d;if(m<0||m>D.MAX)continue;
      for(let x=D.at[m];x<D.at[m+1];x++){
        const q=D.lt[x],h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ))continue;
        if(X.l[q]&&X.l[q].stay&&h<X.i[q])continue;
        const v=r.S.st[h],p=pend[v];
        if(p){let k=0;for(const l of p)if(l.on<=t){if(l.c<S[v]){S[v]=l.c;lab[v]=l}}else p[k++]=l;p.length=k}
        let l=lab[v],c=S[v]+board;const f=hom.get(v);if(f&&t>=f.on){const e=f.c+board-WAIT*(t-t0);if(e<c){c=e;l=f}} // z domu można wyjść później, więc to liczymy osobno
        if(c<X.c[q]-1e-9){X.c[q]=c;X.l[q]=l;X.i[q]=h}
        if(X.c[q]===Infinity)continue;
        const km=r.S.km[h+1]-r.S.km[h];X.c[q]+=km*(perKm+(r.ex?pen:0));
        const u=r.S.st[h+1],ta=1440*X.d+T.trip.st[D.tr[q]]+r.arr[h+1],z=X.c[q];if(ta-t0+z>=bc||ta>until)continue;
        const y={v:u,t:ta,on:ta+CHANGE,c:z,prev:X.l[q],r,i:X.i[q],j:h+1,d:X.d,trip:D.tr[q]};
        reach(u,y);if(!(ST[u][3]&32))walk(u,y);
      }
    }
  }
  if(!best)return null;const out=[];for(let l=best;l.prev;l=l.prev)out.push(l);return out.reverse();
}
function rideParts(p){
  const o=p.map(q=>{
    if(q.walk)return{walk:true,km:q.walk,min:walkMin(q.walk),dep:q.prev.t,arr:q.t,ids:[q.prev.v,q.v],edges:[]};
    const S=q.r.S,g=T.poc[q.r.g],edges=[],ids=[S.st[q.i]],t=1440*q.d+T.trip.st[q.trip];for(let i=q.i;i<q.j;i++)T.path(S.hops[i]).forEach((v,n,l)=>{if(n){edges.push({key:edgeKey(l[n-1],v),u:l[n-1],v});ids.push(v)}});
    return{g,r:q.r,col:colAg(g),no:T.naz[T.trip.nm[q.trip]],stay:!!q.prev.stay,last:{d:q.d,trip:q.trip,i:q.j},stops:S.st.slice(q.i,q.j+1).map((v,n)=>[v,t+(n?q.r.arr[q.i+n]:q.r.dep[q.i])]),end:S.st[S.st.length-1],km:S.km[q.j]-S.km[q.i],dep:t+q.r.dep[q.i],arr:t+q.r.arr[q.j],min:q.r.arr[q.j]-q.r.dep[q.i],ids,edges};
  });
  if(o.length>1&&o[0].walk){o[0].arr=o[1].dep-1;o[0].dep=o[0].arr-o[0].min} // z domu wychodzimy tak, żeby zdążyć na pociąg
  return o;
}
function solve(){
  route.opts=null;if(route.rails){solveRails();return}
  const st=route.stops.filter(v=>v!=null);route.result=null;route.fail=null;if(!T||st.length<2||route.stops.includes(null))return;
  const from=route.from=route.at==null?nowMin():route.at;
  const make=(key,find)=>{
    const legs=[],set=new Set(st),ends=[...st];let ex=0,occ='',km=0,changes=-1,t=from,stay=null;
    for(let i=1;i<st.length;i++){
      if(st[i]===st[i-1])continue;const p=find(st[i-1],st[i],t,stay,i);if(!p){if(key==='fast')route.fail=[st[i-1],st[i]];return null}
      const parts=rideParts(p),d=parts.reduce((s,g)=>s+g.km,0),z=parts[parts.length-1];km+=d;
      for(const g of parts){if(g.r){if(!g.stay)changes++;if(g.r.ex)ex+=g.km;if(g.r.occ)occ=g.g[6]}ends.push(g.ids[0],g.ids[g.ids.length-1]);for(const s of g.stops||g.ids.map(v=>[v]))set.add(s[0])}
      legs.push({a:st[i-1],b:st[i],parts,km:d,dep:parts[0].dep,arr:z.arr});t=z.arr;stay=z.last||null;
    }
    if(!legs.length)return null;const dep=legs[0].dep,arr=legs[legs.length-1].arr;
    return{key,ex,occ,legs,set,ends:[...new Set(ends)],km,dep,arr,min:arr-dep,changes:Math.max(0,changes)};
  };
  const fast=make('fast',(a,b,t,stay)=>scan(a,b,t,{stay}));if(!fast)return;
  const l=[fast],lim=i=>{const f=fast.legs[i-1]||fast.legs[fast.legs.length-1];return f.arr},same=(x,y)=>x.dep===y.dep&&x.arr===y.arr&&x.ex===y.ex&&Math.abs(x.km-y.km)<.5;
  const short=make('short',(a,b,t,stay,i)=>scan(a,b,t,{stay,perKm:3,until:Math.max(t,lim(i))+480}));if(short&&fast.km-short.km>=1)l.push(short);
  if(fast.ex){
    // Budżetowa: jak najmniej kilometrów dalekobieżnymi, ale na miejscu najwyżej 40% czasu jazdy później (od 30 do 90 minut) niż najszybsza.
    const cap=fast.arr+Math.max(30,Math.min(90,fast.min*.4)),low=make('cheap',(a,b,t,stay,i)=>scan(a,b,t,{stay,pen:1,board:20,until:i===st.length-1?cap:lim(i)+(cap-fast.arr)*i/(st.length-1)}));
    const regio=make('regio',(a,b,t,stay)=>scan(a,b,t,{stay:stay&&!T.trip.run[stay.trip].ex?stay:null,regio:true,board:10}));
    const joined=low&&regio&&!low.ex&&!low.occ&&regio.arr<=low.arr;
    if(low&&!joined&&low.ex<fast.ex*.95)l.push(low);
    if(regio){l.push(regio);regio.cheap=!!joined}
    route.noRegio=!regio;
  }
  route.opts=l;route.result=l.find(o=>o.key===route.opt)||(route.opt==='cheap'&&l.find(o=>o.cheap))||fast;
}
const OPT={fast:'Najszybsza',short:'Najkrótsza',cheap:'Budżetowa',regio:'Tylko regio'};
function optText(R){
  const fast=route.opts[0],l=[],has=k=>route.opts.some(o=>o.key===k),late=R.arr>fast.arr?` Na miejscu ${minText(R.arr-fast.arr)} później niż najszybszą.`:'';
  if(R.key==='cheap')l.push((R.ex?`Pociągami dalekobieżnymi jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi.`:'Cała trasa bez pociągów dalekobieżnych.')+late);
  else if(R.key==='regio')l.push('Bez IC, TLK, EIC, EIP, EC, Leo Express i RegioJet.'+late);
  else if(R.key==='short')l.push(`O ${kmText(fast.km-R.km)} km krócej niż najszybsza.`+late);
  else if(!fast.ex)l.push('Ta trasa korzysta tylko z pociągów regionalnych.');
  else{
    if(route.noRegio)l.push('Samymi pociągami regionalnymi nie da się tu dojechać w ciągu trzech dni.');
    if(!has('cheap')&&!route.opts.some(o=>o.cheap))l.push('Nie znaleziono trasy budżetowej bez dużej straty czasu.');
  }
  l.push(`Na przesiadkę liczymy co najmniej ${CHANGE} minut.`);
  if(R.key==='cheap'||R.key==='regio')l.push('Mapa nie zna cen biletów: zakłada, że pociągi regionalne są tańsze.');
  return l.join(' ');
}
""")
rep("const validity=()=>{const n=new Date(),t=n.getFullYear()*1e4+(n.getMonth()+1)*100+n.getDate();return`<p>Rozkład na ${day(T.od)} – ${day(T.do)}${t>+T.do?'. Ten okres już minął, dane mogą być nieaktualne':''}.</p>`};",
"const validity=()=>`<p>Rozkład na ${day(T.od)} – ${day(T.do)}${dayOf(Math.max(nowMin(),route.at||0))>=T.len?'. Ten okres już minął: godziny pochodzą z ostatniego tygodnia rozkładu i mogą być nieaktualne':''}. Bez opóźnień i zmian z ostatniej chwili.</p>`;")
rep("Rozkład nie ma pociągów, którymi da się dojechać ze stacji ${esc(ST[route.fail[0]][0])} do stacji ${esc(ST[route.fail[1]][0])}.","W ciągu trzech dni od wybranej godziny nie da się dojechać pociągami ze stacji ${esc(ST[route.fail[0]][0])} do stacji ${esc(ST[route.fail[1]][0])}.")
cut("  let h='<div class=\"opts\">'+route.opts.map(","  h+=`<p>${optText(R)}</p>`;",r"""  let h='<div class="opts">'+route.opts.map(o=>`<button data-opt="${o.key}" aria-pressed="${o===R}"><b>${o.cheap?'Budżetowa, tylko regio':OPT[o.key]}</b><strong>${hm(o.dep)} – ${hm(o.arr)}</strong><span>${dayName(o.dep)?'odjazd '+dayName(o.dep)+', ':dayName(o.arr)?'przyjazd '+dayName(o.arr)+', ':''}${minText(o.min)}, ${changesText(o.changes)}, ${kmText(o.km)} km</span></button>`).join('')+'</div><div class="act"><button data-later="1">Późniejszy odjazd</button></div>';
""")
cut("  R.legs.forEach(l=>{\n    if(R.legs.length>1)h+=`<h3>${esc(ST[l.a][0])} – ${esc(ST[l.b][0])}, ${minText","  return h+validity();\n}\nconst stopRows",r"""  const w0=R.dep-route.from;if(w0>=90)h+=`<p class="warn">Najlepsze połączenie rusza dopiero o ${hmDay(R.dep)}, za ${minText(w0)}.</p>`;
  let prev=null;
  R.legs.forEach(l=>{
    if(R.legs.length>1)h+=`<h3>${esc(ST[l.a][0])} – ${esc(ST[l.b][0])}, ${hm(l.dep)} – ${hm(l.arr)}</h3>`;
    h+='<ol class="way">';
    l.parts.forEach((g,n)=>{
      const A=ST[g.ids[0]][0],B=ST[g.ids[g.ids.length-1]][0];
      if(prev!=null&&g.r&&!(n===1&&l===R.legs[0]&&l.parts[0].walk)){const w=g.dep-prev;h+=g.stay?'<li class="walk"><b>Zostajesz w tym samym pociągu</b></li>':w>=90?`<li class="walk"><b>Czekanie ${minText(w)}</b><p class="warn">${night(prev,g.dep)?'Pierwszy pociąg rano w tę stronę':'Następny pociąg w tę stronę'} o ${hmDay(g.dep)}, stacja ${esc(A)}.</p></li>`:`<li class="walk"><b>Przesiadka, ${minText(w)}</b><p>${esc(A)}</p></li>`}
      prev=g.arr;
      if(g.walk){h+=`<li class="walk"><b>${hm(g.dep)} pieszo ok. ${g.min} min</b><p>${esc(A)} – ${esc(B)}, ok. ${Math.round(g.km*100)*10} m</p></li>`;return}
      h+=`<li style="--c:${cssCol(g.col)}"><div class="leg">${pill(g.g[1]||T.ag[g.g[0]][0],g.col)}<b>${hm(g.dep)} ${esc(A)}<br>${hm(g.arr)} ${esc(B)}</b></div><p>${minText(g.min)}, ${kmText(g.km)} km. ${esc(trainName(g.g))}${g.no?' '+esc(g.no):''}, kierunek ${esc(ST[g.end][0])}</p>${g.r.occ?`<p>Pociąg okazjonalny, ${legDays(g.g,g.stops[0][0],g.stops[g.stops.length-1][0])}.</p>`:''}${g.stops.length>2?`<details><summary>${stopsText(g.stops.length)}</summary>${stopRows(g.stops)}</details>`:''}</li>`;
    });
    h+='</ol>';
  });
""")
rep("const stopRows=l=>l.map(([v,m])=>`<button data-st=\"${v}\" class=\"stop\"><span>${esc(ST[v][0])}</span><small>${m?minText(m):'start'}</small></button>`).join('');",
"""const stopRows=(l,rel)=>l.map(([v,m])=>`<button data-st="${v}" class="stop"><span>${esc(ST[v][0])}</span><small>${rel?m?minText(m):'start':hm(m)}</small></button>`).join('');
// czy między tymi chwilami mija noc (jest po drodze 3:00)
const night=(a,b)=>Math.floor((b-180)/1440)>Math.floor((a-180)/1440)||((a%1440)+1440)%1440<240;
const relKey=r=>{const p=T.poc[r.g],x=r.S.st[0],y=r.S.st[r.S.st.length-1];return[p[0],p[1],p[2],Math.min(x,y),Math.max(x,y)].join('|')};
// najbliższe odjazdy ze stacji: [godzina, przejazd, numer postoju, numer pociągu]
function departures(v,from,count,days,ok){
  const o=[];
  for(let d=dayOf(from)-1;d<=dayOf(from)+days;d++){
    const k=realDay(d);
    for(const[r,i]of T.at[v]){if(i===r.S.st.length-1||!r.trips||ok&&!ok(r))continue;for(const t of r.trips)if(T.trip.mask[t]>>>k&1){const m=1440*d+T.trip.st[t]+r.dep[i];if(m>=from)o.push([m,r,i,t])}}
    if(o.length>=count&&d>=dayOf(from)){o.sort((x,y)=>x[0]-y[0]);if(o[count-1][0]<1440*(d+1))break}
  }
  return o.sort((x,y)=>x[0]-y[0]).slice(0,count);
}
function depBox(q){
  const n=q.more?30:6,l=departures(q.id,nowMin(),n,3);q.next=l.length?l[0][0]:null;if(!l.length)return'';
  return`<h3>Najbliższe odjazdy</h3><ul class="deps">${l.map(([t,r])=>{const g=T.poc[r.g],y=r.S.st[r.S.st.length-1],dn=dayName(t);return`<li><button data-rel="${esc(relKey(r))}" data-of="${q.id}" data-t="${t}"><time>${hm(t)}${dn?`<small>${dn}</small>`:''}</time>${pill(g[1]||T.ag[g[0]][0],colAg(g))}<span>${esc(ST[y][0])}</span></button></li>`}).join('')}</ul>${q.more||l.length<n?'':'<div class="act"><button data-more="1">Więcej odjazdów</button></div>'}`;
}""")
rep("  return`<h3>Trasy (${l.length})</h3>","  return`<div id=\"deps\">${depBox(q)}</div><h3>Trasy (${l.length})</h3>")


rep("||((a%1440)+1440)%1440<240;","||((a%1440)+1440)%1440<240;".replace("||","||",1))
rep("const night=(a,b)=>Math.floor((b-180)/1440)>Math.floor((a-180)/1440)||((a%1440)+1440)%1440<240;","const night=(a,b)=>(b%1440+1440)%1440<660&&(Math.floor((b-180)/1440)>Math.floor((a-180)/1440)||(a%1440+1440)%1440<240);")
rep("(do 550 m)","(do 600 m)");rep("-ST[p][1]<.55;","-ST[p][1]<.6;");rep("if(d<.55&&","if(d<.6&&")
cut("function relCard(q){","\n}",r"""function relCard(q){
  const r=relations(q.id).find(r=>r.key===q.key);if(!r)return'';if(!q.hl)q.hl=highlight(q.id,r.runs,false);
  const l=departures(q.id,Math.min(nowMin(),q.t||1e9),12,8,x=>relKey(x)===q.key),pick=l.find(x=>x[0]===q.t)||l[0],a=pick?pick[1]:r.runs[0],S=a.S,x=S.st.length-1,by=new Map(),o=pick?pick[0]-a.dep[pick[2]]:0;q.next=l.length?l[0][0]:null;
  for(const d of l){const y=d[1].S.st[d[1].S.st.length-1];if(!by.has(y))by.set(y,[]);by.get(y).push(d)}
  let h=`<div class="top"><button class="back" data-home="${q.id}" aria-label="Wróć do stacji ${esc(ST[q.id][0])}">←</button><span>${esc(ST[q.id][0])}</span></div><button id="x" aria-label="Zamknij">×</button><div class="leg">${pill(r.g[1]||T.ag[r.g[0]][0],colAg(r.g))}<h2>${esc(ST[r.x][0])} – ${esc(ST[r.y][0])}</h2></div><p>${esc(trainName(r.g))}${r.g[6]?', '+esc(r.g[6]):''}, ${r.runs.every(q=>T.poc[q.g][8])?onlyDays({8:[...new Set(r.runs.flatMap(q=>T.poc[q.g][8]))]}):perDay(r.n)+' w obu kierunkach'}. ${kmText(S.km[x])} km, ${minText(a.arr[x])}.</p>`;
  if(!l.length)h+='<p>W najbliższych dniach nic na tej trasie stąd nie odjeżdża.</p>';
  for(const[y,ds]of by)h+=`<h3>Odjazdy, kierunek ${esc(ST[y][0])}</h3><div class="act times">${ds.map(d=>{const n=dayName(d[0]);return`<button data-pick="${d[0]}" aria-pressed="${d===pick}">${hm(d[0])}${n?` <small>${n}</small>`:''}</button>`}).join('')}</div>`;
  const no=pick?T.naz[T.trip.nm[pick[3]]]:'';
  return h+`<h3>Postoje${pick?`, odjazd ${hmDay(pick[0])}`:''}</h3>${no?`<p>${esc(trainName(r.g))} ${esc(no)}</p>`:''}<div class="way">${stopRows(S.st.map((v,i)=>[v,pick?o+(i<x?a.dep[i]:a.arr[i]):a.arr[i]]),!pick)}</div>`;""")
rep("else if(d.rel){open({type:'rel',id:+d.of,key:d.rel});","else if(d.rel){const back=sel.type==='station'?{all:sel.all,more:sel.more,scroll:$('card').scrollTop}:null;open({type:'rel',id:+d.of,key:d.rel,t:d.t?+d.t:null,back});")
rep("else if(d.home)open({type:'station',id:+d.home});","""else if(d.home){const f=sel.back||{};open({type:'station',id:+d.home,all:f.all,more:f.more});$('card').scrollTop=f.scroll||0;const b=stSegs[+d.home]&&ST[+d.home];if(b&&(X(b[1])<0||X(b[1])>W||Y(b[2])<0||Y(b[2])>H))fly(k,b[1],b[2])}
  else if(d.pick){sel.t=+d.pick;again()}
  else if(d.more){sel.more=true;again()}
  else if(d.later){route.at=route.result.dep+1;route.opt=route.result.key;showRoute(false)}""")
rep("else if(d.all){sel.all=true;open(sel)}","else if(d.all){sel.all=true;again()}")
rep("$('card').addEventListener('click',e=>{","const again=()=>{const s=$('card').scrollTop;open(sel);$('card').scrollTop=s}; // odśwież kartę bez przewijania\n$('card').addEventListener('click',e=>{")
rep("result:null,opt:'fast',rails:false};","result:null,opt:'fast',rails:false,at:null};")
rep("function closeRoute(){","function closeRoute(){route.at=null;")
rep("$('turn').onclick=","""// godzina odjazdu: domyślnie teraz i idzie z zegarem, dopóki nikt jej nie zmieni
const syncWhen=()=>{if(!T)return;const e=$('when');if(document.activeElement!==e||route.at==null)e.value=isoOf(route.at==null?nowMin():route.at);$('now').hidden=route.at==null;$('when-l').textContent=route.at==null?'Odjazd teraz':'Odjazd od'};
$('when').onchange=()=>{const v=$('when').value;route.at=v?Math.round((Date.parse(v+'Z')-T.utc)/6e4):null;showRoute(false)};
$('now').onclick=()=>{route.at=null;showRoute(false);$('when').focus()};
self.onMinute=()=>{
  if(!T)return;syncWhen();if(!sel)return;const n=nowMin();
  if(sel.type==='station'&&sel.next!=null&&sel.next<n&&$('deps'))$('deps').innerHTML=depBox(sel);
  else if(sel.type==='rel'&&sel.next!=null&&sel.next<n&&!sel.t)again();
  else if(sel.type==='route'&&route.at==null&&!route.rails&&(!route.opts||route.opts.some(o=>o.dep<n))){solve();again()}
};
$('turn').onclick=""")
rep("function showRoute(move){solve();","function showRoute(move){solve();syncWhen();")
rep("e.textContent=clockF.format(n);","e.textContent=clockF.format(n);if(self.onMinute)self.onMinute();")
rep("  // poza okresem","  // poza okresem",0)
h=open('bak5/index.html').read()
def r2(o,n):
    global h
    assert h.count(o)==1,(h.count(o),o);h=h.replace(o,n)
r2('<ol id="stops"></ol>','<ol id="stops"></ol><div class="row time"><label for="when" id="when-l">Odjazd teraz</label><input id="when" type="datetime-local"><button id="now" type="button" hidden>Teraz</button></div>')
r2(".way{list-style:none;",""".time{padding-left:14px}.time label{font-size:14px;white-space:nowrap}#when{flex:1;min-width:0;height:44px;border:0;background:none;padding:0 8px;font:inherit;font-size:14px;color:var(--ink);font-variant-numeric:tabular-nums}
.top{display:flex;align-items:center;gap:4px;margin:-6px 0 4px -10px;padding-right:36px;font-weight:600}.back{width:44px;height:44px;border:0;border-radius:22px;background:none;color:var(--blue);font-size:24px;line-height:1;cursor:pointer}.back:hover{background:var(--hover)}
#card .deps li button{gap:8px}.deps time{flex:none;width:46px;font-weight:600;font-variant-numeric:tabular-nums}.deps small,.times small{font-size:13px;font-weight:400;color:var(--soft)}.deps time small{display:block;line-height:1.1}
.times button{padding:4px 10px;font-variant-numeric:tabular-nums}.times button[aria-pressed=true]{border-color:var(--blue);box-shadow:inset 0 0 0 1px var(--blue)}
.way{list-style:none;""")
r2(".opts strong{font-size:20px;",".opts strong{font-size:18px;white-space:nowrap;font-variant-numeric:tabular-nums;")
r2("połączenie według rozkładu przez kilka stacji","połączenie według godzin odjazdu, z czasem na przesiadki i przejściami pieszo, przez kilka stacji, sprawdzić najbliższe odjazdy ze stacji")
open(P+'app.js','w').write(a);open(P+'index.html','w').write(h)
# --- płynność: cała sieć na własnej warstwie
a=open(P+'app.js').read();h=open(P+'index.html').read()
rep("function drawGlow(net){\n  const nk=net?[gray,...Object.values(show)].join():'';","function drawGlow(){")
rep("same=gl&&gl.nk===nk&&gl.th===theme&&","same=gl&&gl.th===theme&&")
rep("||f>(net?2:3)||f<.45||","||f>3||f<.45||")
rep("const s=moving?Math.min(dpr,net?1:.75):Math.min(dpr,net?2:1.5),","const s=moving?Math.min(dpr,.75):Math.min(dpr,1.5),")
cut("    if(net){const main=c,","    // cała Polska mieści się w obrazku:","")
rep("gl={k,tx,ty,W,H,nk,th:theme,","gl={k,tx,ty,W,H,th:theme,")
rep("// Przy wybranej trasie na tej samej warstwie leży też wyblakła sieć linii.\n","")
rep("const glow=$('glow'),gc=","""// Sieć linii leży na własnej warstwie, większej od ekranu. W ruchu przeglądarka tylko ją przesuwa i skaluje, a rysujemy ją na nowo,
// gdy zabraknie zapasu z boku, zmieni się wyraźnie skala albo mapa stanie.
const rails=$('rails'),rc=rails.getContext('2d'),NM=.2;let nl=null;
function drawNet(faded,focus){
  const mx=Math.round(W*NM),my=Math.round(H*NM),nk=[faded,focus,gray,dpr,W,H,...Object.values(show)].join(),moving=busy();
  let f=nl?k/nl.k:0,ox=nl?tx-nl.tx*f:0,oy=nl?ty-nl.ty*f:0;
  const same=nl&&nl.nk===nk&&nl.th===theme,exact=same&&f===1&&!ox&&!oy&&!nl.rough;
  const covers=ox-mx*f<=0&&oy-my*f<=0&&ox+(W+mx)*f>=W&&oy+(H+my)*f>=H;
  if(!exact&&(!same||!moving||f>1.7||f<.6||!covers&&!nl.whole)){
    const s=moving?Math.min(dpr,1.25):dpr,gw=Math.ceil((W+2*mx)*s),gh=Math.ceil((H+2*my)*s);
    if(rails.width!==gw||rails.height!==gh){rails.width=gw;rails.height=gh}
    rails.style.cssText=`left:${-mx}px;top:${-my}px;width:${W+2*mx}px;height:${H+2*my}px;transform-origin:${mx}px ${my}px`;
    rc.setTransform(s,0,0,s,mx*s,my*s);rc.clearRect(-mx,-my,W+2*mx,H+2*my);
    const main=c,w=lineW(),l=netSegs(mx,my,w),al=q=>faded?.22:focus>=0&&q.line!==focus?.16:1;c=rc;
    if(focus>=0){for(const[q,p]of l){c.globalAlpha=al(q);drawSeg(q,w,p)}c.globalAlpha=1;for(const[q,p]of l)if(q.line===focus)drawSeg(q,w*1.35,p)}
    else drawLines(l,w,faded?.22:0);
    for(const[q,p]of l)if(q.st==='r'){c.globalAlpha=al(q);drawStars(q,w,p)}
    c.globalAlpha=1;c=main;
    nl={k,tx,ty,nk,th:theme,rough:s<dpr,whole:X(EXT[0])>-mx&&X(EXT[2])<W+mx&&Y(EXT[1])>-my&&Y(EXT[3])<H+my};f=1;ox=oy=0;
  }
  rails.style.transform=`translate(${ox}px,${oy}px) scale(${f})`;
}
const glow=$('glow'),gc=""")
cut("  drawGlow(!!R);","  // stacje i podpisy:","  drawGlow();drawNet(!!R,focus);c.globalAlpha=1;\n")
rep("drawnSegs=R?null:seen;","drawnSegs=null;")
r2('<canvas id="glow" aria-hidden="true"></canvas>','<canvas id="glow" aria-hidden="true"></canvas>\n<canvas id="rails" aria-hidden="true"></canvas>')
r2('#glow{pointer-events:none;','#glow,#rails{pointer-events:none;')
open(P+'app.js','w').write(a);open(P+'index.html','w').write(h)
# --- filtry na karcie stacji
a=open(P+'app.js').read();h=open(P+'index.html').read()
rep("function depBox(q){\n  const n=q.more?30:6,l=departures(q.id,nowMin(),n,3);","""// filtr stacji: q.kind = 'ex' dalekobieżne albo 'reg' regionalne, q.ag = numer przewoźnika
const passes=(q,r)=>(!q.kind||q.kind==='ex'===r.ex)&&(q.ag==null||T.poc[r.g][0]===q.ag);
function filters(q,all){
  const kinds=new Set(all.map(x=>x.runs[0].ex)),of=all.filter(x=>!q.kind||q.kind==='ex'===x.runs[0].ex),ags=[...new Set(of.map(x=>x.g[0]))].sort((x,y)=>T.ag[x][1].localeCompare(T.ag[y][1],'pl'));
  let h='';if(kinds.size>1)h+=`<div class="seg" role="group" aria-label="Rodzaj pociągów">${[['','Wszystkie'],['ex','Dalekobieżne'],['reg','Regionalne']].map(([v,t])=>`<button data-kind="${v}" aria-pressed="${(q.kind||'')===v}">${t}</button>`).join('')}</div>`;
  if(ags.length>1||q.ag!=null)h+=`<select id="ag" aria-label="Przewoźnik"><option value="">Wszyscy przewoźnicy</option>${ags.map(x=>`<option value="${x}"${x===q.ag?' selected':''}>${esc(T.ag[x][1])}</option>`).join('')}</select>`;
  return h&&`<div class="flt">${h}</div>`;
}
function depBox(q){
  const n=q.more?30:6,l=departures(q.id,nowMin(),n,3,r=>passes(q,r));""")
rep("if(!l.length)return'';\n  return`<h3>Najbliższe odjazdy</h3>","if(!l.length)return'<h3>Najbliższe odjazdy</h3><p>W najbliższych trzech dniach nic stąd nie odjeżdża.</p>';\n  return`<h3>Najbliższe odjazdy</h3>")
rep("  const l=relations(q.id);if(!l.length)return`<p>W rozkładzie","  const all=relations(q.id),l=all.filter(x=>passes(q,x.runs[0]));if(!all.length)return`<p>W rozkładzie")
rep("  return`<div id=\"deps\">","  return`${filters(q,all)}<div id=\"deps\">")
rep("?{all:sel.all,more:sel.more,scroll:","?{all:sel.all,more:sel.more,kind:sel.kind,ag:sel.ag,scroll:")
rep("all:f.all,more:f.more});","all:f.all,more:f.more,kind:f.kind,ag:f.ag});")
rep("  else if(d.pick){","  else if(d.kind!=null){sel.kind=d.kind;if(sel.ag!=null&&!relations(sel.id).some(x=>passes(sel,x.runs[0])))sel.ag=null;again();const f=document.querySelector(`[data-kind=\"${d.kind}\"]`);if(f)f.focus()}\n  else if(d.pick){")
rep("// --- trasa po torach\n","$('card').addEventListener('change',e=>{if(e.target.id==='ag'){sel.ag=e.target.value===''?null:+e.target.value;again();$('ag').focus()}});\n\n// --- trasa po torach\n")
r2(".times button{",""".flt{display:grid;gap:8px;margin-top:14px}.seg{display:flex;border:1px solid var(--rule);border-radius:6px;overflow:hidden}.seg button{flex:1 1 auto;min-height:44px;padding:0 6px;border:0;background:none;font-size:14px;font-weight:600;color:var(--blue);cursor:pointer}.seg button+button{border-left:1px solid var(--rule)}.seg button:hover{background:var(--hover)}.seg button[aria-pressed=true]{background:var(--blue);color:var(--card)}
#ag{width:100%;height:44px;padding:0 10px;border:1px solid var(--rule);border-radius:6px;background:var(--card);color:var(--ink);font:inherit;font-size:14px}
.times button{""")
r2("sprawdzić najbliższe odjazdy ze stacji","sprawdzić najbliższe odjazdy ze stacji z filtrem przewoźnika i rodzaju pociągu")
open(P+'app.js','w').write(a);open(P+'index.html','w').write(h)
# --- napisy przygotowane z wyprzedzeniem
a=open(P+'app.js').read()
rep("if(!pages.length||ay+h>PH){const q=","if(!pages.length||ay+h>PH){if(pages.length)freeze(pages[pages.length-1]);const q=")
rep("function sprite(i){","""// Zapełniona strona już się nie zmieni, więc zamieniamy ją w gotowy obraz: rysuje się szybciej niż z płótna.
function freeze(q){if(!self.createImageBitmap)return;createImageBitmap(q).then(b=>{for(const s of spr.values())if(s[4]===q)s[4]=b}).catch(()=>{})}
// Napisy najbliższych poziomów przybliżenia robimy po kilka, gdy mapa stoi.
let ahead=0;const idle=self.requestIdleCallback?f=>requestIdleCallback(f,{timeout:1500}):f=>setTimeout(f,60);
function prepare(){
  if(ahead||!plan)return;const top=k*6,list=[];for(let i=0;i<ST.length;i++)if(ST[i][0]&&plan.at[i]<=top&&!spr.has(i))list.push(i);
  if(!list.length||spr.size>1500)return;const cx=W/2,cy=H/2,far=i=>Math.hypot(X(ST[i][1])-cx,Y(ST[i][2])-cy);list.sort((x,y)=>(plan.at[x]-plan.at[y])||far(x)-far(y));
  const step=()=>{ahead=0;if(busy()){return}const t=performance.now();while(list.length&&performance.now()-t<5&&spr.size<=1500)sprite(list.shift());if(list.length&&spr.size<=1500)ahead=idle(step)||1};
  ahead=idle(step)||1;
}
function sprite(i){""")
rep("drawnSegs=null;if(moving)ask();","drawnSegs=null;if(moving)ask();else if(!busy())prepare();")
open(P+'app.js','w').write(a)
# --- metro
a=open(P+'app.js').read();h=open(P+'index.html').read()
rep("WKD:'#F386A1',RJ:'#B26300'}","WKD:'#F386A1',RJ:'#B26300'},METRO={M1:'#1F4FD8',M2:'#D0202E'}")
rep("colAg=g=>T.ag[g[0]][0]==='IC'&&IC[g[1]]||","colAg=g=>T.ag[g[0]][0]==='METRO'?METRO[g[1]]:T.ag[g[0]][0]==='IC'&&IC[g[1]]||")
rep("for(const s of segs)if(LN[s.line][4]!=='z')s.path","for(const s of segs)if(LN[s.line][4]!=='z'&&LN[s.line][4]!=='m')s.path")
rep("const kind=f&32?","const kind=f&64?'Stacja metra':f&32?")
rep("${L[0]?(isNaN(L[0])?esc(L[0]):","${L[4]==='m'?'Metro '+esc(L[0]):L[0]?(isNaN(L[0])?esc(L[0]):")
rep("<summary>Linie kolejowe (${by.size})</summary>","<summary>${f&64?'Linie metra':'Linie kolejowe'} (${by.size})</summary>")
rep("${g.r.occ?`<p>Pociąg okazjonalny","${T.ag[g.g[0]][0]==='METRO'?'<p>Metro kursuje co kilka minut, godziny są orientacyjne.</p>':''}${g.r.occ?`<p>Pociąg okazjonalny")
r2("Rozkład: PKP PLK, Koleje Mazowieckie i WKD, opracowanie","Rozkład: PKP PLK, Koleje Mazowieckie, WKD i ZTM Warszawa (metro), opracowanie")
open(P+'app.js','w').write(a);open(P+'index.html','w').write(h)
# --- wcześniejszy odjazd
a=open(P+'app.js').read()
rep("""route.stops.includes(null))return;
  const from=route.from=route.at==null?nowMin():route.at;
""","""route.stops.includes(null))return;
  route.from=route.at==null?nowMin():route.at;const l=options(st,route.from);if(!l)return;
  route.opts=l;route.result=choose(l,route.opt)||l[0];
}
const choose=(l,key)=>l.find(o=>o.key===key)||(key==='cheap'&&l.find(o=>o.cheap));
// Wszystkie propozycje od podanej chwili; only = policz tylko tyle, ile trzeba do tej jednej.
function options(st,from,only){
""")
rep("make('fast',(a,b,t,stay)=>scan(a,b,t,{stay}));if(!fast)return;","make('fast',(a,b,t,stay)=>scan(a,b,t,{stay}));if(!fast)return null;if(only==='fast')return[fast];")
rep("  const short=make('short'","  const short=only&&only!=='short'?null:make('short'")
rep("if(short&&fast.km-short.km>=1)l.push(short);\n  if(fast.ex){","if(short&&fast.km-short.km>=1)l.push(short);\n  if(fast.ex&&only!=='short'){")
rep("  route.opts=l;route.result=l.find(o=>o.key===route.opt)||(route.opt==='cheap'&&l.find(o=>o.cheap))||fast;\n}","""  return l;
}
// Ostatnie połączenie tego samego rodzaju, które rusza przed obecnym: cofamy się coraz dalej, a potem idziemy do przodu.
function earlier(){
  const R=route.result,st=route.stops,key=R.key,no=route.noRegio;let hit=null;
  for(const back of[45,120,300,720,1440]){
    let t=R.dep-back;for(let n=0;n<40;n++){const l=options(st,t,key),o=l&&(choose(l,key)||l[0]);if(!o||o.dep>=R.dep)break;hit=o;t=o.dep+1}
    if(hit)break;
  }
  route.noRegio=no;return hit;
}""")
rep('<button data-later="1">Późniejszy odjazd</button></div>\';','<button data-early="1">Wcześniejszy odjazd</button><button data-later="1">Późniejszy odjazd</button></div>\';\n  if(route.late)h+=\'<p class="warn">W ciągu poprzedniej doby nie ma wcześniejszego połączenia.</p>\';else if(R.dep<nowMin())h+=\'<p class="warn">Ten odjazd już był.</p>\';route.late=false;')
rep("  else if(d.later){","  else if(d.early||d.later){const f=$('card').querySelector(d.early?'[data-early]':'[data-later]');if(d.early){const o=earlier();route.opt=route.result.key;if(o)route.at=o.dep;else route.late=true}else{")
rep("route.at=route.result.dep+1;route.opt=route.result.key;showRoute(false)}","route.at=route.result.dep+1;route.opt=route.result.key}showRoute(false);const g=$('card').querySelector(d.early?'[data-early]':'[data-later]');if(g)g.focus()}")
rep("const f=$('card').querySelector(d.early?'[data-early]':'[data-later]');if(d.early){","if(d.early){")
open(P+'app.js','w').write(a);h=open(P+'index.html').read()
r2(".times button{padding",".act button[data-early],.act button[data-later]{flex:1;padding:4px 8px;font-size:14px;white-space:nowrap}\n.times button{padding")
open(P+'index.html','w').write(h)
# --- ceny
a=open(P+'app.js').read();h=open(P+'index.html').read()
CENKOD=r"""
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
  const c=T.ag[g.g[0]][0],n=g.g[1];
  if(c==='IC')return n==='EIP'||n==='EIC'?n:n==='EC'?'EC':'IC';
  if(c==='PR'&&/^IR/.test(n))return'IR';if(c==='LKA'&&n==='ŁS')return'LS';if(c==='SKM'||c==='METRO')return'ZTM';return c;
}
const flat=t=>t==null?null:[t,t];
function fare(kind,l){
  const km=l.reduce((s,g)=>s+g.km,0),st=[...new Set(l.flatMap(g=>g.stops.map(s=>s[0])))],min=l[l.length-1].arr-l[0].dep;
  const ic=()=>{const p=band('ICp',km),b=band('IC',km);return b==null?null:[p,b]};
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
    case'ZTM':{const one=st.every(v=>/^(Warszawa|Metro) /.test(ST[v][0]));return flat(one?min<=20?3.4:min<=75?4.4:8.8:min<=20?3.4:min<=90?7:14)}
  }
  return null;
}
const SHARED=new Set(['IC','EC','EIC','EIP','PR','IR','SKMT','LKA','LS','KM','KD','KS','KW','KML','AR']),EXTRA=new Set(['IC','EC','EIC','EIP','IR','LS']);
const company=k=>({EC:'IC',EIC:'IC',EIP:'IC',IR:'PR',LS:'LKA'})[k]||k;
function priceOf(o){
  if(typeof CENY==='undefined'||!T)return null;
  const all=o.legs.flatMap(l=>l.parts),run=all.filter(g=>g.r),tk=[];if(!run.length)return null;
  for(const g of run){const k=fareKind(g),z=tk[tk.length-1];if(z&&z.k===k&&(!['EIC','EIP','EC'].includes(k)||g.stay)&&(k!=='ZTM'||g.arr-z.l[0].dep<=75))z.l.push(g);else tk.push({k,l:[g]})}
  for(const t of tk){
    const x=t.l[0],y=t.l[t.l.length-1];t.a=x.ids[0];t.b=y.ids[y.ids.length-1];t.km=t.l.reduce((s,g)=>s+g.km,0);
    if(t.l.some(abroad))t.why='trasa zagraniczna';else{t.p=['EIC','EIP','EC'].includes(t.k)&&t.l.length>1?fare(t.k,[{...x,ids:t.l.flatMap(g=>g.ids),stops:t.l.flatMap(g=>g.stops),km:t.km,arr:y.arr}]):fare(t.k,t.l);if(!t.p||t.p.some(v=>v==null)){t.p=null;t.why='brak cennika'}}
  }
  const sum=tk.every(t=>t.p)?[0,1].map(i=>tk.reduce((s,t)=>s+t.p[i],0)):null;
  // Wspólny Bilet: jedna opłata za całą drogę plus różnice za pociągi droższe od regionalnych
  let wb=null;const km=tk.reduce((s,t)=>s+t.km,0);
  if(o.legs.length===1&&new Set(tk.map(t=>company(t.k))).size>1&&km<=1400&&tk.every(t=>SHARED.has(t.k)&&t.why!=='trasa zagraniczna'&&(t.p||!EXTRA.has(t.k)))
    &&run.every((g,i)=>!i||g.stay||g.dep-run[i-1].arr>=10)&&all.every(g=>g.r||/^(Warszawa|Częstochowa)/.test(ST[g.ids[0]][0])&&/^(Warszawa|Częstochowa)/.test(ST[g.ids[1]][0]))
    &&!tk.some(t=>[t.a,t.b].some(v=>ST[v][0]==='Kraków Lotnisko')))
    wb=[0,1].map(i=>band('WB',km)+tk.reduce((s,t)=>s+(EXTRA.has(t.k)?Math.max(0,t.p[i]-band('WB',t.km)):0),0));
  const best=wb&&(!sum||wb[1]<sum[1]-.01)?wb:sum;
  return{tk,sum,wb,p:best,joint:best!=null&&best===wb};
}
const zl=v=>v.toFixed(2).replace('.',',').replace(',00','');
const zlRange=p=>p[1]-p[0]<.01?zl(p[1])+' zł':zl(Math.floor(p[0]))+'–'+zl(p[1])+' zł';
const KIND={ZTM:'ZTM Warszawa',IR:'PolRegio interREGIO',LS:'ŁKA Sprinter',IC:'PKP Intercity IC/TLK',EC:'PKP Intercity EC',EIC:'PKP Intercity EIC',EIP:'PKP Intercity EIP'};
const priceLine=o=>o.price&&o.price.p?(o.price.p[1]-o.price.p[0]<.01?'ok. ':'')+zlRange(o.price.p):'cena nieznana';
function priceBox(o){
  const q=o.price;if(!q)return'';
  const name=t=>KIND[t.k]||T.ag[t.l[0].g[0]][1],has=k=>q.tk.some(t=>k.includes(t.k));
  let h=`<details class="fare"><summary>Bilety: ${esc(priceLine(o))}</summary><ul>`+q.tk.map(t=>`<li><span>${esc(ST[t.a][0])} – ${esc(ST[t.b][0])}<small>${esc(name(t))}</small></span><b>${t.p?zlRange(t.p):t.why}</b></li>`).join('')+'</ul>';
  if(q.joint)h+=`<p>Osobne bilety${q.sum?' kosztowałyby '+zlRange(q.sum):' trudno wycenić'}. Suma u góry to Wspólny Bilet: jeden bilet na pociągi różnych przewoźników, z przesiadkami co najmniej 10 minut.</p>`;
  h+='<p>Bilet normalny, klasa 2, według cenników. Bez ulg i ofert specjalnych; liczba kilometrów jest przybliżona, więc cena może się trochę różnić.</p>';
  if(has(['IC','EC','EIC','EIP']))h+='<p>PKP Intercity: wyższa kwota to cena bazowa, czyli najwyższa. Niższa to najtańsze Promo, dopóki są takie bilety.</p>';
  if(has(['EC']))h+='<p>EC: widełki obejmują cennik IC i EIC, bo cena zależy od pociągu.</p>';
  if(has(['LKA','LS','KW']))h+='<p>Ten przewoźnik ma dwie taryfy, stąd widełki.</p>';
  return h+'</details>';
}
"""
rep("const changesText=n=>",CENKOD.lstrip()+"const changesText=n=>")
rep("  return l;\n}\n// Ostatnie połączenie","""  for(const o of l)o.price=priceOf(o);
  // Budżetowa to najtańsza według cen bazowych, które zawsze są dostępne. Bez kompletu cen zostaje ta z najmniejszą liczbą kilometrów dalekobieżnymi.
  const cap2=fast.arr+Math.max(30,Math.min(90,fast.min*.4)),in2=l.filter(o=>o===fast||o.arr<=cap2),hi=o=>o.price.p[1];
  if(!only&&in2.length>1&&in2.every(o=>o.price&&o.price.p)){
    const best=in2.reduce((x,y)=>hi(y)<hi(x)-.5?y:x);for(const o of l)o.cheap=false;
    if(best!==fast&&best.key!=='cheap')best.cheap=true;
    if(best.key!=='cheap'){const i=l.findIndex(o=>o.key==='cheap');if(i>=0)l.splice(i,1)}
  }
  return l;
}
// Ostatnie połączenie""")
rep("${o.cheap?'Budżetowa, tylko regio':OPT[o.key]}</b>","${o.cheap?o.key==='regio'?'Budżetowa, tylko regio':'Budżetowa i najkrótsza':OPT[o.key]}</b>")
rep("${kmText(o.km)} km</span></button>`).join('')+'</div>","${kmText(o.km)} km</span>${o.price?`<em>${priceLine(o)}</em>`:''}</button>`).join('')+'</div>")
rep("  h+=`<p>${optText(R)}</p>`;","  h+=priceBox(R)+`<p>${optText(R)}</p>`;")
rep("  if(R.key==='cheap'||R.key==='regio')l.push('Mapa nie zna cen biletów: zakłada, że pociągi regionalne są tańsze.');\n","  if((R.key==='cheap'||R.cheap)&&!(R.price&&R.price.p))l.push('Nie znamy wszystkich cen na tej trasie, więc budżetowa to ta, w której najmniej jedziesz pociągami dalekobieżnymi.');\n")
open(P+'app.js','w').write(a)
r2('<script src="app.js"></script>','<script src="prices.js"></script>\n<script src="app.js"></script>')
r2(".opts b{font-size:14px",".opts em{font-style:normal;font-weight:600;font-size:14px;margin-top:2px}.fare ul{list-style:none;margin:0 0 8px;padding:0}.fare li{display:flex;gap:12px;justify-content:space-between;padding:8px 0;border-top:1px solid var(--rule)}.fare li span{flex:1;min-width:0;white-space:normal;overflow-wrap:anywhere}.fare li b{flex:none;white-space:nowrap;font-variant-numeric:tabular-nums}.fare small{display:block;font-size:13px;color:var(--soft)}\n.opts b{font-size:14px")
r2("z czasem na przesiadki i przejściami pieszo,","z orientacyjną ceną biletów z cenników, czasem na przesiadki i przejściami pieszo,")
r2("<br>Stan: grudzień 2026.","<br>Ceny: cenniki PKP Intercity, PolRegio, KM, KD, KW, KMŁ, ŁKA (2025), Arriva i Wspólnego Biletu; WKD i ZTM według doniesień prasowych.<br>Stan: grudzień 2026.")
open(P+'index.html','w').write(h)
# --- najtańsza
a=open(P+'app.js').read();h=open(P+'index.html').read()
rep("const priceLine=o=>","""// najtańsza: najniższa cena, za którą bilet kupisz zawsze (bez liczenia na Promo); przy remisie wszystkie
function cheapest(){
  const l=route.opts||[],k=l.filter(o=>o.price&&o.price.p);if(l.length<2||!k.length)return{on:()=>false};
  const min=Math.min(...k.map(o=>o.price.p[1])),low=k.filter(o=>o.price.p[1]<min+.01),promo=k.filter(o=>!low.includes(o)&&o.price.p[0]<Math.min(...low.map(q=>q.price.p[0]))-.5).sort((x,y)=>x.price.p[0]-y.price.p[0])[0];
  return{on:o=>low.includes(o)&&low.length<l.length,all:k.length===l.length,promo};
}
const optName=o=>o.cheap?o.key==='regio'?'Budżetowa, tylko regio':'Budżetowa i najkrótsza':OPT[o.key];
const priceLine=o=>""")
rep("${o.cheap?o.key==='regio'?'Budżetowa, tylko regio':'Budżetowa i najkrótsza':OPT[o.key]}</b>","${optName(o)}</b>")
rep("  let h='<div class=\"opts\">'+route.opts.map(","  const low=cheapest();let h='<div class=\"opts\">'+route.opts.map(")
rep("`<em>${priceLine(o)}</em>`","`<em>${priceLine(o)}${low.on(o)?` <i>${low.all?'Najtańsza':'Najtańsza ze znanych cen'}</i>`:''}</em>`")
rep("  h+=priceBox(R)+","  if(low.promo)h+=`<p>Z tanim biletem Promo mniej może kosztować „${optName(low.promo)}”: od ${zl(Math.floor(low.promo.price.p[0]))} zł.</p>`;\n  h+=priceBox(R)+")
open(P+'app.js','w').write(a)
r2(".fare ul{",".opts em{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}.opts em i{font-style:normal;font-size:13px;white-space:nowrap;padding:0 8px;border-radius:10px;background:var(--blue);color:var(--card)}\n#card,#side{scrollbar-color:var(--soft) var(--card)}\n.fare ul{")
open(P+'index.html','w').write(h)
