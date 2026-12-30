import re
# FlixBus: nakładka na wynik app8.py
exec(open('app8.py').read())
a=open(P+'app.js').read();h=open(P+'index.html').read()
def rep(x,y,n=1):
    global a
    assert a.count(x)==n,(a.count(x),x[:90]);a=a.replace(x,y)
def r2(x,y):
    global h
    assert h.count(x)==1,(h.count(x),x[:90]);h=h.replace(x,y)
rep("const {stations:ST,lines:LN","""// FlixBus: tylko przystanki, trasy rysujemy dopiero po wybraniu. Flaga 1024, zagraniczne miasta wspólne z koleją mają jej numer.
const FN=DATA.stations.length,FM=self.FLIX&&FLIX.n===FN?FLIX:null,FXC='#4FA800';
if(FM){for(const s of FM.st)DATA.stations.push([s[0],s[1],s[2],s[5]?1024:1025|s[3],-1,s[4],s[5]]);DATA.alias=Object.assign(DATA.alias||{},FM.alias)}
const {stations:ST,lines:LN""")
rep("const isBus=i=>","const isFx=i=>(ST[i][3]&1056)===1024;\nconst isBus=i=>")
rep("CT[ST[i][4]][0]):''),both=i=>ST[i][0]+(","CT[ST[i][4]][0]):isFx(i)?', FlixBus':''),both=i=>ST[i][0]+(isFx(i)?' (FlixBus)':")
rep("t:true,o:true}","t:true,o:true,f:true}")
rep("const showAt=i=>","const showAt=i=>isFx(i)?Math.max(26,kFit*10):")
rep("const stationOn=i=>","const stationOn=i=>isFx(i)?show.f:")
rep("?BM.n:ST.length;if(upTo<ST.length)for(let i=upTo;i<ST.length;i++)dotA","?BM.n:FN;for(let i=upTo;i<FN;i++)dotA")
rep("for(let i=0;i<upTo;i++){\n","for(let i=0;i<ST.length;i++){\n    if(i>=upTo&&i<FN)continue;\n")
rep("for(let i=BM.n;i<ST.length;i++)s.push","for(let i=BM.n;i<FN;i++)s.push")
rep("    c.globalAlpha=dotA[i];c.beginPath();c.arc(x,y,r,0,7);\n    c.fillStyle=theme.bg;","""    if(isFx(i)){const q=(2.6+w*.62)*(.5+.5*dotA[i]);c.globalAlpha=dotA[i];c.beginPath();c.roundRect(x-q,y-q,2*q,2*q,q*.45);const off=!(f&1);c.fillStyle=off?theme.bg:FXC;c.strokeStyle=theme.bg;c.lineWidth=3;c.stroke();c.fill();c.strokeStyle=off?FXC:theme.ring;c.lineWidth=off?2:1.2;c.stroke();
      if(ring.has(i)){c.globalAlpha=1;c.beginPath();c.arc(x,y,q+6,0,7);c.strokeStyle='#dc241f';c.lineWidth=3;c.stroke()}pts[j][3]=q;continue}
    c.globalAlpha=dotA[i];c.beginPath();c.arc(x,y,r,0,7);
    c.fillStyle=theme.bg;""")
