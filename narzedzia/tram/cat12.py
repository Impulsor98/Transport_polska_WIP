# --- tryby mapy: „Pociągi na żywo” i „Moje trasy”
rep("const colour=l=>gray&&","function inMode(){return!!sel&&(sel.type==='live'||sel.type==='mine')}\nfunction modeShows(i){const f=ST[i][3];return!(f&1184)&&(sel.type==='live'||!(f&64)&&(MINE.woj<0||wojOf(i)===MINE.woj))&&!!(f&3)}\nconst colour=l=>inMode()?theme.gray:gray&&")
rep("m=e.length>1&&!gray?","m=e.length>1&&!gray&&!inMode()?")
rep("  const o=[];\n  for(const st of['u','r','a','b'])if(show[st])for(const s of segs){","  const o=[],md=inMode(),mine=md&&sel.type==='mine';\n  for(const st of md?['r','a']:['u','r','a','b'])if(md||show[st])for(const s of segs){\n    if(mine&&LN[s.line][4]==='m')continue;")
rep("nk=[faded,reaching()?REACH.key:'',","FA=inMode()?.5:.22,nk=[faded,inMode()?sel.type+(sel.type==='mine'?MINE.ver:''):'',reaching()?REACH.key:'',")
rep("al=q=>faded?.22:","al=q=>faded?FA:")
rep("drawLines(l,w,faded?.22:0);","drawLines(l,inMode()?w*.8:w,faded?FA:0);")
rep("    const tl=focus>=0&&LN[focus][4]==='t';drawTrams(","    const tl=focus>=0&&LN[focus][4]==='t';if(!inMode())drawTrams(")
rep("for(const[q,p]of l)if(q.st==='r'){","if(!inMode())for(const[q,p]of l)if(q.st==='r'){")
rep("if(reaching())drawReach(mx,my,w);","if(reaching())drawReach(mx,my,w);if(inMode()&&sel.type==='mine'){drawMine(mx,my,w);if(MINE.woj>=0)drawWoj(mx,my)}")
rep("drawNet(!!R||reaching(),focus);","drawNet(!!R||reaching()||inMode(),focus);")
rep("  if(R)drawRoute(R,w);\n","  if(R)drawRoute(R,w);const live=inMode()&&sel.type==='live';if(live&&LIVE.hl)drawRoute(LIVE.hl,w);\n")
rep(":sel.type==='route'?route.stops.filter(v=>v!=null):[]);",":sel.type==='route'?route.stops.filter(v=>v!=null):sel.type==='mine'&&MINE.from!=null?[MINE.from]:[]);")
rep("stationOn(i)&&inPlan&&k>=plan.dot[i]&&(!reaching()","(inMode()?modeShows(i):stationOn(i))&&inPlan&&k>=plan.dot[i]&&(!reaching()")
rep("c.globalAlpha=dotA[i];c.beginPath();c.arc(x,y,r,0,7);\n","c.globalAlpha=dotA[i];c.beginPath();c.arc(x,y,live?r*.6:r,0,7);\n")
rep("  labels=[];const named=","  if(live)drawLive();\n  labels=[];const named=")
rep("  if(reaching())return null;","  if(reaching())return null;if(inMode()&&sel.type==='live')return pickLive(x,y,touch?22:14);")
rep("for(const[s,p]of drawnSegs||netSegs(0,0,lineW()))","if(inMode())return null;\n  for(const[s,p]of drawnSegs||netSegs(0,0,lineW()))")
rep("  if(reaching())return;\n","  if(reaching())return;if(inMode()){if(sel.type==='live')chooseLive(q);else if(q)minePoint(q.id);return}\n")
rep("if(reaching())leaveReach();else open(null)}","if(reaching())leaveReach();else if(inMode())leaveMode();else open(null)}")
rep("function room(){","function room(){if(inMode())return W>700?[380,60,90,60]:[24,$('mbox').offsetHeight+36,24,60];")
rep("if(reaching()){solveReach(sel.id);showReach()}","if(reaching()){solveReach(sel.id);showReach()}if(inMode()){if(sel.type==='live')liveStep();else mineDraw()}")
rep("  if(!T)return;syncWhen();if(!sel)return;","  if(!T)return;syncWhen();if(!sel||inMode())return;")
rep("  return h+validity();\n}\nconst stopRows","  if(R.legs.some(l=>l.parts.some(railPart)))h+='<div class=\"act\"><button data-mine=\"1\">Dodaj do moich tras</button></div>';\n  return h+validity();\n}\nconst stopRows")
rep("  else if(d.back)showRoute(true);\n","  else if(d.back)showRoute(true);\n  else if(d.mine){if(!b.disabled){mineFromRoute(route.result);b.disabled=true;b.textContent='Dodano do moich tras'}}\n")
rep("$('begin').onclick=","""// --- tryb: pociągi na żywo. Pozycja wynika z rozkładu: między postojami pociąg jedzie równo po torze.
const LIVE={T:null,rail:[],day:new Map(),b:null,list:[],pts:[],pick:null,hl:null,only:null,own:false,fast:false,base:0,p0:0,timer:0,min:null};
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
  if(LIVE.T!==T){LIVE.T=T;LIVE.b=null;LIVE.rail=[];const Q=T.trip;for(let i=0;i<Q.run.length;i++){const g=T.poc[Q.run[i].g];if(!g[2]&&!['TRAM','BUS','FLIX'].includes(T.ag[g[0]][0]))LIVE.rail.push(i)}}
  const b=Math.floor(t/2);if(LIVE.b===b)return LIVE.list;LIVE.b=b;LIVE.list=[];const Q=T.trip,t0=2*b,t1=t0+2;
  for(let d=dayOf(t)-2;d<=dayOf(t);d++){const rd=realDay(d);for(const i of LIVE.rail){if(!(Q.mask[i]>>>rd&1))continue;const r=Q.run[i],s=1440*d+Q.st[i];if(s<=t1&&s+r.arr[r.arr.length-1]>=t0)LIVE.list.push({i,d,s,r,h:0})}}
  return LIVE.list;
}
// gdzie jest pociąg: [x, y, kąt] albo null, gdy nie jedzie lub jest już za granicą; q.h = numer postoju za nim, q.go = czy jedzie
function livePos(q,t){
  const r=q.r,x=t-q.s,n=r.S.hops.length;if(x<0||x>=r.arr[n])return null;
  if(x<r.arr[q.h])q.h=0;while(q.h<n-1&&x>=r.arr[q.h+1])q.h++;
  const o=hopLine(r.S.hops[q.h]),L=o.L,all=L[L.length-1],a=r.dep[q.h],m=r.arr[q.h+1]-a;q.go=x>=a;
  const l=q.go&&m>0?all*(x-a)/m:0;let lo=0,hi=L.length-1;while(hi-lo>1){const c=lo+hi>>1;if(L[c]<=l)lo=c;else hi=c}
  if(o.off[hi])return null;const u=o.p[lo],v=o.p[hi],f=L[hi]>L[lo]?(l-L[lo])/(L[hi]-L[lo]):0;
  return[u[0]+(v[0]-u[0])*f,u[1]+(v[1]-u[1])*f,Math.atan2(v[1]-u[1],v[0]-u[0])];
}
const isLive=q=>LIVE.pick&&q.i===LIVE.pick.i&&q.d===LIVE.pick.d;
function drawLive(){
  LIVE.pts=[];if(!T)return;const t=liveNow(),R=Math.max(3.4,Math.min(6.5,2.6+k*.09)),len=k<7?0:Math.min(11,2+k*.12),dark=theme===THEMES.dark;let own=null;
  c.globalAlpha=1;c.strokeStyle=theme.bg;
  const one=(q,p,x,y,big)=>{const g=T.poc[q.r.g],col=colAg(g),r=big?R+2:R,l=big&&len?len+2:len;c.beginPath();
    if(l){const dx=Math.cos(p[2])*l,dy=Math.sin(p[2])*l;c.lineCap='round';c.moveTo(x-dx,y-dy);c.lineTo(x+dx,y+dy);c.strokeStyle=big?theme.ink:theme.bg;c.lineWidth=2*r+3;c.stroke();c.strokeStyle=dark&&onDark[col]||col;c.lineWidth=2*r;c.stroke()}
    else{c.arc(x,y,r,0,7);c.fillStyle=dark&&onDark[col]||col;c.strokeStyle=big?theme.ink:theme.bg;c.lineWidth=big?3:2;c.stroke();c.fill()}};
  for(const q of liveList(t)){
    const g=T.poc[q.r.g];if(T.ag[g[0]][0]==='METRO'&&k<14&&!isLive(q)||LIVE.only&&liveKind(g)!==LIVE.only&&!isLive(q))continue;
    const p=livePos(q,t);if(!p)continue;const x=X(p[0]),y=Y(p[1]);if(x<-30||y<-30||x>W+30||y>H+30)continue;
    LIVE.pts.push([q,x,y]);if(isLive(q))own=[q,p,x,y];else one(q,p,x,y,false);
  }
  if(own)one(...own,true);
}
function pickLive(x,y,m){let b=null;for(const[q,px,py]of LIVE.pts){const d=Math.hypot(px-x,py-y);if(d<m){m=d;b={type:'train',i:q.i,d:q.d}}}return b}
function chooseLive(q){
  LIVE.pick=q;LIVE.hl=null;if(!q)$('tq').value='';
  if(q){const r=T.trip.run[q.i],g=T.poc[r.g],edges=[];for(const h of r.S.hops)T.path(h).forEach((v,n,l)=>{if(n)edges.push({key:edgeKey(l[n-1],v),u:l[n-1],v})});LIVE.hl={legs:[{parts:[{g,col:colAg(g),edges,ids:[]}]}]}}
  liveInfo();ask();
}
function liveInfo(){
  if(!T){$('ln').textContent='Wczytuję rozkład…';return}
  const t=liveNow(),by=new Map();let n=0;for(const q of liveList(t)){if(!livePos(q,t))continue;const g=T.poc[q.r.g],kd=liveKind(g),e=by.get(kd)||{n:0,g};e.n++;by.set(kd,e);if(T.ag[g[0]][0]!=='METRO')n++}
  $('ln').textContent=`${n} ${n%10>1&&n%10<5&&(n%100<10||n%100>20)?'pociągi':'pociągów'} w trasie. Pozycje z rozkładu, bez opóźnień.`;
  const foc=document.activeElement&&document.activeElement.dataset.only;
  $('lk').innerHTML=[...by].sort((a,b)=>b[1].n-a[1].n).map(([kd,e])=>`<button type="button" data-only="${esc(kd)}" aria-pressed="${LIVE.only===kd}"><i style="background:${cssCol(colAg(e.g))}"></i><span>${esc(kd)}</span><small>${e.n}</small></button>`).join('');
  if(foc){const f=[...$('lk').children].find(b=>b.dataset.only===foc);if(f)f.focus()}
  const P=LIVE.pick,el=$('lt');el.hidden=!P;if(!P){el.innerHTML='';return}
  const r=T.trip.run[P.i],g=T.poc[r.g],q={i:P.i,d:P.d,s:1440*P.d+T.trip.st[P.i],r,h:0},x=t-q.s,S=r.S.st,N=S.length-1,no=T.naz[T.trip.nm[P.i]];livePos(q,t);
  const at=x<0?`Rusza o ${hm(q.s)}`:x>=r.arr[N]?`Dojechał o ${hm(q.s+r.arr[N])}`:q.go?`Następna stacja: ${esc(ST[S[q.h+1]][0])}, ${hm(q.s+r.arr[q.h+1])}`:`Stoi na stacji ${esc(ST[S[q.h]][0])}, odjazd ${hm(q.s+r.dep[q.h])}`;
  const open_=el.querySelector('details')&&el.querySelector('details').open,sc=el.querySelector('ol')?el.querySelector('ol').scrollTop:0;
  el.innerHTML=`<div class="leg">${pill(g[1]||T.ag[g[0]][0],colAg(g))}<b>${esc(ST[S[0]][0])} – ${esc(ST[S[N]][0])}</b></div><p>${esc(trainName(g))}${no?' '+esc(no):''}</p><p class="nx">${at}</p><details${open_?' open':''}><summary>Wszystkie stacje (${S.length})</summary><ol tabindex="0">${S.map((v,n)=>`<li${x>=r.dep[n]||n===N&&x>=r.arr[n]?' class="was"':''}><span>${esc(ST[v][0])}</span><time>${hm(q.s+(n?r.arr[n]:0))}</time></li>`).join('')}</ol></details>`;
  if(sc)el.querySelector('ol').scrollTop=sc;
}
// odświeżamy tak często, żeby pociąg przesuwał się najwyżej o około pół piksela
function liveStep(){
  clearTimeout(LIVE.timer);if(!sel||sel.type!=='live')return;
  if(!document.hidden){const t=T?liveNow():0,m=Math.floor(t);if(T)$('mc').textContent=(LIVE.own&&dayName(t)?dayName(t)+', ':'')+hm(m);if(m!==LIVE.min){LIVE.min=m;if(T)liveHour(m);if(!LIVE.fast||m%3===0||!LIVE.pick)liveInfo()}ask()}
  LIVE.timer=setTimeout(liveStep,Math.max(33,Math.min(1000,(LIVE.fast?200:12500)/k)));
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
function trainGo(b){
  const q={type:'train',i:+b.dataset.i,d:+b.dataset.d},r=T.trip.run[q.i];$('tq').value=T.naz[T.trip.nm[q.i]];$('tr').innerHTML='';$('tq').blur();chooseLive(q);
  const p=livePos({r,s:1440*q.d+T.trip.st[q.i],h:0},liveNow());
  if(p){const n=Math.max(k,12),[l,t,rr,b]=room();fly(n,p[0]-(l-rr)/2/n,p[1]-(t-b)/2/n)}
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
  if(route.stops.some(v=>v!=null))closeRoute();open(null);$('res').innerHTML='';sel={type};root.classList.add('inmode');$('mbox').hidden=false;$('live').hidden=type!=='live';$('mine').hidden=type!=='mine';$('mt').textContent=type==='live'?'Pociągi na żywo':'Moje trasy';$('mc').textContent='';
  if(type==='live'){LIVE.pick=LIVE.hl=null;LIVE.only=null;$('lt').hidden=true;$('lw').open=false;LIVE.own=LIVE.fast=false;LIVE.min=null;liveMark();findPlace();$('ts').hidden=false;$('tq').value='';$('tr').innerHTML='';liveStep()}else{MINE.from=null;MINE.woj=-1;$('md').open=$('mo').open=false;mineLoad();mineDraw()}
  $('mb').focus({preventScroll:true});if(k<kFit*1.25)frame(EXT);ask();
}
function leaveMode(){const b=sel.type==='live'?'go-live':'go-mine';clearTimeout(LIVE.timer);LIVE.hl=null;$('ts').hidden=true;sel=null;root.classList.remove('inmode');$('mbox').hidden=true;$('mr').innerHTML='';open(null);$(b).focus({preventScroll:true})}
$('go-live').onclick=()=>enterMode('live');$('go-mine').onclick=()=>enterMode('mine');$('mb').onclick=leaveMode;
$('mbox').addEventListener('keydown',e=>{if(e.key==='Escape'){if(e.target.id==='mq'&&e.target.value){e.target.value='';$('mr').innerHTML=''}else leaveMode()}});
// --- tryb: moje trasy. Przejazd = {id,a,b,p,c}; p to punkty toru w setkach metrów (x,y;x,y|...), żeby przetrwał zmianę numerów stacji.
const MINE={list:[],from:null,ver:0,db:null,col:null,gone:null,ask:false,state:'',dead:new Set(),cache:new Map(),alt:new Map(),total:0,set:new Map(),woj:-1};
{const d=store('mapa-przejazdy');if(d)try{MINE.list=JSON.parse(d).filter(q=>q&&q.id&&typeof q.p==='string')}catch{MINE.list=[]}}
const railPart=g=>!g.walk&&g.g&&!tramG(g.g)&&!g.g[2]&&!['TRAM','BUS','FLIX','METRO'].includes(T.ag[g.g[0]][0]);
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
  if(T)for(const[x,y,rev]of[[a,b,false],[b,a,true]])for(const[r,i]of T.at[x]){
    if(!r.trips||!railPart({g:T.poc[r.g]}))continue;const j=r.S.st.indexOf(y,i+1);if(j<0)continue;
    const v=[r.S.st[i]];for(let h=i;h<j;h++)v.push(...T.path(r.S.hops[h]).slice(1));if(v.some(n=>ST[n][3]&32))continue;if(rev)v.reverse();const s=v.join();const e=by.get(s)||{v,n:0};e.n+=r.trips.length;by.set(s,e);
  }
  const l=[...by.values()].sort((p,q)=>q.n-p.n).map(e=>e.v),f=find(a,b,false)||find(a,b,true);if(f&&!f.some(e=>e.e.walk||e.e.use.every(s=>LN[s.line][4]==='m')))l.push([a,...f.map(e=>e.v)]);
  const out=[];for(const v of l){const m=new Map();v.forEach((n,i)=>{if(i)m.set(edgeKey(v[i-1],n),edgeLen(v[i-1],n))});let km=0;for(const x of m.values())km+=x;
    if(!out.some(o=>{let s=0;for(const[e,x]of m)if(o.m.has(e))s+=x;return s>.93*Math.max(km,o.km)}))out.push({v,m,km,p:packPath(v)})}
  if(T)MINE.alt.set(id,out);return out;
}
const mineVia=q=>{const P=mineEdges(q).pass,A=ST[P[0]],B=ST[P[P.length-1]],D=P.length?Math.hypot(A[1]-B[1],A[2]-B[2])*.17:0,away=v=>Math.hypot(ST[v][1]-A[1],ST[v][2]-A[2])>D&&Math.hypot(ST[v][1]-B[1],ST[v][2]-B[2])>D,n=[...new Set(mineEdges(q).pass)].filter(v=>ST[v][0]&&ST[v][3]&1&&ST[v][0]!==q.a&&ST[v][0]!==q.b&&away(v)).sort((x,y)=>x-y),o=[],all=mineEdges(q).pass;for(const v of n){if(o.length<2&&!o.some(u=>Math.hypot(ST[u][1]-ST[v][1],ST[u][2]-ST[v][2])<15)&&v<400)o.push(v)}return o.sort((x,y)=>all.indexOf(x)-all.indexOf(y)).map(v=>ST[v][0]).join(', ')};
// województwo: wielokąty, przynależność stacji i podział odcinków toru, gdy przecinają granicę
const WJ=(self.WOJ||[]).map(([name,rs])=>{const R=rs.map(d=>{const p=[];let x=0,y=0;for(let i=0;i<d.length;i+=2){x+=d[i];y+=d[i+1];p.push([x/100,y/100])}return p}),b=[1e9,1e9,-1e9,-1e9];for(const p of R)for(const q of p){b[0]=Math.min(b[0],q[0]);b[1]=Math.min(b[1],q[1]);b[2]=Math.max(b[2],q[0]);b[3]=Math.max(b[3],q[1])}return{name,R,b}});
const inWoj=(w,x,y)=>{if(x<w.b[0]||x>w.b[2]||y<w.b[1]||y>w.b[3])return false;let o=false;for(const p of w.R)for(let i=0,j=p.length-1;i<p.length;j=i++)if(p[i][1]>y!==p[j][1]>y&&x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0])o=!o;return o};
function wojAt(x,y){const i=WJ.findIndex(w=>inWoj(w,x,y));if(i>=0)return i;let b=-1,m=1e9;WJ.forEach((w,n)=>{if(x>w.b[0]-5&&x<w.b[2]+5&&y>w.b[1]-5&&y<w.b[3]+5)for(const p of w.R)for(const q of p){const d=Math.hypot(q[0]-x,q[1]-y);if(d<m){m=d;b=n}}});return b}
const wojS=new Map(),wojOf=i=>{let v=wojS.get(i);if(v==null)wojS.set(i,v=wojAt(ST[i][1],ST[i][2]));return v};
const wojE=new Map();
function edgeWoj(key){ // [[województwo, km], ...]
  let o=wojE.get(key);if(o)return o;const a=Math.floor(key/1e4),b=key%1e4,u=wojOf(a),v=wojOf(b),l=edgeLen(a,b),p=shape.get(key);
  if(u===v||!p)o=[[u,l]];else{const m=new Map();let all=0;for(let i=1;i<p.length;i++){const d=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]),n=Math.max(1,Math.ceil(d));for(let j=0;j<n;j++){const f=(j+.5)/n,w=wojAt(p[i-1][0]+(p[i][0]-p[i-1][0])*f,p[i-1][1]+(p[i][1]-p[i-1][1])*f);m.set(w,(m.get(w)||0)+d/n);all+=d/n}}o=[...m].map(([w,d])=>[w,l*d/(all||1)])}
  wojE.set(key,o);return o;
}
function drawWoj(mx,my){
  const w=WJ[MINE.woj],d=new Path2D();for(const p of w.R){p.forEach((q,i)=>i?d.lineTo(X(q[0]),Y(q[1])):d.moveTo(X(q[0]),Y(q[1])));d.closePath()}
  const out=new Path2D(d);out.rect(-mx-9,-my-9,W+2*mx+18,H+2*my+18);c.globalAlpha=.82;c.fillStyle=theme.bg;c.fill(out,'evenodd');
  c.lineJoin='round';c.strokeStyle=theme.glow;for(const[l,a]of[[22,.05],[14,.06],[8,.08],[4,.12],[1.4,.6]]){c.lineWidth=l;c.globalAlpha=a;c.stroke(d)}c.globalAlpha=1;
}
const wojFrame=()=>{if(MINE.woj>=0){const b=WJ[MINE.woj].b;frame(b)}else frame(EXT)};
$('wj').innerHTML='<option value="-1">Cała Polska</option>'+WJ.map((w,i)=>`<option value="${i}">${esc(w.name)}</option>`).join('');$('wj').hidden=!WJ.length;
$('wj').onchange=()=>{MINE.woj=+$('wj').value;mineDraw();wojFrame()};
function mineSum(){
  if(!MINE.total){if(!net)buildNet();const seen=new Set();for(const l of net)for(const e of l)if(!e.walk&&e.ok&&!seen.has(e.key)&&!e.use.every(s=>['m','z'].includes(LN[s.line][4]))){seen.add(e.key);MINE.total+=edgeLen(Math.floor(e.key/1e4),e.key%1e4)}MINE.on=seen;MINE.wt=WJ.map(()=>0);for(const key of seen)for(const[w,l]of edgeWoj(key))if(w>=0)MINE.wt[w]+=l}
  MINE.set=new Map();let all=0;const st=new Set();for(const q of MINE.list){const e=mineEdges(q);all+=e.km;for(const[key,x]of e.m)MINE.set.set(key,x);for(const v of e.pass)if(ST[v][0]&&ST[v][3]&1)st.add(v)}
  let km=0,on=0;const wk=WJ.map(()=>0),wo=WJ.map(()=>0);for(const[key,x]of MINE.set){km+=x;const q=MINE.on.has(key);if(q)on+=x;for(const[w,l]of edgeWoj(key))if(w>=0){wk[w]+=l;if(q)wo[w]+=l}}MINE.ver++;MINE.wo=wo;MINE.wp=wo.map((v,i)=>MINE.wt[i]?100*v/MINE.wt[i]:0);MINE.tot={all,km,pc:100*on/MINE.total,st:st.size,n:MINE.list.length,wj:wk.filter(v=>v>1).length};const z=MINE.woj;if(z>=0)return{km:wk[z],all:0,pc:MINE.wp[z],st:[...st].filter(v=>wojOf(v)===z).length,of:MINE.wt[z]};return{km,all,pc:100*on/MINE.total,st:st.size};
}
// odznaki: [grupa, [[nazwa, ile jest, ile trzeba, opis postępu], ...]]
function mineGoals(){
  const t=MINE.tot,step=(v,l,u)=>l.map(n=>[`${numPl(n)} ${u(n)}`,v,n,`${numPl(Math.min(v,n))} z ${numPl(n)}`]),pl=(a,b)=>n=>n%10>1&&n%10<5&&(n%100<10||n%100>20)?a:b;
  return[['Kilometry, razem z powtórkami',step(t.all,[100,500,1000,5000,10000,25000],()=>'km')],['Liczba przejazdów',step(t.n,[10,20,50,100,250],pl('przejazdy','przejazdów'))],['Różne stacje na trasie',step(t.st,[100,500,1000],pl('stacje','stacji'))],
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
  const l=R.legs.flatMap(l=>l.parts).filter(railPart),p=[],ends=[];for(const g of l){let run=[g.ids[0]];const put=()=>{if(run.length>1){p.push(packPath(run));ends.push(run[0],run[run.length-1])}};for(const e of g.edges){if((ST[e.u][3]|ST[e.v][3])&32){put();run=[e.v]}else run.push(e.v)}put()}
  if(p.length)mineAdd({a:ST[ends[0]][0]||ST[l[0].ids[0]][0],b:ST[ends[ends.length-1]][0]||'granica',p:p.join('|')});
}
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
      MINE.list=[...have,...wait];mineKeep();if(first&&!(s.metadata&&s.metadata.fromCache)){wait.forEach(minePush);MINE.dead.forEach(mineDrop)}if(sel&&sel.type==='mine')mineDraw();
    },()=>none());
  }catch{none()}
}
function drawMine(mx,my,w){
  const d=new Path2D();for(const key of MINE.set.keys()){const p=shape.get(key);if(!p)continue;d.moveTo(X(p[0][0]),Y(p[0][1]));for(let i=1;i<p.length;i++)if(i===p.length-1||p[i][2]*k>=fine())d.lineTo(X(p[i][0]),Y(p[i][1]))}
  c.lineCap=c.lineJoin='round';c.globalAlpha=1;c.strokeStyle=theme.bg;c.lineWidth=w*1.4+3;c.stroke(d);c.strokeStyle=theme===THEMES.dark?'#35C6FF':'#00A6E8';c.lineWidth=w*1.4;c.stroke(d);
}
const mineFind=t=>{const v=fold(t.trim());if(!v)return'';const words=v.split(/\\s+/),ok=idx.filter(s=>railNode(s[1])&&ST[s[1]][3]&3&&words.every(x=>s[0].includes(x))),l=[...ok.filter(s=>s[0].startsWith(v)),...ok.filter(s=>!s[0].startsWith(v))].slice(0,6);return l.map(([,i])=>`<li><button type="button" data-st="${i}">${esc(ST[i][0])}</button></li>`).join('')||'<li><p>Nie ma takiej stacji kolejowej na mapie.</p></li>'};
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
$('begin').onclick=""")

