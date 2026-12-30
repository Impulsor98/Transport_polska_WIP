const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:860}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file:///home/user/mapa-kolejowa/index.html');await p.waitForTimeout(900);
const put=async(id,t)=>{await p.fill(id,t);await p.keyboard.press('Enter');await p.waitForTimeout(700)};
await put('#q','Warszawa Ochota');for(let i=0;i<5;i++){await p.click('#zi');await p.waitForTimeout(500)}await p.click('#x');await p.waitForTimeout(400);await p.screenshot({path:'n3.png'});await p.click('#zf');await put('#q','Rząsawa');await p.waitForTimeout(500);await p.screenshot({path:'n4.png'});await put('#q','Warszawa Centralna');await p.click('[data-st] >> nth=0');await p.waitForTimeout(700);console.log('obok:',await p.textContent('#card h2'));
for(let i=0;i<3;i++){await p.click('#zi');await p.waitForTimeout(520)}await p.click('#x');await p.waitForTimeout(400);await p.screenshot({path:'n2.png'});
// klik w kropkę Śródmieścia na środku ekranu
await p.mouse.click(640,430);await p.waitForTimeout(300);console.log('klik:',await p.textContent('#card h2'));
// klikanie stacji na mapie wypełnia trasę; odwracanie, usuwanie, kolejność
await p.click('[data-from]');await p.click('#zf');await p.waitForTimeout(600);
await p.fill('#stop-1','Kraków Lot');await p.keyboard.press('Enter');await p.waitForTimeout(700);const t=()=>p.evaluate(()=>[...document.querySelectorAll('#stops input')].map(e=>e.value).join(' > ')+' = '+document.querySelector('#card h2').textContent);
console.log(await t());await p.click('#turn');await p.waitForTimeout(100);console.log(await t());await p.click('#more');await p.keyboard.type('zakop');await p.keyboard.press('Enter');await p.waitForTimeout(200);console.log(await t());await p.click('[data-up="2"]');console.log(await t());await p.click('[data-del="0"]');console.log(await t());
await p.click('.way li button >> nth=0');await p.waitForTimeout(200);console.log('linia:',await p.textContent('#card h2'));await p.keyboard.press('Escape');
await b.close()})()
