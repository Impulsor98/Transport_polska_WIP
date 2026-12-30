const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all([[1100,800],[390,800],[320,640]].map(async([w,h])=>{const x=await b.newContext({viewport:{width:w,height:h}}),p=await x.newPage(),L=(...a)=>console.log(w,...a);p.on('pageerror',e=>L('ERR',e.stack.slice(0,300)));await p.clock.install({time:new Date('2026-12-30T08:30:00+01:00')});
const go=async()=>{await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(5000)};await go();
L('fav ukryte',await p.isHidden('#fav'));
const route=async(a,c)=>{await p.click('#begin');for(const[i,t]of[a,c].entries()){await p.fill('#stop-'+i,t);await p.waitForTimeout(600);await p.keyboard.press('Enter');await p.waitForTimeout(1200)}await p.waitForTimeout(1500)};
await route('Kutno','Zakopane');L('gwiazdka',await p.getAttribute('#star','aria-label'));await p.click('#star');L(await p.getAttribute('#star','aria-label'));await p.screenshot({path:`fv${w}a.png`});await p.click('#end');
await route('Biskupiec','Mrągowo');await p.click('#star');L('trasa2',(await p.innerText('#card')).slice(0,60).replace(/\n/g,' '));await p.click('#end');
await go();L('po odświeżeniu',await p.innerText('#favn'));await p.click('#favn');await p.waitForTimeout(5000);L((await p.innerText('#favl')).replace(/\n+/g,' | '));await p.screenshot({path:`fv${w}b.png`});
await p.click('#favl li:last-child button');await p.waitForTimeout(3000);L('otwarta',await p.inputValue('#stop-0'),await p.inputValue('#stop-1'),await p.getAttribute('#star','aria-pressed'),(await p.innerText('#card')).slice(0,40).replace(/\n/g,' '));await p.click('#star');await p.click('#end');await p.waitForTimeout(300);L(await p.innerText('#favn'));
for(const q of['lotnisko','KRK','lublin','babimost','modlin','szymany']){await p.fill('#q',q);await p.waitForTimeout(300);L(q,'→',(await p.innerText('#res')).replace(/\n+/g,' | ').slice(0,150))}
for(const q of['KRK','IEG','BZG','RDO','WAW','LCJ','SZY','LUZ']){await p.fill('#q',q);await p.waitForTimeout(300);await p.keyboard.press('Enter');await p.waitForTimeout(2600);L(q,(await p.innerText('#card')).replace(/\n+/g,' | '));if(q==='KRK')await p.screenshot({path:`fv${w}c.png`})}
await p.click('#card [data-to]');await p.waitForTimeout(800);L('trasa na',await p.inputValue('#stop-1'),await p.getAttribute('#home','aria-label'));await p.click('#home');await p.waitForTimeout(900);L('powrót',(await p.innerText('#card h2')));await p.click('#x');
}));await b.close()})()
