exec(open('app7.py').read())
def ra(o,n):
    global a
    assert o in a,o[:80];a=a.replace(o,n)
# dane: flaga 256 = przystanek autobusowy (razem z 128), 512 = druga strefa ZTM; linia ma l[6]=1
rep("const {stations:ST","""// Autobusy ZTM Warszawa: przystanek wspólny z tramwajem ma jego numer, pozostałe dochodzą na końcu.
const BM=self.BUS&&TM&&BUS.n===DATA.stations.length&&BUS.l===DATA.lines.length?BUS:null,BUSC='#7B3FA0';
if(BM){for(const s of BM.st)DATA.stations.push([s[0],s[1],s[2],385+(s[3]?512:0),0]);for(const l of BM.lines)DATA.lines.push([l[0],l[1],BUSC,l[2],'t',0,1]);for(const s of BM.segs)DATA.segs.push([s[0],'a',0,s[1]]);for(const k in BM.tracks)if(!DATA.tracks[k])DATA.tracks[k]=BM.tracks[k]}
const {stations:ST""")
rep("u:true,t:true};\n","u:true,t:true,o:true};\nconst isBus=i=>!!(ST[i][3]&256),busL=l=>LN[l][6]===1,stopWord=i=>isBus(i)?'autobus':stSegs[i].some(s=>busL(s.line))?'tramwaj i autobus':'tramwaj';\n")
rep("' (tramwaj)':''","' ('+stopWord(i)+')':''")
rep("ST[i][3]&128?Math.max(26,kFit*10)","ST[i][3]&256?210:ST[i][3]&128?Math.max(26,kFit*10)")
rep("isTram(i)?show.t:stSegs","isBus(i)?show.o:isTram(i)?show.t||show.o&&stSegs[i].some(s=>busL(s.line)):stSegs")
# rysowanie
rep("tramE=CT.map(()=>({box:[1e9,1e9,-1e9,-1e9],l:[]}));","tramE=CT.map(()=>({box:[1e9,1e9,-1e9,-1e9],l:[]})),busE={box:[1e9,1e9,-1e9,-1e9],l:[]},busA=()=>BM&&show.o?Math.max(0,Math.min(1,(k-20)/16)):0,busW=()=>Math.max(.9,Math.min(2.2,lineW()*.3));")
rep("b=[1e9,1e9,-1e9,-1e9],q=tramE[ST[i][4]];","b=[1e9,1e9,-1e9,-1e9],e=edge.get(key),to=[];if(e.some(busL))to.push(busE);if(!e.every(busL))to.push(tramE[ST[i][4]]);")
rep("  q.l.push({key,p,box:b});for(let n=0;n<4;n++)q.box[n]=","  for(const q of to)q.l.push({key,p,box:b});for(const q of to)for(let n=0;n<4;n++)q.box[n]=")
rep("function drawTrams(mx,my,al,line){\n","""// Autobusy: najcieńsze i półprzezroczyste. Wszystkie ulice jedną ścieżką, żeby na skrzyżowaniach nie ciemniały.
function drawBuses(mx,my,al,line){
  const A=line!=null?1:busA()*al*.42;if(A<=0||!inView(busE.box,mx,my))return;const d=new Path2D(),tol=fine();c.lineCap=c.lineJoin='round';
  for(const e of busE.l){if(!inView(e.box,mx,my)||line!=null&&!edge.get(e.key).includes(line))continue;const p=e.p;d.moveTo(X(p[0][0]),Y(p[0][1]));for(let i=1;i<p.length;i++)if(p[i][2]*k>=tol)d.lineTo(X(p[i][0]),Y(p[i][1]))}
  c.globalAlpha=A;c.strokeStyle=gray&&line==null?theme.gray:tramCol(BUSC);c.lineWidth=line!=null?Math.max(2.6,busW()*1.9):busW();c.stroke(d);c.globalAlpha=1;
}
function drawTrams(mx,my,al,line){
  if(line!=null&&busL(line))return drawBuses(mx,my,al,line);if(line==null)drawBuses(mx,my,al);
""")
rep("const r=isTram(i)?(1+w*(hub?.4:.3))","const r=isBus(i)?(.8+w*.2)*(.5+.5*dotA[i]):isTram(i)?(1+w*(hub?.4:.3))")
rep("hub=isTram(i)?lineCount[i]>5:","hub=isTram(i)?!isBus(i)&&lineCount[i]>5:")
# trafienia
rep("  if(!b&&tramA()>.3)for(const q of tramE)if(inView(q.box))","  if(!b)for(const q of [...(tramA()>.3?tramE:[]),...(busA()>.5?[busE]:[])])if(!(b&&q===busE)&&inView(q.box))")
rep("n=edge.get(e.key);b=","n=edge.get(e.key).filter(l=>busL(l)?show.o:show.t);b=")
# karty
rep("const kind=f&128?'Przystanek tramwajowy, '","const kind=f&128?'Przystanek '+(f&256?'autobusowy':stopWord(q.id)==='tramwaj'?'tramwajowy':'tramwajowy i autobusowy')+(f&512?', 2. strefa biletowa':'')+', '")
rep("<h2>Tory tramwajowe, ${esc","<h2>${edge.get(q.key).every(busL)?'Trasa autobusów':edge.get(q.key).some(busL)?'Trasa tramwajów i autobusów':'Tory tramwajowe'}, ${esc")
rep("${isTram(i)?' <small>tramwaj</small>':''}","${isTram(i)?` <small>${stopWord(i)}</small>`:''}")
rep("f&128?'Linie tramwajowe'","f&256?'Linie autobusowe':f&128?stopWord(q.id)==='tramwaj'?'Linie tramwajowe':'Linie tramwajowe i autobusowe'")
rep("(L[0]?'Tramwaj '+esc(L[0]):'Tramwaje')","(L[6]?'Autobus '+esc(L[0]):L[0]?'Tramwaj '+esc(L[0]):'Tramwaje')")
rep("'nie zatrzymuje się tu żaden tramwaj'+","'nie zatrzymuje się tu żaden '+(isBus(q.id)?'autobus':'tramwaj')+")
# rozkład
rep("self.onTrams=()=>{\n  const J=self.RJ,Q=self.TRJ;if(!J||!Q||!TM||J.tram)return;J.tram=true;const ag=","self.onTrams=()=>cityRJ(self.TRJ,'TRAM');self.onBuses=()=>{if(BM)cityRJ(self.BRJ,'BUS')};\nfunction cityRJ(Q,kind){\n  const J=self.RJ;if(!J||!Q||!TM||J[kind])return;J[kind]=true;const ag=")
rep("for(const q of CT)J.ag.push(['TRAM','Tramwaj, '+q[0],q[1]]);","(kind==='BUS'?[CT[0]]:CT).forEach((q,n)=>J.ag.push(kind==='BUS'?['BUS','Autobus, '+q[0],BUSC,n]:['TRAM','Tramwaj, '+q[0],q[1],n]));")
rep("  T=null;self.onRJ();\n};","  T=null;self.onRJ();\n}")
rep("CT[g.g[0]-T.ag.length+CT.length][0];return m","CT[T.ag[g.g[0]][3]][0];return m")
rep("if(c==='SKM'||c==='METRO')return'ZTM';","if(c==='SKM'||c==='METRO'||c==='BUS')return'ZTM';")
rep("${tramG(g.g)&&CT[g.g[0]-T.ag.length+CT.length][2]","${tramG(g.g)&&!busG(g.g)&&CT[T.ag[g.g[0]][3]][2]")
rep("const tramG=g=>g[0]!=null&&T.ag[g[0]][0]==='TRAM';","const busG=g=>g[0]!=null&&T.ag[g[0]][0]==='BUS',tramG=g=>g[0]!=null&&(T.ag[g[0]][0]==='TRAM'||busG(g));")
rep("${tramG(g.g)?'tramwaju':'pociągu'}","${busG(g.g)?'autobusie':tramG(g.g)?'tramwaju':'pociągu'}")
rep("?'Cała trasa tramwajem.'","?'Cała trasa '+(R.legs.some(q=>q.parts.some(g=>g.r&&busG(g.g)))?'komunikacją miejską.':'tramwajem.')")
rep("', między tramwajami 2'","', na przystankach miejskich 2'")
# ceny: 2. strefa i bilety na linie L
rep("const one=st.every(v=>isTram(v)||/^(Warszawa|Metro) /.test(ST[v][0]));return flat(one?min<=20?3.4:min<=75?4.4:8.8:min<=20?3.4:min<=90?7:14)}",
"const one=st.every(v=>isTram(v)?!(ST[v][3]&512):/^(Warszawa|Metro) /.test(ST[v][0])),full=one?min<=20?3.4:min<=75?4.4:8.8:min<=20?3.4:min<=90?7:14,L=BM&&l.every(g=>busG(g.g)&&BM.local[g.g[1]])?l.reduce((s,g)=>s+BM.local[g.g[1]],0):1e9;return flat(Math.min(full,L))}")
# filtry i szukanie
rep("l=[...new Set(all.map(x=>x.g[1]))].sort((x,y)=>","num=x=>(/^\\d/.test(x)?0:1e4)+(parseInt(x.replace(/\\D/g,''))||999),l=[...new Set(all.map(x=>x.g[1]))].sort((x,y)=>num(x)-num(y)||")
rep("||parseInt(x.replace(/\\D/g,'')||999)-parseInt(y.replace(/\\D/g,'')||999)||x.localeCompare","||x.localeCompare")
rep("s[0]+' '+CT[s[4]][0]+' tramwaj'","s[0]+' '+CT[s[4]][0]+' '+stopWord(i)")
rep("tw=/^tramwaj\\s+/.test(v),num=v.replace(/^(linia|tramwaj)\\s+/","tw=/^(tramwaj|autobus)\\s+/.test(v),bw=/^autobus\\s/.test(v),num=v.replace(/^(linia|tramwaj|autobus)\\s+/")
rep("...all.filter(([l])=>l[4]==='t')","...all.filter(([l])=>l[4]==='t'&&(!tw||bw===!!l[6]))")
rep("${l[4]==='t'?`<small>${esc(CT[l[5]][0])}</small>`","${l[4]==='t'?`<small>${l[6]?'autobus, ':''}${esc(CT[l[5]][0])}</small>`")
rep("`<small>tramwaj, ${esc","`<small>${stopWord(i)}, ${esc")
# podpisy: przystanki autobusowe liczymy w tle, a układ całej mapy zapamiętujemy
rep("if(!plan||plan.focus!==fkey||plan.kFit!==kFit)plan={focus:fkey,kFit,...planLabels(","if(!plan||plan.focus!==fkey||plan.kFit!==kFit)plan=!R&&focus<0&&whole&&whole.kFit===kFit?Object.assign(whole,{focus:fkey}):{focus:fkey,kFit,...planLabels(")
rep(",R?R.ends:[])};",",R?R.ends:[])};if(!R&&focus<0)whole=plan;")
rep("function planLabels(only,first){\n","let whole=null;\nfunction planLabels(only,first){\n  const SA=ST.map((s,i)=>showAt(i));\n")
rep("const order=[...first,...ST.keys()].filter((v,n,l)=>n>=first.length||l.indexOf(v)===n),lead","const order=[...new Set(first)];first=[...order];for(let i=0;i<ST.length;i++)order.push(i);const lead")
rep("  for(let n=0;n<order.length;n++){\n    const i=order[n];if(!ST[i][0]||","  const step=n=>{\n    const i=order[n];if(!ST[i][0]||")
rep("n>=first.length&&lead.has(i))continue;","n>=first.length&&lead.has(i))return;")
rep("const k0=only?0:showAt(i),sx","const k0=only?0:SA[i],sx")
rep("(only||showAt(j)<=K*1.15);j++)","(only||SA[j]<=K*1.15);j++)")
rep("byCity[c].push(e);\n  }\n  return{at,side,dot};","byCity[c].push(e);\n  };\n  let n=0;const all=order.length,now=only||!BM?all:BM.n+first.length;while(n<now)step(n++);\n  if(n<all){for(let i=n;i<all;i++){at[order[i]]=Infinity;side[order[i]]=0;dot[order[i]]=SA[order[i]]}\n    const kf=kFit,go=()=>{if(kFit!==kf)return;const t=performance.now();while(n<all&&performance.now()-t<7)step(n++);if(n<all)setTimeout(go,busy()?60:4);else ask()};setTimeout(go,60)}\n  return{at,side,dot};")
# szybkość: autobusy w osobnym zestawie odjazdów, przeglądane tylko tam, gdzie mogą pomóc
rep("function dayConns(d){\n  const key=realDay(d);if(T.days.has(key))return T.days.get(key);","""const BIG=48;let busNear=null;
function busUse(a,b){ // do kiedy (w minutach od wyjazdu) brać pod uwagę autobusy; 0 = wcale
  if(!BM)return 0;if(!busNear){const s=[];for(let i=BM.n;i<ST.length;i++)s.push(ST[i]);busNear=v=>isTram(v)?ST[v][4]===0:s.some(q=>Math.abs(q[1]-ST[v][1])<1&&Math.abs(q[2]-ST[v][2])<1)}
  const x=busNear(a),y=busNear(b);if(x&&y)return 1e9;if(y)return b<BIG?0:1e9;return x&&a>=BIG?240:0;
}
function dayConns(d,bus){
  const rd=realDay(d),key=rd+(bus?1000:0);if(T.days.has(key))return T.days.get(key);""")
