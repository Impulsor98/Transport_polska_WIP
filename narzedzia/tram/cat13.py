# --- nagłówek pociągu: nazwa na pierwszym planie, numer obok, niżej przewoźnik; przejazd jako kawałek linii ze stacjami
rep("function connCard(){","""const trainHead=(g,no,sub)=>{const m=/^(\\S+)\\s*(.*)$/.exec(no||''),nr=m?m[1]:'',name=m&&m[2],who=trainName(g),low=[name?who:'',sub].filter(Boolean).join(', ');
  return`<div class="tn">${pill(g[1]||T.ag[g[0]][0],colAg(g))}<div><b>${esc(name||who)}</b>${nr?` <span>${esc(nr)}</span>`:''}${low?`<small>${esc(low)}</small>`:''}</div></div>`};
const placesText=(g,n)=>tramG(g.g)||g.r.fx?n+' '+(n===1?'przystanek':n%10>1&&n%10<5&&(n%100<10||n%100>20)?'przystanki':'przystanków'):stopsText(n);
const pointRow=(t,v,cls)=>`<button class="pt ${cls}" data-st="${v}"><time>${hm(t)}</time><b>${esc(ST[v][0])}</b></button>`;
function connCard(){""")
cut("      h+=`<li style=\"--c:${cssCol(g.col)}\"><div class=\"leg\">${pill(g.g[1]||T.ag[g.g[0]][0],g.col)}<b>${hm(g.dep)}","    });\n    h+='</ol>';","""      const mid=g.stops.slice(1,-1),len=`${minText(g.min)}, ${kmText(g.km)} km`,Z=g.ids[g.ids.length-1];
      h+=`<li class="train" style="--c:${cssCol(g.col)}">${trainHead(g.g,g.no,'kierunek '+ST[g.end][0]+(tramG(g.g)&&!busG(g.g)&&CT[T.ag[g.g[0]][3]][2]>>>realDay(dayOf(g.dep))&1?' (rozkład z podobnego dnia)':''))}
        <div class="ride">${pointRow(g.dep,g.ids[0],'first')}<div class="mid"><span>${len}</span>${mid.length?`<details><summary>${placesText(g,mid.length)} po drodze</summary>${mid.map(([v,m])=>`<button data-st="${v}" class="stop"><time>${hm(m)}</time><span>${esc(ST[v][0])}</span></button>`).join('')}</details>`:''}</div>${pointRow(g.arr,Z,'last')}</div>
        ${T.ag[g.g[0]][0]==='METRO'?'<p>Metro kursuje co kilka minut, godziny są orientacyjne.</p>':''}${g.r.fx&&abroad(g)?'<p>Godziny za granicą także według czasu polskiego.</p>':''}${g.r.occ?`<p>Pociąg okazjonalny, ${legDays(g.g,g.stops[0][0],g.stops[g.stops.length-1][0])}.</p>`:''}</li>`;
""")
rep("${no?`<p>${esc(trainName(r.g))} ${esc(no)}</p>`:''}<div class=\"way\">","${no?trainHead(r.g,no):''}<div class=\"way\">")
rep("el.innerHTML=`<div class=\"leg\">${pill(g[1]||T.ag[g[0]][0],colAg(g))}<b>${esc(ST[S[0]][0])} – ${esc(ST[S[N]][0])}</b></div><p>${esc(trainName(g))}${no?' '+esc(no):''}</p>","el.innerHTML=`${trainHead(g,no)}<p class=\"nx\">${esc(ST[S[0]][0])} – ${esc(ST[S[N]][0])}</p>")
rep("<p class=\"nx\">${at}</p>","<p>${at}</p>")
# --- znaczek FlixBusa zamiast samego słowa
rep("f&32?'Zagraniczny przystanek FlixBusa, położenie poglądowe':ST[q.id][6]?'Sezonowy przystanek FlixBusa':'Przystanek FlixBusa'","f&32?`Zagraniczny przystanek ${FXB}, położenie poglądowe`:ST[q.id][6]?`Sezonowy przystanek ${FXB}`:`Przystanek ${FXB}`")
rep(" <small>${isFx(i)?'FlixBus':stopWord(i)}</small>","${isFx(i)?' '+FXB:` <small>${stopWord(i)}</small>`}")
rep("ST[i][3]&1024?'<small>FlixBus</small>'","ST[i][3]&1024?`<small>${FXB}</small>`")
rep("<small>FlixBus</small></button></li>`).join('')+ls","<small>${FXB}</small></button></li>`).join('')+ls")
rep("function open(q){","const FXB='<span class=\"fxb\">FlixBus</span>';\nfunction open(q){")
rep("l.push(`Na przesiadkę liczymy co najmniej ${CHANGE} minut${R.legs.some(q=>q.parts.some(g=>g.r&&tramG(g.g)))?', na przystankach miejskich 2':''}.`);","if(R.changes)l.push(`Przesiadka: min. ${CHANGE} min${R.legs.some(q=>q.parts.some(g=>g.r&&tramG(g.g)))?', w komunikacji miejskiej 2 min':''}.`);")
rep("const isFx=i=>(ST[i][3]&1056)===1024;","const isFx=i=>(ST[i][3]&1056)===1024;\n// podpis na mapie: przy FlixBusie sama nazwa przystanku, bez miasta\nconst lbl=i=>ST[i][3]&1024?'FLIXBUS '+ST[i][0].slice(ST[i][0].indexOf(',')+1).trim():ST[i][0];")
rep("g.strokeText(ST[i][0],5,h/dpr/2)","g.strokeText(lbl(i),5,h/dpr/2)")
rep("g.fillText(ST[i][0],5,h/dpr/2)","g.fillText(lbl(i),5,h/dpr/2)")
rep("return c.measureText(s[0]).width","return c.measureText(lbl(i)).width")
# ---- szybsze szukanie tras (te same wyniki)
rep("const n=at[MAX+1],lt=new Int32Array(n),hp=new Int16Array(n),pos=at.slice();","const n=at[MAX+1],lt=new Int32Array(n),hp=new Int16Array(n),fr=new Int16Array(n),pos=at.slice();")
rep("lt[p]=l;hp[p]=h}});","lt[p]=l;hp[p]=h;fr[p]=r.S.st[h]}});")
rep("const o={tr,at,lt,hp,MAX};","const o={tr,at,lt,hp,fr,MAX};")
# szerokie dojścia: siatka 3 km zamiast przeglądania wszystkich przystanków
rep("let farKm=0;const wideL=new Map(),wide=v=>{","""let farKm=0,wideT=null,wideG=null;const wideL=new Map(),wide=v=>{""")
rep("const key=v+'|'+farKm;if(wideL.has(key))return wideL.get(key);","""if(wideT!==T){wideT=T;wideL.clear();wideG=new Map();for(let i=0;i<ST.length;i++)if(!isTram(i)&&!(ST[i][3]&32)&&T.at[i].length){const q=Math.floor(ST[i][1]/3)*1e4+Math.floor(ST[i][2]/3),l=wideG.get(q);if(l)l.push(i);else wideG.set(q,[i])}}
  const key=v*10+farKm;if(wideL.has(key))return wideL.get(key);""")
