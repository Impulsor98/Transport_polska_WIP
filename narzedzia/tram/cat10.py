# kategorie propozycji: Najszybsza, Najmniej przesiadek, Oszczędna, Bez IC, Najtańsza (nazwy jako plakietki na dole)
def cut(x,y,new):
    global a
    assert a.count(x)==1,(a.count(x),x[:80]);i=a.index(x);j=a.index(y,i);a=a[:i]+new+a[j:]
cut("  const short=only&&only!=='short'?null","  return l;\n}\n// Ostatnie połączenie","""  const add=o=>{if(!o)return;const q=l.find(p=>same(p,o)&&p.changes===o.changes);if(q&&!only)q.tags.push(o.key);else l.push(o)},want=k=>!only||only===k,cont=(stay,ok)=>stay&&ok(T.trip.run[stay.trip])?stay:null;
  // Najmniej przesiadek: każde wejście do pociągu kosztuje tyle co 2 godziny, ale podróż trwa najwyżej dwa razy dłużej (i do 4 godzin dłużej)
  if(want('few')&&(fast.changes||only)){
    const few=make('few',(a,b,t,stay,i)=>scan(a,b,t,{stay,board:120,until:lim(i)+Math.max(45,Math.min(240,fast.min))}));
    if(few&&(few.changes<fast.changes||only))add(few);
  }
  // gdy najszybciej jest FlixBusem, pokazujemy też najszybszą drogę bez niego
  if(fast.fx&&want('rail'))add(make('rail',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.fx),nofx:true})));
  // Oszczędna: gdy najszybsza korzysta z EIP lub EIC. Bez nich, bez EC (bywa w cenie EIC) i bez przewoźników, których cen nie znamy; musi wychodzić taniej.
  if(fast.prem&&want('eco')||only==='eco'){const o=make('eco',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.dear),noprem:true}));if(o){const p=priceOf(o),q=priceOf(fast);if(only||!(p&&p.p&&q&&q.p)||p.p[1]<q.p[1]-.5)add(o)}}
  if(fast.ex&&want('regio')){const regio=make('regio',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.ex),regio:true,board:10}));add(regio);route.noRegio=!regio}
  // gdy nic nie prowadzi FlixBusem, sprawdzamy jeszcze autobus razem z pociągami regionalnymi
  if(fast.ex&&want('flix')&&!l.some(o=>o.fx)){const o=make('flix',(a,b,t,stay)=>scan(a,b,t,{stay:cont(stay,r=>!r.ex),onlyfx:true,until:t+Math.max(420,fast.min*3)}));if(o&&o.fx)add(o)}
  // Mało kilometrów dalekobieżnymi i najwyżej 40% czasu jazdy później (od 30 do 90 minut). Pokazujemy, tylko gdy cennik potwierdza, że wychodzi najtaniej.
  let low=null;if(fast.ex&&want('cheap')){const cap=fast.arr+Math.max(30,Math.min(90,fast.min*.4));low=make('cheap',(a,b,t,stay,i)=>scan(a,b,t,{stay,pen:1,board:20,until:i===st.length-1?cap:lim(i)+(cap-fast.arr)*i/(st.length-1)}))}
  for(const o of l)o.price=priceOf(o);
  if(low){low.price=priceOf(low);const hi=o=>o.price&&o.price.p?o.price.p[1]:Infinity;if(only||hi(low)<Math.min(...l.map(hi))-.5&&hi(low)<Infinity&&!l.some(o=>same(o,low)))l.push(low)}
  if(!only&&l.length>1&&!l.some(o=>o.key==='few'||o.tags.includes('few'))){const m=Math.min(...l.map(o=>o.changes));if(l.some(o=>o.changes>m)){const q=l.find(o=>o.changes===m);q.tags.push('few')}}
""")
rep("return{key,ex,fx,occ,legs","return{key,tags:[key],prem,ex,fx,occ,legs")
rep("let ex=0,fx=0,occ='',km=0","let ex=0,fx=0,prem=0,occ='',km=0")
rep("if(g.r.fx)fx+=g.km;","if(g.r.fx)fx+=g.km;if(g.r.prem)prem+=g.km;")
rep("nofx=false,onlyfx=false,until","nofx=false,onlyfx=false,noprem=false,until")
rep("||nofx&&r.fx||","||nofx&&r.fx||noprem&&r.dear||")
rep("const choose=(l,key)=>l.find(o=>o.key===key)||(key==='cheap'&&l.find(o=>o.cheap));","const choose=(l,key)=>l.find(o=>o.key===key)||l.find(o=>o.tags.includes(key));")
cut("const OPT={fast:'Najszybsza'","function optText(R){","const OPT={fast:'Najszybsza',few:'Najmniej przesiadek',eco:'Oszczędna',regio:'Bez IC',rail:'Bez FlixBusa',flix:'FlixBusem',cheap:'Najtańsza'};\n")
cut("  const fast=route.opts[0],l=[],has=k=>","  if(route.far&&route.far.km&&R.legs","""  const fast=route.opts[0],l=[],is=k=>R.tags.includes(k),late=R.arr>fast.arr?`Na miejscu ${minText(R.arr-fast.arr)} później niż najszybszą.`:'';
  if(is('few')&&R!==fast)l.push(`${changesText(R.changes).replace(/^./,x=>x.toUpperCase())} zamiast ${fast.changes}.`);
  if(is('eco'))l.push('Bez droższych pociągów: EIP, EIC i EC.');
  if(is('regio'))l.push('Bez IC, TLK, EIC, EIP, EC, Leo Express, RegioJet i FlixBusa.');
  if(is('flix'))l.push('Bez pociągów dalekobieżnych, za to FlixBusem.');
  if(is('rail'))l.push('Najszybsze połączenie bez FlixBusa.');
  if(is('cheap'))l.push(R.ex?`Pociągami dalekobieżnymi jedziesz ${kmText(R.ex)} km zamiast ${kmText(fast.ex)} km, resztę regionalnymi.`:'Cała trasa bez pociągów dalekobieżnych.');
  if(R!==fast){if(late)l.push(late)}
  else if(!fast.ex)l.push(R.legs.every(q=>q.parts.every(g=>!g.r||tramG(g.g)))?'Cała trasa '+(R.legs.some(q=>q.parts.some(g=>g.r&&busG(g.g)))?'komunikacją miejską.':'tramwajem.'):'Ta trasa nie korzysta z pociągów dalekobieżnych.');
  else if(route.noRegio)l.push('Samymi pociągami regionalnymi nie da się tu dojechać w ciągu trzech dni.');
""")
cut("  if((R.key==='cheap'||R.cheap)&&","  return l.join(' ');","")
cut("const optName=o=>","const priceLine=","const optName=o=>o.tags.map(k=>OPT[k]).join(' i ').replace(/ i (.)/g,(m,x)=>' i '+x.toLowerCase()).replace('bez ic','bez IC').replace('bez flixbusa','bez FlixBusa').replace('flixBusem','FlixBusem');\n")
rep('"><b>${optName(o)}</b><strong>${hm(o.dep)}','"><strong>${hm(o.dep)}')
i=a.index("${o.price?`<em>${priceLine(o)}${low.on(o)");j=a.index("</button>`).join('')",i)
a=a[:i]+"${o.price?`<em>${priceLine(o)}</em>`:''}<small>${o.tags.filter(k=>k!=='cheap').map(k=>`<i>${OPT[k]}</i>`).join('')}${low.on(o)?`<i>Najtańsza</i>`:''}</small>"+a[j:]
rep("ex:express(p),occ:","ex:express(p),prem:J.ag[p[0]][0]==='IC'&&(p[1]==='EIP'||p[1]==='EIC'),dear:['LEO','RJ','FLIX'].includes(J.ag[p[0]][0])||J.ag[p[0]][0]==='IC'&&['EIP','EIC','EC'].includes(p[1]),occ:")
rep("if(l.length<2||!k.length)return","if(l.length<2||k.length<2)return")
rep("  if(low.promo)h+=","  if(!low.all&&route.opts.some(o=>low.on(o)))h+='<p>Najtańsza z tras, których ceny znamy.</p>';\n  if(low.promo)h+=")
