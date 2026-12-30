p='app.js';a=open(p).read()
def rep(o,n,cnt=1):
    global a
    assert a.count(o)==cnt,(a.count(o),o[:60]);a=a.replace(o,n)
i=a.index("  // delikatna szara poświata");j=a.index("  const w=lineW(),seen=[];")
a=a[:i]+"""  drawGlow();
"""+a[j:]
rep("function draw(){","""// Poświata konturu jest droga w rysowaniu, więc trzymamy ją jako obrazek i w ruchu tylko skalujemy.
const glow=document.createElement('canvas'),gc=glow.getContext('2d'),GM=.25;let gl=null;
function drawGlow(){
  const f=gl?k/gl.k:0,ox=gl?tx-gl.tx*f:0,oy=gl?ty-gl.ty*f:0,mx=W*GM,my=H*GM; // położenie starego obrazka na nowym ekranie
  const covers=gl&&ox-mx*f<=0&&oy-my*f<=0&&ox+(W+mx)*f>=W&&oy+(H+my)*f>=H;
  if(!gl||gl.th!==theme||gl.W!==W||gl.H!==H||!(f>.8&&f<1.3)||(!covers&&!(f<1&&k<=kFit*1.05))||(!busy()&&f!==1)){
    const s=Math.min(dpr,1.5),gw=Math.ceil((W+2*mx)*s),gh=Math.ceil((H+2*my)*s);
    if(glow.width!==gw||glow.height!==gh){glow.width=gw;glow.height=gh}
    gc.setTransform(s,0,0,s,mx*s,my*s);gc.clearRect(-mx,-my,W+2*mx,H+2*my);gc.lineJoin='round';gc.strokeStyle=theme.glow;
    const bp=new Path2D();
    for(const q of BW){const r=q.filter(p=>p[2]*k>.4);r.forEach((p,i)=>i?bp.lineTo(X(p[0]),Y(p[1])):bp.moveTo(X(p[0]),Y(p[1])));bp.closePath()}
    for(const[w,a]of[[22,.05],[14,.06],[8,.08],[4,.12],[1.2,.4]]){gc.lineWidth=w;gc.globalAlpha=a;gc.stroke(bp)}
    gc.globalAlpha=1;gl={k,tx,ty,W,H,th:theme};c.drawImage(glow,-mx,-my,W+2*mx,H+2*my);
  }else c.drawImage(glow,ox-mx*f,oy-my*f,(W+2*mx)*f,(H+2*my)*f);
}
// Podpisy: każdy napis z obwódką rysujemy raz do wspólnego obrazka, potem tylko go przesuwamy.
const atlas=document.createElement('canvas'),ac=atlas.getContext('2d');let spr=new Map(),ax=0,ay=0,ah=0,akey='';
function sprites(ids){
  const key=[dpr,theme.bg,W<700,FONT].join();
  if(key!==akey||!plan.fresh){akey=key;plan.fresh=true;atlas.width=atlas.height=2048;spr=new Map();ax=ay=ah=0}
  for(let again=0;again<2;again++){
    let full=false;
    for(const i of ids){
      if(spr.has(i))continue;
      const h=Math.ceil((i<21?28:26)*dpr),w=Math.ceil((widths[i]+10)*dpr);
      if(ax+w>2048){ax=0;ay+=ah;ah=0}
      if(ay+h>2048){full=true;break}
      ac.setTransform(dpr,0,0,dpr,ax,ay);ac.font=fontOf(i);ac.textBaseline='middle';ac.lineJoin='round';ac.lineWidth=4;
      ac.strokeStyle=theme.bg;ac.strokeText(ST[i][0],5,h/dpr/2);ac.fillStyle=ST[i][3]&1?theme.ink:theme.soft;ac.fillText(ST[i][0],5,h/dpr/2);
      spr.set(i,[ax,ay,w,h]);ax+=w+1;ah=Math.max(ah,h+1);
    }
    if(!full)return;
    ac.setTransform(1,0,0,1,0,0);ac.clearRect(0,0,2048,2048);spr=new Map();ax=ay=ah=0;
  }
}
const busy=()=>rolling||flying||gliding||ptr.size>0;
function draw(){""")
i=a.index("  labels=[];c.textBaseline=");j=a.index("  c.globalAlpha=1;drawn=pts;")
a=a[:i]+"""  labels=[];const named=pts.filter(q=>labA[q[0]]>0),snap=busy()?v=>v:v=>Math.round(v*dpr)/dpr;sprites(named.map(q=>q[0]));
  for(let j=named.length-1;j>=0;j--){
    const[i,x,y,r]=named[j],s=spr.get(i);if(!s)continue;
    const[ox,oy,tw,h]=box(i,plan.side[i]||0,r+4.5),lx=x+ox,ly=y+oy;
    c.globalAlpha=labA[i]*labA[i]*(3-2*labA[i]);c.drawImage(atlas,s[0],s[1],s[2],s[3],snap(lx-5),snap(ly-s[3]/dpr/2),s[2]/dpr,s[3]/dpr);
    labels.push([i,[lx,ly-h/2,lx+tw,ly+h/2]]);
  }
"""+a[j:]
# linie w jednym kolorze razem
rep("    c.globalAlpha=focus>=0&&s.line!==focus?.16:1;drawSeg(s,w,p);\n  }\n","""    if(st==='a'&&focus<0){const col=colour(s.line);if(!byCol.has(col))byCol.set(col,new Path2D());const q=byCol.get(col);q.moveTo(p[0][0],p[0][1]);for(let i=1;i<p.length;i++)q.lineTo(p[i][0],p[i][1])}
    else{c.globalAlpha=focus>=0&&s.line!==focus?.16:1;drawSeg(s,w,p)}
  }
  c.lineCap=c.lineJoin='round';c.lineWidth=w;for(const[col,q]of byCol){c.strokeStyle=col;c.stroke(q)}
""")
rep("const w=lineW(),seen=[];","const w=lineW(),seen=[],byCol=new Map();")
# ruch
rep("let anim=0;","let anim=0,flying=false,gliding=false;")
rep("ask();if(u<1)anim=requestAnimationFrame(step)};","flying=u<1;ask();if(u<1)anim=requestAnimationFrame(step)};flying=true;")
a=a.replace("cancelAnimationFrame(anim)","halt()")
rep("function fly(","const halt=()=>{cancelAnimationFrame(anim);flying=gliding=false};\nfunction fly(")
i=a.index("let rest=0,wx=0");j=a.index("cv.addEventListener('wheel'")
a=a[:i]+"""let rest=0,wx=0,wy=0,rolling=false,rollT=0;
// zbliżanie wygasa w czasie, a nie w klatkach, więc tempo jest równe na każdym ekranie
function roll(t){const d=Math.abs(rest)<.002||still?rest:rest*(1-Math.exp(-Math.min(50,t-rollT)/85));rollT=t;rest-=d;zoomAt(Math.exp(d),wx,wy);if(rest)requestAnimationFrame(roll);else{rolling=false;ask()}}
"""+a[j:]
rep("if(!rolling){rolling=true;requestAnimationFrame(roll)}","if(!rolling){rolling=true;rollT=performance.now();requestAnimationFrame(roll)}")
rep("const ptr=new Map();let moved=0,down=null;","const ptr=new Map();let moved=0,down=null,trail=[];")
rep("if(ptr.size===1){moved=0;","trail=[];if(ptr.size===1){moved=0;")
rep("if(ptr.size===1){tx+=e.clientX-p[0];","if(ptr.size===1){trail.push([e.timeStamp,e.clientX,e.clientY]);tx+=e.clientX-p[0];")
rep("const up=e=>{const had=ptr.delete(e.pointerId);","""// po puszczeniu mapa jeszcze chwilę sunie
function glide(vx,vy){let t0=performance.now();gliding=true;const step=t=>{const dt=Math.min(50,t-t0);t0=t;tx+=vx*dt;ty+=vy*dt;const q=Math.exp(-dt/260);vx*=q;vy*=q;gliding=Math.hypot(vx,vy)>.015;ask();if(gliding)anim=requestAnimationFrame(step)};anim=requestAnimationFrame(step)}
const up=e=>{const had=ptr.delete(e.pointerId);ask();
  if(had&&e.type==='pointerup'&&!ptr.size&&moved>=6&&!still){const r=trail.filter(q=>e.timeStamp-q[0]<90),f=r[0],l=r[r.length-1];if(r.length>2&&l[0]>f[0]){const vx=(l[1]-f[1])/(l[0]-f[0]),vy=(l[2]-f[2])/(l[0]-f[0]);if(Math.hypot(vx,vy)>.15)glide(vx,vy)}}
  """)
open(p,'w').write(a)