rep("for(let i=0;i<ST.length;i++)if(i!==v&&!has.has(i)&&!isTram(i)&&!(ST[i][3]&32)&&T.at[i].length){const d=Math.hypot(ST[i][1]-ST[v][1],ST[i][2]-ST[v][2]);if(d<farKm)o.push([i,d])}",
"const gx=Math.floor(ST[v][1]/3),gy=Math.floor(ST[v][2]/3),c=[];for(let x=gx-1;x<=gx+1;x++)for(let y=gy-1;y<=gy+1;y++)for(const i of wideG.get(x*1e4+y)||[])if(i!==v&&!has.has(i))c.push(i);\n  for(const i of c.sort((a,b)=>a-b)){const d=Math.hypot(ST[i][1]-ST[v][1],ST[i][2]-ST[v][2]);if(d<farKm)o.push([i,d])}")
# scan: pomijamy kursy z nieosiągniętych przystanków i przyjazdy gorsze od wcześniejszego
rep("first=dayOf(t0)-1,hom=new Map(),busTo=t0+busUse(a,b);","first=dayOf(t0)-1,hom=new Map(),busTo=t0+busUse(a,b),live=new Uint8Array(n),rc=new Float64Array(n).fill(Infinity),rt=new Float64Array(n);")
rep("if(l.home){hom.set(v,l);return}","if(l.home){hom.set(v,l);live[v]=1;return}")
rep("if(q.on<=l.on&&q.c<=l.c+1e-9)return;p.push(l);\n  };\n  const walk","if(q.on<=l.on&&q.c<=l.c+1e-9)return;p.push(l);live[v]=1;\n  };\n  const walk")
rep("""        const q=D.lt[x],h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ)||nofx&&r.fx||noprem&&r.dear||onlyfx&&(r.ex&&!r.fx||r.occ))continue;
        if(X.l[q]&&""","""        const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]===Infinity)continue;
        const h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ)||nofx&&r.fx||noprem&&r.dear||onlyfx&&(r.ex&&!r.fx||r.occ))continue;
        if(X.l[q]&&""")
rep("const v=r.S.st[h],p=pend[v];\n        if(p){let k=0;","const p=pend[v];\n        if(p&&p.length){let k=0;")
rep("z=X.c[q];if(ta-t0+z>=bc||ta>until)continue;","z=X.c[q];if(ta-t0+z>=bc||ta>until||rc[u]<=z&&rt[u]<=ta)continue;if(z<=rc[u]){rc[u]=z;rt[u]=ta}")
# profile: to samo dla „przyjazd o” i „Dokąd dojadę”
rep("first=dayOf(t0)-1,home=new Map([[a,0]]);for(const[u,d]of wide(a))home.set(u,walkMin(d)+1);","first=dayOf(t0)-1,home=new Map([[a,0]]),live=new Uint8Array(n),rs=new Float64Array(n).fill(-1e9),rt=new Float64Array(n);live[a]=1;for(const[u,d]of wide(a)){home.set(u,walkMin(d)+1);live[u]=1}")
rep("if(q[0]<=on&&q[1]>=s)return;p.push([on,s])};","if(q[0]<=on&&q[1]>=s)return;p.push([on,s]);live[u]=1};")
rep("""      const q=D.lt[x],h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ)||nofx&&r.fx||noprem&&r.dear||onlyfx&&(r.ex&&!r.fx||r.occ))continue;
      const v=r.S.st[h],p=pend[v];""","""      const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]<t0)continue;
      const h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ)||nofx&&r.fx||noprem&&r.dear||onlyfx&&(r.ex&&!r.fx||r.occ))continue;
      const p=pend[v];""")
