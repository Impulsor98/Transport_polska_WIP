const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const go=async(f,A,B)=>{const p=await b.newPage({viewport:{width:1000,height:760}});p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,300)));await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1300);
const put=async(id,t)=>{await p.fill(id,t);await p.keyboard.press('Enter');await p.waitForTimeout(250)};
await p.click('#begin');await put('#stop-0',A);await put('#stop-1',B);await p.waitForTimeout(900);console.log(A,B,'|',(await p.evaluate(()=>[...document.querySelectorAll('.opts button,.leg')].map(e=>e.innerText.replace(/\s+/g,' ')).join('; '))).slice(0,400));if(f)await p.screenshot({path:f});await p.close()};
await Promise.all([go('w1.png','Oświęcim','Praga'),go('w2.png','Suwałki','Wilno'),go('w3.png','Kraków Główny','Wiedeń'),go('w4.png','Warszawa Centralna','Berlin')]);
await Promise.all([go('','Przemyśl Główny','Kijów'),go('','Wrocław Główny','Leipzig'),go('','Nowy Sącz','Poprad'),go('','Szczecin Główny','Berlin')]);await b.close()})()
