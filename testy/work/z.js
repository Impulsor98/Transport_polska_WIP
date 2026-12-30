const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const go=async(f,act)=>{const p=await b.newPage({viewport:{width:1000,height:760}});p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,300)));await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(1300);await act(p);await p.waitForTimeout(900);await p.screenshot({path:f})};
const put=async(p,id,t)=>{await p.fill(id,t);await p.keyboard.press('Enter');await p.waitForTimeout(300)};
await Promise.all([go('z1.png',async p=>{}),go('z2.png',async p=>{await put(p,'#q','Poznań Główny');await p.waitForTimeout(500);await p.click('#zf')}),
go('z3.png',async p=>{await put(p,'#q','Poznań Główny');await p.waitForTimeout(600);await p.click('[data-all]');await p.click('[data-rel]:has-text("Berlin")')}),
go('z4.png',async p=>{await put(p,'#q','Berlin');await p.waitForTimeout(600);await p.click('#zf');console.log(await p.innerText('#card h2'))})]);
const p=await b.newPage();await b.close()})()
