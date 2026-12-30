import re
p='index.html';h=open(p).read()
i=h.index(':root{color-scheme');j=h.index('*{box-sizing')
h=h[:i]+""":root{color-scheme:light;--bg:#fff;--ink:#1d2433;--soft:#626a7a;--card:#fff;--rule:#dcdfe5;--blue:#0019a8;--hover:#eef0f8}
:root[data-tlo=dark]{color-scheme:dark;--bg:#14161c;--ink:#eceff6;--soft:#a3a9ba;--card:#1f222b;--rule:#3a3e4b;--blue:#8fa2ff;--hover:#2b2f3c}
"""+h[j:]
h=h.replace('Cabin:wght@400;500;600;700','Figtree:wght@400;500;600;700').replace('Cabin,"Gill Sans",Verdana,sans-serif','Figtree,"Segoe UI",system-ui,sans-serif')
h=re.sub(r'color-mix\(in srgb,var\(--blue\) 12%,transparent\)','var(--hover)',h)
h=re.sub(r'#mode\{right:68px.*\n','#opts{right:68px;bottom:12px;display:flex}\n#opts button{height:44px;padding:0 14px;border:0;background:none;cursor:pointer;white-space:nowrap}\n#opts button+button{border-left:1px solid var(--rule)}\n#opts button:hover{background:var(--hover)}\n',h)
h=re.sub(r'<button class="box" id="mode".*\n','<div class="box" id="opts"><button id="mode" type="button">Ciemne tło</button><button id="gray" type="button">Szare linie</button></div>\n',h)
h=h.replace('#mode{right:12px;bottom:152px}','#opts{right:12px;bottom:152px;flex-direction:column}#opts button+button{border-left:0;border-top:1px solid var(--rule)}')
h=h.replace('wybrać jasne lub ciemne tło.','wybrać jasne lub ciemne tło i wyłączyć kolory linii.')
h=h.replace('stroke="#dc241f"','stroke="var(--demo)"')
open(p,'w').write(h)

