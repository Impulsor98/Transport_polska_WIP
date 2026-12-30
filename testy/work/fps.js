const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [n,o] of [['komputer 1280x860',{viewport:{width:1280,height:860}}],['komputer 1920x1080',{viewport:{width:1920,height:1080}}],['telefon 390x800 @2.5',{viewport:{width:390,height:800},deviceScaleFactor:3}]]){
const p=await b.newPage(o);await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1200);const r=[];
for(const z of [0,3,4,4]){for(let i=0;i<z;i++)await p.click('#zi').then(()=>p.waitForTimeout(500));await p.waitForTimeout(400);
r.push(await p.evaluate(async()=>{const m=document.getElementById('map'),d=[];let l=await new Promise(requestAnimationFrame);for(let i=0;i<90;i++){m.dispatchEvent(new KeyboardEvent('keydown',{key:i%2?'ArrowLeft':'ArrowRight'}));const t=await new Promise(requestAnimationFrame);d.push(t-l);l=t}d.sort((a,b)=>a-b);return `${Math.round(90000/d.reduce((a,b)=>a+b))} fps (najgorsze 5%: ${Math.round(d[85])} ms)`}))}
console.log(n,'| cała Polska, x6, x60, max:',r.join(' | '));await p.close()}
await b.close()})()
