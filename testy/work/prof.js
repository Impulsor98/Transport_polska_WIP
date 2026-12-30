const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:860}});await p.addInitScript(()=>{window.C={};for(const f of['stroke','fill','strokeText','fillText','arc','drawImage']){const o=CanvasRenderingContext2D.prototype[f];CanvasRenderingContext2D.prototype[f]=function(){C[f]=(C[f]||0)+1;return o.apply(this,arguments)}}});
await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1200);
const s=await p.context().newCDPSession(p);await s.send('Profiler.enable');
for(const z of[0,3,4]){for(let i=0;i<z;i++){await p.click('#zi');await p.waitForTimeout(500)}await p.evaluate(()=>{C={}});await s.send('Profiler.start');
await p.evaluate(async()=>{for(let i=0;i<30;i++){document.getElementById('map').dispatchEvent(new KeyboardEvent('keydown',{key:i%2?'ArrowLeft':'ArrowRight'}));await new Promise(requestAnimationFrame)}});
const {profile:r}=await s.send('Profiler.stop');const t={},n=Object.fromEntries(r.nodes.map(x=>[x.id,x.callFrame.functionName||'?']));r.samples.forEach((x,i)=>t[n[x]]=(t[n[x]]||0)+r.timeDeltas[i]/30000);
console.log(z,Object.entries(t).sort((a,b)=>b[1]-a[1]).slice(0,9).map(([k,v])=>k+' '+v.toFixed(1)).join(', '),'| na klatkę',JSON.stringify(await p.evaluate(()=>Object.fromEntries(Object.entries(C).map(([k,v])=>[k,Math.round(v/30)])))))}
await b.close()})()
