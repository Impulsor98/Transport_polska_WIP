const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:860}});await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1500);
for(const s of['Warszawa Centralna','Warszawa Wschodnia','Warszawa Zachodnia','Warszawa Gdańska','Czeremcha']){await p.fill('#q',s);await p.keyboard.press('Enter');await p.waitForTimeout(500);for(let i=0;i<8;i++){const m=await p.$('#side button:has-text("Pokaż")');if(m)await m.click().catch(()=>{});else break}
const t=await p.evaluate(()=>document.getElementById('side').innerText);console.log('##',s,(t.match(/Trasy \(\d+\)/)||[])[0],JSON.stringify(t.split('\n').filter((l,i,a)=>s==='Czeremcha'||/Czeremcha/.test(l)).slice(0,60)))}
await b.close()})()
