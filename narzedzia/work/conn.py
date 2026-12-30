D='/home/user/mapa-kolejowa/'
a=open('app.v5.js').read()
def rep(o,n,c=1):
    global a
    assert a.count(o)==c,(a.count(o),o[:90]);a=a.replace(o,n)
rep("const showAt=i=>i<48?0:","const showAt=i=>i<48||ST[i][3]&32?0:")
rep("for(const s of segs)s.path.forEach((v,i)=>{if(i){const a=ST[s.path[i-1]],b=ST[v];km","for(const s of segs)if(LN[s.line][4]!=='z')s.path.forEach((v,i)=>{if(i){const a=ST[s.path[i-1]],b=ST[v];km")
rep("R=sel&&sel.type==='route'?route.result:null","R=sel&&sel.hl||null")
rep("(R?inPlan:stationOn(i)","(R?inPlan&&(!R.hub||k>=plan.at[i]||k>=showAt(i)):stationOn(i)")
rep("sel.type==='station'?[sel.id]:sel","sel.type==='station'||sel.type==='rel'?[sel.id]:sel")
# karta stacji
rep("  if(q.type==='route')h=routeCard();\n","  if(q.type==='route'){h=routeCard();q.hl=route.result}\n  else if(q.type==='rel')h=relCard(q);\n")
rep("f&2?'Przejście","f&32?'Zagraniczna stacja końcowa, położenie poglądowe':f&2?'Przejście")
i=a.index("    h+='<ul>';\n    for(const[l,ss]of by)");j=a.index("  }else{\n    const ss=segs.filter(s=>s.line===q.id)")
a=a[:i]+"""    h+=relList(q);
    h+=`<details class="rail"><summary>Linie kolejowe (${by.size})</summary><ul>`;
    for(const[l,ss]of by)h+=`<li><button data-line="${l}">${badge(l)}<span>${esc(LN[l][1])}</span></button>${ss.map(s=>`<p>${ss.length>1?between(s)+': '+status(s):status(s)}</p>`).join('')}</li>`;
    h+='</ul></details>';
"""+a[j:]
rep("L[4]?'Kolej wąskotorowa'","L[4]==='l'?'Łączniki torów':L[4]==='z'?'Za granicę':L[4]?'Kolej wąskotorowa'")
rep("(LN[l][4]?'wąsk.':'–')","(LN[l][4]==='w'?'wąsk.':'–')")
rep("  else if(d.back)showRoute(true);","  else if(d.back)showRoute(true);\n  else if(d.rel){open({type:'rel',id:+d.of,key:d.rel});const b=sel.hl.legs[0].parts.map(p=>p.box);frame([Math.min(...b.map(q=>q[0])),Math.min(...b.map(q=>q[1])),Math.max(...b.map(q=>q[2])),Math.max(...b.map(q=>q[3]))])}\n  else if(d.home)open({type:'station',id:+d.home});\n  else if(d.all){sel.all=true;open(sel)}\n  else if(d.opt){route.opt=+d.opt;showRoute(true)}\n  else if(d.rails){route.rails=true;showRoute(true)}")
rep("const route={stops:[null,null],result:null};","const route={stops:[null,null],result:null,opt:0,rails:false};")
rep("function solve(){\n  const st","function solveRails(){\n  const st")
rep("out.push({walk:true,km:p.e.len,ids:[p.u,p.v],edges:[]})","out.push({walk:true,km:p.e.len,min:walkMin(p.e.len),ids:[p.u,p.v],edges:[]})")
rep("ids:[p.u,...part.map(q=>q.v)],edges:part,","ids:[p.u,...part.map(q=>q.v)],col:LN[pick.line][2],edges:part.map(q=>({key:q.e.key,u:q.u,v:q.v})),")
rep("part.some(q=>(q.u===v","part.some(q=>(q.u===v")
rep("  route.result={legs,set,","  route.result={rails:true,legs,set,")
rep("for(const q of g.edges){let p=shape.get(q.e.key).filter(t=>t[2]*k>=.45);if(q.u>q.v)","for(const q of g.edges){let p=(shape.get(q.key)||[ST[Math.min(q.u,q.v)],ST[Math.max(q.u,q.v)]].map(s=>[s[1],s[2],1e9])).filter(t=>t[2]*k>=.45);if(q.u>q.v)")
rep("LN[g.line][2];c.lineWidth=g.walk","(theme===THEMES.dark&&onDark[g.col]||g.col);c.lineWidth=g.walk")
rep("const W2=Math.max(4,w*1.5);","const W2=R.hub?Math.max(2.5,w*1.15):Math.max(4,w*1.5);")
rep("  for(const l of R.legs)for(const g of l.parts){\n    const pts=[]","  for(const l of R.legs)for(const g of l.parts){\n    if(g.box&&(X(g.box[2])<-30||X(g.box[0])>W+30||Y(g.box[3])<-30||Y(g.box[1])>H+30))continue;\n    const pts=[]")
rep("function routeCard(){\n","function routeCard(){\n  if(!route.rails)return connCard();\n")
rep("function startRoute(stops){route.stops=stops;","function startRoute(stops){route.stops=stops;route.rails=false;route.opt=0;")
rep("function closeRoute(){","function closeRoute(){route.rails=false;route.opt=0;")
rep("function setStop(i,v){\n","function setStop(i,v){\n  route.rails=false;route.opt=0;\n")
i=a.index("function drawRoute(R,w){")
a=a[:i]+r"""
// --- połączenia z rozkładu
// Pierwsza wersja nie zna godzin: liczy się sam czas jazdy, a przesiąść się można na każdy pociąg, który staje na danej stacji.
// Połączenia: [przewoźnik, oznaczenie, autobus, przebieg, pociągów w zwykły dzień, dni w okresie, nazwa, [[jazda, postój, jazda, ...] w minutach]]
const COL={IC:'#EE7C0E',PR:'#DC241F',KM:'#0B8A3C',KD:'#EDB900',KS:'#2456E6',KW:'#B0207A',KML:'#0098D4',LKA:'#A08A3C',SKM:'#8061C0',SKMT:'#00A29A',AR:'#84B817',WKD:'#F386A1',RJ:'#B26300'};
const IC={EIC:'#767676',EIP:'#13265C',EC:'#80601C',TLK:'#B57BEA'}; // pociągi PKP Intercity z własnym kolorem, reszta jak IC
let T=null;
const walkMin=d=>Math.max(1,Math.round(d*15)),colAg=g=>T.ag[g[0]][0]==='IC'&&IC[g[1]]||COL[T.ag[g[0]][0]]||'#7C8590';
const cssCol=h=>h===IC.EIP?'var(--eip)':h; // granat na ciemnym tle musi być jaśniejszy
const onDark={[IC.EIP]:'#5B78D6'};
const pill=(t,h)=>`<span class="no" style="background:${cssCol(h)};color:${['#B57BEA','#EDB900','#F386A1','#EE7C0E','#84B817','#0098D4','#00A29A'].includes(h)?'#111':'#fff'}">${esc(t)}</span>`;
const minText=m=>{m=Math.round(m);return m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+m%60+' min':'')};
const day=s=>+s.slice(6)+'.'+s.slice(4,6)+'.'+s.slice(0,4);
const edgeKey=(u,v)=>Math.min(u,v)*1e4+Math.max(u,v),lens=new Map();
function edgeLen(u,v){
  const key=edgeKey(u,v);let l=lens.get(key);if(l!=null)return l;const far=DATA.far[Math.min(u,v)+','+Math.max(u,v)],p=shape.get(key);l=0;
  if(far)l=far;else if(p)for(let i=1;i<p.length;i++)l+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);else l=1.2*Math.hypot(ST[u][1]-ST[v][1],ST[u][2]-ST[v][2]);
  lens.set(key,l);return l;
}
function useTimetable(){
  if(T||!self.RJ)return;const J=self.RJ;
  const hopKm=J.hops.map(h=>h.reduce((t,v,i)=>i?t+edgeLen(h[i-1],v):0,0));
  const path=h=>h>=0?J.hops[h]:[...J.hops[-h-1]].reverse();
  const seq=J.seq.map(s=>{const st=[path(s[0])[0]],km=[0];for(const h of s){const p=path(h);st.push(p[p.length-1]);km.push(km[km.length-1]+hopKm[h>=0?h:-h-1])}return{hops:s,st,km}});
  const at=ST.map(()=>[]),runs=[];
  J.poc.forEach((p,g)=>{const S=seq[p[3]];p[7].forEach((tm,n)=>{ // przyjazd i odjazd w minutach od startu
    const arr=[0],dep=[0];for(let i=0;i<S.hops.length;i++){arr.push(dep[i]+tm[2*i]);dep.push(arr[i+1]+(tm[2*i+1]||0))}
    const r={g,S,arr,dep,first:!n};S.st.forEach((v,i)=>at[v].push([r,i]));runs.push(r)})});
  T={ag:J.ag,poc:J.poc,seq,at,path,od:J.od,do:J.do,rels:new Map()};
}
self.onRJ=()=>{useTimetable();if(sel&&(sel.type==='station'||sel.type==='route')){if(sel.type==='route')solve();const s=$('card').scrollTop;open(sel);$('card').scrollTop=s}};
// Dijkstra po stacjach: z każdej osiągniętej stacji jedziemy każdym pociągiem do wszystkich jego dalszych postojów.
function ride(a,b,byKm){
  const best=new Float64Array(ST.length).fill(Infinity),from=[],done=new Uint8Array(ST.length),heap=[];
  const put=x=>{let i=heap.push(x)-1;while(i){const p=i-1>>1;if(heap[p][0]<=x[0])break;heap[i]=heap[p];i=p}heap[i]=x};
  const take=()=>{const r=heap[0],x=heap.pop();if(heap.length){let i=0;for(;;){let m=2*i+1;if(m>=heap.length)break;if(m+1<heap.length&&heap[m+1][0]<heap[m][0])m++;if(heap[m][0]>=x[0])break;heap[i]=heap[m];i=m}heap[i]=x}return r};
  const reach=(v,cost,how)=>{if(cost<best[v]-1e-9){best[v]=cost;from[v]=how;put([cost,v])}};
  best[a]=0;put([0,a]);
  while(heap.length){
    const[cost,v]=take();if(done[v])continue;done[v]=1;if(v===b)break;
    if(v!==a&&ST[v][3]&32)continue; // za granicą bez przesiadek: inaczej omijałyby postój graniczny tego samego pociągu
    // przesiadka musi się opłacać: co najmniej 5 minut albo 1 km zysku. Dopłata służy tylko do wyboru, nie do podanego czasu
    const on=from[v]&&from[v].r&&from[v],rest=on?on.r.S.st.slice(on.j).join():'';
    for(const[r,i]of T.at[v]){
      if(on&&(on.r.S===r.S||r.S.st.length-i===on.r.S.st.length-on.j&&r.S.st.slice(i).join()===rest))continue; // te same dalsze postoje: zostajemy w pociągu
      const base=cost+(byKm?1:5)+(T.poc[r.g][2]?.5:0);
      for(let j=i+1;j<r.S.st.length;j++){const u=r.S.st[j];if(done[u])continue;const m=r.arr[j]-r.dep[i],d=r.S.km[j]-r.S.km[i];reach(u,base+(byKm?d+m*1e-5:m+d*1e-5),{v,r,i,j})}
    }
    if(!(from[v]&&from[v].walk))for(const[u,d]of near[v])if(!done[u])reach(u,cost+.02+(byKm?d+.0001:walkMin(d)),{v,walk:d});
  }
  if(best[b]===Infinity)return null;const out=[];for(let v=b;v!==a;v=from[v].v)out.push({...from[v],to:v});return out.reverse();
}
function rideParts(p){
  return p.map(q=>{
    if(q.walk)return{walk:true,km:q.walk,min:walkMin(q.walk),ids:[q.v,q.to],edges:[]};
    const S=q.r.S,g=T.poc[q.r.g],edges=[],ids=[q.v];for(let i=q.i;i<q.j;i++)S.hops.slice(i,i+1).forEach(h=>T.path(h).forEach((v,n,l)=>{if(n){edges.push({key:edgeKey(l[n-1],v),u:l[n-1],v});ids.push(v)}}));
    return{g,col:colAg(g),stops:S.st.slice(q.i,q.j+1).map((v,n)=>[v,q.r.arr[q.i+n]-q.r.dep[q.i]]),end:S.st[S.st.length-1],km:S.km[q.j]-S.km[q.i],min:q.r.arr[q.j]-q.r.dep[q.i],ids,edges};
  });
}
function solve(){
  route.opts=null;if(route.rails){solveRails();return}
  const st=route.stops.filter(v=>v!=null);route.result=null;route.fail=null;if(!T||st.length<2||route.stops.includes(null))return;
  const make=byKm=>{
    const legs=[],set=new Set(st),ends=[...st];let km=0,min=0,trains=0;
    for(let i=1;i<st.length;i++){
      if(st[i]===st[i-1])continue;const p=ride(st[i-1],st[i],byKm);if(!p){route.fail=[st[i-1],st[i]];return null}
      const parts=rideParts(p),t=parts.reduce((s,g)=>s+g.min,0),d=parts.reduce((s,g)=>s+g.km,0);km+=d;min+=t;
      const n=parts.filter(g=>!g.walk).length;trains+=Math.max(0,n-1);
      for(const g of parts){ends.push(g.ids[0],g.ids[g.ids.length-1]);for(const s of g.stops||g.ids.map(v=>[v]))set.add(s[0])}
      legs.push({a:st[i-1],b:st[i],parts,km:d,min:t});
    }
    return{legs,set,ends:[...new Set(ends)],km,min,changes:trains};
  };
  const fast=make(false);if(!fast)return;const short=make(true),other=short&&fast.km-short.km>=.5;
  route.opts=other?[fast,short]:[fast];route.opt=Math.min(route.opt,route.opts.length-1);route.result=route.opts[route.opt];
}
const changesText=n=>!n?'bez przesiadek':n===1?'1 przesiadka':n+(n%10>1&&n%10<5&&(n%100<10||n%100>20)?' przesiadki':' przesiadek');
const validity=()=>{const n=new Date(),t=n.getFullYear()*1e4+(n.getMonth()+1)*100+n.getDate();return`<p>Rozkład na ${day(T.od)} – ${day(T.do)}${t>+T.do?'. Ten okres już minął, dane mogą być nieaktualne':''}.</p>`};
const trainName=g=>g[2]?'autobus':g[0]!=null&&T.ag[g[0]][1];
function connCard(){
  if(!T)return'<p>Wczytuję rozkład…</p>';
  if(route.fail)return`<h2>Brak połączenia</h2><p>Rozkład nie ma pociągów, którymi da się dojechać ze stacji ${esc(ST[route.fail[0]][0])} do stacji ${esc(ST[route.fail[1]][0])}.</p><div class="act"><button data-rails="1">Pokaż drogę po torach</button></div>`+validity();
  if(!route.opts)return'';
  const R=route.result;
  let h='<div class="opts">'+route.opts.map((o,i)=>`<button data-opt="${i}" aria-pressed="${i===route.opt}"><b>${i?'Najkrótsza':'Najszybsza'}</b><strong>${minText(o.min)}</strong><span>${kmText(o.km)} km, ${changesText(o.changes)}</span></button>`).join('')+'</div>';
  h+=`<p>${route.opts.length<2?'To także najkrótsza droga. ':''}Sam czas jazdy, bez czekania na przesiadki. Przesiadka jest proponowana, gdy skraca jazdę o co najmniej 5 minut.</p>`;
  R.legs.forEach(l=>{
    if(R.legs.length>1)h+=`<h3>${esc(ST[l.a][0])} – ${esc(ST[l.b][0])}, ${minText(l.min)}</h3>`;
    h+='<ol class="way">';
    for(const g of l.parts){
      const A=ST[g.ids[0]][0],B=ST[g.ids[g.ids.length-1]][0];
      if(g.walk){h+=`<li class="walk"><b>Pieszo ok. ${g.min} min</b><p>${esc(A)} – ${esc(B)}</p></li>`;continue}
      h+=`<li style="--c:${cssCol(g.col)}"><div class="leg">${pill(g.g[1]||T.ag[g.g[0]][0],g.col)}<b>${esc(A)} – ${esc(B)}</b></div><p>${minText(g.min)}, ${kmText(g.km)} km. ${esc(trainName(g.g))}, kierunek ${esc(ST[g.end][0])}</p>${g.stops.length>2?`<details><summary>${stopsText(g.stops.length)}</summary>${stopRows(g.stops)}</details>`:''}</li>`;
    }
    h+='</ol>';
  });
  return h+validity();
}
const stopRows=l=>l.map(([v,m])=>`<button data-st="${v}" class="stop"><span>${esc(ST[v][0])}</span><small>${m?minText(m):'start'}</small></button>`).join('');
// wszystkie relacje przez stację: te same oznaczenie i te same stacje krańcowe, w obu kierunkach
function relations(v){
  if(T.rels.has(v))return T.rels.get(v);const m=new Map();
  for(const[r]of T.at[v]){
    if(!r.first)continue;const p=T.poc[r.g],S=r.S,x=S.st[0],y=S.st[S.st.length-1],key=[p[0],p[1],p[2],Math.min(x,y),Math.max(x,y)].join('|');
    if(!m.has(key))m.set(key,{key,g:p,n:0,runs:[]});const q=m.get(key);if(!q.runs.includes(r)){q.runs.push(r);q.n+=p[4]}
  }
  const l=[...m.values()];for(const q of l){q.runs.sort((a,b)=>T.poc[b.g][4]-T.poc[a.g][4]);const S=q.runs[0].S;q.x=S.st[0];q.y=S.st[S.st.length-1]}
  l.sort((a,b)=>a.g[2]-b.g[2]||b.n-a.n);T.rels.set(v,l);return l;
}
function highlight(id,runs,hub){
  const E=new Map(),set=new Set([id]);
  for(const r of runs){for(const v of r.S.st)set.add(v);for(const h of r.S.hops)T.path(h).forEach((v,n,l)=>{if(n){const key=edgeKey(l[n-1],v);if(!E.has(key))E.set(key,[l[n-1],v,r])}})}
  const parts=[...E].map(([key,[u,v,r]])=>{const p=shape.get(key)||[[ST[u][1],ST[u][2]],[ST[v][1],ST[v][2]]],xs=p.map(q=>q[0]),ys=p.map(q=>q[1]);return{col:hub&&edge.has(key)?LN[edge.get(key)[0]][2]:colAg(T.poc[r.g]),ids:[u,v],edges:[{key,u,v}],box:[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)]}});
  return{hub,set,ends:[id],legs:[{parts}]};
}
const perDay=n=>n?n+' dziennie':'w wybrane dni';
const relRow=(q,id)=>`<li><button data-rel="${esc(q.key)}" data-of="${id}">${pill(q.g[1]||T.ag[q.g[0]][0],colAg(q.g))}<span>${esc(ST[q.x][0])} – ${esc(ST[q.y][0])}</span></button><p>${esc(trainName(q.g))}, ${perDay(q.n)}</p></li>`;
function relList(q){
  if(!T)return'<p>Wczytuję rozkład…</p>';
  const l=relations(q.id);if(!l.length)return`<p>W rozkładzie na ${day(T.od)} – ${day(T.do)} nie zatrzymuje się tu żaden pociąg.${near[q.id].some(([i])=>T.at[i].length)?' Sprawdź stacje tuż obok.':''}</p>`;
  q.hl=highlight(q.id,l.flatMap(r=>r.runs),true);const some=q.all?l:l.slice(0,12);
  return`<h3>Trasy (${l.length})</h3><ul>${some.map(r=>relRow(r,q.id)).join('')}</ul>${some.length<l.length?`<div class="act"><button data-all="1">Pokaż wszystkie trasy</button></div>`:''}${validity()}`;
}
function relCard(q){
  const r=relations(q.id).find(r=>r.key===q.key);if(!r)return'';q.hl=highlight(q.id,r.runs,false);const a=r.runs[0],S=a.S,x=S.st.length-1;
  return`<button id="x" aria-label="Zamknij">×</button><div class="leg">${pill(r.g[1]||T.ag[r.g[0]][0],colAg(r.g))}<h2>${esc(ST[r.x][0])} – ${esc(ST[r.y][0])}</h2></div><p>${esc(trainName(r.g))}${r.g[6]?', '+esc(r.g[6]):''}, ${perDay(r.n)} w obu kierunkach. ${kmText(S.km[x])} km, ${minText(a.arr[x])}.</p><div class="act"><button data-home="${q.id}">Wszystkie trasy: ${esc(ST[q.id][0])}</button></div><h3>Postoje</h3>${r.runs.some(o=>o.S!==S)?'<p>Najczęstszy wariant. Niektóre pociągi stają inaczej.</p>':''}<div class="way">${stopRows(S.st.map((v,i)=>[v,a.arr[i]]))}</div>`;
}
"""+a[i:]
rep("const idx=ST.map((s,i)=>[fold(s[0]),i]).filter(s=>s[0]);","const idx=ST.map((s,i)=>[fold(s[0]),i]).filter(s=>s[0]);for(const i in DATA.alias)if(DATA.alias[i])idx.push([fold(DATA.alias[i]),+i]);")
rep("const frame=","const frame=") if "const frame=" in a else None
rep('wide?[356,40,90,60]','wide?[420,40,110,130]')
rep('theme.ring:gray?','theme.ring:gray&&(R.hub||R.rails)?')

