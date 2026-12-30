p='app.js';a=open(p).read()
i=a.index("// Poświata konturu jest droga");j=a.index("const busy=()=>")
a=a[:i]+"""// Poświata konturu leży na osobnej warstwie pod mapą. W ruchu przeglądarka tylko ją skaluje, na nowo rysujemy ją po zatrzymaniu.
const glow=$('glow'),gc=glow.getContext('2d'),GM=.3;let gl=null;
function drawGlow(){
  const mx=W*GM,my=H*GM;let f=gl?k/gl.k:0,ox=gl?tx-gl.tx*f:0,oy=gl?ty-gl.ty*f:0;
  const same=gl&&gl.th===theme&&gl.W===W&&gl.H===H,still_=same&&f===1&&!ox&&!oy;
  const covers=ox-mx*f<=0&&oy-my*f<=0&&ox+(W+mx)*f>=W&&oy+(H+my)*f>=H;
  if(!still_&&(!same||!busy()||f>3||f<.45||!covers&&!gl.whole)){
    const s=Math.min(dpr,1.5),gw=Math.ceil((W+2*mx)*s),gh=Math.ceil((H+2*my)*s);
    if(glow.width!==gw||glow.height!==gh){glow.width=gw;glow.height=gh;glow.style.cssText=`left:${-mx}px;top:${-my}px;width:${W+2*mx}px;height:${H+2*my}px;transform-origin:${mx}px ${my}px`}
    gc.setTransform(s,0,0,s,mx*s,my*s);gc.clearRect(-mx,-my,W+2*mx,H+2*my);gc.lineJoin='round';gc.strokeStyle=theme.glow;
    const bp=new Path2D();
    for(const q of BW){const r=q.filter(p=>p[2]*k>.4);r.forEach((p,i)=>i?bp.lineTo(X(p[0]),Y(p[1])):bp.moveTo(X(p[0]),Y(p[1])));bp.closePath()}
    for(const[w,a]of[[22,.05],[14,.06],[8,.08],[4,.12],[1.2,.4]]){gc.lineWidth=w;gc.globalAlpha=a;gc.stroke(bp)}
    // cała Polska mieści się w obrazku: przy oddalaniu nie ma czego dorysowywać
    gl={k,tx,ty,W,H,th:theme,whole:X(EXT[0])>-mx&&X(EXT[2])<W+mx&&Y(EXT[1])>-my&&Y(EXT[3])<H+my};f=1;ox=oy=0;
  }
  glow.style.transform=`translate(${ox}px,${oy}px) scale(${f})`;
}
// Podpisy: każdy napis z obwódką rysujemy raz na małym obrazku (po kilkanaście na stronę), potem tylko go przesuwamy.
const PW=1024,PH=384;let spr=new Map(),pages=[],ax=0,ay=0,akey='';
function sprite(i){
  let s=spr.get(i);if(s)return s;
  const h=Math.ceil((i<21?28:26)*dpr),w=Math.min(PW,Math.ceil((widths[i]+10)*dpr));
  if(ax+w>PW){ax=0;ay+=h+3}
  if(!pages.length||ay+h>PH){const q=document.createElement('canvas');q.width=PW;q.height=PH;pages.push(q);ax=ay=0}
  const q=pages[pages.length-1],g=q.getContext('2d');
  g.setTransform(dpr,0,0,dpr,ax,ay);g.font=fontOf(i);g.textBaseline='middle';g.lineJoin='round';g.lineWidth=4;
  g.strokeStyle=theme.bg;g.strokeText(ST[i][0],5,h/dpr/2);g.fillStyle=ST[i][3]&1?theme.ink:theme.soft;g.fillText(ST[i][0],5,h/dpr/2);
  s=[ax,ay,w,h,q];spr.set(i,s);ax+=w+2;return s;
}
function freshSprites(){
  const key=[dpr,theme.bg,W<700].join();
  if(key!==akey||!plan.fresh||pages.length>40){akey=key;plan.fresh=true;spr=new Map();pages=[];ax=ay=0}
}
"""+a[j:]
a=a.replace("sprites(named.map(q=>q[0]));","freshSprites();").replace("s=spr.get(i);if(!s)continue;","s=sprite(i);").replace("c.drawImage(atlas,","c.drawImage(s[4],")
open(p,'w').write(a)
h=open('index.html').read()
h=h.replace('<canvas id="map"','<canvas id="glow" aria-hidden="true"></canvas>\n<canvas id="map"',1).replace("canvas.drag{","#glow{pointer-events:none;will-change:transform}\ncanvas.drag{",1)
open('index.html','w').write(h)
