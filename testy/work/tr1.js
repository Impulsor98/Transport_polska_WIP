const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all([0,1].map(async n=>{const p=await b.newPage({viewport:{width:n?1280:390,height:844}});p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,300)));await p.clock.install({time:new Date('2026-12-30T08:10:00+01:00')});let t=Date.now();await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1500);await p.clock.runFor(1500);
const S=async(t)=>{await p.fill('#q',t);await p.keyboard.press('Enter');await p.clock.runFor(1200);await p.waitForTimeout(250);await p.clock.runFor(400)};
await p.screenshot({path:`t${n}0.png`});
if(n){await S('Centrum warszawa');console.log(await p.evaluate(()=>document.querySelector('#card').innerText.replace(/\n+/g,' | ').slice(0,700)));await p.screenshot({path:'t11.png'});await p.click('#x');await p.clock.runFor(500);await p.screenshot({path:'t12.png'});await S('tramwaj 17 warszawa');await p.screenshot({path:'t13.png'})}
else{await S('Rynek wroclaw');await p.click('text=Ciemne tło').catch(()=>{});await p.clock.runFor(500);await p.screenshot({path:'t01.png'});await p.click('#x')}
if(!n){for(const s of['rondo','tramwaj 1']){await p.fill('#q',s);console.log(s,'→',await p.evaluate(()=>document.querySelector('#res').innerText.replace(/\n+/g,' | ')))}await p.fill('#q','')}
await p.click('#begin');
const L=n?[['Centrum Warszawa','Rynek Wrocław'],['Metro Młociny','Wyścigi warszawa'],['Hala Targowa kraków','Plac Rodła'],['Lublin Główny','Gumieńce']]:[['Katowice Rynek','Bytom Plac Sikorskiego'],['Warszawa Centralna','Kraków Główny'],['Suwałki','Jelenia Góra'],['Oliwa gdańsk','Gdańsk Główny'],['Kielce Główne','Manufaktura łódź'],['Metro Kabaty','Winnica warszawa']];
for(const[A,B]of L){for(const[i,t]of[['#stop-0',A],['#stop-1',B]]){await p.fill(i,t);const x=Date.now();await p.keyboard.press('Enter');if(i==='#stop-1')console.log('czas',Date.now()-x,'ms');await p.clock.runFor(300)}
console.log('##',A,B,await p.evaluate(()=>[...document.querySelectorAll('.opts button')].map(e=>e.innerText.replace(/\n+/g,' ')).join(' || ')+'\n   '+[...document.querySelectorAll('.way>li')].map(e=>e.innerText.replace(/\n+/g,' ').slice(0,130)).join('\n   ')));
if(L[0][0]===A){await p.clock.runFor(900);await p.screenshot({path:`t${n}4.png`})}}
let x=Date.now();await p.click('[data-early]');console.log('wcześniej',Date.now()-x,'ms')
}));await b.close()})()