rep("for(let i=0;i<ST.length;i++)order.push(i);","for(let i=0;i<ST.length;i++)if(i===(TM?TM.n:FN)&&FM)for(let j=FN;j<ST.length;j++)order.push(j);for(let i=0;i<FN;i++)order.push(i);")
# przystanki FlixBusa zaraz po kolei, przed tramwajami
rep("for(let i=0;i<ST.length;i++)if(i===(TM?TM.n:FN)&&FM)for(let j=FN;j<ST.length;j++)order.push(j);for(let i=0;i<FN;i++)order.push(i);","const cut=TM?TM.n:FN;for(let i=0;i<cut;i++)order.push(i);for(let i=FN;i<ST.length;i++)order.push(i);for(let i=cut;i<FN;i++)order.push(i);")
rep("only||!BM?all:BM.n+first.length","only||!BM?all:BM.n+ST.length-FN+first.length")
rep("    let best=null;\n    for(let o=0;o<8;o++){","    if(!only&&!tm&&i<FN)for(let j=FN;j<ST.length;j++){const dx=(ST[j][1]-sx)*K,dy=(ST[j][2]-sy)*K;if(Math.abs(dx)<190&&Math.abs(dy)<45&&SA[j]<=K*1.15&&!(ST[j][3]&32))dots.push([dx,dy])}\n    let best=null;\n    for(let o=0;o<8;o++){")
rep("const kind=f&128?","const kind=f&1024?(f&32?'Zagraniczny przystanek FlixBusa, położenie poglądowe':ST[q.id][6]?'Sezonowy przystanek FlixBusa':'Przystanek FlixBusa'):f&128?")
rep("${isTram(i)?` <small>${stopWord(i)}</small>`:''}","${isTram(i)||isFx(i)?` <small>${isFx(i)?'FlixBus':stopWord(i)}</small>`:''}")
rep("isTram(i)?s[0]+' '+CT[s[4]][0]+' '+stopWord(i):s[0]","isTram(i)?s[0]+' '+CT[s[4]][0]+' '+stopWord(i):s[3]&1024?s[0]+' flixbus':s[0]")
rep(":ST[i][3]&1?'':'<small>bez pociągów</small>'",":ST[i][3]&1024?'<small>FlixBus</small>':ST[i][3]&1?'':'<small>bez pociągów</small>'")
# rozkład
rep("const express=g=>['IC','LEO','RJ']","const express=g=>['IC','LEO','RJ','FLIX']")
rep("// pociągi dalekobieżne: PKP","// dalekobieżne: FlixBus oraz PKP")
rep("bus:J.ag[p[0]][0]==='BUS',","bus:J.ag[p[0]][0]==='BUS',fx:J.ag[p[0]][0]==='FLIX',")
rep("self.onRJ=()=>{useTimetable();","""// FlixBus: przebieg tras i rozkład z osobnego pliku. fxL = linie do wyszukiwarki.
const fxL=new Map();
self.onFlix=()=>{
  const J=self.RJ,Q=self.FRJ;if(!J||!Q||!FM||J.FLIX)return;J.FLIX=true;const hop=new Map(),ag=J.ag.length;J.ag.push(['FLIX','FlixBus',FXC]);
  for(const k in Q.tracks){const[a,b]=k.split(',').map(Number),d=Q.tracks[k],p=[[ST[a][1],ST[a][2]]];let x=Math.round(p[0][0]*100),y=Math.round(p[0][1]*100);for(let i=0;i<d.length;i+=2){x+=d[i];y+=d[i+1];p.push([x/100,y/100])}p.push([ST[b][1],ST[b][2]]);shape.set(edgeKey(a,b),weigh(curve(p)))}
  for(const k in Q.km)DATA.far[k]=Q.km[k];
  for(const[no,n,q,pt]of Q.runs){
    const s=[];for(let i=1;i<q.length;i++){const key=q[i-1]*1e4+q[i];let h=hop.get(key);if(h==null){h=J.hops.length;J.hops.push([q[i-1],q[i]]);hop.set(key,h)}s.push(h)}
    J.seq.push(s);J.poc.push([ag,no,0,J.seq.length-1,n,31,'',pt.map(p=>p[0]),0,pt.map(p=>{const o=[];for(let i=0;i<p[1].length;i+=2)o.push(p[1][i],p[1][i+1],0);return o})]);
    let c=0;for(const p of pt)for(let i=1;i<p[1].length;i+=2)for(let m=p[1][i];m;m&=m-1)c++;
    const x=q[0],y=q[q.length-1],key=[ag,no,0,Math.min(x,y),Math.max(x,y)].join('|');if(!fxL.has(no))fxL.set(no,new Map());const m=fxL.get(no),e=m.get(key)||{key,c:0,q};e.c+=c;m.set(key,e);
  }
  T=null;self.onRJ();
};
self.onRJ=()=>{useTimetable();""")
rep("{board=5,perKm=0,pen=0,regio=false,","{board=5,perKm=0,pen=0,regio=false,nofx=false,onlyfx=false,")
rep("if(regio&&(r.ex||r.occ))continue;","if(regio&&(r.ex||r.occ)||nofx&&r.fx||onlyfx&&(r.ex&&!r.fx||r.occ))continue;")
rep("(perKm+(r.ex?pen:0))","(perKm+(r.fx?pen*.4:r.ex?pen:0))")
rep("on:l.t+m+(l.home?1:2)","on:l.t+m+(l.home?1:isFx(u)?5:2)")
rep("const legs=[],set=new Set(st),ends=[...st];let ex=0,","const legs=[],set=new Set(st),ends=[...st];let ex=0,fx=0,")
rep("if(g.r.ex)ex+=g.km;","if(g.r.ex)ex+=g.km;if(g.r.fx)fx+=g.km;")
rep("return{key,ex,occ,","return{key,ex,fx,occ,")
rep("  if(fast.ex&&only!=='short'){\n","""  // gdy najszybciej jest FlixBusem, pokazujemy też najszybszą drogę bez niego
  if(fast.fx&&(!only||only==='rail')){const rail=make('rail',(a,b,t,stay)=>scan(a,b,t,{stay:stay&&!T.trip.run[stay.trip].fx?stay:null,nofx:true}));if(rail)l.splice(1,0,rail)}
  // odwrotnie: gdy nic nie prowadzi FlixBusem, sprawdzamy jeszcze autobus razem z pociągami regionalnymi
  const viaFx=()=>{if(l.some(o=>o.fx)||only&&only!=='flix'||!fast.ex)return;const o=make('flix',(a,b,t,stay)=>scan(a,b,t,{stay:stay&&!T.trip.run[stay.trip].ex?stay:null,onlyfx:true,until:t+Math.max(420,fast.min*3)}));if(o&&o.fx)l.push(o)};
  if(only==='flix'){viaFx()}else if(fast.ex&&only!=='short'&&only!=='rail'){
""")
rep("if(low&&!joined&&low.ex<fast.ex*.95)l.push(low);","if(low&&!joined&&low.ex<fast.ex*.95){const q=l.find(o=>o.key==='short'&&same(o,low));if(q)q.cheap=true;else l.push(low)}")
rep("  for(const o of l)o.price=priceOf(o);\n","  viaFx();\n  for(const o of l)o.price=priceOf(o);\n")
rep("in2=l.filter(o=>o===fast||o.arr<=cap2)","in2=l.filter(o=>(o===fast||o.arr<=cap2)&&(!o.fx||o.key==='cheap'||o===fast))")
rep("const OPT={fast:'Najszybsza',","const OPT={fast:'Najszybsza',rail:'Bez FlixBusa',flix:'FlixBusem',")
rep("(R.ex?`Pociągami dalekobieżnymi jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi.`","(R.fx?'Najmniej kilometrów pociągami dalekobieżnymi, z FlixBusem na części lub całej trasie.':R.ex?`${fast.fx?'Dalekobieżnie':'Pociągami dalekobieżnymi'} jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi.`")
rep("'Bez IC, TLK, EIC, EIP, EC, Leo Express i RegioJet.'","'Bez IC, TLK, EIC, EIP, EC, Leo Express, RegioJet i FlixBusa.'")
rep("  else if(R.key==='short')l.push(","  else if(R.key==='flix')l.push('Bez pociągów dalekobieżnych, za to FlixBusem.'+late);\n  else if(R.key==='rail')l.push('Najszybsze połączenie bez FlixBusa.'+late);\n  else if(R.key==='short')l.push(")
rep("  const c=T.ag[g.g[0]][0],n=g.g[1];\n","  const c=T.ag[g.g[0]][0],n=g.g[1];if(c==='FLIX')return c;\n")
rep("    if(t.l.some(abroad))t.why=","    if(t.k==='FLIX')t.why='cena zmienna';else if(t.l.some(abroad))t.why=")
rep("  if(has(['EC']))h+=","  if(has(['FLIX']))h+='<p>FlixBus nie ma stałego cennika: cena zależy od dnia i liczby wolnych miejsc. Sprawdź ją na <a href=\"https://www.flixbus.pl\" target=\"_blank\" rel=\"noopener\">flixbus.pl</a>.</p>';\n  if(has(['EC']))h+=")
rep("'#0098D4','#00A29A'].includes(h)?'#111':'#fff'}\">${esc(t)}","'#0098D4','#00A29A',FXC].includes(h)?'#111':'#fff'}\">${esc(t)}")
rep("${busG(g.g)?'autobusie':","${busG(g.g)||g.r.fx?'autobusie':")
rep("nie da się dojechać pociągami ze stacji","nie da się dojechać ze stacji")
rep("${tramG(g.g)?g.stops.length+' '","${tramG(g.g)||g.r.fx?g.stops.length+' '")
rep("${g.r.occ?`<p>Pociąg okazjonalny","${g.r.fx&&abroad(g)?'<p>Godziny za granicą także według czasu polskiego.</p>':''}${g.r.occ?`<p>Pociąg okazjonalny")
rep("${kmText(S.km[x])} km, ${minText(a.arr[x])}.</p>`","${kmText(S.km[x])} km, ${minText(a.arr[x])}.${a.fx&&(ST[r.x][3]|ST[r.y][3])&32?' Za granicą pokazujemy tylko przystanek przy granicy i końcowy, godziny według czasu polskiego.':''}</p>`")
# dłuższe dojście tylko wtedy, gdy inaczej się nie da
rep("const CHANGE=5,WAIT=.15;","""// Dłuższe dojścia (między stacjami kolejowymi i przystankami FlixBusa) bierzemy pod uwagę tylko wtedy, gdy bez nich nie ma połączenia.
let farKm=0;const wideL=new Map(),wide=v=>{
  if(!farKm||isTram(v)||ST[v][3]&32)return near[v];const key=v+'|'+farKm;if(wideL.has(key))return wideL.get(key);const has=new Set(near[v].map(q=>q[0])),o=[...near[v]];
  for(let i=0;i<ST.length;i++)if(i!==v&&!has.has(i)&&!isTram(i)&&!(ST[i][3]&32)&&T.at[i].length){const d=Math.hypot(ST[i][1]-ST[v][1],ST[i][2]-ST[v][2]);if(d<farKm)o.push([i,d])}
  wideL.set(key,o);return o;
};
const CHANGE=5,WAIT=.15;""")
rep("const walk=(v,l)=>{for(const[u,d]of near[v])","const walk=(v,l)=>{for(const[u,d]of wide(v))")
rep("  const fast=make('fast',(a,b,t,stay)=>scan(a,b,t,{stay}));if(!fast)return null;","""  const go=()=>make('fast',(a,b,t,stay)=>scan(a,b,t,{stay})),id=st.join(),known=only&&route.far&&route.far.id===id?route.far.km:0;farKm=known;let fast=go();
  for(const km of[1.5,3]){if(fast||only)break;farKm=km;fast=go()}
  // okrężna droga: dojście do 3 km bierzemy, gdy skraca podróż co najmniej o 2 godziny i o 40%
  if(fast&&!only&&!farKm&&fast.arr-from>=240){const o=(farKm=3,go());if(o&&o.arr<=fast.arr-120&&o.arr-from<=(fast.arr-from)*.6)fast=o;else farKm=0}
  if(!fast)return null;route.fail=null;route.far={id,km:farKm};""")
