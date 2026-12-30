// paczki: karta przystanku, linia, trasa, dojazd, ceny, brak pliku
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const T=async(n,w,f)=>{const p=await b.newPage({viewport:{width:w,height:w<500?800:760}});p.on('pageerror',e=>console.log(n,'ERR',e.stack.slice(0,400)));await p.clock.setFixedTime(new Date('2026-12-30T08:10:00+01:00'));await p.goto('file:///sciezka/robocza/rev/v2n/index.html');await p.waitForTimeout(3000);try{await f(p)}catch(e){console.log(n,'BŁĄD',e.message.slice(0,300))}await p.screenshot({path:`../rev/p_${n}.png`});await p.close()};
const card=async(p,n=500)=>(await p.innerText('#card')).replace(/\n+/g,' | ').slice(0,n),pick=async(p,q,t)=>{await p.fill(q,t);await p.waitForTimeout(450);await p.keyboard.press('Enter');await p.waitForTimeout(q==='#q'?2200:900)};
const trip=async(p,a,c,wait=2200)=>{await p.click('#begin');await pick(p,'#stop-0',a);await pick(p,'#stop-1',c);await p.waitForTimeout(wait);return(await card(p,560))};
await Promise.all([
T('rzesz',390,async p=>{console.log('RZESZÓW',await trip(p,'Rzeszów Główny','Lwowska szpital pętla'))}),
T('opole',1200,async p=>{await p.clock.setFixedTime(new Date('2027-01-09T10:00:00+01:00'));console.log('OPOLE',await trip(p,'Opole Główne','Prószków - Rynek'))}),
T('konin',1200,async p=>{console.log('KONIN',await trip(p,'Konin','Kazimierz Biskupi - Dębowa'))}),
T('bielsko',1200,async p=>{console.log('BIELSKO',await trip(p,'Bielsko-Biała Główna','Hałcnów Kościół'))})]);
await Promise.all([
T('karta',1200,async p=>{await pick(p,'#q','Niemodlińska - Koszyka');await p.waitForTimeout(800);console.log('KARTA',await card(p,700))}),
T('lin',390,async p=>{await pick(p,'#q','autobus 0A rzeszow');await p.waitForTimeout(1200);console.log('LINIA',await card(p,250))})]);
await b.close()})()