rep("$('zf').onclick=()=>{halt();fit()};","$('zf').onclick=()=>{halt();if(inMode()&&sel.type==='mine')wojFrame();else if(inMode())frame(EXT);else fit()};")
# --- pełny ekran (przycisk tylko tam, gdzie przeglądarka na to pozwala)
rep("$('begin').onclick=","""const fsOn=()=>document.fullscreenElement||document.webkitFullscreenElement,fsGo=root.requestFullscreen||root.webkitRequestFullscreen;
const fsText=()=>{$('full').textContent=fsOn()?'Zamknij pełny ekran':'Pełny ekran'};
$('full').hidden=!fsGo||!(document.fullscreenEnabled||document.webkitFullscreenEnabled);
$('full').onclick=async()=>{try{if(fsOn())await(document.exitFullscreen||document.webkitExitFullscreen).call(document);else await fsGo.call(root)}catch{$('full').textContent='Pełny ekran zablokowany'}};
for(const e of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(e,fsText);
$('begin').onclick=""")
# --- z trasy z powrotem do okienka stacji, z której ją zaczęto
rep("  else if(d.from!=null)startRoute([+d.from,null]);\n  else if(d.to!=null)startRoute([null,+d.to]);","  else if(d.from!=null||d.to!=null){const s={...sel},y=$('card').scrollTop,cam=[k,(W/2-tx)/k,(H/2-ty)/k];startRoute(d.from!=null?[+d.from,null]:[null,+d.to]);route.home={s,y,cam};homeBtn()}")
rep("function closeRoute(){","const homeBtn=()=>{const h=route.home;$('home').hidden=!h;if(h)$('home').setAttribute('aria-label','Wróć do stacji '+ST[h.s.id][0])};\nfunction closeRoute(){route.home=null;homeBtn();")
rep("$('begin').onclick=","$('home').onclick=()=>{const h=route.home;closeRoute();open(h.s);$('card').scrollTop=h.y;fly(...h.cam);const b=$('card').querySelector('[data-from]');if(b)b.focus({preventScroll:true})};\n$('begin').onclick=")

# sieć jest zawsze szara; kolor dostaje dopiero wybrana linia, trasa albo pociąg
rep(",gray=store('mapa-szare')==='1';",";const gray=true;")
rep("$('gray').textContent=gray?'Kolorowe linie':'Szare linie';","")
rep("$('gray').onclick=()=>{gray=!gray;store('mapa-szare',gray?'1':'0');readTheme()};\n","")