rep("if(Q.mask[i]>>>key&1){","if(Q.mask[i]>>>rd&1&&!!Q.run[i].bus===!!bus){")
rep("const r={g,S,arr,dep,","const r={g,S,arr,dep,bus:J.ag[p[0]][0]==='BUS',")
rep("first=dayOf(t0)-1,hom=new Map();","first=dayOf(t0)-1,hom=new Map(),busTo=t0+busUse(a,b);")
rep("for(let s=0;first+s<=dayOf(t);s++){\n      const X=slots[s]||(slots[s]=(d=>({D:dayConns(d),d,c:null}))(first+s));","for(let s=0;first+(s>>1)<=dayOf(t);s++){\n      if(s&1&&t>=busTo)continue;const X=slots[s]||(slots[s]=(d=>({D:dayConns(d,s&1),d,c:null}))(first+(s>>1)));")
rep("full=i=>ST[i][0]+(isTram(i)?', '+(","full=i=>ST[i][0]+(isTram(i)?', '+(isBus(i)?'autobus':")
rep("+', '+esc(CT[ST[q.id][4]][0]):f&64","+', '+(f&256?'ZTM ':'')+esc(CT[ST[q.id][4]][0]):f&64")
rep("const wd=g=>g.tram?Math.max(2.5,W2*.62):W2;","const wd=g=>g.col===BUSC?Math.max(2.2,W2*.48):g.tram?Math.max(2.5,W2*.62):W2;")
rep("  for(let i=0;i<ST.length;i++){\n    const s=ST[i];if(!s[0])continue;\n    const x=X(s[1])","  const upTo=BM&&!R&&focus<0&&k<205&&!ring.size?BM.n:ST.length;if(upTo<ST.length)for(let i=upTo;i<ST.length;i++)dotA[i]=labA[i]=0;\n  for(let i=0;i<upTo;i++){\n    const s=ST[i];if(!s[0])continue;\n    const x=X(s[1])")
r2("#leg{right:68px;bottom:64px;width:272px}","#leg{right:68px;bottom:64px;width:272px;max-height:calc(100vh - 76px);overflow:auto}#leg summary{position:sticky;top:0;background:var(--card);z-index:1}")
rep("isTram(+d.st)?110:60","isBus(+d.st)?240:isTram(+d.st)?110:60")
rep("isTram(i)?110:kFit*9","isBus(i)?240:isTram(i)?110:kFit*9")
rep("SKM:'#8061C0'","SKM:'#A30D2E'")
rep("onDark={[IC.EIP]:'#5B78D6'}","onDark={[IC.EIP]:'#5B78D6','#A30D2E':'#D94A68'}")
rep("const kMax=450,","const kMax=1000,")
# legenda
rep("if(TM)$('s-t').onchange","if(BM){$('rows').insertAdjacentHTML('beforeend',`<label for=\"s-o\"><input type=\"checkbox\" id=\"s-o\" checked><svg width=\"52\" height=\"18\" aria-hidden=\"true\"><path d=\"M2 9H50\" stroke=\"var(--demo)\" stroke-width=\"1.7\" opacity=\".5\"/><circle cx=\"26\" cy=\"9\" r=\"2.3\" fill=\"var(--card)\" stroke=\"var(--ink)\" stroke-width=\"1.2\"/></svg><span>Autobusy ZTM</span><small>po zbliżeniu</small></label>`);$('s-o').onchange=e=>{show.o=e.target.checked;ask()}}\nif(TM)$('s-t').onchange")
rep("if(TM&&d.show&&d.show.t===false)","if(BM&&d.show&&d.show.o===false){show.o=false;$('s-o').checked=false}if(TM&&d.show&&d.show.t===false)")
rep("${lines?'","${lines?'") if a.count("${lines?'")==1 else None
open(P+'app.js','w').write(a)
r2('<script src="app.js"></script>','<script src="buses.js"></script>\n<script src="app.js"></script>');r2('<script src="tramrj.js"></script>','<script src="tramrj.js"></script>\n<script src="busrj.js"></script>')
r2("cieńszymi liniami i mniejszymi kropkami.","cieńszymi liniami i mniejszymi kropkami, a w Warszawie także wszystkie autobusy ZTM, jeszcze cieńszymi, półprzezroczystymi liniami.")
r2("Tramwaje: rozkłady","Autobusy: rozkład i ceny biletów ZTM Warszawa z tego samego opracowania. Tramwaje: rozkłady")
open(P+'index.html','w').write(h)
