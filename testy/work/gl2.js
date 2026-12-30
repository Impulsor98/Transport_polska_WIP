const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:860}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('**/app.js',r=>r.fulfill({body:fs.readFileSync('t.js','utf8').replace('const busy=','window.S=()=>[Math.round(tx),gliding,trail.length];\nconst busy='),contentType:'text/javascript'}));
await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(900);const s=()=>p.evaluate(()=>S());
await p.mouse.move(700,300);console.log('start',await s());await p.mouse.down();for(let i=1;i<10;i++){await p.mouse.move(700-i*20,300);await p.waitForTimeout(12)}await p.mouse.up();
for(let i=0;i<6;i++){console.log(await s(),await p.evaluate(()=>document.getElementById('glow').style.transform));await p.waitForTimeout(150)}await p.waitForTimeout(1500);console.log(await p.evaluate(()=>window.L));console.log('koniec',await s());
await p.mouse.move(700,300);await p.mouse.down();for(let i=1;i<6;i++){await p.mouse.move(700-i*20,300);await p.waitForTimeout(12)}await p.waitForTimeout(300);await p.mouse.up();await p.waitForTimeout(100);console.log('zatrzymane przed puszczeniem',await s());
await b.close()})()
