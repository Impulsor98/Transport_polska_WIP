# --- 1. bilet studencki
rep("const zl=v=>v.toFixed(2)","let stud=store('bilet')==='student';\nconst zl=v=>v.toFixed(2)")
rep("  const best=wb&&(!sum||wb[1]<sum[1]-.01)?wb:sum;\n","""  // student: 51% ulgi ustawowej w pociągach, 50% w komunikacji miejskiej
  const cutP=(p,k)=>p&&p.map(v=>Math.round(v*(k==='ZTM'||k.startsWith('M:')?50:49))/100);
  if(stud){for(const t of tk)if(t.p)t.p=cutP(t.p,t.k);if(sum)for(const i of[0,1])sum[i]=tk.reduce((s,t)=>s+t.p[i],0);if(wb)wb=cutP(wb,'WB')}
  const best=wb&&(!sum||wb[1]<sum[1]-.01)?wb:sum;
""")
rep("h+='<p>Bilet normalny, klasa 2, według cenników. Bez ulg i ofert specjalnych;","h+=(stud?'<p>Bilet studencki, klasa 2: 51% zniżki w pociągach (do 26 lat) i 50% w komunikacji miejskiej, liczone od cenników. Bez innych ofert;':'<p>Bilet normalny, klasa 2, według cenników. Bez ulg i ofert specjalnych;')+'")
rep("wyższa kwota to cena bazowa, czyli najwyższa. Niższa to najtańsze Promo, dopóki są takie bilety.</p>'","wyższa kwota to cena bazowa, czyli najwyższa. Niższa to najtańsze Promo, dopóki są takie bilety'+(stud?'; nie każda promocja musi łączyć się z ulgą':'')+'.</p>'")
# --- 2. przeglądanie rozkładu od jednej stacji: ile minut od wyjścia z domu
rep("function rideParts(p){","""// Dla każdej stacji i pociągu pamiętamy najpóźniejszą godzinę wyjścia ze stacji a, z którą da się w nim siedzieć.
function profile(a,t0,t1,{regio=false,nofx=false,onlyfx=false,noprem=false,bus=true,dur=1e9,last=1e9,hop=null,arr=null}={}){
  const n=ST.length,S=new Float64Array(n).fill(-1e9),pend=new Array(n),slots=[],first=dayOf(t0)-1,home=new Map([[a,0]]);for(const[u,d]of wide(a))home.set(u,walkMin(d)+1);
  const put=(u,on,s)=>{if(s<=S[u])return;const p=pend[u]||(pend[u]=[]);for(const q of p)if(q[0]<=on&&q[1]>=s)return;p.push([on,s])};
  for(let t=t0;t<=t1;t++)for(let s=0;first+(s>>1)<=dayOf(t);s++){
    if(s&1&&!bus)continue;const X=slots[s]||(slots[s]=(d=>({D:dayConns(d,s&1),d,c:null}))(first+(s>>1)));if(!X.c)X.c=new Float64Array(X.D.tr.length).fill(-1e9);
    const D=X.D,m=t-1440*X.d;if(m<0||m>D.MAX)continue;
    for(let x=D.at[m];x<D.at[m+1];x++){
      const q=D.lt[x],h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ)||nofx&&r.fx||noprem&&r.dear||onlyfx&&(r.ex&&!r.fx||r.occ))continue;
      const v=r.S.st[h],p=pend[v];if(p&&p.length){let w=0;for(const l of p)if(l[0]<=t){if(l[1]>S[v])S[v]=l[1]}else p[w++]=l;p.length=w}
      let c=S[v];const g=home.get(v);if(g!=null&&t-g>=t0&&t<=last&&t-g>c)c=t-g;if(c>X.c[q])X.c[q]=c;c=X.c[q];if(c<t0||t-c>dur)continue;
      const u=r.S.st[h+1],ta=1440*X.d+T.trip.st[D.tr[q]]+r.arr[h+1],far=ST[u][3]&32;if(hop)hop(r.S.hops[h],t-c,ta-c,r);if(ta>t1)continue;
      if(arr)arr(u,ta,c);if(far)continue;put(u,ta+(ST[u][3]&128?2:CHANGE),c);
      for(const[w,d]of wide(u)){const m=walkMin(d);if(arr)arr(w,ta+m,c);if(!(ST[w][3]&32))put(w,ta+m+(isFx(w)?5:2),c)}
    }
  }
}
// najpóźniejszy wyjazd z a, z którym jest się w b najpóźniej o D
function latest(a,b,D,flags){
  let best=null;const w=near[a].find(q=>q[0]===b);if(w)best=D-walkMin(w[1]);
  for(const back of[600,1440,4320]){profile(a,D-back,D,{...flags,bus:busUse(a,b)>0,arr:(u,t,s)=>{if(u===b&&t<=D&&(best==null||s>best))best=s}});if(best!=null)break}
  return best;
}
function rideParts(p){""")
# --- 3. przyjazd o
rep("function options(st,from,only){","function options(st,from,only,by=route.by){")
rep("const make=(key,find)=>{","const make=(key,find,start=from)=>{")
rep("km=0,changes=-1,t=from,stay=null;","km=0,changes=-1,t=start,stay=null;")
rep("  const go=()=>make('fast',(a,b,t,stay)=>scan(a,b,t,{stay})),id=","""  // „Przyjazd o”: od końca trasy liczymy, kiedy najpóźniej trzeba wyruszyć, a potem szukamy jak zwykle, z terminem na każdej stacji
  const plans=new Map(),backs=f=>{const key=JSON.stringify(f)+farKm;if(plans.has(key))return plans.get(key);const lims=[];let d=from;for(let i=st.length-1;i>0&&d!=null;i--){lims[i]=d;if(st[i]!==st[i-1])d=latest(st[i-1],st[i],d,f)}const o=d==null?null:{d,lims};plans.set(key,o);return o};
  const mkBy=(key,flags,{board=5,pen=0,back=0}={})=>{
    const b=backs(flags);if(!b)return null;const f=s=>make(key,(x,y,t,stay,i)=>scan(x,y,t,{...flags,board,pen,until:b.lims[i],stay}),s);let o=f(b.d-back);
    if(!back){for(const g of[30,90,240])if(!o)o=f(b.d-g);return o}
    for(let n=0;n<8&&o;n++){const p=f(o.dep+1);if(!p||p.changes>o.changes||p.ex>o.ex+1)break;o=p}return o;
  };
  const go=()=>by?mkBy('fast',{}):make('fast',(a,b,t,stay)=>scan(a,b,t,{stay})),id=""")