# zagranica widoczna tylko na wybranym połączeniu
rep("    if(s.st!==st)continue;","    if(s.st!==st||LN[s.line][4]==='z')continue; // połączenia za granicę rysuje tylko wybrana trasa")
rep("if(!ST[i][0]||only&&!only.has(i)||","if(!ST[i][0]||(only?!only.has(i):ST[i][3]&32)||")
rep("for(const s of stSegs[q.id]){if(!by","for(const s of stSegs[q.id]){if(LN[s.line][4]==='z')continue;if(!by")
rep("  const E=new Map(),set=new Set([id]);","  const E=new Map(),set=new Set([id]),abroad=v=>hub&&!(ST[id][3]&32)&&ST[v][3]&32;")
rep("for(const v of r.S.st)set.add(v);for","for(const v of r.S.st)if(!abroad(v))set.add(v);for")
rep("if(n){const key=edgeKey(l[n-1],v);if(!E.has","if(n&&!abroad(v)&&!abroad(l[n-1])){const key=edgeKey(l[n-1],v);if(!E.has")
rep("<details class=\"rail\"><summary>Linie kolejowe (${by.size})</summary><ul>`;\n    for","<details class=\"rail\"${by.size?'':' hidden'}><summary>Linie kolejowe (${by.size})</summary><ul>`;\n    for")

