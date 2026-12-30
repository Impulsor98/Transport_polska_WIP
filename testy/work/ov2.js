const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all([[1280,860],[390,800]].map(async([w,h])=>{const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.addInitScript(()=>{const f=CanvasRenderingContext2D.prototype.fillText,cl=CanvasRenderingContext2D.prototype.clearRect;window.T=[];CanvasRenderingContext2D.prototype.clearRect=function(){T.length=0;return cl.apply(this,arguments)};CanvasRenderingContext2D.prototype.fillText=function(t,x,y){T.push([t,x,y,this.measureText(t).width,parseFloat(this.font.match(/([\d.]+)px/)[1]),this.globalAlpha]);return f.apply(this,arguments)}});
await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1200);await p.screenshot({path:'v'+w+'.png'});let prev=null,out=[];
for(let i=0;i<16;i++){const t=(await p.evaluate(()=>T)).filter(q=>q[5]>.99);let o=0;for(let a=0;a<t.length;a++)for(let c=0;c<a;c++){const A=t[a],B=t[c];if(A[1]<B[1]+B[3]&&B[1]<A[1]+A[3]&&Math.abs(A[2]-B[2])<(A[4]+B[4])/2)o++}
 let lost=[];if(prev)for(const q of prev){const cx=w/2,cy=h/2;const nx=cx+(q[1]+q[3]/2-cx)*1.35,ny=cy+(q[2]-cy)*1.35;if(Math.abs(nx-cx)<w/2-60&&Math.abs(ny-cy)<h/2-60&&!t.some(r=>r[0]===q[0]))lost.push(q[0])}
 out.push(`${t.length}/${o}/${lost.length}${lost.length?lost.slice(0,3):''}`);prev=t;
 await p.mouse.move(w/2,h/2);await p.mouse.wheel(0,-100);await p.waitForTimeout(900)}
console.log(w,'podpisy/nakładki/zniknięte',out.join('  '))}));await b.close()})()