rep("if(ta>t1)continue;\n      if(arr)","if(ta>t1||rs[u]>=c&&rt[u]<=ta)continue;if(c>=rs[u]){rs[u]=c;rt[u]=ta}\n      if(arr)")
# ---- FlixBus w miejscowościach bez kolei: wcześniej i z nazwą miejscowości
rep("const lbl=i=>ST[i][3]&1024?'FLIXBUS '+ST[i][0].slice(ST[i][0].indexOf(',')+1).trim():ST[i][0];",
"""const town=i=>ST[i][0].split(',')[0];
const lone=new Uint8Array(ST.length); // 1 = w promieniu 5 km nie ma czynnej stacji kolejowej, 2 = i to jedyny przystanek w miejscowości
{const rail=[],cnt={};for(let i=0;i<ST.length;i++){if(isFx(i))cnt[town(i)]=(cnt[town(i)]||0)+1;else if(ST[i][3]&1&&!(ST[i][3]&(128|32|1024)))rail.push(ST[i])}
  for(let i=0;i<ST.length;i++)if(isFx(i)&&!rail.some(s=>Math.hypot(s[1]-ST[i][1],s[2]-ST[i][2])<5))lone[i]=cnt[town(i)]>1||/lotnisko/.test(ST[i][0])?1:2}
const lbl=i=>ST[i][3]&1024?'FLIXBUS '+(lone[i]===2?town(i):lone[i]?ST[i][0]:ST[i][0].slice(ST[i][0].indexOf(',')+1).trim()):ST[i][0];""")
rep("const showAt=i=>isFx(i)?ST[i][6]?TRAMK:HUBK:","const showAt=i=>isFx(i)?lone[i]?ST[i][6]?HUBK:LONEK:ST[i][6]?TRAMK:HUBK:")
rep("const HUBK=75,TRAMK=115,","const LONEK=10,HUBK=75,TRAMK=115,")
# ---- szukanie tras, cd.: nie rozważamy miejsc, z których i tak nie zdąży się do celu (216 km/h w linii prostej)
rep("rt=new Float64Array(n);\n  let best=null,bc=Infinity;","rt=new Float64Array(n),fast=until<t0+4320&&!(ST[b][3]&32),bx=ST[b][1],by=ST[b][2];\n  let best=null,bc=Infinity;")
rep("||rc[u]<=z&&rt[u]<=ta)continue;if(z<=rc[u])","||rc[u]<=z&&rt[u]<=ta||fast&&!(ST[u][3]&32)&&ta+Math.hypot(ST[u][1]-bx,ST[u][2]-by)/3.6>until)continue;if(z<=rc[u])")
rep("for(const[u,d]of wide(v)){const m=walkMin(d);reach(u,{v:u,","for(const[u,d]of wide(v)){if(u!==b&&!l.home&&l.c+.5+perKm*d>=S[u])continue;const m=walkMin(d);reach(u,{v:u,")
# długie dojście sprawdzamy tylko do godziny, przy której naprawdę by się opłaciło
rep("const go=()=>by?mkBy('fast',{}):make('fast',(a,b,t,stay)=>scan(a,b,t,{stay})),","const go=lim=>by?mkBy('fast',{}):make('fast',(a,b,t,stay)=>scan(a,b,t,lim?{stay,until:Math.min(lim,t+4320)}:{stay})),")
rep("const o=(farKm=3,go());if(o&&o.arr<=fast.arr-120&&","const fail=route.fail,o=(farKm=3,go(Math.floor(Math.min(fast.arr-120,from+(fast.arr-from)*.6))));route.fail=fail;if(o&&o.arr<=fast.arr-120&&")
# ---- podpowiedź: stację trasy można kliknąć na mapie
rep("placeholder=\"${i===0?'Skąd':i===n-1?'Dokąd':'Przez'}\"","placeholder=\"${i===0?'Skąd':i===n-1?'Dokąd':'Przez'}${route.stops.indexOf(null)===i?' (albo kliknij na mapie)':''}\"")
# ---- szybsza pętla: dane odcinków w tablicach zamiast w obiektach
rep("fr=new Int16Array(n),pos=at.slice();","fr=new Int16Array(n),to=new Int16Array(n),ar=new Int16Array(n),fl=Uint8Array.from(tr,i=>{const r=Q.run[i];return(r.ex?1:0)|(r.occ?2:0)|(r.fx?4:0)|(r.dear?8:0)}),pos=at.slice();")
rep("fr[p]=r.S.st[h]}});","fr[p]=r.S.st[h];to[p]=r.S.st[h+1];ar[p]=s+r.arr[h+1]}});")
rep("const o={tr,at,lt,hp,fr,MAX};","const o={tr,at,lt,hp,fr,to,ar,fl,MAX};")
rep("// Koszt = godzina","const banned=(regio,nofx,onlyfx,noprem)=>Uint8Array.from({length:16},(_,f)=>regio&&f&3||nofx&&f&4||noprem&&f&8||onlyfx&&(f&1&&!(f&4)||f&2)?1:0);\n// Koszt = godzina")
rep("bx=ST[b][1],by=ST[b][2];\n","bx=ST[b][1],by=ST[b][2],no=banned(regio,nofx,onlyfx,noprem);\n")
rep("""const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]===Infinity)continue;
        const h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ)||nofx&&r.fx||noprem&&r.dear||onlyfx&&(r.ex&&!r.fx||r.occ))continue;
        if(X.l""","""const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]===Infinity||no[D.fl[q]])continue;
        const h=D.hp[x];if(X.l""")
rep("const f=hom.get(v);if(f&&t>=f.on)","const f=live[v]===2?hom.get(v):null;if(f&&t>=f.on)")
rep("if(l.home){hom.set(v,l);live[v]=1;return}","if(l.home){hom.set(v,l);live[v]=2;return}")
rep("p.push(l);live[v]=1;\n  };\n  const walk","p.push(l);if(!live[v])live[v]=1;\n  };\n  const walk")
rep("""const km=r.S.km[h+1]-r.S.km[h];X.c[q]+=km*(perKm+(r.fx?pen*.4:r.ex?pen:0));
        const u=r.S.st[h+1],ta=1440*X.d+T.trip.st[D.tr[q]]+r.arr[h+1],z=X.c[q];""","""if(perKm||pen){const r=T.trip.run[D.tr[q]];X.c[q]+=(r.S.km[h+1]-r.S.km[h])*(perKm+(r.fx?pen*.4:r.ex?pen:0))}
        const u=D.to[x],ta=1440*X.d+D.ar[x],z=X.c[q];""")
rep("c:z,prev:X.l[q],r,i:X.i[q]","c:z,prev:X.l[q],r:T.trip.run[D.tr[q]],i:X.i[q]")
rep("live[u]=1}\n  const put=","live[u]=1}const no=banned(regio,nofx,onlyfx,noprem);\n  const put=")
rep("""const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]<t0)continue;
      const h=D.hp[x],r=T.trip.run[D.tr[q]];if(regio&&(r.ex||r.occ)||nofx&&r.fx||noprem&&r.dear||onlyfx&&(r.ex&&!r.fx||r.occ))continue;""","""const q=D.lt[x],v=D.fr[x];if(!live[v]&&X.c[q]<t0||no[D.fl[q]])continue;""")