# --- płynność widoku stacji: wyblakła sieć na warstwie tła, trasy złączone w długie linie
rep("cv=$('map'),c=cv.getContext('2d');","cv=$('map');let c=cv.getContext('2d');")
rep("const glow=$('glow'),gc=","""// Przy wybranej trasie na tej samej warstwie leży też wyblakła sieć linii.
function netSegs(mx,my,w){
  const o=[];
  for(const st of['u','r','a','b'])if(show[st])for(const s of segs){
    if(s.st!==st||LN[s.line][4]==='z')continue; // połączenia za granicę rysuje tylko wybrana trasa
    if(X(s.box[2])<-30-mx||X(s.box[0])>W+30+mx||Y(s.box[3])<-30-my||Y(s.box[1])>H+30+my)continue;
    o.push([s,lane(s,w)]);
  }
  return o;
}
function drawLines(list,w,faint){
  const byCol=new Map(),al=faint||1;
  for(const[s,p]of list){
    if(s.st==='a'){const col=colour(s.line);if(!byCol.has(col))byCol.set(col,new Path2D());const q=byCol.get(col);q.moveTo(p[0][0],p[0][1]);for(let i=1;i<p.length;i++)q.lineTo(p[i][0],p[i][1])}
    else{c.globalAlpha=al;drawSeg(s,w,p)}
  }
  c.globalAlpha=al;c.lineCap=c.lineJoin='round';c.lineWidth=w;for(const[col,q]of byCol){c.strokeStyle=col;c.stroke(q)}
}
const glow=$('glow'),gc=""")
rep("function drawGlow(){","function drawGlow(net){\n  const nk=net?[gray,...Object.values(show)].join():'';")
rep("same=gl&&gl.th===theme&&","same=gl&&gl.nk===nk&&gl.th===theme&&")
rep("||f>3||f<.45||","||f>(net?2:3)||f<.45||")
rep("const s=moving?Math.min(dpr,.75):Math.min(dpr,1.5),","const s=moving?Math.min(dpr,net?1:.75):Math.min(dpr,net?2:1.5),")
rep("    // cała Polska mieści się w obrazku:","""    gc.globalAlpha=1;
    if(net){const main=c,w=lineW();c=gc;const l=netSegs(mx,my,w);drawLines(l,w,.22);c.globalAlpha=.22;for(const[s,p]of l)if(s.st==='r')drawStars(s,w,p);c.globalAlpha=1;c=main}
    // cała Polska mieści się w obrazku:""")
