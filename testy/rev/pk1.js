// paczki: karta przystanku, linia, trasa, dojazd, ceny, brak pliku
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const T=async(n,w,f)=>{const p=await b.newPage({viewport:{width:w,height:w<500?800:760}});p.on('pageerror',e=>console.log(n,'ERR',e.stack.slice(0,400)));await p.clock.setFixedTime(new Date('2026-12-30T08:10:00+01:00'));await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(3000);try{await f(p)}catch(e){console.log(n,'BŁĄD',e.message.slice(0,300))}await p.screenshot({path:`../rev/p_${n}.png`});await p.close()};
const card=async(p,n=500)=>(await p.innerText('#card')).replace(/\n+/g,' | ').slice(0,n),pick=async(p,q,t)=>{await p.fill(q,t);await p.waitForTimeout(450);await p.keyboard.press('Enter');await p.waitForTimeout(q==='#q'?2200:900)};
const trip=async(p,a,c,wait=2200)=>{await p.click('#begin');await pick(p,'#stop-0',a);await pick(p,'#stop-1',c);await p.waitForTimeout(wait);return(await card(p,560))};
await Promise.all([
T('przyst',1200,async p=>{await pick(p,'#q','Nowy Kleparz krakow');console.log('PRZYST',await card(p));await p.screenshot({path:'../rev/p_przyst.png'});await p.click('[data-reach]');await p.waitForTimeout(1500);await p.evaluate(()=>{const r=document.getElementById('rr');r.value=45;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))});await p.waitForTimeout(3500)}),
T('linia',390,async p=>{await pick(p,'#q','autobus 304');await p.waitForTimeout(1500);console.log('LINIA',await card(p,250));await p.fill('#q','jaslo rynek');await p.waitForTimeout(500);console.log('JASŁO',(await p.innerText('#res')).replace(/\n+/g,' | '))}),
T('pks',1200,async p=>{console.log('PKS',await trip(p,'Suwałki','Augustów'));}),
T('miasto',390,async p=>{console.log('WROCŁAW',await trip(p,'Wrocław Główny','Iwiny - rondo'))})]);
await Promise.all([
T('poznan',1200,async p=>{console.log('POZNAŃ',await trip(p,'Poznań Główny','rondo rataje'))}),
T('gdansk',1200,async p=>{console.log('GDAŃSK',await trip(p,'Sopot','Nowatorów'))}),
T('lodz',1200,async p=>{console.log('ŁÓDŹ',await trip(p,'Łódź Fabryczna','Sikorskiego-Nastrojowa'))}),
T('awaria',1200,async p=>{await p.route('**/bus/**',r=>r.abort());console.log('AWARIA',await trip(p,'Kraków Główny','Wieliczka Park'));})]);
await b.close()})()