rep("const u=r.S.st[h+1],ta=1440*X.d+T.trip.st[D.tr[q]]+r.arr[h+1],far=ST[u][3]&32;if(hop)hop(r.S.hops[h],t-c,ta-c,r);","const u=D.to[x],ta=1440*X.d+D.ar[x],far=ST[u][3]&32;if(hop){const r=T.trip.run[D.tr[q]];hop(r.S.hops[D.hp[x]],t-c,ta-c,r)}")
rep("const u=Math.min(1,(t-t0)/D),e=1-(1-u)**3;","const u=Math.max(0,Math.min(1,(t-t0)/D)),e=1-(1-u)**3;") # po zacięciu czas klatki bywa wcześniejszy niż start
rep("const dt=Math.min(50,t-t0);t0=t;","const dt=Math.max(0,Math.min(50,t-t0));t0=t;")
# ---- płynność pierwszego przybliżenia: zapas napisów nie może przekroczyć limitu, przy którym wszystko jest kasowane
rep("if(!list.length||spr.size>1500)return;","if(!list.length||spr.size>1500||pages.length>=PMAX)return;")
rep("while(list.length&&performance.now()-t<5&&spr.size<=1500)sprite(list.shift());if(list.length&&spr.size<=1500)","while(list.length&&performance.now()-t<5&&spr.size<=1500&&pages.length<PMAX)sprite(list.shift());if(list.length&&spr.size<=1500&&pages.length<PMAX)")
rep("||pages.length>40){","||pages.length>(busy()?PMAX+30:PMAX+8)){")
rep("let ahead=0;","const PMAX=36;let ahead=0;")
# stacja, która dopiero wjeżdża na ekran, od razu ma właściwy stan (nie wygasza się na oczach)
rep("dotA[i]=on?1:0;labA[i]=lab?1:0;continue}\n","dotA[i]=on?1:0;labA[i]=lab?1:0;off_[i]=1;continue}\n    if(off_[i]){off_[i]=0;dotA[i]=on?1:0;labA[i]=lab?1:0}\n")
rep("labA=new Float32Array(ST.length);","labA=new Float32Array(ST.length),off_=new Uint8Array(ST.length);")
# rozmyty brzeg kraju na dużym ekranie nie potrzebuje pełnej ostrości
rep("Math.min(dpr,.75):Math.min(dpr,1.5),gw","Math.min(dpr,.75):Math.min(dpr,1.5,Math.max(1,Math.sqrt(12e6/((W+2*mx)*(H+2*my))))),gw")
# ---- FlixBus w miejscowości z nieczynną stacją: razem z podpisem tej stacji (Mrągowo)
rep("const showAt=i=>isFx(i)?lone[i]?","""const twin=new Map();for(let i=0;i<ST.length;i++)if(isFx(i)&&lone[i]&&!ST[i][6]){let d=5;for(let j=0;j<FN;j++)if(ST[j][0]&&!(ST[j][3]&(1|32|64|128|1024))&&(ST[j][0]===town(i)||ST[j][0].startsWith(town(i)+' '))){const q=Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2])+(ST[j][0]===town(i)?0:1);if(q<d){d=q;twin.set(i,j)}}}
const showAt=i=>twin.has(i)?Math.min(LONEK,showAt(twin.get(i))):isFx(i)?lone[i]?""")
rep("const k0=only?0:SA[i],sx=","const tw=only?null:twin.get(i),k0=only?0:tw!=null&&at[tw]!=null?Math.max(SA[i],Math.min(LONEK,at[tw])):SA[i],sx=")
rep("const showAt=i=>twin.has(i)?Math.min(LONEK,showAt(twin.get(i))):isFx(i)?lone[i]?ST[i][6]?HUBK:LONEK:","const showAt=i=>twin.has(i)?showAt(twin.get(i)):isFx(i)?lone[i]?ST[i][6]?HUBK:Math.max(LONEK,5*kFit):")
rep("Math.max(SA[i],Math.min(LONEK,at[tw]))","Math.max(SA[i],Math.min(40,at[tw]))")
rep("const LONEK=10,","const LONEK=7,")
rep("  for(let j=pts.length-1;j>=0;j--){\n    const[i,x,y]=pts[j],f=ST[i][3],hub","  if(pts.some(q=>twin.has(q[0])))pts.sort((p,q)=>twin.has(q[0])-twin.has(p[0])); // kwadrat na wierzchu, nad kropką nieczynnej stacji\n  for(let j=pts.length-1;j>=0;j--){\n    const[i,x,y]=pts[j],f=ST[i][3],hub")
# przystanki autobusowe trochę wcześniej
rep("ST[i][3]&256?210:","ST[i][3]&256?165:")
rep("&&k<205&&!ring.size","&&k<160&&!ring.size")
rep("na końcu autobusy (210)","na końcu autobusy (165)")
# „Dokąd dojadę”: czerwony kontur i plakietka „nowe”
rep('">Dokąd dojadę</button>`','">Dokąd dojadę <span class="new">nowe</span></button>`')
r2(".act button[data-early],",".act button[data-reach]{position:relative;border:2px solid #dc241f;margin-top:6px;padding-right:22px}.new{position:absolute;top:-12px;right:8px;padding:0 7px;border-radius:10px;background:#dc241f;color:#fff;font-size:13px;font-weight:700;line-height:19px}\n.act button[data-early],")
# „Dokąd dojadę” zaczyna zawsze od 5 minut
rep("REACH.auto=true;const from=sel;solveReach(id);","REACH.auto=true;$('rr').value=5;const from=sel;solveReach(id);")
# słupki o tej samej nazwie przy różnych ulicach to osobne punkty: przejście do 600 m, w wyszukiwarce raz
rep("d<(isTram(p)&&isTram(q)?.3:.6)","d<(isTram(p)&&isTram(q)&&ST[p][0]!==ST[q][0]?.3:.6)")
rep("f=[...a.sort((x,y)=>side(x)-side(y)),...b].slice(0,8)","f=[...a.sort((x,y)=>side(x)-side(y)),...b].filter(([,i],n,l)=>!isTram(i)||!l.slice(0,n).some(([,j])=>isTram(j)&&ST[j][0]===ST[i][0]&&ST[j][4]===ST[i][4]&&Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2])<.6)).slice(0,8)")
# kilka słupków o tej samej nazwie obok siebie: podpis przy jednym, reszta dopiero gdy się rozsuną
rep("let whole=null;","{const by=new Map();for(let i=0;i<ST.length;i++)if(isTram(i)&&ST[i][0]){const l=by.get(ST[i][0]);if(!l){by.set(ST[i][0],[i]);continue}let d=.5;for(const j of l)d=Math.min(d,Math.hypot(ST[j][1]-ST[i][1],ST[j][2]-ST[i][2]));if(d<.5)lateK[i]=Math.max(lateK[i],110/Math.max(d,.02));l.push(i)}}\nlet whole=null;")
# „Najszybsza” zawsze przy najkrótszej podróży; pierwsza propozycja to najwcześniejszy przyjazd
rep("if(!route.by||!route.opts)return o.tags.map(k=>OPT[k]);","if(!route.opts)return o.tags.map(k=>OPT[k]);")
rep("[]:['Najpóźniejszy wyjazd']","[]:[route.by?'Najpóźniejszy wyjazd':'Najwcześniej na miejscu']")
rep("później niż najszybszą.`","później niż w pierwszej propozycji.`")
r2(".act button[data-early],.act button[data-later]{flex:1;padding:4px 8px;font-size:14px;white-space:nowrap}",".act button[data-early],.act button[data-later]{flex:1 1 0;min-width:0;padding:4px 6px;font-size:14px;line-height:1.2}")
# strzałka z trasy pociągu do stacji: wraca też widok mapy sprzed otwarcia trasy
rep("ag:sel.ag,scroll:$('card').scrollTop}:null;","ag:sel.ag,scroll:$('card').scrollTop,cam:[k,(W/2-tx)/k,(H/2-ty)/k]}:null;")
rep("const b=stSegs[+d.home]&&ST[+d.home];if(b&&(X(b[1])<0||X(b[1])>W||Y(b[2])<0||Y(b[2])>H))fly(k,b[1],b[2])}","const i=+d.home,s=ST[i],q=f.cam;if(q&&Math.abs(s[1]-q[1])*q[0]<W/2&&Math.abs(s[2]-q[2])*q[0]<H/2)fly(...q);else fly(stZoom(i),s[1],s[2])}")
rep("fly(Math.max(k,isBus(i)?240:isTram(i)?130:isFx(i)?120:kFit*9),ST[i][1],ST[i][2])","fly(Math.max(k,stZoom(i)),ST[i][1],ST[i][2])")
rep("const again=()=>","const stZoom=i=>isBus(i)?240:isTram(i)?130:isFx(i)?120:kFit*9;\nconst again=()=>")
# ---- oddalanie: wolniej, z łagodnym startem; czas liczony od pierwszej klatki, więc nie przeskakuje po dłuższym liczeniu
rep("t0=performance.now(),D=matchMedia('(prefers-reduced-motion:reduce)').matches?1:450;","out=nk<k0,D=still?1:out?Math.min(1100,520+150*Math.log(k0/nk)):nk>k0*1.01?Math.min(1900,420+400*Math.log(nk/k0)):500;let t0=null;")
rep("const step=t=>{const u=Math.max(0,Math.min(1,(t-t0)/D)),e=1-(1-u)**3;","const step=t=>{if(t0==null)t0=t-(still?1:16);const u=Math.max(0,Math.min(1,(t-t0)/D)),e=(1-Math.cos(Math.PI*u))/2;")
rep("rest*(1-Math.exp(-Math.min(50,t-rollT)/85))","rest*(1-Math.exp(-Math.min(34,t-rollT)/(rest<0?125:85)))")
rep("*(e.ctrlKey?.009:.0026);","*(e.ctrlKey?.009:.0026)*(e.deltaY>0?.78:1);")
rep("$('zo').onclick=()=>fly(k/1.8,","$('zo').onclick=()=>fly(k/1.65,")
# przy oddalaniu warstwa linii ma większy zapas z boku, więc rzadziej trzeba ją rysować od nowa
rep("NM=.2;let nl=null;","NM=.2;let nl=null,wasK=0;")
rep("const mx=Math.round(W*NM),my=Math.round(H*NM),FA=","const outw=busy()&&k<wasK*.9995,nm=outw?.36:NM;wasK=k;let mx=nl?nl.mx:0,my=nl?nl.my:0;const FA=")
rep("const s=moving?Math.min(dpr,1.25):dpr,gw=Math.ceil((W+2*mx)*s),gh=Math.ceil((H+2*my)*s);\n    if(rails.width","mx=Math.round(W*nm);my=Math.round(H*nm);const s=moving?Math.min(dpr,outw?1:1.25):dpr,gw=Math.ceil((W+2*mx)*s),gh=Math.ceil((H+2*my)*s);\n    if(rails.width")
rep("nl={k,tx,ty,nk,th:theme,","nl={k,tx,ty,nk,mx,my,th:theme,")
# „Dokąd dojadę”: kadr obejmuje też podświetlone tory (nie tylko stacje) i zostawia zapas; oddala się już w trakcie przesuwania suwaka
rep("if(REACH.t[i]<=REACH.lim&&!(ST[i][3]&32))add(i);\n","if(REACH.t[i]<=REACH.lim&&!(ST[i][3]&32))add(i);\n  for(const e of REACH.edges){if(e.v>REACH.lim)break;b[0]=Math.min(b[0],e.box[0]);b[1]=Math.min(b[1],e.box[1]);b[2]=Math.max(b[2],e.box[2]);b[3]=Math.max(b[3],e.box[3])}\n  const[l,t,r,d]=room(),px=(b[2]-b[0])*.07+.3,py=(b[3]-b[1])*.07+.3;\n")
rep("if(outOnly&&X(b[0])>10&&X(b[2])<W-10&&Y(b[1])>10&&Y(b[3])<H-10)return;frame(b);","if(outOnly&&X(b[0])>l*.8&&X(b[2])<W-r*.8&&Y(b[1])>t*.8&&Y(b[3])<H-d*.8)return;frame([b[0]-px,b[1]-py,b[2]+px,b[3]+py]);")
rep("$('rr').addEventListener('input',showReach);","let rrT=0;$('rr').addEventListener('input',()=>{showReach();clearTimeout(rrT);rrT=setTimeout(()=>{if(reaching()&&REACH.auto&&!flying)frameReach(true)},90)});")
rep("()=>{showReach();clearTimeout(rrT);","()=>{REACH.auto=true;showReach();clearTimeout(rrT);")
# ---- karta trasy pociągu: nazwa i numer pociągu, pod nimi relacja i przewoźnik
rep("""<div class="leg">${pill(r.g[1]||T.ag[r.g[0]][0],colAg(r.g))}<h2>${esc(ST[r.x][0])} – ${esc(ST[r.y][0])}</h2></div><p>${esc(trainName(r.g))}${r.g[6]?', '+esc(r.g[6]):''}, ${r.runs.every""","""${relHead(r,pick,S)}<p>${r.runs.every""")
rep("""onlyDays({8:[...new Set(r.runs.flatMap(q=>T.poc[q.g][8]))]}):perDay(r.n)+' w obu kierunkach'}. ${kmText(S.km[x])} km, ${minText(a.arr[x])}.""","""onlyDays({8:[...new Set(r.runs.flatMap(q=>T.poc[q.g][8]))]}).replace(/^k/,'K'):r.n?r.n+' dziennie w obu kierunkach':'Kursuje w wybrane dni'}. ${kmText(S.km[x])} km, ${minText(a.arr[x])}.""")
rep("""  const no=pick?T.naz[T.trip.nm[pick[3]]]:'';
  return h+`""","  return h+`")