p='app.js';a=open(p).read()
a=a.replace("FONT='Cabin,\"Gill Sans\",Verdana,sans-serif'","FONT='Figtree,\"Segoe UI\",system-ui,sans-serif'").replace("'600 14px Cabin').then(ask,()=>{})","'600 14px Figtree').then(()=>{plan=null;ask()},()=>{})")
i=a.index("const root=document.documentElement;");j=a.index("const ask=")
a=a[:i]+"""const root=document.documentElement;
const store=(n,v)=>{try{if(v===undefined)return localStorage.getItem(n);localStorage.setItem(n,v)}catch{return null}};
const THEMES={light:{bg:'#ffffff',ink:'#1d2433',soft:'#747b8a',glow:'#8b8f98',ring:'#1d2433',gray:'#8d939e'},dark:{bg:'#14161c',ink:'#eceff6',soft:'#969dae',glow:'#8b93a8',ring:'#f1f3fa',gray:'#7f8796'}};
let bgMode=store('mapa-tlo'),gray=store('mapa-szare')==='1';
// wybór użytkownika wygrywa; bez wyboru mapa idzie za ustawieniem strony lub systemu
const isDark=()=>(bgMode||root.dataset.theme||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'))==='dark';
function readTheme(){
  const d=isDark();theme=THEMES[d?'dark':'light'];root.dataset.tlo=d?'dark':'light';
  $('mode').textContent=d?'Jasne tło':'Ciemne tło';$('gray').textContent=gray?'Kolorowe linie':'Szare linie';
  root.style.setProperty('--demo',gray?theme.gray:'#dc241f');ask();
}
const colour=l=>gray&&!(sel&&sel.type==='line'&&sel.id===l)?theme.gray:LN[l][2];
"""+a[j:]
a=a.replace("const col=LN[s.line][2];","const col=colour(s.line);").replace("c.fillStyle=LN[s.line][2]","c.fillStyle=colour(s.line)")
a=a.replace("m=e.length>1?","m=e.length>1&&!gray?")
a=re.sub(r"\$\('mode'\)\.onclick=.*\n","$('mode').onclick=()=>{bgMode=isDark()?'light':'dark';store('mapa-tlo',bgMode);readTheme()};\n$('gray').onclick=()=>{gray=!gray;store('mapa-szare',gray?'1':'0');readTheme()};\n",a)
a=a.replace('fill="#dc241f"','fill="var(--demo)"').replace('stroke="#dc241f"','stroke="var(--demo)"')
# --- podpisy
i=a.index("// ile najważniejszych stacji");j=a.index("let kFit=1;")
a=a[:i]+"""// Od jakiego przybliżenia widać stację o danej ważności (im mniej ważna, tym później).
const showAt=i=>i<48?0:kFit*Math.max(ST[i][3]&2?5:0,1.25*Math.pow((i-13)/48,1/2.15));
"""+a[j:]
i=a.index("  // siatka zajętości");j=a.index("let drawn=[],drawnSegs=[];")
a=a[:i]+"""  // stacje i podpisy: o widoczności decyduje tylko przybliżenie, więc przy przesuwaniu nic nie znika
  if(!plan||plan.focus!==focus||plan.kFit!==kFit)plan={focus,kFit,...planLabels(focus)};
  const now=performance.now(),dt=Math.min(60,now-lastT),stepA=still?1:dt/220;lastT=now;let moving=false;
  const pts=[],z=k/kFit,sid=sel&&sel.type==='station'?sel.id:-1;
  for(let i=0;i<ST.length;i++){
    const s=ST[i];if(!s[0])continue;
    const x=X(s[1]),y=Y(s[2]),inPlan=plan.at[i]!==undefined;
    const on=stationOn(i)&&(i===sid||inPlan&&k>=plan.dot[i]),lab=on&&(i===sid||k>=plan.at[i]);
    if(x<-200||y<-40||x>W+200||y>H+40){dotA[i]=on?1:0;labA[i]=lab?1:0;continue}
    const go=(A,t)=>{if(A[i]!==t){A[i]=t>A[i]?Math.min(t,A[i]+stepA):Math.max(t,A[i]-stepA);if(A[i]!==t)moving=true}};
    go(dotA,on?1:0);go(labA,lab?1:0);
    if(dotA[i]>0)pts.push([i,x,y,0]);
  }
  for(let j=pts.length-1;j>=0;j--){
    const[i,x,y]=pts[j],f=ST[i][3],hub=lineCount[i]>2||i<48;
    const r=((hub?1.02:.72)*w+(hub?1.6:.9)+(i<21?Math.max(0,1-z/4):0))*(.5+.5*dotA[i]);
    c.globalAlpha=dotA[i];c.beginPath();c.arc(x,y,r,0,7);
    c.fillStyle=theme.bg;c.strokeStyle=f&1||f&8?theme.ring:theme.soft;c.lineWidth=Math.max(1.3,r*(hub?.42:.38));c.fill();c.stroke();
    if(sid===i){c.globalAlpha=1;c.beginPath();c.arc(x,y,r+5,0,7);c.strokeStyle='#dc241f';c.lineWidth=3;c.stroke()}
    pts[j][3]=r;
  }
  labels=[];c.textBaseline='middle';c.textAlign='left';c.lineJoin='round';
  for(let j=pts.length-1;j>=0;j--){
    const[i,x,y,r]=pts[j];if(!labA[i])continue;
    const[ox,oy,tw,h]=box(i,plan.side[i]||0,r+4.5),lx=x+ox,ly=y+oy;
    c.font=fontOf(i);c.strokeStyle=theme.bg;c.lineWidth=4;c.globalAlpha=labA[i]*.9;c.strokeText(ST[i][0],lx,ly);
    c.globalAlpha=labA[i];c.fillStyle=ST[i][3]&1?theme.ink:theme.soft;c.fillText(ST[i][0],lx,ly);
    labels.push([i,[lx,ly-h/2,lx+tw,ly+h/2]]);
  }
  c.globalAlpha=1;drawn=pts;drawnSegs=seen;if(moving)ask();
}
// --- stały plan podpisów
// Każda stacja dostaje jedną stronę podpisu i jedno przybliżenie, od którego podpis już zostaje.
let plan=null,lastT=0;
const still=matchMedia('(prefers-reduced-motion:reduce)').matches,dotA=new Float32Array(ST.length),labA=new Float32Array(ST.length);
const fontOf=i=>i<21?`600 16px ${FONT}`:i<48?`600 14px ${FONT}`:`500 13px ${FONT}`;
let widths=null;
// prostokąt podpisu względem kropki: [lewa, środek w pionie, szerokość, wysokość]
function box(i,o,g){
  const w=widths[i],h=i<21?19:i<48?17:16,q=g*.72;
  return[[g,0],[-g-w,0],[-w/2,-g-h/2+2],[-w/2,g+h/2-2],[q,-q-h/2+3],[q,q+h/2-3],[-q-w,-q-h/2+3],[-q-w,q+h/2-3]][o].concat(w,h);
}
// kierunki torów wychodzących ze stacji (ok. 1,5 km dalej)
const ways=ST.map(()=>[]);
for(const[key,p]of shape){
  const a=Math.floor(key/1e4),b=key%1e4;
  for(const[v,q]of[[a,p],[b,[...p].reverse()]]){const e=q.find(t=>Math.hypot(t[0]-q[0][0],t[1]-q[0][1])>1.5)||q[q.length-1];ways[v].push(Math.atan2(e[1]-q[0][1],e[0]-q[0][0]))}
}
const SIDE=[0,Math.PI,-Math.PI/2,Math.PI/2,-.7,.7,-Math.PI+.7,Math.PI-.7];
function planLabels(focus){
  widths=ST.map((s,i)=>{c.font=fontOf(i);return c.measureText(s[0]).width});
  const only=focus>=0?new Set(segs.filter(s=>s.line===focus).flatMap(s=>s.stops)):null;
  const at=[],side=[],dot=[],put=[],PAD=4,GAP=10,DOT=6;
  for(let i=0;i<ST.length;i++){
    if(!ST[i][0]||only&&!only.has(i))continue;
    const k0=only?0:showAt(i),sx=ST[i][1],sy=ST[i][2],near=[];dot[i]=k0;
    for(const q of put){const dx=sx-q.x,dy=sy-q.y;if(Math.abs(dx)*Math.max(k0,kMin)<420&&Math.abs(dy)*Math.max(k0,kMin)<60)near.push([dx,dy,q])}
    let best=null;
    for(let o=0;o<8;o++){
      const[ox,oy,w,h]=box(i,o,GAP);let need=k0;
      // zakres przybliżeń, w którym dwa prostokąty na siebie nachodzą
      const clash=(dx,dy,l1,r1,t1,b1,l2,r2,t2,b2)=>{
        let lo=0,hi=Infinity;
        for(const[d,p,q]of[[dx,l2-r1,r2-l1],[dy,t2-b1,b2-t1]]){ // p < d*k < q
          if(Math.abs(d)<1e-6){if(p>=0||q<=0)return}
          else{const u=p/d,v=q/d;lo=Math.max(lo,Math.min(u,v));hi=Math.min(hi,Math.max(u,v))}
        }
        if(hi>lo&&hi>need)need=hi;
      };
      for(const[dx,dy,q]of near){
        const L=ox-PAD,R=ox+w+PAD,T=oy-h/2,B=oy+h/2;
        clash(dx,dy,L,R,T,B,-DOT,DOT,-DOT,DOT);
        if(q.b)clash(dx,dy,L,R,T,B,q.b[0],q.b[0]+q.b[2],q.b[1]-q.b[3]/2,q.b[1]+q.b[3]/2),clash(dx,dy,-DOT,DOT,-DOT,DOT,q.b[0],q.b[0]+q.b[2],q.b[1]-q.b[3]/2,q.b[1]+q.b[3]/2);
      }
      let cost=[0,.15,.35,.35,.3,.3,.45,.45][o];
      for(const t of ways[i]){const d=Math.abs(Math.atan2(Math.sin(t-SIDE[o]),Math.cos(t-SIDE[o])));cost+=Math.max(0,1-d/(o<2?.75:o<4?1.15:.7))}
      if(sx<-230&&(o===1||o>5)||sx>230&&(o===0||o===4||o===5))cost+=W<700?3:.4;
      cost+=3*Math.log(Math.max(need,kFit)/Math.max(k0,kFit));
      if(need<kMax&&(!best||cost<best.cost))best={cost,need,o,b:[ox,oy,w,h]};
    }
    if(best){at[i]=best.need;side[i]=best.o}else at[i]=Infinity;
    put.push({x:sx,y:sy,b:best&&best.b});
  }
  return{at,side,dot};
}
"""+a[j:]
# płynne kółko
i=a.index("cv.addEventListener('wheel'");j=a.index("cv.addEventListener('dblclick'")
a=a[:i]+"""let rest=0,wx=0,wy=0,rolling=false;
function roll(){const d=Math.abs(rest)<.004||still?rest:rest*.24;rest-=d;zoomAt(Math.exp(d),wx,wy);if(rest)requestAnimationFrame(roll);else rolling=false}
cv.addEventListener('wheel',e=>{
  e.preventDefault();const u=e.deltaMode===1?18:1;rest-=Math.max(-160,Math.min(160,e.deltaY*u))*(e.ctrlKey?.009:.0026);
  rest=Math.max(-1.6,Math.min(1.6,rest));wx=e.clientX;wy=e.clientY;if(!rolling){rolling=true;requestAnimationFrame(roll)}
},{passive:false});
"""+a[j:]
a=a.replace("cancelAnimationFrame(anim);cv.setPointerCapture","cancelAnimationFrame(anim);rest=0;cv.setPointerCapture")
open(p,'w').write(a)