rep("gl={k,tx,ty,W,H,th:theme,","gl={k,tx,ty,W,H,nk,th:theme,")
i=a.index("  drawGlow();\n");j=a.index("  if(focus>=0){c.globalAlpha=1;for(const[s,p]of seen)")
a=a[:i]+"""  const w=lineW(),focus=sel&&sel.type==='line'?sel.id:-1,R=sel&&sel.hl||null;
  drawGlow(!!R);
  const seen=R?[]:netSegs(0,0,w),faint=s=>focus>=0&&s.line!==focus?.16:1;
  if(focus<0)drawLines(seen,w);else for(const[s,p]of seen){c.globalAlpha=faint(s);drawSeg(s,w,p)}
"""+a[j:]
rep("drawn=pts;drawnSegs=seen;","drawn=pts;drawnSegs=R?null:seen;")
rep("of drawnSegs)for","of drawnSegs||netSegs(0,0,lineW()))for")
i=a.index("function drawRoute(R,w){");j=a.index("const stopsText=")
a=a[:i]+r"""// Odcinki tego samego koloru łączymy raz w długie ciągi: mniej kresek do malowania w każdej klatce.
function chains(R){
  if(R.ch)return R.ch;const o=[],pts=q=>shape.get(q.key)||[ST[Math.min(q.u,q.v)],ST[Math.max(q.u,q.v)]].map(s=>[s[1],s[2],1e9]);
  const item=q=>{let p=pts(q);if(q.u>q.v)p=[...p].reverse();let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const t of p){x0=Math.min(x0,t[0]);x1=Math.max(x1,t[0]);y0=Math.min(y0,t[1]);y1=Math.max(y1,t[1])}return[p,x0,y0,x1,y1]};
  const all=R.legs.flatMap(l=>l.parts);
  if(!R.hub)for(const g of all)o.push({g,run:g.walk?null:g.edges.map(item)});
  else{
    const by=new Map();for(const g of all){if(!by.has(g.col))by.set(g.col,[]);by.get(g.col).push(g.edges[0])}
    for(const[col,E]of by){
      const at=new Map(),used=new Set(),put=(v,q)=>{if(!at.has(v))at.set(v,[]);at.get(v).push(q)};for(const q of E){put(q.u,q);put(q.v,q)}
      const run=[],walk=v=>{for(;;){const q=at.get(v).find(q=>!used.has(q));if(!q)return;used.add(q);const n=q.u===v?q.v:q.u;run.push(item({key:q.key,u:v,v:n}));v=n}};
      for(const[v,l]of at)if(l.length%2)walk(v);for(const v of at.keys())walk(v);
      o.push({g:{col},run});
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
  c.strokeStyle=theme.bg;c.lineWidth=W2+4;for(const[,q]of L)c.stroke(q);
  for(const[g,q]of L){
    c.strokeStyle=g.walk?theme.ring:gray&&(R.hub||R.rails)?(theme===THEMES.dark?'#6f8dff':'#2456E6'):(theme===THEMES.dark&&onDark[g.col]||g.col);c.lineWidth=g.walk?3:W2;
    if(g.walk){c.setLineDash([.1,7])}else if(g.bad){c.lineCap='butt';c.setLineDash([W2*1.6,W2])}
    c.stroke(q);c.setLineDash([]);c.lineCap='round';
  }
}
"""+a[j:]