rep("for(const km of[1.5,3]){if(fast||only)break;farKm=km;fast=go()}","for(const km of[1.5,3]){if(fast||only)break;farKm=km;fast=go()}\n  if(!fast&&by&&!only)route.fail=[st[0],st[st.length-1]];")
rep("  if(fast&&!only&&!farKm&&fast.arr-from>=240){","  if(by&&fast&&!only&&!farKm&&from-fast.dep>=240){const o=(farKm=3,go());if(o&&o.dep>=fast.dep+120&&from-o.dep<=(from-fast.dep)*.6)fast=o;else farKm=0}\n  if(!by&&fast&&!only&&!farKm&&fast.arr-from>=240){")
rep("const few=make('few',","const few=by?mkBy('few',{},{board:120,back:Math.max(45,Math.min(240,fast.min))}):make('few',")
rep("add(make('rail',","add(by?mkBy('rail',{nofx:true}):make('rail',")
rep("const o=make('eco',","const o=by?mkBy('eco',{noprem:true}):make('eco',")
rep("const regio=make('regio',","const regio=by?mkBy('regio',{regio:true},{board:10}):make('regio',")
rep("const o=make('flix',","const o=by?mkBy('flix',{onlyfx:true}):make('flix',")
rep("if(o&&o.fx)add(o)}","if(o&&o.fx&&(!by||o.dep>=fast.dep-Math.max(420,fast.min*3)))add(o)}")
rep("low=make('cheap',","low=by?mkBy('cheap',{},{pen:1,board:20,back:cap-fast.arr}):make('cheap',")
rep("  const R=route.result,st=route.stops,key=R.key,no=route.noRegio;let hit=null;\n","""  const R=route.result,st=route.stops,key=R.key,no=route.noRegio;let hit=null;
  if(route.by){let D=R.arr-1;for(let n=0;n<8;n++){const l=options(st,D,key),o=l&&(choose(l,key)||l[0]);if(!o)break;if(o.dep<R.dep){hit=o;break}D=o.arr-1}route.noRegio=no;return hit}
""")
rep("if(o)route.at=o.dep;else route.late=true}else{route.at=route.result.dep+1;route.opt=route.result.key}","if(o)route.at=route.by?o.arr:o.dep;else route.late=true}else{const R=route.result;route.opt=R.key;if(route.by){const l=options(route.stops,R.dep+1,R.key,false),o=l&&(choose(l,R.key)||l[0]);if(o)route.at=Math.max(o.arr,R.arr+1)}else route.at=R.dep+1}")
rep("late=R.arr>fast.arr?","late=route.by?R.dep<fast.dep?`Wyjeżdżasz ${minText(fast.dep-R.dep)} wcześniej niż najszybszą.`:'':R.arr>fast.arr?")
rep("if(w0>=90)h+=","if(w0>=90&&!route.by)h+=")
rep("<p>W ciągu trzech dni od wybranej godziny nie da się","<p>W ciągu trzech dni ${route.by?'przed wybraną godziną':'od wybranej godziny'} nie da się")
rep("function closeRoute(){route.at=null;","function closeRoute(){route.at=null;route.by=false;")
rep("$('when-l').textContent=route.at==null?'Odjazd teraz':'Odjazd od'}","$('by-d').textContent=route.at==null?'Wyjazd teraz':'Wyjazd o';$('by-d').setAttribute('aria-pressed',!route.by);$('by-a').setAttribute('aria-pressed',!!route.by);e.setAttribute('aria-label',route.by?'Przyjazd najpóźniej o':'Wyjazd od')}")
rep("route.at=v?Math.round((Date.parse(v+'Z')-T.utc)/6e4):null;showRoute(false)};","route.at=v?Math.round((Date.parse(v+'Z')-T.utc)/6e4):null;if(route.at==null)route.by=false;showRoute(false)};\n$('by-d').onclick=()=>{if(route.by&&route.result)route.at=route.result.dep;route.by=false;showRoute(false)};\n$('by-a').onclick=()=>{if(!T||route.by)return;route.at=route.result?route.result.arr:nowMin()+120;route.by=true;showRoute(false)};\n$('bilet').value=stud?'student':'';$('bilet').onchange=()=>{stud=$('bilet').value==='student';store('bilet',stud?'student':'');showRoute(false)};")
rep("$('now').onclick=()=>{route.at=null;","$('now').onclick=()=>{route.at=null;route.by=false;")
# --- 4. dokąd dojadę
rep("let farKm=0;const wideL","""const REACH={id:-1,lim:120,t:null,edges:[],key:''},reaching=()=>!!sel&&sel.type==='reach';
// Najkrótszy czas od wyjazdu do każdej stacji i każdego odcinka toru, dla wyjazdów w ciągu najbliższej doby.
function solveReach(id){
  farKm=0;const MAXR=480,t0=Math.floor(nowMin()),H=self.RJ.hops.length,x0=new Float32Array(2*H),x1=new Float32Array(2*H).fill(1e9),kd=new Uint8Array(2*H),t=new Float32Array(ST.length).fill(1e9),E=new Map();t[id]=0;for(const[u,d]of near[id])t[u]=walkMin(d);
  const kind=r=>r.fx?1:r.bus?3:T.ag[T.poc[r.g][0]][0]==='TRAM'?2:0;
  profile(id,t0,t0+1440+MAXR,{dur:MAXR,last:t0+1440,hop:(h,a,b,r)=>{const i=h>=0?2*h:-2*h-1;if(b<x1[i]){x1[i]=b;x0[i]=a;kd[i]=kind(r)}},arr:(u,ta,s)=>{if(ta-s<t[u])t[u]=ta-s}});
  for(let i=0;i<2*H;i++){
    if(x1[i]>1e8||x0[i]>MAXR)continue;const p=T.path(i&1?-(i+1)/2:i/2),L=[0];for(let n=1;n<p.length;n++)L.push(L[n-1]+edgeLen(p[n-1],p[n]));const all=L[L.length-1]||1;
    for(let n=1;n<p.length;n++){if((ST[p[n]][3]|ST[p[n-1]][3])&32)continue;const v=x0[i]+(x1[i]-x0[i])*L[n]/all,key=edgeKey(p[n-1],p[n]),e=E.get(key);if(!e)E.set(key,[v,kd[i],key]);else{if(v<e[0])e[0]=v;if(kd[i]<e[1])e[1]=kd[i]}}
  }
  REACH.id=id;REACH.t=t;REACH.edges=[...E.values()].sort((a,b)=>a[0]-b[0]).map(([v,kd,key])=>{const a=Math.floor(key/1e4),b=key%1e4,p=shape.get(key)||[[ST[a][1],ST[a][2],1e9],[ST[b][1],ST[b][2],1e9]],x=[1e9,1e9,-1e9,-1e9];for(const q of p){x[0]=Math.min(x[0],q[0]);x[1]=Math.min(x[1],q[1]);x[2]=Math.max(x[2],q[0]);x[3]=Math.max(x[3],q[1])}return{v,kd,p,box:x}});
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
  if(outOnly&&X(b[0])>10&&X(b[2])<W-10&&Y(b[1])>10&&Y(b[3])<H-10)return;frame(b);
}
function enterReach(id){
  if(!T)return;REACH.cam=[k,(W/2-tx)/k,(H/2-ty)/k];REACH.auto=true;const from=sel;solveReach(id);sel={type:'reach',id,from};document.documentElement.classList.add('reaching');$('reach').hidden=false;$('card').hidden=true;showReach();frameReach();$('rr').focus({preventScroll:true});
}
function leaveReach(){
  const s=sel.from,q=REACH.cam;document.documentElement.classList.remove('reaching');$('reach').hidden=true;open(s);fly(...q);const b=$('card').querySelector('[data-reach]');if(b)b.focus({preventScroll:true});
}
$('rr').addEventListener('input',showReach);$('rr').addEventListener('change',()=>{if(REACH.auto)frameReach(true)});$('rb').onclick=leaveReach;$('reach').addEventListener('keydown',e=>{if(e.key==='Escape')leaveReach()});
let farKm=0;const wideL""")
rep("""<button data-to="${q.id}">Trasa tutaj</button>`}</div>`;""","""<button data-to="${q.id}">Trasa tutaj</button>`}${T&&!(f&32)&&T.at[q.id].length?`<button data-reach="${q.id}">Dokąd dojadę</button>`:''}</div>`;""")
rep("  else if(d.back)showRoute(true);","  else if(d.back)showRoute(true);\n  else if(d.reach)enterReach(+d.reach);")
rep("drawNet(!!R,focus);","drawNet(!!R||reaching(),focus);")
rep("nk=[faded,focus,","nk=[faded,reaching()?REACH.key:'',focus,")
rep("    c.globalAlpha=1;c=main;","    c.globalAlpha=1;if(reaching())drawReach(mx,my,w);c=main;")
rep("sel.type==='station'||sel.type==='rel'?[sel.id]","sel.type==='station'||sel.type==='rel'||sel.type==='reach'?[sel.id]")
rep(":stationOn(i)&&inPlan&&k>=plan.dot[i])",":stationOn(i)&&inPlan&&k>=plan.dot[i]&&(!reaching()||REACH.t[i]<=REACH.lim))")
rep("function pick(x,y,touch){","function pick(x,y,touch){\n  if(reaching())return null;")
rep("function tap(q){","function tap(q){\n  if(reaching())return;")
rep("function room(){","function room(){if(reaching())return W>700?[50,110,50,50]:[24,44,24,120];")
rep("else if(e.key==='Escape')open(null);","else if(e.key==='Escape'){if(reaching())leaveReach();else open(null)}")
rep("cv.addEventListener('pointerdown',e=>{","cv.addEventListener('pointerdown',e=>{REACH.auto=false;")
rep("self.onRJ=()=>{useTimetable();","self.onRJ=()=>{useTimetable();if(reaching()){solveReach(sel.id);showReach()}")
cut("const optName=o=>","const priceLine=","""// przy „Przyjazd o” pierwsza propozycja to najpóźniejszy wyjazd; „Najszybsza” należy się najkrótszej podróży
const tagNames=o=>{if(!route.by||!route.opts)return o.tags.map(k=>OPT[k]);const q=route.opts.reduce((x,y)=>y.min<x.min?y:x);return[...(q===o?['Najszybsza']:[]),...o.tags.flatMap(k=>k==='fast'?q===o?[]:['Najpóźniejszy wyjazd']:[OPT[k]])]};
const optName=o=>tagNames(o).map((n,i)=>i&&!n.startsWith('Flix')?n[0].toLowerCase()+n.slice(1):n).join(' i ');
""")
rep("${o.tags.filter(k=>k!=='cheap').map(k=>`<i>${OPT[k]}</i>`).join('')}","${tagNames(o).filter(n=>n!=='Najtańsza').map(n=>`<i>${n}</i>`).join('')}")
rep("wcześniej niż najszybszą.`:''","wcześniej niż w pierwszej propozycji.`:''")
# nie proponujemy pociągów, które już odjechały, jeśli termin jest dopiero przed nami
rep("const b=backs(flags);if(!b)return null;const f=s=>make(","const b=backs(flags),lo=from>=nowMin()?nowMin():-1e9;if(!b||b.d<lo)return null;const f=s=>make(")
rep("until:b.lims[i],stay}),s);let o=","until:b.lims[i],stay}),Math.max(s,lo));let o=")
rep("if(route.fail)return`<h2>Brak połączenia</h2><p>W ciągu","if(route.fail&&route.by&&route.at>=nowMin()&&route.at<nowMin()+4320)return`<h2>Nie zdążysz na tę godzinę</h2><p>Żadne połączenie, które jeszcze nie odjechało, nie dojeżdża do stacji ${esc(ST[route.fail[1]][0])} na wybraną godzinę. Wybierz późniejszą godzinę albo „Wyjazd o”, żeby zobaczyć najbliższe połączenia.</p>`+validity();\n  if(route.fail)return`<h2>Brak połączenia</h2><p>W ciągu")
rep("'Samymi pociągami regionalnymi nie da się tu dojechać w ciągu trzech dni.'","route.by?'Samymi pociągami regionalnymi nie da się dojechać na tę godzinę.':'Samymi pociągami regionalnymi nie da się tu dojechać w ciągu trzech dni.'")
rep("""h+='<p class="warn">W ciągu poprzedniej doby nie ma wcześniejszego połączenia.</p>'""","""h+=`<p class="warn">${route.by?'Nie ma już wcześniejszego połączenia.':'W ciągu poprzedniej doby nie ma wcześniejszego połączenia.'}</p>`""")
rep("if(route.by&&route.result)route.at=route.result.dep;","if(route.by)route.at=route.result?route.result.dep:null;")