rep("${no?trainHead(r.g,no):''}<div class=\"way\">${stopRows(","<div class=\"way\">${stopRows(")
rep("function relCard(q){","""const nice=s=>s&&s===s.toUpperCase()?s.toLowerCase().replace(/(^|[\\s-])(\\S)/g,(_,a,b)=>a+b.toUpperCase()):s;
function relHead(r,pick,S){
  const who=trainName(r.g);let no=pick?T.naz[T.trip.nm[pick[3]]]||'':'';
  if(!no){const l=new Set(r.runs.flatMap(x=>(x.trips||[]).map(t=>T.naz[T.trip.nm[t]]||'')));if(l.size===1)no=[...l][0]} // cała relacja to jeden pociąg
  const m=/^(\\S+)\\s*(.*)$/.exec(no),name=m&&m[2]||nice(r.g[6])||'',x=pick?S.st[0]:r.x,y=pick?S.st[S.st.length-1]:r.y;
  return`<div class="tn rh">${pill(r.g[1]||T.ag[r.g[0]][0],colAg(r.g))}<div><h2>${esc(name||who)}</h2>${m?` <span>${esc(m[1])}</span>`:''}<p>${esc(ST[x][0])} – ${esc(ST[y][0])}</p>${name?`<small>${esc(who)}</small>`:''}</div></div>`;
}
function relCard(q){""")
r2(".act button[data-early],",".rh{margin:2px 0 10px}.rh h2{display:inline;margin:0;padding:0;font-size:21px;line-height:1.25}#card .rh div>p{margin:4px 0 0;color:var(--ink);font-size:16px;font-weight:600;line-height:1.35}.rh .no{margin-top:1px}\n.act button[data-early],")
rep("W najbliższych dniach nic na tej trasie stąd nie odjeżdża.","Brak odjazdów w najbliższych dniach.")
rep("W najbliższych trzech dniach nic stąd nie odjeżdża.","Brak odjazdów w najbliższych dniach.")
# ---- przejazdy po mieście: druga droga innym środkiem (np. koleją i metrem), jeśli trwa najwyżej 7 minut dłużej
rep("function scan(a,b,t0,{","""// czego unikamy (3 minuty kary za km), szukając drugiej drogi: rodzaj transportu albo linie z pierwszej propozycji; krótki dojazd nimi jest w porządku
const ALT=7,wayOf=g=>busG(g)?'autobusem':tramG(g)?'tramwajem':T.ag[g[0]][0]==='METRO'?'metrem':'koleją',lineKey=g=>g[0]+'|'+g[1],skips=new Map();
const METROP=[['Warszawa Centralna',18],['Kraków Główny',14],['Łódź Fabryczna',13],['Wrocław Główny',14],['Poznań Główny',13],['Sopot',20],['Katowice',18],['Szczecin Główny',13],['Bydgoszcz Główna',12]].map(([n,r])=>[ST.find(s=>s[0]===n),r]).filter(q=>q[0]);
const bigCity=l=>METROP.some(([c,r])=>l.every(v=>Math.hypot(ST[v][1]-c[1],ST[v][2]-c[2])<=r));
const skipOf=id=>{
  if(skips.T!==T){skips.clear();skips.T=T}let u=skips.get(id);if(u)return u;const L=id.startsWith('L:')?new Set(id.slice(2).split(';')):null;
  u=Uint8Array.from(T.poc,g=>g[0]==null?0:L?L.has(lineKey(g)):id==='bus'?busG(g):id==='city'?tramG(g):wayOf(g)==='koleją');if(skips.size>40)skips.clear();skips.set(id,u);return u;
};
function scan(a,b,t0,{skip=null,""")
rep("if(!live[v]&&X.c[q]===Infinity||no[D.fl[q]])continue;","if(!live[v]&&X.c[q]===Infinity||no[D.fl[q]])continue;")
rep("        const u=D.to[x],ta=1440*X.d+D.ar[x],z=X.c[q];if(ta-t0+z>=bc","        if(sk){const r=T.trip.run[D.tr[q]];if(sk[r.g])X.c[q]+=(r.S.km[h+1]-r.S.km[h])*3}\n        const u=D.to[x],ta=1440*X.d+D.ar[x],z=X.c[q];if(ta-t0+z>=bc")
rep("fast=until<t0+4320&&!(ST[b][3]&32),bx=","sk=skip&&skipOf(skip),fast=until<t0+4320&&!(ST[b][3]&32),bx=")
rep("  for(const o of l)o.price=priceOf(o);\n","""  // Po mieście: druga droga innym środkiem transportu, najwyżej 7 minut dłuższa i najwyżej 7 minut później na miejscu
  const rides=o=>o.legs.flatMap(q=>q.parts.filter(g=>g.r)),mode=o=>{const R=rides(o),km=R.reduce((s,g)=>s+g.km,0);return[...new Set(R.filter(g=>g.km>=km*.15).map(g=>wayOf(g.g)))]},inTown=o=>rides(o).some(g=>wayOf(g.g)!=='koleją');
  if(want('alt')&&!fast.fx&&bigCity(st)&&fast.min<=120&&rides(fast).length){
    const m0=mode(fast),L=new Set(rides(fast).map(g=>lineKey(g.g))),last=st.length-1,slack=only?60:ALT,ids=only?[route.result.skip]:[...(m0.includes('autobusem')?['bus']:[]),...(m0.some(m=>m==='autobusem'||m==='tramwajem')?['city']:[]),...(m0.includes('koleją')?['rail']:[]),'L:'+[...L].join(';')];
    let best=null;for(const skip of ids){
      if(!skip)continue;const o=make('alt',(a,b,t,stay,i)=>scan(a,b,t,{skip,regio:true,board:3,until:by&&i===last?from:lim(i)+slack}),by?fast.dep-slack:from);if(!o||!rides(o).length)continue;
      if(!only&&(o.changes>fast.changes+2||o.arr>fast.arr+ALT||by&&o.dep<fast.dep-ALT||o.min>fast.min+ALT||!inTown(o)&&!inTown(fast)))continue;
      const R=rides(o),km=R.reduce((s,g)=>s+g.km,0);if(!only&&R.reduce((s,g)=>s+(L.has(lineKey(g.g))?g.km:0),0)>km*.5)continue; // to wciąż ta sama droga
      const m=mode(o),diff=m.some(x=>!m0.includes(x))||m0.some(x=>!m.includes(x));o.skip=skip;
      if(!only&&(!diff||o.changes>fast.changes&&(o.changes>3||o.changes>fast.changes+1&&o.min>fast.min)))continue; // więcej przesiadek tylko wtedy, gdy to naprawdę inna droga
      o.val=o.arr-fast.arr+Math.max(0,o.min-fast.min)+o.changes*3+(diff?0:8);if(!best||o.val<best.val)best=o;
    }
    if(best){const q=l.find(p=>same(p,best)&&p.changes===best.changes);if(q&&q!==fast)q.skip=best.skip;if(q!==fast)add(best)}
  }
  for(const o of l)o.price=priceOf(o);
""")
rep("return[...(q===o?['Najszybsza']:[]),...o.tags.flatMap(k=>k==='fast'?q===o?[]:[route.by?'Najpóźniejszy wyjazd':'Najwcześniej na miejscu']:[OPT[k]])]};","const e=route.opts.reduce((x,y)=>(route.by?y.dep>x.dep:y.arr<x.arr)?y:x);return[...(q===o?['Najszybsza']:o===e?[route.by?'Najpóźniejszy wyjazd':'Najwcześniej']:[]),...o.tags.flatMap(k=>k==='fast'?[]:k==='alt'?[]:[OPT[k]])]};")
rep("const optName=o=>","const moreCh=o=>o.tags.includes('alt')&&route.opts&&o.changes>route.opts[0].changes;\nconst optName=o=>")
rep("${low.on(o)?`<i>Najtańsza</i>`:''}","${low.on(o)?`<i>Najtańsza</i>`:''}${moreCh(o)?'<i class=\"hot\">Więcej przesiadek</i>':''}")
rep("  if(is('eco'))l.push(","  if(is('eco'))l.push(")
r2(".opts b{font-size:14px",".opts .hot{background:#C8102E;color:#fff}.opts b{font-size:14px")
# jeden bilet czasowy ZTM obejmuje też przejazdy rozdzielone pociągiem innego przewoźnika, gdy tak wychodzi taniej
rep("const k=fareKind(g),z=tk[tk.length-1];if(","const k=fareKind(g);let z=tk[tk.length-1];if(k==='ZTM'&&z&&z.k!==k){const y=tk.findLast(t=>t.k===k);if(y&&g.arr-y.l[0].dep<=75){const p=l=>(fare(k,l)||[0,1e9])[1];if(p([...y.l,g])<=p(y.l)+p([g]))z=y}}if(")
r2(".opts .hot{",".opts button{padding-inline:9px}.opts i{padding-inline:7px;white-space:nowrap}.opts .hot{")