rep("c.lineWidth=W2+4;for(const[,q]of L)c.stroke(q);","c.lineWidth=W2+4;if(!R.hub||!busy())for(const[,q]of L)c.stroke(q); // w ruchu bez obwódki: przy wielu trasach najwięcej kosztuje")
# --- budżetowa i tylko regio
rep("const r={g,S,arr,dep,first:!n};","const r={g,S,arr,dep,first:!n,ex:express(p)};")
rep("function useTimetable(){","// pociągi dalekobieżne: PKP Intercity (IC, TLK, EIC, EIP, EC), Leo Express i RegioJet\nconst express=g=>['IC','LEO','RJ'].includes(self.RJ.ag[g[0]][0]);\nfunction useTimetable(){")
rep("function ride(a,b,byKm){","// mode: byKm = najkrótsza, regio = bez dalekobieżnych, pen = kara w minutach za każdy km pociągiem dalekobieżnym\nfunction ride(a,b,{byKm,regio,pen=0,board=5}={}){")
rep("    for(const[r,i]of T.at[v]){\n      if(on&&(","    for(const[r,i]of T.at[v]){\n      if(regio&&r.ex)continue;\n      if(on&&!(pen&&on.r.ex&&!r.ex)&&(")
rep("const base=cost+(byKm?1:5)+","const pk=r.ex?pen:0,base=cost+(byKm?1:board)+")
rep(":m+d*1e-5),{v,r,i,j})",":m+d*(1e-5+pk)),{v,r,i,j})")
rep("  const make=byKm=>{","""  // Budżetowa: jak najmniej kilometrów dalekobieżnymi, ale najwyżej 40% dłużej (od 20 do 90 minut) niż najszybsza.
  const exKm=p=>p.reduce((s,q)=>s+(q.r&&q.r.ex?q.r.S.km[q.j]-q.r.S.km[q.i]:0),0),time=p=>p.reduce((s,q)=>s+(q.walk?walkMin(q.walk):q.r.arr[q.j]-q.r.dep[q.i]),0);
  const cheap=(a,b)=>{
    const f=ride(a,b);if(!f||!exKm(f))return f;const cap=time(f)+Math.max(20,Math.min(90,time(f)*.4));let best=f;
    for(const[pen,board]of[[1.2,15],[.5,15],[.25,15],[.12,15],[.5,5],[.25,5],[.12,5]]){const p=ride(a,b,{pen,board});if(p&&time(p)<=cap&&exKm(p)<exKm(best)*.9){best=p;break}}
    return best;
  };
  const make=(key,find)=>{""")
