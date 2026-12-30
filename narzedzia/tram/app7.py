P='/home/user/mapa-kolejowa/';W='/sciezka/robocza/work/'
a=open(W+'app.v6.js').read();h=open(W+'index.v6.html').read()
def rep(o,n,c=1):
    global a
    assert a.count(o)==c,(a.count(o),o[:90]);a=a.replace(o,n)
def r2(o,n):
    global h
    assert h.count(o)==1,(h.count(o),o[:90]);h=h.replace(o,n)
rep("const {stations:ST","""// Tramwaje dokładamy do stacji i linii kolejowych: flaga 128, miasto w s[4], rodzaj linii 't'.
const TM=self.TRAM&&TRAM.n===DATA.stations.length?TRAM:null,CT=TM?TM.cities:[];
if(TM){for(const s of TM.st)DATA.stations.push([s[0],s[1],s[2],129,s[3]]);for(const l of TM.lines)DATA.lines.push([l[0],l[1],CT[l[2]][1],l[3],'t',l[2]]);for(const s of TM.segs)DATA.segs.push([s[0],'a',0,s[1]]);Object.assign(DATA.tracks,TM.tracks);if(self.CENY)CENY.m=TM.fares}
const {stations:ST""")
rep("const show={a:true,b:true,r:true,u:true};","const show={a:true,b:true,r:true,u:true,t:true};\nconst isTram=i=>!!(ST[i][3]&128),full=i=>ST[i][0]+(isTram(i)?', '+(CT[ST[i][4]][0].startsWith('Śląsk')?'tramwaj':CT[ST[i][4]][0]):''),both=i=>ST[i][0]+(isTram(i)?' (tramwaj)':'');")
rep("const a=Math.floor(key/1e4),b=key%1e4,d=TR[a+','+b]||[],p=[[ST[a][1],ST[a][2]]];\n  let x=Math.round(p[0][0]*100),y=Math.round(p[0][1]*100);","const a=Math.floor(key/1e4),b=key%1e4,d=TR[a+','+b]||[],p=[[ST[a][1],ST[a][2]]],sc=ST[a][3]&128?500:1000;\n  let x=Math.round(p[0][0]*sc),y=Math.round(p[0][1]*sc);")
rep("p.push([x/100,y/100])","p.push([x/sc,y/sc])")
rep("LN[s.line][4]!=='m')s.path","LN[s.line][4]!=='m'&&LN[s.line][4]!=='t')s.path")
rep("const showAt=i=>i<48","const showAt=i=>ST[i][3]&128?Math.max(26,kFit*10):i<48")
rep("const stationOn=i=>stSegs","const stationOn=i=>isTram(i)?show.t:stSegs")
rep("if(s.st!==st||LN[s.line][4]==='z')continue;","if(s.st!==st||LN[s.line][4]==='z'||LN[s.line][4]==='t')continue;")
rep("function drawLines(list,w,faint){","""// Tramwaje: każdy tor raz, cienką kreską w kolorze miasta, dopiero gdy widać miasto z bliska
const tramW=()=>Math.max(1.1,Math.min(3,lineW()*.43)),tramA=()=>show.t?Math.max(0,Math.min(1,(k-7)/5)):0,tramE=CT.map(()=>({box:[1e9,1e9,-1e9,-1e9],l:[]}));
for(const[key,p]of shape){const i=Math.floor(key/1e4);if(!isTram(i))continue;const b=[1e9,1e9,-1e9,-1e9],q=tramE[ST[i][4]];for(const t of p){b[0]=Math.min(b[0],t[0]);b[1]=Math.min(b[1],t[1]);b[2]=Math.max(b[2],t[0]);b[3]=Math.max(b[3],t[1])}
  q.l.push({key,p,box:b});for(let n=0;n<4;n++)q.box[n]=(n<2?Math.min:Math.max)(q.box[n],b[n])}
const inView=(b,mx=0,my=0)=>!(X(b[2])<-30-mx||X(b[0])>W+30+mx||Y(b[3])<-30-my||Y(b[1])>H+30+my);
function drawTrams(mx,my,al,line){
  const A=line!=null?1:tramA()*al;if(A<=0)return;c.lineCap=c.lineJoin='round';
  tramE.forEach((q,n)=>{if(!inView(q.box,mx,my)||line!=null&&LN[line][5]!==n)return;const d=new Path2D();
    for(const e of q.l){if(!inView(e.box,mx,my)||line!=null&&!edge.get(e.key).includes(line))continue;const p=e.p;d.moveTo(X(p[0][0]),Y(p[0][1]));for(let i=1;i<p.length;i++)if(p[i][2]*k>=.4)d.lineTo(X(p[i][0]),Y(p[i][1]))}
    c.globalAlpha=A;c.strokeStyle=gray&&line==null?theme.gray:tramCol(CT[n][1]);c.lineWidth=line!=null?Math.max(3,tramW()*1.5):tramW();c.stroke(d)});
  c.globalAlpha=1;
}
// na ciemnym tle kolory miast rozjaśniamy
const lit=new Map(),tramCol=h=>{if(theme!==THEMES.dark)return h;let v=lit.get(h);if(!v){v='#'+[1,3,5].map(i=>Math.round(parseInt(h.slice(i,i+2),16)*.62+97).toString(16).padStart(2,'0')).join('');lit.set(h,v)}return v};
function drawLines(list,w,faint){""")
rep("    if(focus>=0){for(const[q,p]of l)","    const tl=focus>=0&&LN[focus][4]==='t';drawTrams(mx,my,faded?.3:focus>=0?.25:1);\n    if(tl){drawLines(l,w,.16);drawTrams(mx,my,1,focus)}\n    else if(focus>=0){for(const[q,p]of l)")
rep("hub=lineCount[i]>2||i<48;\n    const r=((","hub=isTram(i)?lineCount[i]>5:lineCount[i]>2||i<48;\n    const r=isTram(i)?(1+w*(hub?.4:.3))*(.5+.5*dotA[i]):((")
# plan podpisów
rep("    for(const q of put){const dx=","    const tm=isTram(i);if(tm&&!byCity[ST[i][4]]){const b=tramE[ST[i][4]].box;byCity[ST[i][4]]=put.filter(q=>q.x>b[0]-16&&q.x<b[2]+16&&q.y>b[1]-3&&q.y<b[3]+3)}\n    for(const q of tm?byCity[ST[i][4]]:put){const dx=")
rep("    put.push({x:sx,y:sy,b:best&&best.b});","    const e={x:sx,y:sy,b:best&&best.b};put.push(e);if(tm)byCity[ST[i][4]].push(e);else for(const c in byCity)byCity[c].push(e);")
rep("at=[],side=[],dot=[],put=[],PAD","at=[],side=[],dot=[],put=[],byCity={},PAD")
rep("for(let j=i+1;j<ST.length&&(only||showAt(j)<=K*1.15);j++){if(only&&!only.has(j))continue;","for(let j=i+1;j<ST.length&&(only||showAt(j)<=K*1.15);j++){if(only&&!only.has(j)||Math.abs(ST[j][1]-sx)*K>190)continue;")
# trafienia
rep("  return b;\n}\n// --- karta","""  if(!b&&tramA()>.3)for(const q of tramE)if(inView(q.box))for(const e of q.l){if(!(x>X(e.box[0])-9&&x<X(e.box[2])+9&&y>Y(e.box[1])-9&&y<Y(e.box[3])+9))continue;
    for(let i=1;i<e.p.length;i++){const ax=X(e.p[i-1][0]),ay=Y(e.p[i-1][1]),bx=X(e.p[i][0]),by=Y(e.p[i][1]),l=(bx-ax)**2+(by-ay)**2,t=l?Math.max(0,Math.min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/l)):0,d=Math.hypot(ax+(bx-ax)*t-x,ay+(by-ay)*t-y);if(d<bd){bd=d;const n=edge.get(e.key);b=n.length>1?{type:'track',key:e.key}:{type:'line',id:n[0]}}}}
  return b;
}
// --- karta""")
rep("const near=ST.map(()=>[]);  //","const near=ST.map(()=>[]);  // (między przystankami tramwajowymi do 300 m)\n//")
rep("if(d<.6&&(ST[p][3]&1)","if(d<(isTram(p)&&isTram(q)?.3:.6)&&(ST[p][3]&1)")
rep("const kind=f&64?","const kind=f&128?'Przystanek tramwajowy, '+esc(CT[ST[q.id][4]][0]):f&64?")
rep("if(near[q.id].length)h+=`<p>Tuż obok:</p><div class=\"act\">${near[q.id].sort((p,r)=>p[1]-r[1]).map(([i])=>`<button data-st=\"${i}\">${esc(ST[i][0])}</button>`).join('')}</div>`;",
 """const by1=near[q.id].filter(([i])=>!(f&128&&isTram(i))).sort((p,r)=>p[1]-r[1]),by2=[...by1.filter(([i])=>!isTram(i)),...by1.filter(([i])=>isTram(i)).slice(0,4)];
    if(by2.length)h+=`<p>Tuż obok:</p><div class="act">${by2.map(([i])=>`<button data-st="${i}">${esc(ST[i][0])}${isTram(i)?' <small>tramwaj</small>':''}</button>`).join('')}</div>`;""")
