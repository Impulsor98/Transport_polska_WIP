// losowe trasy i niezmienniki; node trasy.js <ziarno> <rodzaj> <sekundy>
const {chromium}=require('playwright');const [,,seed='1',kind='miasto',sec='45']=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:800}});const errs=[];p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
const src=require('fs').readFileSync('/home/user/mapa-kolejowa/app.js','utf8').trimEnd();const cut=src.indexOf('function useTimetable(){');await p.route('**/app.js*',r=>r.fulfill({contentType:'text/javascript; charset=utf-8',body:src.slice(0,cut)+'self.__e=s=>eval(s);\n'+src.slice(cut)}));await p.goto('file:///home/user/mapa-kolejowa/index.html');for(let i=0;i<40&&!await p.evaluate(()=>!!(self.__e&&self.__e('T')));i++)await p.waitForTimeout(500);await p.waitForTimeout(1500);
const F=async([seed,kind,sec])=>{
 let s=seed*7919+13;const rnd=()=>(s=(s*1103515245+12345)%2147483648)/2147483648,pick=l=>l[Math.floor(rnd()*l.length)];const B=[];const st_={n:0,brak:0,max:0,czas:0,op:0};const bug=(k,...x)=>{B.push([k,...x])};
 const end=performance.now()+sec*1000;const nm=v=>ST[v][0]+'#'+v;const cnt={};
 while(performance.now()<end){
  let a,c;const day=Math.floor(rnd()*20)+1,at=nowMin()-nowMin()%1440+day*1440+Math.floor(rnd()*1140)+240,by=rnd()<.25;
  if(kind==='kolej'){const L=[];for(let i=0;i<DATA.stations.length;i++)if(!isTram(i)&&T.at[i].length)L.push(i);a=pick(L);c=pick(L)}
  else if(kind==='daleko'){const q=PK.filter(x=>!x.bad);const p1=pick(q),p2=pick(q);await packLoad([p1,p2],true);a=pick(p1.ids);c=rnd()<.5?pick(p2.ids):Math.floor(rnd()*TM.n)}
  else if(kind==='fx'){const L=[];for(let i=FN;i<FN+FM.st.length;i++)L.push(i);a=pick(L);c=pick(L)}
  else{const q=pick(PK);await packLoad([q],true);if(!q.ids.length)continue;a=pick(q.ids);c=pick(q.ids)}
  if(a==null||c==null||a===c)continue;const nz=nm(a)+' → '+nm(c)+' '+(by?'PRZYJAZD ':'')+isoOf(at);
  try{const ms=packsFor([a,c]);if(ms.length)await packLoad(ms,true);
   route.stops=[a,c];route.at=at;route.by=by;route.fail=null;route.off=null;route.opts=null;route.rails=false;route.opt='fast';const t0=performance.now();let l=options([a,c],at);const dt=performance.now()-t0;st_.n++;st_.czas+=dt;if(dt>st_.max){st_.max=dt;st_.naj=nz}if(dt>4000)bug('WOLNO',Math.round(dt),nz);
   if(!l){st_.brak++;continue}st_.op+=l.length;const f=l[0],dist=gap(a,c);
   for(const o of l){const w=nz+' ['+o.key+'] '+isoOf(o.dep)+'–'+isoOf(o.arr)+' '+o.legs.flatMap(q=>q.parts.map(g=>g.r?g.no||g.g[1]:'pieszo '+g.km.toFixed(1))).join(' > ');
    if(!by&&o.dep<at-1)bug('ZA WCZEŚNIE',w);if(by&&o.arr>at)bug('ZA PÓŹNO',w);if(!(o.arr>=o.dep))bug('CZAS WSTECZ',w);
    if(!by&&o!==f&&o.arr<f.arr)bug('NIE NAJSZYBSZA',w,'fast '+isoOf(f.arr));
    const P=o.legs.flatMap(q=>q.parts);let prev=null,wk=0;
    for(const g of P){if(prev){if(g.dep<prev.arr-0)bug('NAKŁADA SIĘ',w,g.dep-prev.arr);const u=prev.ids[prev.ids.length-1],v=g.ids[0];if(u!==v&&gap(u,v)>.05&&miejsce(u)!==miejsce(v))bug('PRZERWA',w,nm(u),nm(v));if(!g.r&&!prev.r)bug('DWA DOJŚCIA',w);if(g.r&&prev.r&&prev.lt[0]===g.lt[0]&&!g.stay)bug('TEN SAM KURS',w)}
     if(g.r){const v=g.km/Math.max(1,g.min)*60,mx=busG(g.g)?115:tramG(g.g)?75:230;if(g.km>3&&v>mx)bug('PRĘDKOŚĆ',Math.round(v),w,nm(g.ids[0]),nm(g.ids[g.ids.length-1]),g.km.toFixed(1));if(g.ids.length<2)bug('PUSTY PRZEJAZD',w);const dd=gap(g.ids[0],g.ids[g.ids.length-1]);if(dd<.35&&g.km>1&&P.filter(x=>x.r).length>1)bug('KÓŁKO',w,nm(g.ids[0]),nm(g.ids[g.ids.length-1]),g.km.toFixed(1),g.stops.length)}else{wk+=g.km;if(g.km>3.1)bug('DALEKO PIESZO',w)}prev=g}
    const R=P.filter(g=>g.r);for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const x=R[i].stops[0][0],y=R[j].stops[R[j].stops.length-1][0];if(gap(x,y)<.25&&gap(x,c)>.6)bug('ZAWRACA',w,nm(x))}
    // przesiadka w miejscu, które mijaliśmy wcześniej tym samym pojazdem albo jadąc z powrotem
    for(let i=1;i<R.length;i++){const A=new Map(R[i-1].stops.map(z=>[z[0],z[1]]));let m=0;for(const z of R[i].stops.slice(1))if(A.has(z[0]))m++;if(m>=2)bug('COFA SIĘ',m,w,R[i-1].stops.map(z=>nm(z[0])+' '+isoOf(z[1]).slice(11)).slice(-7).join(', '),'||',R[i].stops.map(z=>nm(z[0])+' '+isoOf(z[1]).slice(11)).slice(0,7).join(', '))}
    const pieszo=walkMin(dist);if(R.length&&dist<1.3&&o===f&&o.arr-(by?o.dep:at)>pieszo+25&&!by)bug('PIESZO SZYBCIEJ',pieszo,o.arr-at,w);
    if(o.price&&o.price.p&&(o.price.p[0]>o.price.p[1]+.001||!(o.price.p[0]>=0)))bug('CENA',JSON.stringify(o.price.p),w);
    if(o.min>dist*12+720&&dist>5)bug('BARDZO DŁUGO',o.min,w);
    for(const x of l)if(x!==o&&x.dep>=o.dep&&x.arr<=o.arr&&x.changes<=o.changes&&(x.dep>o.dep||x.arr<o.arr||x.changes<o.changes)&&!o.tags.some(k=>['rail','regio','eco','cheap','flix','alt'].includes(k)))bug('ZDOMINOWANA',w,x.key);
   }
   if(!by){const m=options([a,c],f.dep+1,'fast');if(m&&m[0].arr<=f.arr&&m[0].changes<=f.changes&&m[0].dep>=f.dep+15)bug('PÓŹNIEJ TAK SAMO',nz,isoOf(f.dep)+'–'+isoOf(f.arr),'a można',isoOf(m[0].dep)+'–'+isoOf(m[0].arr),f.legs.flatMap(q=>q.parts.map(g=>g.r?g.no||g.g[1]:'p'+g.km.toFixed(1))).join('>'),m[0].legs.flatMap(q=>q.parts.map(g=>g.r?g.no||g.g[1]:'p'+g.km.toFixed(1))).join('>'))}
   if(rnd()<.35){route.at=at;route.stops=[a,c];route.by=by;solve();const R=route.result;if(R){if(!by&&R.key==='fast'){const q=options([a,c],later());if(q&&q[0].arr<=R.arr)bug('PÓŹNIEJSZY BEZ SENSU',nz,isoOf(R.dep)+'–'+isoOf(R.arr),isoOf(q[0].dep)+'–'+isoOf(q[0].arr),q[0].tags.join())}const e=earlier();if(e&&(e.dep>=R.dep||e.arr>=R.arr))bug('WCZEŚNIEJSZY BEZ SENSU',nz,isoOf(R.dep)+'–'+isoOf(R.arr),isoOf(e.dep)+'–'+isoOf(e.arr))}}
   if(rnd()<.25){route.at=at;route.stops=[a,c];solve();for(const o of route.opts||[]){route.result=o;const h=connCard();if(/undefined|NaN|\[object|null</.test(h))bug('TEKST',nz,(/.{60}(undefined|NaN|\[object|null<).{40}/.exec(h)||[''])[0])}}
  }catch(e){bug('WYJĄTEK',e.message,(e.stack||'').split('\n').slice(1,4).join(' ').replace(/file:\S+\//g,''),nz)}
 }
 return[st_,B]};const o=await p.evaluate(([f,a])=>self.__e('('+f+')')(a),[F.toString(),[+seed,kind,+sec]]);
const c={};for(const x of o[1])c[x[0]]=(c[x[0]]||0)+1;console.log(kind,JSON.stringify(o[0]),JSON.stringify(c),errs.slice(0,3));require('fs').writeFileSync(`trasy_${kind}_${seed}.json`,JSON.stringify(o[1]));
await b.close()})();
