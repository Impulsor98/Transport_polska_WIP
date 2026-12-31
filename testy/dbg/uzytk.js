// klika jak użytkownik: trasa, późniejszy i wcześniejszy odjazd, propozycje, szczegóły; sprawdza sens
const {chromium} = require('playwright');
const [, , seed = '1', W = '1300', H = '800', sec = '40'] = process.argv;
let s = +seed * 104729 + 7;
const rnd = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648;
const pick = l => l[Math.floor(rnd() * l.length)];
const R6 = () => Math.floor(rnd() * 1e6);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: +W, height: +H}});
  const B = {};
  const bug = (k, ...x) => { (B[k] = B[k] || []).push(x.join(' ')); };
  p.on('pageerror', e => bug('WYJĄTEK', e.message.slice(0, 200), (e.stack || '').split('\n')[1]));
  const src = require('fs').readFileSync('/home/user/mapa-kolejowa/app.js', 'utf8');
  const cut = src.indexOf('function useTimetable(){');
  await p.route('**/app.js*', r => r.fulfill({contentType: 'text/javascript; charset=utf-8', body: src.slice(0, cut) + 'self.__e=s=>eval(s);\n' + src.slice(cut)}));
  await p.goto('file:///home/user/mapa-kolejowa/index.html');
  await p.waitForTimeout(3500);
  const E = x => p.evaluate(x => self.__e(x), x);
  const stan = () => E(`(()=>{const R=route.result,f=o=>({dep:o.dep,arr:o.arr,ch:o.changes,min:o.min,key:o.key,t:hm(o.dep)+'–'+hm(o.arr)});
    return{wait:route.wait,R:R&&f(R),opts:(route.opts||[]).map(f),by:route.by,typ:sel&&sel.type,
    pressed:document.querySelectorAll('[data-opt][aria-pressed=true]').length,nazwy:route.stops.map(v=>v==null?'?':ST[v][0]).join(' → ')}})()`);
  const czekaj = async () => { for (let i = 0; i < 40; i++) { const z = await stan(); if (!z.wait) return z; await p.waitForTimeout(150); } return stan(); };
  const T0 = Date.now();
  let n = 0, kl = 0;
  while (Date.now() - T0 < sec * 1000) {
    n++;
    const near = rnd() < .6, day = Math.floor(1 + rnd() * 15), min = Math.floor(rnd() * 1100 + 280), by = rnd() < .2;
    await E(`(()=>{const q=PK[${R6()}%PK.length];return packLoad([q],true).then(()=>{const L=q.ids.length?q.ids:[0],w=i=>L[i%L.length];let r=w(${R6()});
      if(!${near}){const o=[];for(let i=0;i<PN;i++)if(!isTram(i)&&!(ST[i][3]&32)&&T.at[i].length)o.push(i);r=o[${R6()}%o.length]}
      route.at=nowMin()-nowMin()%1440+${day}*1440+${min};route.by=${by};route.stops=[w(${R6()}),r];showRoute(true)})})()`);
    let z = await czekaj();
    if (!z.R) continue;
    const op = z.nazwy;
    for (let i = 0; i < 4 && z.R; i++) {
      const a = rnd() < .5 ? 'later' : 'early', btn = await p.$(`#card [data-${a}]`);
      if (!btn) break;
      const R = z.R, d = z.by ? '(przyjazd)' : '';
      await btn.click({timeout: 3000});
      kl++;
      z = await czekaj();
      if (!z.R) { bug('ZNIKŁA PO ' + a, op, R.t, d); break; }
      const same = z.R.dep === R.dep && z.R.arr === R.arr, opis = [op, R.t, R.key, '→', z.R.t, z.R.key, d].join(' ');
      if (a === "later" && same && !(await E("document.querySelector(\"#card .warn\")?.textContent.includes(\"późniejszego\")"))) bug('PÓŹNIEJSZY NIC NIE ZMIENIŁ', opis);
      else if (a === 'later' && !same && (z.by ? z.R.dep <= R.dep : z.R.arr <= R.arr)) bug('PÓŹNIEJSZY BEZ SENSU', opis);
      if (a === 'early' && !same && (z.R.dep >= R.dep || z.R.arr >= R.arr)) bug('WCZEŚNIEJSZY BEZ SENSU', opis);
      if (z.pressed !== 1) bug('ZAZNACZONE ' + z.pressed, op);
      if (z.R.key !== R.key && z.opts.some(o => o.key === R.key)) bug('PRZESKOK NA INNĄ PROPOZYCJĘ', opis);
      for (const x of z.opts) for (const y of z.opts) if (x.key < y.key && x.dep === y.dep && x.arr === y.arr && x.ch === y.ch) bug('DWIE TAKIE SAME', op, x.t, x.key, y.key, x.ch);
    }
    if (z.opts && z.opts.length > 1) {
      const l = await p.$$('#card [data-opt]');
      await pick(l).click({timeout: 2000}).catch(() => {});
      z = await stan();
      if (z.pressed !== 1) bug('ZAZNACZONE ' + z.pressed, op);
    }
    if (rnd() < .4) {
      const a0 = z.nazwy;
      await p.click('#turn', {timeout: 2000}).catch(e => bug('KLIK zamiana', e.message.slice(0, 60)));
      await czekaj();
      await p.click('#turn', {timeout: 2000}).catch(() => {});
      z = await czekaj();
      if (z.nazwy !== a0) bug('ZAMIANA', a0, z.nazwy);
    }
    if (rnd() < .3 && z.R) {
      const d = await p.$('#card [data-rel],#card [data-st]');
      if (d && await d.isVisible()) {
        await d.click({timeout: 1500}).catch(() => {});
        await p.waitForTimeout(150);
        await p.click('#x', {timeout: 1500}).catch(() => {});
        const q = await stan();
        if (!q.R || q.typ !== 'route') bug('PO × NIE WRACA DO TRASY', op, q.typ);
      }
    }
  }
  console.log(`== ${W}x${H} ziarno ${seed}: tras ${n}, kliknięć ${kl}`);
  for (const k in B) { console.log('•', k, B[k].length); for (const x of B[k].slice(0, 4)) console.log('    ', x.slice(0, 260)); }
  await b.close();
})();
