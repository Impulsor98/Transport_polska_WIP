const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const run=async L=>{const p=await b.newPage({viewport:{width:1280,height:860}});p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,300)));await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1500);
for(const[A,B]of L){let o=A+' → '+B;const put=async(id,t)=>{await p.fill(id,t);await p.keyboard.press('Enter');await p.waitForTimeout(150)};
if(await p.$('#begin:visible'))await p.click('#begin');await put('#stop-0',A);const t=Date.now();await put('#stop-1',B);o+=' '+(Date.now()-t-150)+'ms';await p.waitForTimeout(300);
const n=await p.evaluate(()=>[...document.querySelectorAll('.opts button')].map(e=>e.dataset.opt));
for(const k of n){await p.click(`[data-opt=${k}]`);await p.waitForTimeout(150);o+='\n  '+await p.evaluate(()=>document.querySelector('.opts [aria-pressed=true]').innerText.replace(/\s+/g,' ')+' | '+[...document.querySelectorAll('.way>li .leg')].map(e=>e.innerText.replace(/\s+/g,' ')).join('; ')+(document.querySelector('.opts [aria-pressed=true]').dataset.opt=='fast'?' || '+document.querySelector('.opts+p').innerText.slice(0,120):''))}
console.log(o);if(A==='Warszawa Centralna'&&B==='Kraków Główny'){await p.click('[data-opt=cheap]').catch(()=>p.click('[data-opt=regio]'));await p.waitForTimeout(700);await p.screenshot({path:'bu.png'})}
await p.click('[data-opt=fast]')}
await p.close()};
await Promise.all([run([['Warszawa Centralna','Kraków Główny'],['Warszawa Centralna','Gdańsk Główny'],['Szczecin Główny','Przemyśl Główny'],['Grodzisk Mazowiecki','Pruszków']]),run([['Warszawa Centralna','Zakopane'],['Radom Główny','Zakopane'],['Warszawa Centralna','Czeremcha'],['Poznań Główny','Wrocław Główny'],['Warszawa Centralna','Berlin'],['Kraków Główny','Katowice'],['Łódź Fabryczna','Warszawa Centralna'],['Suwałki','Wilno']])]);await b.close()})()