rep("  l.push(`Na przesiadkę liczymy","  if(route.far&&route.far.km&&R.legs.some(q=>q.parts.some(g=>g.walk&&g.km>.6)))l.push('Bez dłuższego dojścia pieszo nie ma tu połączenia albo jest dużo dłuższe, dlatego trasa je zawiera.');\n  l.push(`Na przesiadkę liczymy")
# przystanki sezonowe
rep("function relList(q){\n","""// Przystanek FlixBusa bez kursów w okresie rozkładu: ST[i][6] = [pierwszy dzień, [[linia, dokąd, godzina, od kiedy], ...]]
const dayWord=s=>+s.slice(8)+' '+MON[+s.slice(5,7)-1]+' '+s.slice(0,4),season=i=>`W rozkładzie na ${day(T.od)} – ${day(T.do)} nic tu nie jeździ. FlixBus podaje kursy z przystanku ${esc(ST[i][0])} dopiero od ${dayWord(ST[i][6][0])}.`;
function relList(q){
  if(T&&ST[q.id][6]){const l=ST[q.id][6][1];q.hl=null;return`<p class="warn">${season(q.id)}</p>${l.length?`<h3>Zapowiedziane odjazdy</h3><ul>${l.map(([no,to,h,d])=>`<li><div class="leg">${pill(no,FXC)}<b>${h} ${esc(to)}</b></div><p>od ${dayWord(d)}</p></li>`).join('')}</ul><p>Godzina najczęstszego kursu na danej linii. Mapa nie szuka jeszcze tras na te dni.</p>`:''}`}
""")
rep("  route.from=route.at==null?nowMin():route.at;","  const off=st.find(v=>ST[v][6]);if(off!=null){route.fail=[st[0],st[st.length-1]];route.off=off;return}route.off=null;\n  route.from=route.at==null?nowMin():route.at;")
rep("  if(route.fail)return`<h2>Brak połączenia</h2><p>W ciągu","  if(route.fail&&route.off!=null&&ST[route.off][6])return`<h2>Jeszcze nie kursuje</h2><p>${season(route.off)}</p>`+validity();\n  if(route.fail)return`<h2>Brak połączenia</h2><p>W ciągu")
rep("isTram(i)?110:kFit*9","isTram(i)?130:isFx(i)?Math.max(30,kFit*11):kFit*9")
# przejrzystość: kolejne poziomy szczegółów
rep("const showAt=i=>isFx(i)?Math.max(26,kFit*10):","""// Poziomy: kolej i metro, potem węzły tramwajowe i FlixBus (HUBK), wszystkie przystanki tramwajowe (TRAMK), na końcu autobusy (210).
const HUBK=75,TRAMK=115,tramHub=new Uint8Array(ST.length);
{const n=ST.map(()=>0),top={};for(let i=0;i<ST.length;i++)if(isTram(i)&&!isBus(i)){n[i]=new Set(stSegs[i].filter(s=>!busL(s.line)).map(s=>s.line)).size;top[ST[i][4]]=Math.max(top[ST[i][4]]||0,n[i])}
  for(let i=0;i<ST.length;i++)if(n[i]>=3&&n[i]>=top[ST[i][4]]*.6)tramHub[i]=1}
const showAt=i=>isFx(i)?ST[i][6]?TRAMK:HUBK:""")
rep("ST[i][3]&128?Math.max(26,kFit*10):","ST[i][3]&128?tramHub[i]?HUBK:TRAMK:")
rep("tramA=()=>show.t?Math.max(0,Math.min(1,(k-7)/5)):0","tramA=()=>show.t?Math.max(0,Math.min(1,(k-14)/10))*(.38+.62*Math.max(0,Math.min(1,(k-60)/50))):0")
rep("Math.max(0,Math.min(1,(k-20)/16))","Math.max(0,Math.min(1,(k-20)/12))*(.5+.5*Math.max(0,Math.min(1,(k-110)/80)))")
rep("busA()>.5?[busE]","busA()>.7?[busE]")
rep("isFx(i)?Math.max(30,kFit*11):","isFx(i)?120:")
rep("PAD=4,GAP=10","PD=4,GAP=10")
rep("    let best=null;\n    for(let o=0;o<8;o++){\n","    let best=null;const PAD=!only&&(tm||isFx(i))?14:PD;\n    for(let o=0;o<8;o++){\n")
rep("g.fillStyle=ST[i][3]&1?theme.ink:theme.soft;","g.fillStyle=ST[i][3]&1&&!isTram(i)?theme.ink:theme.soft;")
rep("let whole=null;\nfunction planLabels","""// Ta sama nazwa tuż obok stacji kolei lub metra: przystanek podpisujemy dopiero z bardzo bliska.
const lateK=new Float32Array(ST.length);
{const nm=s=>s.toLowerCase().replace(/^(warszawa|metro) /,''),R={},rail=[];for(let i=0;i<ST.length;i++)if(ST[i][0]&&ST[i][3]&1&&!isTram(i)&&!(ST[i][3]&1056)){(R[nm(ST[i][0])]=R[nm(ST[i][0])]||[]).push(i);rail.push(i)}
  const by=(i,l,m)=>l.some(j=>Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2])<m);
  for(let i=0;i<ST.length;i++)if(isTram(i)?by(i,R[nm(ST[i][0])]||[],.5):isFx(i)&&by(i,rail,.5))lateK[i]=isTram(i)?300:170}
let whole=null;
function planLabels""")
rep("at[i]=best.need;side[i]","at[i]=only?best.need:Math.max(best.need,lateK[i]);side[i]")
rep("busA()*al*.42;","busA()*al*(.42+.43*busN());")
rep("busW=()=>Math.max(.9,Math.min(2.2,lineW()*.3));","busN=()=>Math.max(0,Math.min(1,(k-230)/200)),busW=()=>Math.max(.9,Math.min(2.2,lineW()*.3))+.8*busN();")
rep("f=[...a,...b].slice(0,8);","side=s=>/ [(](pętla|końcowy)[)]$/.test(ST[s[1]][0])&&!v.includes('(')?1:0,f=[...a.sort((x,y)=>side(x)-side(y)),...b].slice(0,8);")
# wyszukiwarka linii
rep("else if(d.rel){const back=","else if(d.rel){const back=",1)
rep(".slice(0,CT.length)];\n",".slice(0,CT.length)];\n  const fv=v.replace(/^(linia\\s+)?(flixbus|flix)\\s+/,''),fl=lines&&fxL.size?[...fxL].filter(([no])=>fold(no)===fv).flatMap(([no,m])=>[...m.values()].sort((x,y)=>y.c-x.c).slice(0,4).map(e=>[no,e])):[];\n")
rep("  return ls.map(([l,i])=>","  return fl.map(([no,e])=>`<li><button data-rel=\"${esc(e.key)}\" data-of=\"${e.q.find(v=>!(ST[v][3]&32))}\">${pill(no,FXC)}<span>${esc(ST[e.q[0]][0])} – ${esc(ST[e.q[e.q.length-1]][0])}</span><small>FlixBus</small></button></li>`).join('')+ls.map(([l,i])=>")
rep("  if(b.dataset.line){const id=","  if(b.dataset.rel){open({type:'rel',id:+b.dataset.of,key:b.dataset.rel,t:null,back:null});const l=sel.hl.legs[0].parts.map(p=>p.box);frame([Math.min(...l.map(q=>q[0])),Math.min(...l.map(q=>q[1])),Math.max(...l.map(q=>q[2])),Math.max(...l.map(q=>q[3]))])}\n  else if(b.dataset.line){const id=")
rep("if(TM)$('s-t').onchange","if(FM){$('rows').insertAdjacentHTML('beforeend',`<label for=\"s-f\"><input type=\"checkbox\" id=\"s-f\" checked><svg width=\"52\" height=\"18\" aria-hidden=\"true\"><rect x=\"20\" y=\"3\" width=\"12\" height=\"12\" rx=\"3\" fill=\"${FXC}\" stroke=\"var(--ink)\" stroke-width=\"1.2\"/></svg><span>FlixBus</span><small>pusty: sezonowy</small></label>`);$('s-f').onchange=e=>{show.f=e.target.checked;ask()}}\nif(TM)$('s-t').onchange")
rep("if(TM&&d.show&&d.show.t===false)","if(FM&&d.show&&d.show.f===false){show.f=false;$('s-f').checked=false}if(TM&&d.show&&d.show.t===false)")
exec(open('cat10.py').read())
exec(open('cat11.py').read())
exec(open('cat12.py').read())
exec(open('cat13.py').read())
open(P+'app.js','w').write(a)
r2('<script src="app.js"></script>','<script src="flix.js"></script>\n<script src="app.js"></script>');r2('<script src="busrj.js"></script>','<script src="busrj.js"></script>\n<script src="flixrj.js"></script>')
r2("Tramwaje: rozkłady","FlixBus: rozkład i przebieg tras <a href=\"https://global.flixbus.com\">FlixMobility Tech GmbH</a> (ODbL), pobrany 29.12.2026, bez cen; część dróg uzupełniona z OpenStreetMap i Overture Maps. Tramwaje: rozkłady")
r2(", PKP PLK, Overture Maps</p>\n<div",", PKP PLK, Overture Maps, FlixBus</p>\n<div")
r2('.opts em i{font-style:normal;font-size:13px;white-space:nowrap;','.opts em i{font-style:normal;font-size:13px;line-height:1.25;')
r2('jeszcze cieńszymi, półprzezroczystymi liniami. Można','jeszcze cieńszymi, półprzezroczystymi liniami. Zielone kwadraty to przystanki FlixBusa, a jego trasa rysuje się po wybraniu przystanku, kursu albo linii. Można')
r2('.opts button{align-content:start;display:grid;gap:2px;','.opts button{display:flex;flex-direction:column;align-items:flex-start;gap:2px;')
r2('.opts em i{','.opts small{display:flex;flex-wrap:wrap;gap:4px;margin-top:auto;padding-top:6px}.opts i{')
r2('najszybsze, najkrótsze, budżetowe albo tylko regionalne połączenie','połączenie najszybsze, z najmniejszą liczbą przesiadek, najtańsze, oszczędne (bez EIP i EIC) albo bez IC')
r2('<div class="row time"><label for="when" id="when-l">Odjazd teraz</label><input id="when" type="datetime-local"><button id="now" type="button" hidden>Teraz</button></div>','<div class="row by" role="group" aria-label="Której godziny dotyczy czas"><button id="by-d" type="button" aria-pressed="true">Wyjazd teraz</button><button id="by-a" type="button" aria-pressed="false">Przyjazd o</button><button id="now" type="button" hidden>Teraz</button></div><div class="row time"><input id="when" type="datetime-local" aria-label="Wyjazd od"><select id="bilet" aria-label="Rodzaj biletu"><option value="">Normalny</option><option value="student">Studencki</option></select></div>')
r2('<div class="box" id="opts">','<div class="box" id="reach" hidden><button id="rb" class="back" type="button" aria-label="Wróć do stacji">←</button><div><label for="rr" id="rv">2 h od wyjazdu</label><input id="rr" type="range" min="5" max="480" step="5" value="120"></div></div>\n<div class="box" id="opts">')
r2('#card ul{list-style:none;','.by button{padding:0 12px;font-size:14px}.by button[aria-pressed]{color:var(--soft)}.by button[aria-pressed=true]{color:var(--blue);box-shadow:inset 0 -3px 0 var(--blue)}#now{margin-left:auto}#bilet{flex:none;width:118px;height:44px;border:0;border-left:1px solid var(--rule);background:var(--card);color:var(--blue);font:inherit;font-size:14px;font-weight:600;padding:0 8px;cursor:pointer}\n#reach{top:12px;left:12px;width:min(420px,calc(100vw - 24px));display:flex;align-items:center;gap:4px;padding:6px 16px 6px 4px;z-index:4}#reach>div{flex:1;min-width:0}#rv{display:block;font-weight:700;font-variant-numeric:tabular-nums;line-height:1.2;padding-top:4px}\n#rr{-webkit-appearance:none;appearance:none;display:block;width:100%;height:36px;margin:0;background:none;cursor:pointer;--az:#00A6E8}#rr::-webkit-slider-runnable-track{height:6px;border-radius:3px;background:linear-gradient(90deg,var(--az) var(--p,20%),var(--rule) 0)}#rr::-moz-range-track{height:6px;border-radius:3px;background:linear-gradient(90deg,var(--az) var(--p,20%),var(--rule) 0)}#rr::-webkit-slider-thumb{-webkit-appearance:none;width:24px;height:24px;margin-top:-9px;border-radius:50%;background:var(--card);border:5px solid var(--az)}#rr::-moz-range-thumb{box-sizing:border-box;width:24px;height:24px;border-radius:50%;background:var(--card);border:5px solid var(--az)}\n.reaching #side,.reaching #leg,.reaching #opts,.reaching #zoom{display:none}\n#card ul{list-style:none;')
r2('#by{display:none}}','#by{display:none}#reach{top:auto;bottom:12px}.reaching #by{display:block;top:8px;bottom:auto}}')
r2('Można szukać stacji','Ze stacji można pokazać suwakiem, dokąd da się dojechać w wybranym czasie. Można szukać stacji')
r2('według godzin odjazdu, z orientacyjną ceną biletów z cenników','według godziny wyjazdu albo przyjazdu, z orientacyjną ceną biletów normalnych i studenckich z cenników')
r2('<button id="begin" type="button">Trasa</button></div></div>','<button id="begin" type="button">Trasa</button></div><div class="row modes"><button id="go-live" type="button">Pociągi na żywo</button><button id="go-mine" type="button">Moje trasy</button></div></div>')
r2('<div class="box" id="opts">','<div class="box" id="mbox" role="region" aria-labelledby="mt" hidden><div class="mh"><button id="mb" class="back" type="button" aria-label="Wróć do mapy">←</button><h2 id="mt"></h2><time id="mc"></time></div><div id="live"><div class="seg" role="group" aria-label="Tempo"><button id="l1" type="button" aria-pressed="true">Na żywo</button><button id="l60" type="button" aria-pressed="false">60× szybciej</button></div><input id="lh" class="rng" type="range" min="0" max="1439" step="1" value="0" aria-label="Godzina"><p id="ln"></p><div id="lt" hidden></div><details id="lw"><summary>Przewoźnicy</summary><div id="lk"></div></details></div><div id="mine" hidden><select id="wj" aria-label="Obszar"></select><div id="ms"></div><div id="mf" hidden><span></span><button type="button" aria-label="Wyczyść stację początkową">×</button></div><input id="mq" type="search" autocomplete="off"><ul id="mr"></ul><div id="mn" role="status" hidden></div><details id="md"><summary></summary><ul id="ml"></ul></details><details id="mo"><summary>Moje odznaki</summary><div id="mg"></div></details><p id="mw" hidden></p></div></div>\n<div class="box" id="opts">')
r2('#card ul{list-style:none;','.modes button{flex:1;padding:0 8px;font-size:14px;white-space:nowrap}.modes button+button{border-left:1px solid var(--rule)}\n#mbox{top:12px;left:12px;width:332px;max-height:calc(100% - 48px);display:flex;flex-direction:column;z-index:4;scrollbar-color:var(--soft) var(--card)}.mh{flex:none;display:flex;align-items:center;gap:4px;padding:4px 14px 4px 4px}.mh h2{flex:1;margin:0;font-size:20px;line-height:1.15}#mc{font-variant-numeric:tabular-nums;font-weight:600}#live,#mine{padding:0 14px 12px;overflow:auto;min-height:0}#mbox p{margin:8px 0 0;font-size:14px;color:var(--soft)}#mbox summary{padding:10px 0;margin-top:4px}\n#lk button{display:flex;align-items:center;gap:10px;width:100%;min-height:44px;padding:4px 8px;border:0;border-radius:4px;background:none;text-align:left;cursor:pointer}#lk button:hover{background:var(--hover)}#lk button[aria-pressed=true]{box-shadow:inset 0 0 0 2px var(--blue)}#lk i{flex:none;width:22px;height:11px;border-radius:6px}#lk small{margin-left:auto;font-size:14px;color:var(--soft);font-variant-numeric:tabular-nums}\n#lt{margin-top:12px;padding-top:12px;border-top:1px solid var(--rule)}#lt .leg{padding:0}#mbox .nx{color:var(--ink);font-weight:600}#lt ol{list-style:none;margin:0;padding:0;max-height:min(260px,35vh);overflow:auto}#lt li{display:flex;justify-content:space-between;gap:12px;padding:5px 8px 5px 0;font-size:14px}#lt li time{font-variant-numeric:tabular-nums}#lt .was{color:var(--soft)}\n#ms{padding-bottom:12px}#ms strong{display:block;font-size:28px;line-height:1.1;font-variant-numeric:tabular-nums}#ms span{display:block;margin-top:4px;font-size:14px;color:var(--soft)}.bar{display:block;height:6px;margin-top:10px;border-radius:3px;background:var(--rule);overflow:hidden}.bar i{display:block;height:100%;min-width:3px;background:#00A6E8}#mf{display:flex;align-items:center;font-weight:600}#mf span{flex:1;min-width:0}#mf button,.mx{flex:none;width:44px;height:44px;border:0;background:none;font-size:20px;cursor:pointer}#mq{width:100%;border:1px solid var(--rule);border-radius:4px}#mr,#ml{list-style:none;margin:0;padding:0}#mr button{width:100%;min-height:44px;padding:4px 14px;border:0;border-bottom:1px solid var(--rule);background:none;text-align:left;cursor:pointer}#mr button:hover,.mv:hover{background:var(--hover)}#mn{display:flex;align-items:center;gap:8px;margin-top:8px;font-size:14px}#mn span{flex:1}#mn button,.mw{flex:none;min-height:44px;padding:0 8px;border:0;background:none;color:var(--blue);font-weight:600;font-size:14px;cursor:pointer}\n#ml li{display:flex;align-items:center;border-top:1px solid var(--rule)}.mv{flex:1;min-width:0;min-height:44px;padding:8px 0;border:0;background:none;text-align:left;cursor:pointer}.mv b{display:block;font-weight:600;line-height:1.25}.mv small{display:block;margin-top:2px;font-size:13px;color:var(--soft)}\n.inmode #side,.inmode #leg,.inmode #opts{display:none}\n#card ul{list-style:none;')
r2('.reaching #by{display:block;top:8px;bottom:auto}}','.reaching #by{display:block;top:8px;bottom:auto}#mbox{right:12px;width:auto;max-height:52%}.inmode #by{display:block}}')
r2('Można szukać stacji','Tryb „Pociągi na żywo” pokazuje ruch pociągów według rozkładu, z wyszukiwarką pociągów i suwakiem godziny, a „Moje trasy” liczy przejechane kilometry, procent sieci w kraju i województwach oraz odznaki. Można szukać stacji')
r2('<button id="gray" type="button">Szare linie</button>','<button id="full" type="button" hidden>Pełny ekran</button>')
i=h.index('<p id="src">');j=h.index('</p>',i)+4;h=h[:j]+'<p id="cl"><claude-share></claude-share><claude-comment></claude-comment></p>'+h[j:]
r2('#card ul{list-style:none;','#cl{display:flex;gap:8px;margin:0;padding:0 14px 10px;--claude-color:var(--blue);--claude-background:transparent;--claude-height:44px}#cl:not(:has([action],[label])){display:none}\n#card ul{list-style:none;')
r2('<div class="row head"><h2>Trasa</h2>','<div class="row head"><button id="home" class="back" type="button" aria-label="Wróć do stacji" hidden>←</button><h2>Trasa</h2>')
r2('#plan h2{','.row .back{padding:0;font-size:24px;font-weight:400;border-radius:22px;margin-left:4px}.row .back+h2{flex:1}#plan .back:not([hidden])+h2{padding-left:4px}\n#plan h2{')
r2('<div class="box" id="opts">','<div class="box" id="ts" hidden><input id="tq" type="search" placeholder="Numer lub nazwa pociągu" aria-label="Szukaj pociągu po numerze lub nazwie" autocomplete="off"><ul id="tr"></ul></div>\n<div class="box" id="opts">')
r2('<script src="app.js"></script>','<script src="woj.js"></script>\n<script src="app.js"></script>')
r2('Tramwaje: rozkłady ZTM Warszawa','Granice województw: Państwowy Rejestr Granic (GUGiK). Tramwaje: rozkłady ZTM Warszawa')
r2('#card ul{list-style:none;','#ts{top:12px;right:12px;width:264px;z-index:4}#tq{width:100%}#tr{list-style:none;margin:0;padding:0;max-height:min(420px,60vh);overflow:auto}#tr button{display:flex;gap:10px;align-items:flex-start;width:100%;min-height:44px;padding:8px 14px;border:0;border-top:1px solid var(--rule);background:none;text-align:left;cursor:pointer}#tr button:hover,#tr .on{background:var(--hover)}#tr b{display:block;font-weight:600;line-height:1.25}#tr small{display:block;font-size:13px;color:var(--soft)}#tr p{padding:0 14px 12px}#live #ts{position:static;width:auto;margin-bottom:10px}#live #tr{max-height:30vh}\n#wj{width:100%;height:44px;margin-bottom:12px;padding:0 10px;border:1px solid var(--rule);border-radius:4px;background:var(--card);color:var(--ink);font:inherit;font-weight:600}#lh{margin-top:6px}#mg h3{margin:14px 0 2px;font-size:14px;line-height:1.3}#mg ul{list-style:none;margin:0;padding:0}#mg li{display:flex;gap:10px;align-items:center;padding:8px 0}#mg li>div{flex:1;min-width:0;display:grid;grid-template-columns:1fr auto;gap:0 8px;align-items:baseline}#mg b{font-weight:600;font-size:14px}#mg small{font-size:13px;color:var(--soft);font-variant-numeric:tabular-nums}#mg .bar{grid-column:1/-1;margin-top:5px;height:5px}#mg .bar i{min-width:0}#mg svg{flex:none;fill:none;stroke:var(--rule);stroke-width:2.5}#mg .ok circle{fill:#0079AD;stroke:#0079AD}#mg .ok path{stroke:#fff;stroke-linecap:round;stroke-linejoin:round}\n#card ul{list-style:none;')
h=re.sub(r'#rr(?=[{:])','.rng',h).replace('<input id="rr" ','<input id="rr" class="rng" ')
r2(', kolorami i kropkami przypominająca plan londyńskiego metra,',', kropkami stacji przypominająca plan londyńskiego metra,')
r2('Stacje są kropkami, linie mają kolory, a wzór','Stacje są kropkami, linie są szare i nabierają koloru po wybraniu, a wzór')
r2(' oraz wybrać jasne lub ciemne tło i wyłączyć kolory linii.',' oraz wybrać jasne lub ciemne tło.')
r2('#card ul{list-style:none;','.tn{display:flex;gap:10px;align-items:flex-start}.tn .no{min-width:40px;padding:3px 8px;border-radius:4px;font-size:15px}.tn>div{flex:1;min-width:0;line-height:1.25}.tn b{font-size:18px;font-weight:700}.tn span:not(.no){font-size:14px;color:var(--soft);font-variant-numeric:tabular-nums;white-space:nowrap}.tn small{display:block;margin-top:2px;font-size:14px;color:var(--soft)}\n#card .way .train{border-left:0;padding:0 0 12px}.ride{margin-top:6px}.pt,.mid{position:relative;padding-left:34px}.pt::before,.mid::before{content:"";position:absolute;left:8px;top:0;bottom:0;width:6px;background:var(--c)}.pt.first::before{top:19px}.pt.last::before{bottom:auto;height:19px}.pt::after{content:"";position:absolute;box-sizing:border-box;left:2px;top:10px;width:18px;height:18px;border:3px solid var(--ink);border-radius:50%;background:var(--card)}\n#card .pt{display:flex;gap:10px;align-items:baseline;width:100%;min-height:40px;padding:8px 8px 8px 34px;border:0;background:none;text-align:left;cursor:pointer;line-height:1.3}#card .pt:hover b{text-decoration:underline}.pt time,.mid .stop time{flex:none;width:46px;font-variant-numeric:tabular-nums}.pt time{font-weight:700}.pt b{font-weight:600}.mid{padding-block:2px 4px;font-size:14px;color:var(--soft)}.mid>span{display:block;margin-left:56px}.mid details{margin:0}#card .way .mid summary{padding:6px 0 6px 56px;list-style:none}.mid summary::-webkit-details-marker{display:none}.mid summary::after{content:"";display:inline-block;width:7px;height:7px;margin:0 0 3px 8px;border:solid currentColor;border-width:0 2px 2px 0;transform:rotate(45deg)}.mid [open] summary::after{transform:rotate(-135deg);margin-bottom:-1px}#card .way .mid .stop{display:flex;gap:10px;padding:4px 0;color:var(--ink)}.mid .stop::before{content:"";position:absolute;left:8px;width:6px;height:2px;background:var(--card)}#card .way .walk{margin-left:9px;padding-left:21px;margin-bottom:10px}#card .way .walk:has(+.walk){margin-bottom:4px}#card .way .walk:last-child{margin-bottom:0}#card .way .train+.walk{margin-top:4px}\n#card ul{list-style:none;')
r2('#card ul{list-style:none;','.fxb{display:inline-block;padding:1px 8px;border-radius:6px;background:#4FA800;color:#111;font-size:13px;font-weight:700;line-height:1.4;white-space:nowrap}\n#card ul{list-style:none;')
open(P+'index.html','w').write(h)
