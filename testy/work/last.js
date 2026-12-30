const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:860}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file:///home/user/mapa-kolejowa/index.html#fps');await p.waitForTimeout(900);await p.mouse.move(700,500);for(let i=0;i<12;i++){await p.mouse.wheel(0,-90);await p.waitForTimeout(90)}
await p.waitForTimeout(40);await p.screenshot({path:'m1.png'});await p.waitForTimeout(900);
const c=()=>p.evaluate(()=>document.getElementById('glow').style.transform);const g0=await c();
await p.mouse.down();for(let i=1;i<8;i++){await p.mouse.move(700-i*25,500);await p.waitForTimeout(16)}await p.mouse.up();await p.waitForTimeout(60);console.log('sunie po puszczeniu',await c());await p.waitForTimeout(1800);console.log('po zatrzymaniu',await c(),'| przed',g0);
await p.click('#mode');await p.waitForTimeout(400);console.log(await p.textContent('#fps'));await p.screenshot({path:'m2.png'});await b.close()})()