rep("const p=ride(st[i-1],st[i],byKm);if(!p){route.fail=[st[i-1],st[i]];return null}","const p=find(st[i-1],st[i]);if(!p){if(key==='fast')route.fail=[st[i-1],st[i]];return null}")
rep("const legs=[],set=new Set(st),ends=[...st];let km=0,","const legs=[],set=new Set(st),ends=[...st];let ex=0,km=0,")
rep("km+=d;min+=t;","km+=d;min+=t;ex+=exKm(p);")
rep("return{legs,set,ends:[...new Set(ends)],km,","return{key,ex,legs,set,ends:[...new Set(ends)],km,")
i=a.index("  const fast=make(false);");j=a.index("const changesText=")
a=a[:i]+r"""  const fast=make('fast',(a,b)=>ride(a,b));if(!fast)return;
  const l=[fast],short=make('short',(a,b)=>ride(a,b,{byKm:true}));if(short&&fast.km-short.km>=.5)l.push(short);
  if(fast.ex){
    const low=make('cheap',cheap),regio=make('regio',(a,b)=>ride(a,b,{regio:true,board:15}));
    if(low&&low.ex&&low.ex<fast.ex*.95)l.push(low);
    if(regio){l.push(regio);regio.cheap=!!low&&!low.ex}
    route.noRegio=!regio;
  }
  route.opts=l;route.result=l.find(o=>o.key===route.opt)||(route.opt==='cheap'&&l.find(o=>o.cheap))||fast;
}
const OPT={fast:'Najszybsza',short:'Najkrótsza',cheap:'Budżetowa',regio:'Tylko regio'};
function optText(R){
  const fast=route.opts[0],l=[],has=k=>route.opts.some(o=>o.key===k);
  if(R.key==='cheap')l.push(`Pociągami dalekobieżnymi jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi. Jazda trwa ${minText(R.min-fast.min)} dłużej niż najszybsza.`);
  else if(R.key==='regio')l.push(`Bez IC, TLK, EIC, EIP, EC, Leo Express i RegioJet.${R.min>fast.min?` Jazda trwa ${minText(R.min-fast.min)} dłużej niż najszybsza.`:''}`);
  else if(!fast.ex)l.push('Ta trasa korzysta tylko z pociągów regionalnych.');
  else if(R===fast){
    if(route.noRegio)l.push('Samymi pociągami regionalnymi nie da się tu dojechać.');
    if(!has('cheap')&&!route.opts.some(o=>o.cheap))l.push('Nie znaleziono trasy budżetowej bez dużej straty czasu.');
  }
  if(R===fast&&!has('short'))l.unshift('To także najkrótsza droga.');
  const eco=R.key==='cheap'||R.key==='regio';
  l.push(`Sam czas jazdy, bez czekania na przesiadki. Przesiadka jest proponowana, gdy ${R.key==='cheap'?'daje wyraźną oszczędność':R.key==='short'?'skraca drogę':`skraca jazdę o co najmniej ${eco?15:5} minut`}.`);
  if(eco)l.push('Mapa nie zna cen biletów: zakłada, że pociągi regionalne są tańsze.');
  return l.join(' ');
}
"""+a[j:]
i=a.index("  let h='<div class=\"opts\">'+");j=a.index("  R.legs.forEach(l=>{\n    if(R.legs.length>1)h+=`<h3>${esc(ST[l.a][0])} – ${esc(ST[l.b][0])}, ${minText")
a=a[:i]+"""  let h='<div class="opts">'+route.opts.map(o=>`<button data-opt="${o.key}" aria-pressed="${o===R}"><b>${o.cheap?'Budżetowa, tylko regio':OPT[o.key]}</b><strong>${minText(o.min)}</strong><span>${kmText(o.km)} km, ${changesText(o.changes)}</span></button>`).join('')+'</div>';
  h+=`<p>${optText(R)}</p>`;
"""+a[j:]
rep("route.opt=+d.opt;","route.opt=d.opt;")
rep("result:null,opt:0,","result:null,opt:'fast',")
a=a.replace("route.opt=0","route.opt='fast'")
a+='''
// --- zegar: zawsze czas polski, odświeżany równo z początkiem minuty
const clockF=new Intl.DateTimeFormat('pl-PL',{hour:'2-digit',minute:'2-digit',timeZone:'Europe/Warsaw'});
let clockT=0;function tick(){clearTimeout(clockT);const n=new Date();for(const e of document.querySelectorAll('.clock'))e.textContent=clockF.format(n);clockT=setTimeout(tick,60050-n%60000)}
tick();document.addEventListener('visibilitychange',()=>{if(!document.hidden)tick()});
'''
# --- pociągi tylko w wybrane dni: poza wyszukiwarką, chyba że inaczej się nie da
rep("function ride(a,b,{byKm,regio,pen=0,board=5}={}){","// Najpierw pociągi kursujące regularnie, dopiero gdy nimi się nie da, także te w wybrane dni.\nconst ride=(a,b,o={})=>rideOn(a,b,o)||rideOn(a,b,{...o,rare:true});\nfunction rideOn(a,b,{byKm,regio,rare,pen=0,board=5}={}){")
rep("if(regio&&r.ex)continue;","if(regio&&r.ex||!rare&&T.poc[r.g][8])continue;")
rep("const trainName=g=>","""const MON=['stycznia','lutego','marca','kwietnia','maja','czerwca','lipca','sierpnia','września','października','listopada','grudnia'];
const onlyDays=g=>{const d=g[8];if(!d)return'';if(d.length>12)return'kursuje tylko w wybrane dni';const m=new Map();for(const x of [...d].sort((a,b)=>(a<T.od.slice(4))-(b<T.od.slice(4))||a-b)){const k=+x.slice(0,2);if(!m.has(k))m.set(k,[]);m.get(k).push(+x.slice(2))}return'kursuje tylko '+[...m].map(([k,l])=>l.join(', ')+' '+MON[k-1]).join(', ')};
const trainName=g=>""")
rep("kierunek ${esc(ST[g.end][0])}</p>${g.stops","kierunek ${esc(ST[g.end][0])}</p>${g.g[8]?`<p class=\"warn\">Uwaga: ${g.g[6]?esc(g.g[6])+', ':''}${onlyDays(g.g)}.</p>`:''}${g.stops")
rep("<p>${esc(trainName(q.g))}, ${perDay(q.n)}</p>","<p>${esc(trainName(q.g))}${q.runs.every(r=>T.poc[r.g][8])?`${q.g[6]?', '+esc(q.g[6]):''}, ${onlyDays({8:[...new Set(q.runs.flatMap(r=>T.poc[r.g][8]))]})}`:', '+perDay(q.n)}</p>")
rep("  if(eco)l.push('Mapa nie zna","  l.push('Pociągi kursujące tylko w wybrane dni są pomijane, jeśli da się dojechać innymi.');\n  if(eco)l.push('Mapa nie zna")
# --- „Śnieżny” i podobne: mogą być w budżetowej, nigdy w tylko regio
rep("const ride=(a,b,o={})=>rideOn(a,b,o)||rideOn(a,b,{...o,rare:true});","// „Tylko regio” nigdy ich nie używa, a budżetowa może skorzystać z nazwanych pociągów okazjonalnych, np. „Śnieżny”.\nconst ride=(a,b,o={})=>rideOn(a,b,o)||(o.regio?null:rideOn(a,b,{...o,rare:true}));\nconst special=r=>!!T.poc[r.g][8]&&!r.ex&&!T.poc[r.g][2]&&!!T.poc[r.g][6];")
rep("{byKm,regio,rare,pen=0,","{byKm,regio,rare,named,pen=0,")
rep("!rare&&T.poc[r.g][8])continue;","!rare&&T.poc[r.g][8]&&!(named&&special(r)))continue;")
rep("ride(a,b,{pen,board});","ride(a,b,{pen,board,named:true});")
rep("let ex=0,km=0,","let ex=0,occ=false,km=0,")
rep("ex+=exKm(p);","ex+=exKm(p);if(p.some(q=>q.r&&special(q.r)))occ=true;")
rep("return{key,ex,","return{key,ex,occ,")
rep("if(low&&low.ex&&low.ex<fast.ex*.95)l.push(low);","if(low&&(low.ex||low.occ)&&low.ex<fast.ex*.95)l.push(low);")
rep("regio.cheap=!!low&&!low.ex}","regio.cheap=!!low&&!low.ex&&!low.occ}")
rep("l.push(`Pociągami dalekobieżnymi jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi. Jazda","l.push(`${R.ex?`Pociągami dalekobieżnymi jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi.`:'Cała trasa bez pociągów dalekobieżnych.'}${R.occ?' Część pociągów kursuje tylko w wybrane dni.':''} Jazda")
rep("  l.push('Pociągi kursujące tylko w wybrane dni są pomijane,","  if(!R.occ)l.push('Pociągi kursujące tylko w wybrane dni są pomijane,")
rep("const trainName=g=>","""// ten sam pociąg bywa w rozkładzie w kilku wariantach: zbieramy daty wszystkich, które jadą z a do b
const legDays=(g,a,b)=>{const s=new Set(g[8]);for(const[r,i]of T.at[a]){const p=T.poc[r.g];if(p[8]&&p[0]===g[0]&&p[1]===g[1]&&p[6]===g[6]&&r.S.st.indexOf(b,i+1)>0)for(const d of p[8])s.add(d)}return onlyDays({8:[...s]})};
const trainName=g=>""")
rep("${onlyDays(g.g)}.</p>`:''}","${legDays(g.g,g.ids[0],g.ids[g.ids.length-1])}.</p>`:''}")
rep(", ${perDay(r.n)} w obu kierunkach.",", ${r.runs.every(q=>T.poc[q.g][8])?onlyDays({8:[...new Set(r.runs.flatMap(q=>T.poc[q.g][8]))]}):perDay(r.n)+' w obu kierunkach'}.")
open(D+'app.js','w').write(a)
h=open('index.v5.html').read()
def r2(o,n):
    global h
    assert h.count(o)==1,(h.count(o),o);h=h.replace(o,n)
