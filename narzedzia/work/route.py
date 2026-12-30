import re
D='/home/user/mapa-kolejowa/'
a=open(D+'app.js').read()
def rep(o,n,c=1):
    global a
    assert a.count(o)==c,(a.count(o),o[:90]);a=a.replace(o,n)
rep("const kMax=160","const kMax=450")
# --- rysowanie z trasą
rep("const focus=sel&&sel.type==='line'?sel.id:-1;","const focus=sel&&sel.type==='line'?sel.id:-1,R=sel&&sel.type==='route'?route.result:null,dim=focus>=0||!!R,faint=s=>dim&&s.line!==focus?(R?.22:.16):1;")
rep("if(st==='a'&&focus<0)","if(st==='a'&&!dim)")
rep("focus>=0&&s.line!==focus?.16:1","faint(s)",2)
rep("  if(!plan||plan.focus!==focus||plan.kFit!==kFit)plan={focus,kFit,...planLabels(focus)};","""  if(R)drawRoute(R,w);
  const fkey=R||focus;
  if(!plan||plan.focus!==fkey||plan.kFit!==kFit)plan={focus:fkey,kFit,...planLabels(R?R.set:focus>=0?new Set(segs.filter(s=>s.line===focus).flatMap(s=>s.stops)):null,R?R.ends:[])};""")