rep("${f&64?'Linie metra':'Linie kolejowe'}","${f&128?'Linie tramwajowe':f&64?'Linie metra':'Linie kolejowe'}")
rep("<span>${esc(LN[l][1])}</span></button>${ss.map(","<span>${esc(LN[l][1])}</span></button>${f&128?'':ss.map(")
rep("  else if(q.type==='rel')h=relCard(q);","  else if(q.type==='rel')h=relCard(q);\n  else if(q.type==='track')h+=`<h2>Tory tramwajowe, ${esc(CT[ST[q.key%1e4][4]][0])}</h2><p>${esc(ST[Math.floor(q.key/1e4)][0])} – ${esc(ST[q.key%1e4][0])}. Jeżdżą tędy linie:</p><ul>${edge.get(q.key).map(l=>`<li><button data-line=\"${l}\">${badge(l)}<span>${esc(LN[l][1])}</span></button></li>`).join('')}</ul>`;")
rep("h+=`<h2>${L[4]==='m'?","h+=`<h2>${L[4]==='t'?(L[0]?'Tramwaj '+esc(L[0]):'Tramwaje')+', '+esc(CT[L[5]][0]):L[4]==='m'?")
rep("    for(const s of ss)h+=`<li><button data-seg=","    if(L[4]==='t')h+=ss.map((s,n)=>`${n?'<li><p>Wariant trasy:</p></li>':''}`+s.path.map(v=>`<li><button data-st=\"${v}\">${esc(ST[v][0])}</button></li>`).join('')).join('');\n    else for(const s of ss)h+=`<li><button data-seg=")
rep("fly(Math.max(k,60),ST[+d.st][1],ST[+d.st][2])","fly(Math.max(k,isTram(+d.st)?110:60),ST[+d.st][1],ST[+d.st][2])")
rep("fly(Math.max(k,kFit*9),ST[i][1],ST[i][2])","fly(Math.max(k,isTram(i)?110:kFit*9),ST[i][1],ST[i][2])")
rep("Math.max(3,b[3]-b[1]),18))","Math.max(isTr?1:3,b[3]-b[1]),isTr?90:18))")
rep("(W-l-r)/Math.max(3,b[2]-b[0])","(W-l-r)/Math.max(isTr?1:3,b[2]-b[0])")
rep("function frame(b){const","function frame(b){const isTr=TM&&Math.max(b[2]-b[0],b[3]-b[1])<40&&tramE.some(q=>b[0]>=q.box[0]-3&&b[2]<=q.box[2]+3&&b[1]>=q.box[1]-3&&b[3]<=q.box[3]+3);const")
rep("for(const s of segs)s.path.forEach((v,i)=>{if(!i)return;const u=s.path[i-1],key=Math.min(u,v)*1e4+Math.max(u,v);if(!E.has","for(const s of segs)if(LN[s.line][4]!=='t')s.path.forEach((v,i)=>{if(!i)return;const u=s.path[i-1],key=Math.min(u,v)*1e4+Math.max(u,v);if(!E.has")
rep("for(const[v,d]of l)net[u].push","for(const[v,d]of l)if(!isTram(u)&&!isTram(v))net[u].push")
rep("colAg=g=>T.ag","colAg=g=>T.ag[g[0]][2]?T.ag[g[0]][2]:T.ag")
rep("self.onRJ=()=>{","""// Rozkład tramwajów przychodzi osobnym plikiem: rozwijamy go do tej samej postaci co kolejowy.
self.onTrams=()=>{
  const J=self.RJ,Q=self.TRJ;if(!J||!Q||!TM||J.tram)return;J.tram=true;const ag=J.ag.length,hop=new Map(),dig='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ';
  for(const q of CT)J.ag.push(['TRAM','Tramwaj, '+q[0],q[1]]);
  for(const[ci,no,n,q,pt]of Q.runs){
    const s=[];for(let i=1;i<q.length;i++){const u=q[i-1]+TM.n,v=q[i]+TM.n,key=u*1e4+v;let h=hop.get(key);if(h==null){h=J.hops.length;J.hops.push([u,v]);hop.set(key,h)}s.push(h)}
    J.seq.push(s);J.poc.push([ag+ci,no,0,J.seq.length-1,n,31,'',pt.map(p=>{const o=[];for(const x of p[0])o.push(dig.indexOf(x),0);return o}),0,pt.map(p=>{const o=[];let t=0;for(let i=0;i<p[1].length;i+=2){t+=p[1][i];o.push(t,Q.masks[p[1][i+1]],0)}return o})]);
  }
  T=null;self.onRJ();
};
self.onRJ=()=>{""")
rep("const y={v:u,t:ta,on:ta+CHANGE,","const y={v:u,t:ta,on:ta+(ST[u][3]&128?2:CHANGE),")
rep("const trainName=g=>g[2]?","const tramG=g=>g[0]!=null&&T.ag[g[0]][0]==='TRAM';\nconst trainName=g=>g[2]?")
rep("  l.push(`Na przesiadkę liczymy co najmniej ${CHANGE} minut.`);","  l.push(`Na przesiadkę liczymy co najmniej ${CHANGE} minut${R.legs.some(q=>q.parts.some(g=>g.r&&tramG(g.g)))?', między tramwajami 2':''}.`);")
rep("Zostajesz w tym samym pociągu","Zostajesz w tym samym ${tramG(g.g)?'tramwaju':'pociągu'}");rep("'<li class=\"walk\"><b>Zostajesz w tym samym ${tramG(g.g)?'tramwaju':'pociągu'}</b></li>'","`<li class=\"walk\"><b>Zostajesz w tym samym ${tramG(g.g)?'tramwaju':'pociągu'}</b></li>`")
rep("'Pierwszy pociąg rano w tę stronę':'Następny pociąg w tę stronę'} o ${hmDay(g.dep)}, stacja ","'Pierwszy kurs rano w tę stronę':'Następny kurs w tę stronę'} o ${hmDay(g.dep)}, ")
rep("${esc(trainName(g.g))}${g.no?","${esc(trainName(g.g))}${tramG(g.g)&&CT[g.g[0]-T.ag.length+CT.length][2]>>>realDay(dayOf(g.dep))&1?' (rozkład z podobnego dnia)':''}${g.no?")
rep("${stopsText(g.stops.length)}</summary>","${tramG(g.g)?g.stops.length+' '+(g.stops.length%10>1&&g.stops.length%10<5&&(g.stops.length%100<10||g.stops.length%100>20)?'przystanki':'przystanków'):stopsText(g.stops.length)}</summary>")
# filtry: na przystanku wybór linii
rep("&&(q.ag==null||T.poc[r.g][0]===q.ag);","&&(q.ag==null||(isTram(q.id)?T.poc[r.g][1]===q.ag:T.poc[r.g][0]===q.ag));")
rep("function filters(q,all){","function filters(q,all){\n  if(isTram(q.id)){const l=[...new Set(all.map(x=>x.g[1]))].sort((x,y)=>parseInt(x.replace(/\\D/g,'')||999)-parseInt(y.replace(/\\D/g,'')||999)||x.localeCompare(y));return l.length>1?`<div class=\"flt\"><select id=\"ag\" aria-label=\"Linia\"><option value=\"\">Wszystkie linie</option>${l.map(x=>`<option value=\"${esc(x)}\"${x===q.ag?' selected':''}>Linia ${esc(x)}</option>`).join('')}</select></div>`:''}")
rep("nie zatrzymuje się tu żaden pociąg.","${isTram(q.id)?'nie zatrzymuje się tu żaden tramwaj'+(CT[ST[q.id][4]][3]?'. '+esc(CT[ST[q.id][4]][0])+' nie udostępnia rozkładu tramwajów, więc znamy tylko tory i przystanki':''):'nie zatrzymuje się tu żaden pociąg'}.")
rep("const some=q.all?","const rough=isTram(q.id)&&CT[ST[q.id][4]][2]?'<p>Miasto nie podało jeszcze rozkładu na wszystkie te dni. W brakujące dni pokazujemy kursy z podobnego dnia.</p>':'';const some=q.all?")
rep("Pokaż wszystkie trasy</button></div>`:''}${validity()}","Pokaż wszystkie trasy</button></div>`:''}${rough}${validity()}")
# rysowanie trasy
rep("return{col:hub&&edge.has(key)","return{tram:isTram(u),col:hub&&edge.has(key)")
rep("return{g,r:q.r,col:colAg(g),","return{g,r:q.r,tram:tramG(g),col:colAg(g),")
rep("by.get(g.col).push(g.edges[0])}\n    for(const[col,E]of by){","by.get(g.col).push(g.edges[0])}\n    for(const[col,E]of by){const tram=isTram(E[0].u);")
rep("o.push({g:{col},run});","o.push({g:{col,tram},run});")
rep("c.strokeStyle=theme.bg;c.lineWidth=W2+4;if(!R.hub||!busy())for(const[,q]of L)c.stroke(q);","const wd=g=>g.tram?Math.max(2.5,W2*.62):W2;c.strokeStyle=theme.bg;if(!R.hub||!busy())for(const[g,q]of L){c.lineWidth=wd(g)+(g.tram?3:4);c.stroke(q)}")
rep("onDark[g.col]||g.col);c.lineWidth=g.walk?3:W2;","onDark[g.col]||(g.tram?tramCol(g.col):g.col));c.lineWidth=g.walk?3:wd(g);")
# szukanie
rep("const idx=ST.map((s,i)=>[fold(s[0]),i])","const idx=ST.map((s,i)=>[fold(isTram(i)?s[0]+' '+CT[s[4]][0]+' tramwaj':s[0]),i])")
rep("const ls=lines?LN.map((l,i)=>[l,i]).filter(([l])=>l[0]&&fold(l[0])===v.replace(/^linia\\s+/,'')).slice(0,2):[];","const tw=/^tramwaj\\s+/.test(v),num=v.replace(/^(linia|tramwaj)\\s+/,'').split(/\\s+/),all=lines?LN.map((l,i)=>[l,i]).filter(([l])=>l[0]&&fold(l[0])===num[0]&&(num.length<2||l[4]==='t'&&num.slice(1).every(t=>fold(CT[l[5]][0]).includes(t)))):[],ls=[...(tw?[]:all.filter(([l])=>l[4]!=='t').slice(0,2)),...all.filter(([l])=>l[4]==='t').slice(0,CT.length)];")
rep("${badge(i)}<span>${esc(l[1])}</span></button></li>`).join('')+f","${badge(i)}<span>${esc(l[1])}</span>${l[4]==='t'?`<small>${esc(CT[l[5]][0])}</small>`:''}</button></li>`).join('')+f")
rep("<span>${esc(ST[i][0])}</span>${ST[i][3]&1?'':","<span>${esc(ST[i][0])}</span>${isTram(i)?`<small>tramwaj, ${esc(CT[ST[i][4]][0])}</small>`:ST[i][3]&1?'':")
rep("value=\"${v==null?'':esc(ST[v][0])}\"","value=\"${v==null?'':esc(full(v))}\"")
rep("f.value=ST[route.stops[i]][0]","f.value=full(route.stops[i])")
rep("names:route.stops.map(v=>v==null?null:ST[v][0])","names:route.stops.map(v=>v==null?null:full(v))")
rep("ST.findIndex(s=>s[0]===n)","ST.findIndex((s,j)=>full(j)===n)")
rep("`<li><p>Nie ma takiej stacji${lines","`<li><p>Nie ma takiej stacji ani przystanku${lines")
# legenda
rep("for(const s in STATUS)$('s-'+s).onchange","if(TM)$('rows').insertAdjacentHTML('beforeend',`<label for=\"s-t\"><input type=\"checkbox\" id=\"s-t\" checked><svg width=\"52\" height=\"18\" aria-hidden=\"true\"><path d=\"M2 9H50\" stroke=\"var(--demo)\" stroke-width=\"2.4\"/><circle cx=\"26\" cy=\"9\" r=\"3\" fill=\"var(--card)\" stroke=\"var(--ink)\" stroke-width=\"1.4\"/></svg><span>Tramwaje</span><small>po zbliżeniu</small></label>`);\nif(TM)$('s-t').onchange=e=>{show.t=e.target.checked;ask()};\nfor(const s in STATUS)$('s-'+s).onchange")
rep("show[s]=false;$('s-'+s).checked=false}\n","show[s]=false;$('s-'+s).checked=false}if(TM&&d.show&&d.show.t===false){show.t=false;$('s-t').checked=false}\n")
# ceny
rep("if(c==='SKM'||c==='METRO')return'ZTM';","if(c==='SKM'||c==='METRO')return'ZTM';if(c==='TRAM'){const m=CT[g.g[0]-T.ag.length+CT.length][0];return m==='Warszawa'?'ZTM':'M:'+m}")
rep("  switch(kind){\n    case'IC':return ic();","  if(kind.startsWith('M:')){const t=CENY.m&&CENY.m[kind.slice(2)];if(!t)return null;if(t.one)return flat(t.one*l.length);const x=t.find(q=>min<=q[0]);return flat(x?x[1]:Math.ceil(min/t[t.length-1][0])*t[t.length-1][1])}\n  switch(kind){\n    case'IC':return ic();")
rep("&&(k!=='ZTM'||g.arr-z.l[0].dep<=75))","&&(k!=='ZTM'&&!k.startsWith('M:')||g.arr-z.l[0].dep<=(k==='ZTM'?75:cityMax(k))))")
rep("function priceOf(o){","const cityMax=k=>{const t=CENY.m&&CENY.m[k.slice(2)];return t&&!t.one?t[t.length-1][0]:1e4};\nfunction priceOf(o){")
rep("/^(Warszawa|Metro) /.test(ST[v][0])","isTram(v)||/^(Warszawa|Metro) /.test(ST[v][0])")
rep("const name=t=>KIND[t.k]||","const name=t=>t.k.startsWith('M:')?'bilet miejski, '+t.k.slice(2):KIND[t.k]||")
rep("sel.ag=e.target.value===''?null:+e.target.value","sel.ag=e.target.value===''?null:isTram(sel.id)?e.target.value:+e.target.value")
rep("<p>${esc(A)} – ${esc(B)}, ok. ${Math.round(g.km*100)*10} m</p>","<p>${esc(both(g.ids[0]))} – ${esc(both(g.ids[1]))}, ok. ${Math.round(g.km*100)*10} m</p>")
rep("Ten przewoźnik ma dwie taryfy, stąd widełki.</p>';","Ten przewoźnik ma dwie taryfy, stąd widełki.</p>';\n  if(q.tk.some(t=>t.k==='ZTM'||t.k.startsWith('M:')))h+='<p>Bilet miejski: najtańszy papierowy czasowy albo jednorazowy na ten przejazd. W aplikacjach bywa taniej, a mieszkańcy często mają zniżki.</p>';")
rep("'Ta trasa korzysta tylko z pociągów regionalnych.'","R.legs.every(q=>q.parts.every(g=>!g.r||tramG(g.g)))?'Cała trasa tramwajem.':'Ta trasa nie korzysta z pociągów dalekobieżnych.'")
rep("p.push([ST[b][1],ST[b][2]]);shape.set(key,weigh(p));","p.push([ST[b][1],ST[b][2]]);shape.set(key,weigh(curve(p)));")
rep("const shape=new Map();","""// Zaokrąglamy tylko narożniki, najwyżej o kilka metrów. Proste odcinki zostają idealnie proste.
// Punkty dołożone mają małą wagę, więc przy oddaleniu znikają.
function curve(p){
  const n=p.length;if(n<3)return p;const o=[p[0]];
  for(let i=1;i<n-1;i++){
    const a=p[i-1],b=p[i],d=p[i+1],ax=a[0]-b[0],ay=a[1]-b[1],dx=d[0]-b[0],dy=d[1]-b[1],la=Math.hypot(ax,ay)||1e-9,ld=Math.hypot(dx,dy)||1e-9;
    const w=Math.PI-Math.acos(Math.max(-1,Math.min(1,(ax*dx+ay*dy)/la/ld)));if(w<.015){o.push(b);continue}
    const r=Math.min(la*.5,ld*.5,.012/Math.sin(w/2)),m=Math.min(8,1+Math.ceil(w/.06)),A=[b[0]+ax/la*r,b[1]+ay/la*r],D=[b[0]+dx/ld*r,b[1]+dy/ld*r];
    for(let j=0;j<=m;j++){const s=j/m,u=1-s;o.push([u*u*A[0]+2*u*s*b[0]+s*s*D[0],u*u*A[1]+2*u*s*b[1]+s*s*D[1]])}
  }
  o.push(p[n-1]);return o;
}
const fine=()=>k>120?.03:.45;
const shape=new Map();""")
rep("gap=w*1.12,tol=.45/k;","gap=w*1.12,tol=fine()/k;")
rep("if(p[i][2]*k>=.4)d.lineTo","if(p[i][2]*k>=fine())d.lineTo")
open(P+'app.js','w').write(a)
r2('<script src="app.js"></script>\n<script src="trains.js"></script>','<script src="trams.js"></script>\n<script src="app.js"></script>\n<script src="trains.js"></script>\n<script src="tramrj.js"></script>')
r2('placeholder="Szukaj stacji lub linii" aria-label="Szukaj stacji lub numeru linii"','placeholder="Szukaj stacji lub linii" aria-label="Szukaj stacji, przystanku lub numeru linii"')
r2("Można szukać stacji i linii,","Po zbliżeniu widać też tramwaje we wszystkich polskich miastach, cieńszymi liniami i mniejszymi kropkami. Można szukać stacji, przystanków i linii,")
r2("WKD i ZTM według doniesień prasowych.","WKD, ZTM i część miast według doniesień prasowych; Poznań, Szczecin i GZM z cenników.")
r2("Położenia: ©","Tramwaje: rozkłady ZTM Warszawa, ZTP Kraków, ZDiT Łódź, MPK Wrocław, ZTM Poznań, ZTM Gdańsk, ZTM GZM, ZDiTM Szczecin, ZDMiKP Bydgoszcz, MZK Toruń, MPK Częstochowa, ZDZiT Olsztyn, ZKM Elbląg i MZK Gorzów (część w opracowaniu Mikołaja Kuranowskiego i Otwartych Danych Transportowych), pobrane 29.12.2026; Grudziądz bez rozkładu. Położenia: ©")
h=h.replace('Kolejowa mapa Polski','Transport Polska');a=a.replace('Kolejowa mapa Polski','Transport Polska');open(P+'app.js','w').write(a)
open(P+'index.html','w').write(h)
