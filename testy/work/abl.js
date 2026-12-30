const {chromium}=require('playwright');const fs=require('fs');const N=fs.readFileSync('/home/user/mapa-kolejowa/app.js','utf8'),O=fs.readFileSync('app.prev.js','utf8');
const V={stara:O,nowa:N,stara2:O,nowa2:N};
(async()=>{const b=await chromium.launch({args:['--disable-gpu-vsync','--disable-frame-rate-limit']});
for(const [n,o] of [['1920',{viewport:{width:1920,height:1080}}],['tel',{viewport:{width:390,height:800},deviceScaleFactor:3}]])for(const v in V){
const p=await b.newPage(o);await p.route('**/app.js',r=>r.fulfill({body:V[v],contentType:'text/javascript'}));await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(700);
console.log(n,v,await p.evaluate(async()=>{const m=document.getElementById('map'),d=[];const T=performance.now();let l=T,w=0;while(l-T<2600){if(l-T>w){w+=100;m.dispatchEvent(new WheelEvent('wheel',{deltaY:l-T<1300?-70:70,clientX:innerWidth/2,clientY:innerHeight/2,cancelable:true}))}await new Promise(requestAnimationFrame);const t=performance.now();d.push(t-l);l=t}const s=d.reduce((a,b)=>a+b)/d.length;d.sort((a,b)=>a-b);return 'śr '+s.toFixed(1)+' ms, 95% '+d[d.length*.95|0].toFixed(0)+', max '+d[d.length-1].toFixed(0)}));await p.close()}
await b.close()})()