rep("sid=sel&&sel.type==='station'?sel.id:-1;","ring=new Set(!sel?[]:sel.type==='station'?[sel.id]:sel.type==='route'?route.stops.filter(v=>v!=null):[]);")
rep("const on=stationOn(i)&&(i===sid||inPlan&&k>=plan.dot[i]),lab=on&&(i===sid||k>=plan.at[i]);","const must=ring.has(i),on=must||(R?inPlan:stationOn(i)&&inPlan&&k>=plan.dot[i]),lab=on&&(must||k>=plan.at[i]);")
rep("if(sid===i){","if(ring.has(i)){")
rep("function planLabels(focus){","function planLabels(only,first){")
rep("  const only=focus>=0?new Set(segs.filter(s=>s.line===focus).flatMap(s=>s.stops)):null;\n","  const order=[...first,...ST.keys()].filter((v,n,l)=>n>=first.length||l.indexOf(v)===n),lead=new Set(first);\n")
rep("  for(let i=0;i<ST.length;i++){\n    if(!ST[i][0]||only&&!only.has(i))continue;","  for(let n=0;n<order.length;n++){\n    const i=order[n];if(!ST[i][0]||only&&!only.has(i)||n>=first.length&&lead.has(i))continue;")
# --- karta, trasa
i=a.index("function open(q){");j=a.index("// --- ruch kamery")
a=a[:i]+r"""const near=ST.map(()=>[]);  // stacje tuż obok (do 350 m): na mapie trudno w nie trafić, a w trasie można między nimi przejść
{const by=[...ST.keys()].filter(i=>ST[i][0]).sort((p,q)=>ST[p][1]-ST[q][1]);
 by.forEach((p,n)=>{for(let m=n+1;m<by.length&&ST[by[m]][1]-ST[p][1]<.35;m++){const q=by[m],d=Math.hypot(ST[p][1]-ST[q][1],ST[p][2]-ST[q][2]);if(d<.35){near[p].push([q,d]);near[q].push([p,d])}}})}
const status=s=>STATUS[s.st]+(s.note?'. '+esc(NT[s.note]):'');
const kmText=d=>d<10?d.toFixed(1).replace('.',','):String(Math.round(d));
function open(q){
  sel=q;const el=$('card');side();if(!q){el.hidden=true;ask();return}
  let h='<button id="x" aria-label="Zamknij">×</button>';
  if(q.type==='route')h=routeCard();
  else if(q.type==='station'){
    const f=ST[q.id][3],by=new Map();for(const s of stSegs[q.id]){if(!by.has(s.line))by.set(s.line,[]);by.get(s.line).push(s)}
    const kind=f&2?'Przejście graniczne':f&8?'Stacja w budowie':f&1?'Stacja z czynnym peronem'+(f&16?', postój na żądanie':''):'Stacja bez pociągów pasażerskich';
    const going=route.stops.some(v=>v!=null);
    h+=`<h2>${esc(ST[q.id][0])}</h2><p>${kind}${f&4?'. Położenie przybliżone':''}</p><div class="act">${going?`<button class="main" data-add="${q.id}">Dodaj do trasy</button><button data-back="1">Wróć do trasy</button>`:`<button class="main" data-from="${q.id}">Trasa stąd</button><button data-to="${q.id}">Trasa tutaj</button>`}</div>`;
    if(near[q.id].length)h+=`<p>Tuż obok:</p><div class="act">${near[q.id].sort((p,r)=>p[1]-r[1]).map(([i])=>`<button data-st="${i}">${esc(ST[i][0])}</button>`).join('')}</div>`;
    h+='<ul>';
    for(const[l,ss]of by)h+=`<li><button data-line="${l}">${badge(l)}<span>${esc(LN[l][1])}</span></button>${ss.map(s=>`<p>${ss.length>1?between(s)+': '+status(s):status(s)}</p>`).join('')}</li>`;
    h+='</ul>';
  }else{
    const ss=segs.filter(s=>s.line===q.id),L=LN[q.id];
    h+=`<h2>${L[0]?(isNaN(L[0])?esc(L[0]):'Linia '+esc(L[0])):L[4]?'Kolej wąskotorowa':'Linia poza wykazem PLK'}</h2><p>${esc(L[1])}, ok. ${L[3]} km na mapie</p><ul>`;
    for(const s of ss)h+=`<li><button data-seg="${segs.indexOf(s)}">${between(s)}</button><p>${status(s)}</p></li>`;
    h+='</ul>';
  }
  el.innerHTML=h;el.hidden=!h;el.scrollTop=0;ask();
}
$('card').addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(b.id==='x'){open(null);cv.focus()}
  else if(d.from!=null)startRoute([+d.from,null]);
  else if(d.to!=null)startRoute([null,+d.to]);
  else if(d.add!=null){const e=route.stops.indexOf(null);if(e>=0)route.stops[e]=+d.add;else route.stops.push(+d.add);showRoute(true)}
  else if(d.back)showRoute(true);
  else if(d.st!=null){open({type:'station',id:+d.st});fly(Math.max(k,60),ST[+d.st][1],ST[+d.st][2])}
  else if(d.line!=null)open({type:'line',id:+d.line});
  else if(d.seg)frame(segs[+d.seg].box);
});

// --- trasa po torach
// Szukamy najkrótszej drogi po torach, po których jeżdżą pociągi. Ostry zawrót na stacji kosztuje jak 12 km, żeby trasa nie skakała tam i z powrotem.
const route={stops:[null,null],result:null};
const runs=s=>s.st==='a'||s.st==='r'&&/^Pociągi kursują/.test(NT[s.note]);
let net=null;
function buildNet(){
  net=ST.map(()=>[]);const E=new Map();
  for(const s of segs)s.path.forEach((v,i)=>{if(!i)return;const u=s.path[i-1],key=Math.min(u,v)*1e4+Math.max(u,v);if(!E.has(key))E.set(key,[]);E.get(key).push(s)});
  for(const[key,ss]of E){
    const u=Math.floor(key/1e4),v=key%1e4,p=shape.get(key);let len=0;for(let i=1;i<p.length;i++)len+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);
    const dir=q=>{const e=q.find(t=>Math.hypot(t[0]-q[0][0],t[1]-q[0][1])>.4)||q[q.length-1],d=Math.hypot(e[0]-q[0][0],e[1]-q[0][1])||1;return[(e[0]-q[0][0])/d,(e[1]-q[0][1])/d]};
    const a=dir(p),b=dir([...p].reverse()),ok=ss.some(runs),use=ok?ss.filter(runs):ss;
    net[u].push({to:v,len,ok,use,key,out:a,back:b});net[v].push({to:u,len,ok,use,key,out:b,back:a});
  }
  near.forEach((l,u)=>{for(const[v,d]of l)net[u].push({to:v,len:d,ok:true,walk:true,use:[],out:null,back:null})});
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
      if(!e.ok&&!all)continue;let c=x.c+(e.walk?6+e.len:e.ok?e.len:e.len*4);
      if(x.e&&x.e.back&&e.out){const t=x.e.back[0]*e.out[0]+x.e.back[1]*e.out[1];if(t>.5)c+=12} // tory wychodzą w tę samą stronę = zawrót
      put({c,v:e.to,e,from:x});
    }
  }
  return null;
}
// łączymy kolejne odcinki w jak najdłuższe fragmenty jednej linii
function group(path){
  const out=[];
  for(let i=0;i<path.length;){
    const p=path[i];if(p.e.walk){out.push({walk:true,km:p.e.len,ids:[p.u,p.v],edges:[]});i++;continue}
    let pick=null,n=0;for(const s of p.e.use){let j=i;while(j<path.length&&!path[j].e.walk&&path[j].e.ok===p.e.ok&&path[j].e.use.some(t=>t.line===s.line))j++;if(j-i>n){n=j-i;pick=s}}
    const part=path.slice(i,i+n),bad=p.e.ok?null:pick;
    out.push({line:pick.line,bad,ids:[p.u,...part.map(q=>q.v)],edges:part,km:part.reduce((t,q)=>t+q.e.len,0),
      stop:v=>part.some(q=>(q.u===v||q.v===v)&&q.e.use.some(s=>s.line===pick.line&&s.stops.includes(v)))});i+=n;
  }
  return out;
}
function solve(){
  const st=route.stops.filter(v=>v!=null);route.result=null;route.fail=null;if(st.length<2||route.stops.includes(null))return;
  const legs=[],set=new Set(st);
  for(let i=1;i<st.length;i++){
    if(st[i]===st[i-1]){legs.push({a:st[i-1],b:st[i],parts:[],km:0});continue}
    let p=find(st[i-1],st[i],false),closed=false;if(!p){p=find(st[i-1],st[i],true);closed=!!p}
    if(!p){route.fail=[st[i-1],st[i]];return}
    const parts=group(p);for(const g of parts)for(const v of g.ids)if(ST[v][0]&&(ST[v][3]&1||g.bad))set.add(v);
    legs.push({a:st[i-1],b:st[i],parts,closed,km:parts.reduce((t,g)=>t+g.km,0)});
  }
  route.result={legs,set,ends:[...new Set(st)],km:legs.reduce((t,l)=>t+l.km,0)};
}
function drawRoute(R,w){
  const runs=[];
  for(const l of R.legs)for(const g of l.parts){
    const pts=[];if(g.walk)pts.push(...g.ids.map(v=>[X(ST[v][1]),Y(ST[v][2])]));
    else for(const q of g.edges){let p=shape.get(q.e.key).filter(t=>t[2]*k>=.45);if(q.u>q.v)p=[...p].reverse();for(const t of p)pts.push([X(t[0]),Y(t[1])])}
    runs.push([g,pts]);
  }
  c.globalAlpha=1;c.lineCap=c.lineJoin='round';const W2=Math.max(4,w*1.5);
  for(const[,p]of runs){c.strokeStyle=theme.bg;c.lineWidth=W2+4;trace(p);c.stroke()}
  for(const[g,p]of runs){
    c.strokeStyle=g.walk?theme.ring:gray?(theme===THEMES.dark?'#6f8dff':'#2456E6'):LN[g.line][2];c.lineWidth=g.walk?3:W2;
    if(g.walk){c.setLineDash([.1,7])}else if(g.bad){c.lineCap='butt';c.setLineDash([W2*1.6,W2])}
    trace(p);c.stroke();c.setLineDash([]);c.lineCap='round';
  }
}
const stopsText=n=>n===1?'1 stacja':n+(n%10>1&&n%10<5&&(n%100<10||n%100>20)?' stacje':' stacji');
function routeCard(){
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
      h+=`<li style="--c:${gray?'var(--demo)':LN[g.line][2]}"><button data-line="${g.line}">${badge(g.line)}<span>${esc(ST[named[0]][0])} – ${esc(ST[named[named.length-1]][0])}</span></button><p>${kmText(g.km)} km${g.bad?'. '+status(g.bad):''}</p>${mid.length>2?`<details><summary>${stopsText(mid.length)} po drodze</summary>${mid.map(v=>`<button data-st="${v}">${esc(ST[v][0])}</button>`).join('')}</details>`:''}</li>`;
    });
    h+='</ol>';
  });
  return h;
}
function startRoute(stops){route.stops=stops;showRoute(true);const e=stops.indexOf(null);if(e>=0){const f=$('stop-'+e);if(f)f.focus()}}
function showRoute(move){solve();open({type:'route'});const R=route.result;if(R&&move){const b=[1e9,1e9,-1e9,-1e9];for(const l of R.legs)for(const g of l.parts)for(const v of g.ids){b[0]=Math.min(b[0],ST[v][1]);b[1]=Math.min(b[1],ST[v][2]);b[2]=Math.max(b[2],ST[v][1]);b[3]=Math.max(b[3],ST[v][2])}if(b[0]<1e9)frame(b)}}
function closeRoute(){route.stops=[null,null];route.result=route.fail=null;open(null)}
"""+a[j:]
i=a.index("const frame=b=>");j=a.index("function zoomAt(")
a=a[:i]+"""// wolne miejsce na mapie: bez panelu po lewej, a na telefonie bez pola u góry i karty u dołu
function room(){const wide=W>700;return wide?[356,40,90,60]:[24,$('top').offsetHeight+36,24,$('card').hidden?90:Math.min(H*.45,$('card').offsetHeight)+24]}
function frame(b){const[l,t,r,d]=room(),n=Math.max(kMin,Math.min((W-l-r)/Math.max(3,b[2]-b[0]),(H-t-d)/Math.max(3,b[3]-b[1]),18));fly(n,(b[0]+b[2])/2-(l-r)/2/n,(b[1]+b[3])/2-(t-d)/2/n)}
"""+a[j:]
# --- kliknięcia na mapie
rep("&&moved<6)open(pick(e.clientX,e.clientY,e.pointerType==='touch'))","&&moved<6)tap(pick(e.clientX,e.clientY,e.pointerType==='touch'))")
rep("const up=e=>{","""function tap(q){
  const inRoute=sel&&sel.type==='route',e=route.stops.indexOf(null);
  if(inRoute&&e>=0){if(q&&q.type==='station')setStop(slot>=0&&route.stops[slot]==null?slot:e,q.id);return} // kliknięta stacja trafia do pustego pola
  if(inRoute&&(!q||q.type==='line'))return;
  if(!q&&route.result){showRoute(false);return}
  open(q);
}
const up=e=>{""")
# --- wyszukiwarka i pola trasy
i=a.index("$('q').addEventListener('input'");j=a.index("// --- legenda = filtry")
a=a[:i]+r"""let slot=-1; // które pole trasy jest wypełniane; -1 = zwykłe szukanie
function suggest(text,lines){
  const v=fold(text.trim());if(!v)return'';
  const ls=lines?LN.map((l,i)=>[l,i]).filter(([l])=>l[0]&&fold(l[0])===v.replace(/^linia\s+/,'')).slice(0,2):[];
  const words=v.split(/\s+/),a=idx.filter(s=>s[0].startsWith(v)),b=idx.filter(s=>!s[0].startsWith(v)&&words.every(t=>s[0].includes(t))),f=[...a,...b].slice(0,8);
  return ls.map(([l,i])=>`<li><button data-line="${i}">${badge(i)}<span>${esc(l[1])}</span></button></li>`).join('')+f.map(([,i])=>`<li><button data-st="${i}"><span>${esc(ST[i][0])}</span>${ST[i][3]&1?'':'<small>bez pociągów</small>'}</button></li>`).join('')||`<li><p>Nie ma takiej stacji${lines?' ani linii':''} na mapie.</p></li>`;
}
// panel u góry: szukanie albo lista stacji trasy
let sideKey='';
function side(){
  const on=!!sel&&sel.type==='route',key=on?JSON.stringify(route.stops):'';$('find').hidden=on;$('plan').hidden=!on;if(key===sideKey)return;sideKey=key;$('res').innerHTML='';slot=-1;
  if(!on)return;const n=route.stops.length;
  $('stops').innerHTML=route.stops.map((v,i)=>`<li><b>${String.fromCharCode(65+i)}</b><input id="stop-${i}" type="search" autocomplete="off" aria-label="Stacja ${String.fromCharCode(65+i)}" placeholder="${i===0?'Skąd':i===n-1?'Dokąd':'Przez'}" value="${v==null?'':esc(ST[v][0])}">${n>2&&i?`<button data-up="${i}" aria-label="Przesuń wyżej">↑</button>`:''}${n>2?`<button data-del="${i}" aria-label="Usuń stację">×</button>`:''}</li>`).join('');
  $('more').hidden=n>=10||route.stops.includes(null);
}
function setStop(i,v){
  route.stops[i]=v;const e=route.stops.indexOf(null);showRoute(true);
  if(e>=0){const f=$('stop-'+e);if(f)f.focus()}else if(document.activeElement)document.activeElement.blur();
}
$('stops').addEventListener('focusin',e=>{const m=/^stop-(\d+)$/.exec(e.target.id);if(m){slot=+m[1];e.target.select()}});
$('stops').addEventListener('input',e=>{$('res').innerHTML=suggest(e.target.value,false)});
$('stops').addEventListener('focusout',e=>{const i=slot;setTimeout(()=>{if(!$('top').contains(document.activeElement)){$('res').innerHTML='';const f=$('stop-'+i);if(f&&i>=0&&route.stops[i]!=null)f.value=ST[route.stops[i]][0]}},200)});
$('stops').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const s=route.stops;if(b.dataset.del)s.splice(+b.dataset.del,1);else{const i=+b.dataset.up;[s[i-1],s[i]]=[s[i],s[i-1]]}showRoute(true)});
$('more').onclick=()=>{route.stops.push(null);showRoute(false);$('stop-'+(route.stops.length-1)).focus()};
$('turn').onclick=()=>{route.stops.reverse();showRoute(true)};
$('end').onclick=()=>{closeRoute();cv.focus()};
$('begin').onclick=()=>startRoute([null,null]);
$('q').addEventListener('focus',()=>{slot=-1});
$('q').addEventListener('input',()=>{$('res').innerHTML=suggest($('q').value,true)});
function go(b){
  if(b.dataset.st&&slot>=0&&sel&&sel.type==='route'){setStop(slot,+b.dataset.st);return}
  if(b.dataset.line){const id=+b.dataset.line,bs=segs.filter(s=>s.line===id).map(s=>s.box);open({type:'line',id});frame([Math.min(...bs.map(q=>q[0])),Math.min(...bs.map(q=>q[1])),Math.max(...bs.map(q=>q[2])),Math.max(...bs.map(q=>q[3]))])}
  else{const i=+b.dataset.st;open({type:'station',id:i});fly(Math.max(k,kFit*9),ST[i][1],ST[i][2])}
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
"""+a[j:]
rep("if(innerWidth<900||innerHeight<620)$('leg').open=false;\n","")
rep("l=wide?290:0","l=wide?150:0")
# --- stan po podmianie strony
assert a.rstrip().endswith('}');a=a.rstrip()[:-1]+"""// nowa wersja strony odtwarza widok i trasę
const hot=self.claude&&self.claude.hot;
if(hot&&hot.snapshot)hot.snapshot(()=>({v:1,names:route.stops.map(v=>v==null?null:ST[v][0]),on:!!sel&&sel.type==='route',cam:[k/kFit,(W/2-tx)/k,(H/2-ty)/k],show:{...show},q:$('q').value}));
const restore=d=>{
  if(!d||d.v!==1)return;for(const s in STATUS)if(d.show&&d.show[s]===false){show[s]=false;$('s-'+s).checked=false}
  if(d.q)$('q').value=d.q;if(d.on){route.stops=d.names.map(n=>{const i=n==null?-1:ST.findIndex(s=>s[0]===n);return i<0?null:i});showRoute(false)}
  if(d.cam){k=Math.max(kMin,Math.min(kMax,d.cam[0]*kFit));tx=W/2-d.cam[1]*k;ty=H/2-d.cam[2]*k}ask();
};
if(hot&&hot.ready)hot.ready(restore);else if(hot)restore(hot.data);
}
"""
open(D+'app.js','w').write(a)
h=open(D+'index.html').read()
def r2(o,n):
    global h
    assert h.count(o)==1,(h.count(o),o[:80]);h=h.replace(o,n)