r2("wyznaczyć trasę po torach przez kilka stacji oraz","zobaczyć wszystkie trasy pociągów ze stacji, znaleźć najszybsze, najkrótsze, budżetowe albo tylko regionalne połączenie według rozkładu przez kilka stacji oraz")
r2('<script src="app.js"></script>','<script src="app.js"></script>\n<script src="trains.js"></script>')
r2("Punkty i zamknięcia: PKP PLK.","Punkty i zamknięcia: PKP PLK. Rozkład: PKP PLK, Koleje Mazowieckie i WKD, opracowanie <a href=\"https://mkuran.pl/gtfs/\">Mikołaj Kuranowski</a>.")
r2(".way{list-style",""".opts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-right:0}\n.opts button:only-child{grid-column:1/-1}
.opts button{display:grid;gap:2px;text-align:left;padding:8px 12px;border:1px solid var(--rule);border-radius:6px;background:none;cursor:pointer}
.opts button[aria-pressed=true]{border-color:var(--blue);box-shadow:inset 0 0 0 1px var(--blue)}
.opts b{font-size:14px;color:var(--blue)}.opts strong{font-size:20px;line-height:1.15}.opts span{font-size:13px;color:var(--soft)}
.leg{display:flex;gap:8px;align-items:center;padding-right:28px}.way .leg{padding:0}.leg b{font-weight:600;line-height:1.25}
#card .stop{display:flex;gap:8px;width:100%;min-height:36px;align-items:center;padding:4px 8px;border:0;background:none;text-align:left;cursor:pointer}.stop:hover{background:var(--hover)}
.stop small{margin-left:auto;font-size:13px;color:var(--soft);white-space:nowrap}.rail{margin-top:10px;border-top:1px solid var(--rule)}#card .rail summary{padding:10px 0;min-height:0}
.way{list-style""")
r2(':root[data-tlo=dark]{',':root{--eip:#13265C}\n:root[data-tlo=dark]{--eip:#3F5AB5;')
r2('<h1>Kolejowa mapa Polski</h1>','<h1>Kolejowa mapa Polski</h1><time class="clock" title="Aktualna godzina w Polsce"></time>')
r2('<h2>Trasa</h2>','<h2>Trasa</h2><time class="clock" title="Aktualna godzina w Polsce"></time>')
r2(".opts{display:grid;",'.clock{font-size:14px;color:var(--soft);font-variant-numeric:tabular-nums}#find{position:relative}#find .clock{position:absolute;right:14px;top:14px}.head .clock{margin:0 auto 0 0}\n.opts{align-items:stretch;display:grid;')
r2(".opts button{display:grid;",".opts button{align-content:start;display:grid;")
open(D+'index.html','w').write(h)
