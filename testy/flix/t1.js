const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const mk=async(w,h,d)=>{const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.log('ERR',e.message));await p.clock.install({time:new Date('2026-12-30T08:10:00+01:00')});await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1800);await p.clock.runFor(4000);if(d)await p.click('#mode');return p};
const S=async(p,n)=>{await p.clock.runFor(1500);await p.waitForTimeout(300);await p.screenshot({path:n+'.png'})};
const R=async(p,x,y)=>{await p.click('#begin');for(const[i,t]of[['#stop-0',x],['#stop-1',y]]){await p.fill(i,t);await p.keyboard.press('Enter');await p.clock.runFor(200)}};
await Promise.all([
(async()=>{const p=await mk(1000,800);await S(p,'a0');await p.click('#zi');await p.clock.runFor(700);await S(p,'a1');await p.click('#zi');await p.clock.runFor(700);await S(p,'a2')})(),
(async()=>{const p=await mk(1000,800,1);await p.fill('#q','Kraków, dworzec MDA');await p.keyboard.press('Enter');await S(p,'b0');console.log((await p.innerText('#card')).slice(0,900));await p.click('#card .deps button');await S(p,'b1');console.log('REL',(await p.innerText('#card')).slice(0,700))})(),
(async()=>{const p=await mk(1000,800);await p.fill('#q','flixbus N1316');console.log('SZUK',await p.innerText('#res'));await p.keyboard.press('Enter');await S(p,'c0');await p.click('#x');await R(p,'Warszawa Centralna','Kraków Główny');await S(p,'c1');console.log('TRASA',await p.innerText('.opts'));console.log((await p.innerText('#card')).slice(-1800))})(),
(async()=>{const p=await mk(390,844);await R(p,'Wrocław Główny','Praha');await S(p,'d0');console.log('PRAHA',(await p.innerText('.opts')));await p.click('#end');await R(p,'Łódź Fabryczna','Zakopane');await S(p,'d1');console.log('ZAK',(await p.innerText('.opts')))})()]);
await b.close()})()