h=re.sub(r'<script type="module">.*?</script>\n','',h,flags=re.S)
h=re.sub(r'<div class="box" id="top">.*?</ul></div>\n','''<div id="side"><div class="box" id="top">
<div id="find"><h1>Kolejowa mapa Polski</h1><div class="row"><input id="q" type="search" placeholder="Szukaj stacji lub linii" aria-label="Szukaj stacji lub numeru linii" autocomplete="off"><button id="begin" type="button">Trasa</button></div></div>
<div id="plan" hidden><div class="row head"><h2>Trasa</h2><button id="turn" type="button">Odwróć</button><button id="end" type="button" aria-label="Zamknij trasę">×</button></div><ol id="stops"></ol><button id="more" type="button">+ Dodaj kolejną stację</button></div>
<ul id="res"></ul></div>
<div class="box" id="card" role="region" aria-label="Szczegóły" hidden></div></div>
''',h,flags=re.S)
r2('<div class="box" id="card" role="region" aria-label="Szczegóły" hidden></div>\n<div class="box" id="opts">','<div class="box" id="opts">')
r2('id="leg" open>','id="leg">')
r2('<div class="box" id="opts">','<p id="by">© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>, PKP PLK, Overture Maps</p>\n<div class="box" id="opts">')
i=h.index('#top{');j=h.index('#res{list')
h=h[:i]+'''#side{position:fixed;top:12px;left:12px;width:332px;max-height:calc(100% - 48px);display:flex;flex-direction:column;gap:8px;pointer-events:none}
#side>.box{position:relative;pointer-events:auto}#top{flex:none}
[hidden]{display:none!important}
h1{font-size:20px;line-height:1.1;margin:0;padding:12px 14px 8px;font-weight:700}
.row{display:flex;align-items:center;border-top:1px solid var(--rule)}.head{border:0}
.row input{flex:1}.row button,#more{height:44px;padding:0 14px;border:0;background:none;color:var(--blue);font-weight:600;cursor:pointer;flex:none}
.row button:hover,#more:hover,#stops button:hover{background:var(--hover)}
#end{font-size:22px;color:var(--ink);font-weight:400;width:44px;padding:0}
#plan h2{flex:1;margin:0;padding-left:14px;font-size:20px}
input[type=search]{height:44px;border:0;background:none;padding:0 14px;-webkit-appearance:none;appearance:none}
input::placeholder{color:var(--soft);opacity:1}
#stops{list-style:none;margin:0;padding:0 8px;display:grid;gap:6px}
#stops li{display:flex;align-items:center;gap:6px}
#stops b{flex:none;width:24px;height:24px;border:3px solid var(--ink);border-radius:50%;font-size:12px;line-height:18px;text-align:center}
#stops input{flex:1;border:1px solid var(--rule);border-radius:4px;padding:0 10px}
#stops button{flex:none;width:36px;height:44px;border:0;background:none;font-size:18px;cursor:pointer}
#more{width:100%;text-align:left}#more[hidden]+*{margin:0}#stops{margin-bottom:8px}
'''+h[j:]
i=h.index('#card{top');j=h.index('#card h2{')
h=h[:i]+'''#card{flex:0 1 auto;min-height:0;overflow:auto;padding:12px 14px 14px}
.act{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.act button{min-height:40px;padding:4px 14px;border:1px solid var(--rule);border-radius:20px;background:none;cursor:pointer;font-weight:600;color:var(--blue)}
.act button:hover{background:var(--hover)}.act .main{background:var(--blue);border-color:var(--blue);color:var(--card)}.act .main:hover{background:var(--blue);opacity:.9}
#card h3{margin:16px 0 0;font-size:16px;line-height:1.25}
#card .warn{color:var(--ink);font-weight:600}
.way{list-style:none;margin:10px 0 0;padding:0}
#card .way li{border:0;padding:0 0 14px 16px;border-left:6px solid var(--c)}#card .way .walk{border-left:4px dotted var(--soft);margin-left:1px;padding-top:6px}
.way details{margin-top:2px}#card .way summary{padding:6px 0;min-height:0;font-size:14px;color:var(--blue)}
.way details button{display:block;width:100%;min-height:36px;padding:4px 8px;border:0;background:none;text-align:left;cursor:pointer}.way details button:hover{background:var(--hover)}
#by{position:fixed;left:14px;bottom:8px;margin:0;font-size:13px;color:var(--soft);z-index:0}#by a{color:inherit}
'''+h[j:]
h=h.replace("#card[hidden]{display:none}\n","")
r2("#leg{left:12px;bottom:12px;width:min(272px,calc(100vw - 80px))}","#leg{right:68px;bottom:64px;width:272px}#res small{margin-left:auto;color:var(--soft);font-size:13px}")
r2("#card{top:auto;bottom:0;left:0;right:0;width:auto;max-height:45%;border-radius:8px 8px 0 0;z-index:2}#leg{width:min(256px,calc(100vw - 80px))}","#side{right:12px;width:auto;max-height:none}#side>#card{position:fixed;bottom:0;left:0;right:0;max-height:45%;border-radius:8px 8px 0 0;z-index:2}#leg{right:auto;left:12px;bottom:12px;width:min(256px,calc(100vw - 80px))}#by{display:none}")
r2("#fps{top:112px;left:12px;","#fps{top:12px;right:12px;")
h=h.replace("Można szukać stacji i linii oraz","Można szukać stacji i linii, wyznaczyć trasę po torach przez kilka stacji oraz")
open(D+'index.html','w').write(h)