# ---- skrót linii pod ceną
rep("const optName=o=>tagNames(o)","const lineOf=g=>g.g[1]||T.ag[g.g[0]][0],optLines=o=>`<span class=\"lns\">${o.legs.flatMap(q=>q.parts.filter(g=>g.r&&!g.stay).map(g=>pill(lineOf(g),g.col))).join('')}</span>`;\nconst optName=o=>!tagNames(o).length?o.legs.flatMap(q=>q.parts.filter(g=>g.r).map(lineOf)).join(', '):tagNames(o)")
rep("${o.price?`<em>${priceLine(o)}</em>`:''}<small>${tagNames","${o.price?`<em>${priceLine(o)}</em>`:''}${optLines(o)}<small>${tagNames")
r2(".opts .hot{",".opts{margin-inline:-6px;gap:6px}.opts button{padding-inline:7px}.opts i{padding-inline:5px}.opts .lns{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}.opts .lns .no{font-size:13px;line-height:1.35;min-width:28px;padding:1px 5px}.opts .hot{")
# ---- bilety ZTM w pociągach KM (komunikat KM: 13.12.2026 – 11.12.2027); WKD nie honoruje czasowych i jednorazowych
rep("function priceOf(o){","""const HON=['S1','S2','S3','S4','S40'],HON_ENDS=[['Pruszków','Otwock'],['Warszawa Lotnisko Chopina','Sulejówek Miłosna'],['Warszawa Lotnisko Chopina','Warszawa Wschodnia'],['Piaseczno','Legionowo Piaski'],['Piaseczno','Legionowo Piaski']];
// odcinki wspólne KM i SKM bierzemy z tras SKM, między stacjami podanymi w komunikacie
function honSets(){
  if(honSets.T===T)return honSets.l;honSets.T=T;const l=HON.map(()=>new Set()),I=n=>ST.findIndex(s=>s[0]===n);
  for(const r of new Set(T.trip.run)){const g=T.poc[r.g];if(g[0]==null||T.ag[g[0]][0]!=='SKM')continue;const k=HON.indexOf(g[1]);if(k<0)continue;const p=[r.S.st[0]];for(const h of r.S.hops)p.push(...T.path(h).slice(1));
    const[a,b]=HON_ENDS[k].map(n=>p.indexOf(I(n))),x=a<0&&b<0?null:[Math.min(a<0?1e9:a,b<0?1e9:b),Math.max(a,b)];if(a>=0&&b>=0)for(const v of p.slice(x[0],x[1]+1))l[k].add(v)}
  return honSets.l=l;
}
const honored=g=>T.ag[g.g[0]][0]==='KM'&&!g.g[2]&&honSets().some(s=>g.stops.every(q=>s.has(q[0])));
let honOn=false;
// liczymy z honorowaniem i bez niego, zostaje tańszy zestaw biletów
function priceOf(o){
  honOn=false;const a=priceRaw(o);if(!a||!o.legs.some(q=>q.parts.some(g=>g.r&&honored(g))))return a;
  honOn=true;const b=priceRaw(o);honOn=false;if(b&&b.p&&(!a.p||b.p[1]<a.p[1]-.01)){b.hon=true;return b}return a;
}
function priceRaw(o){""")
rep("if(c==='PR'&&/^IR/.test(n))return'IR';","if(honOn&&c==='KM'&&honored(g))return'ZTM';if(c==='PR'&&/^IR/.test(n))return'IR';")
rep("  if(has(['IC','EC','EIC','EIP']))h+=","  if(q.hon)h+='<p>Od 13.12.2026 do 11.12.2027 bilety ZTM, także czasowe i jednorazowe, są ważne w pociągach Kolei Mazowieckich na tym odcinku. Bilet kartonikowy bez skasowania trzeba opisać na odwrocie datą i godziną.</p>';\n  if(has(['IC','EC','EIC','EIP']))h+=")
rep("if(k==='ZTM'&&z&&z.k!==k){const y=tk.findLast(t=>t.k===k);if(y&&g.arr-y.l[0].dep<=75){const p=l=>(fare(k,l)||[0,1e9])[1];if(p([...y.l,g])<=p(y.l)+p([g]))z=y}}","if(k==='ZTM'){const y=tk.findLast(t=>t.k===k),p=l=>(fare(k,l)||[0,1e9])[1];z=y&&g.arr-y.l[0].dep<=90&&p([...y.l,g])<=p(y.l)+p([g])?y:null}")
rep("<=(k==='ZTM'?75:cityMax(k))","<=(k==='ZTM'?90:cityMax(k))")
# ---- bez cofania się: gdy późniejszy pojazd z trasy przejeżdża niedaleko miejsca, w którym już jesteśmy, idziemy tam pieszo (do 1,3 km) albo czekamy
rep("  if(!best)return null;const out=[];for(let l=best;l.prev;l=l.prev)out.push(l);return out.reverse();","  if(!best)return null;const out=[];for(let l=best;l.prev;l=l.prev)out.push(l);return straighten(out.reverse(),b,t0);")
rep("function scan(a,b,t0,{","""const FOOT=1.3,SHORT=.75,gap=(u,v)=>u===v?0:Math.hypot(ST[u][1]-ST[v][1],ST[u][2]-ST[v][2]);
function straighten(p,b,t0){
  for(let again=true,n=0;again&&n<4;n++){again=false;
    const R=p.map((q,x)=>q.r?x:-1).filter(x=>x>=0),at=(q,h)=>1440*q.d+T.trip.st[q.trip]+h;
    find:for(let e=R.length-1;e>0;e--)for(let s=0;s<e;s++){ // s=0: z domu, dalej: po s-tym przejeździe
      const q=p[R[e]],l=s?p[R[s-1]]:p[0].prev;if(l.stay||q.prev.stay||p[R[s]].prev.stay)continue;let hit=null;
      for(let h=q.i;h<q.j;h++){
        const v=q.r.S.st[h],d=gap(l.v,v);if(d>FOOT||ST[v][3]&32||h===q.i&&e-s<2||s&&d===0&&v!==l.v)continue;
        const on=(s?l.t:t0)+(d?walkMin(d)+(s?2:1):s?ST[v][3]&128?2:CHANGE:0);const go=at(q,q.r.dep[h]);if(go<on||hit&&hit.d<=d)continue;
        if(!s){const old=at(p[R[0]],p[R[0]].r.dep[p[R[0]].i])-(R[0]?walkMin(p[0].walk)+1:0),now_=go-(d?walkMin(d)+1:0);if(now_<old||d>SHORT&&e<2&&now_<old+15)continue}else if(d>SHORT&&e-s<2)continue;hit={h,v,d};
      }
      if(!hit)continue;const w=hit.d?{v:hit.v,t:(s?l.t:t0)+walkMin(hit.d),walk:hit.d,prev:l}:l,z={...q,i:hit.h,prev:w};
      p=[...(s?p.slice(0,R[s-1]+1):[]),...(hit.d?[w]:[]),z,...p.slice(R[e]+1)];again=true;break find;
    }
    if(again)continue;
    // to samo na końcu: wysiadamy wcześniej, zamiast minąć cel i wracać
    const end=p[p.length-1].t;for(let e=0;e<R.length-1;e++){const q=p[R[e]];let hit=null;
      for(let h=q.i+1;h<q.j;h++){const v=q.r.S.st[h],d=gap(v,b),t=at(q,q.r.arr[h]);if(d>FOOT||ST[v][3]&32||t+(d?walkMin(d):0)>end||hit&&hit.d<=d||d>SHORT&&R.length-1-e<2&&t+walkMin(d)>end-15)continue;hit={h,v,d,t}}
      if(hit){const z={...q,j:hit.h,v:hit.v,t:hit.t};p=[...p.slice(0,R[e]),z,...(hit.d?[{v:b,t:hit.t+walkMin(hit.d),walk:hit.d,prev:z}]:[])];again=true;break}}
  }
  return p;
}
function scan(a,b,t0,{""")
# ---- plakietki przesiadek: „Bezpośrednio” (jasny czerwony) i „Najmniej przesiadek” (pastelowy róż), bez „Więcej przesiadek”
rep("const moreCh=o=>o.tags.includes('alt')&&route.opts&&o.changes>route.opts[0].changes;\n","const tagCls={'Bezpośrednio':'dir','Najmniej przesiadek':'few'};\n")
rep("${moreCh(o)?'<i class=\"hot\">Więcej przesiadek</i>':''}","")
rep("k==='alt'?[]:[OPT[k]])]};","k==='alt'||k==='few'&&!o.changes?[]:[OPT[k]]),...(o.changes?[]:['Bezpośrednio'])]};")
rep(".map(n=>`<i>${n}</i>`)",".map(n=>`<i${tagCls[n]?` class=\"${tagCls[n]}\"`:''}>${n}</i>`)")
r2(".opts .hot{background:#C8102E;color:#fff}",".opts .few{background:#FFD3E4;color:#6B1140}.opts .dir{background:#FF9A91;color:#4A0808}")
rep("k==='alt'||k==='few'&&!o.changes?[]:[OPT[k]]),...(o.changes?[]:['Bezpośrednio'])]};","k==='alt'||k==='few'?[]:[OPT[k]]),...(!o.changes?['Bezpośrednio']:route.opts.every(x=>x.changes>=o.changes)&&route.opts.some(x=>x.changes>o.changes)?[OPT.few]:[])]};")
rep("'Najwcześniej']","'Wcześniej']")
# ---- „Wcześniejszy odjazd” zawsze się cofa: pamiętamy chwilę, od której szukanie naprawdę daje tę trasę
rep("if(!o||o.dep>=R.dep)break;hit=o;t=o.dep+1}","if(!o||o.dep>=R.dep)break;hit=o;hit.seek=t;t=o.dep+1}")
rep("if(o)route.at=route.by?o.arr:o.dep;else route.late=true","if(o){route.at=route.by?o.arr:o.dep;if(!route.by){const l=options(route.stops,o.dep),q=l&&(choose(l,route.opt)||l[0]);if(!q||q.dep!==o.dep)route.at=o.seek}}else route.late=true")
# z przystanku miejskiego widzimy też stacje kolejowe do 1,3 km; minuta takiego dojścia kosztuje tyle co minuta później na miejscu
rep("reach(a,home);walk(a,home);","reach(a,home);walk(a,home);\n  if(isTram(a)&&!stay){const no=new Set(near[a].map(q=>q[0]));for(let i=0;i<ST.length;i++)if(!isTram(i)&&i!==b&&!no.has(i)&&!(ST[i][3]&(32|1024))&&T.at[i].length){const d=gap(a,i);if(d<=FOOT){const m=walkMin(d);reach(i,{v:i,t:t0+m,on:t0+m+1,c:m,walk:d,prev:home,home:true})}}}")
