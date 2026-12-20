// Graba el vídeo de presentación de Nos Falta (pantalla de móvil)
const { chromium } = require('playwright');
const fs = require('fs');
const { setup, LOG } = require('./setup.js');
const W = 390, H = 844;
const LOGO = 'data:image/png;base64,' + fs.readFileSync(__dirname + '/../../img/brand/logo-512.png').toString('base64');
(async () => {
  const b = await chromium.launch();
  // Se graba con el screencast de Chrome (CDP) a 2× (780×1688): recordVideo de Playwright
  // solo cogía un cuarto de la pantalla cuando deviceScaleFactor es 2.
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, locale: 'es-ES', isMobile: true, hasTouch: true });
  await setup(ctx);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => LOG.push('ERROR ' + e.message));
  const wait = (ms) => p.waitForTimeout(ms);
  const DIR = __dirname + '/raw'; fs.rmSync(DIR, { recursive: true, force: true }); fs.mkdirSync(DIR);
  const FR = []; let rec = false;
  const cdp = await ctx.newCDPSession(p);
  cdp.on('Page.screencastFrame', async (f) => {
    if (rec) { const n = DIR + '/f' + String(FR.length).padStart(5, '0') + '.jpg'; fs.writeFileSync(n, Buffer.from(f.data, 'base64')); FR.push([n, f.metadata.timestamp]); }
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }) } catch (e) {}
  });
  // capa propia: título de inicio/fin, rótulos y toques
  const css = `.demo-bar{display:none!important}
  #vcap{position:fixed;left:14px;right:14px;top:62px;z-index:99999;background:rgba(15,61,44,.94);color:#fff;border-radius:18px;padding:14px 18px;
    font:600 19px/1.3 Archivo,system-ui,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.25);opacity:0;transform:translateY(-12px);transition:opacity .35s,transform .35s;pointer-events:none}
  #vcap.on{opacity:1;transform:none} #vcap small{display:block;font-weight:500;font-size:15px;opacity:.85;margin-top:4px}
  #vcard{position:fixed;inset:0;z-index:100000;background:linear-gradient(160deg,#1f8a5b,#0f3d2c);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;
    text-align:center;padding:32px;font-family:Archivo,system-ui,sans-serif;opacity:0;transition:opacity .5s;pointer-events:none}
  #vcard.on{opacity:1} #vcard img{width:132px;height:132px;border-radius:30px;box-shadow:0 12px 40px rgba(0,0,0,.3);margin-bottom:26px}
  #vcard h1{font-size:42px;margin:0 0 12px;letter-spacing:-.5px} #vcard p{font-size:20px;line-height:1.4;margin:0;opacity:.92;max-width:320px}
  #vcard .url{margin-top:26px;background:#fff;color:#0f3d2c;font-weight:700;border-radius:14px;padding:12px 18px;font-size:17px}
  .vtap{position:fixed;z-index:99998;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(234,88,12,.35);border:2px solid rgba(234,88,12,.9);
    pointer-events:none;animation:vtap .6s ease-out forwards}@keyframes vtap{from{transform:scale(.4);opacity:1}to{transform:scale(1.3);opacity:0}}`;
  const ui = async () => p.evaluate((css) => {
    if (document.getElementById('vcap')) return;
    const s = document.createElement('style'); s.textContent = css; document.head.append(s);
    const c = document.createElement('div'); c.id = 'vcap'; document.body.append(c);
    const k = document.createElement('div'); k.id = 'vcard'; document.body.append(k);
  }, css);
  const cap = (t, sub) => p.evaluate(([t, sub]) => { const c = document.getElementById('vcap'); if (!t) { c.classList.remove('on'); return }
    c.innerHTML = ''; c.append(t); if (sub) { const s = document.createElement('small'); s.textContent = sub; c.append(s) } c.classList.add('on') }, [t, sub || '']);
  const card = (html) => p.evaluate((html) => { const k = document.getElementById('vcard'); if (!html) { k.classList.remove('on'); return } k.innerHTML = html; k.classList.add('on') }, html);
  const tap = async (sel) => { const el = p.locator(sel).first(); await el.scrollIntoViewIfNeeded(); const bx = await el.boundingBox();
    await p.evaluate(([x, y]) => { const d = document.createElement('div'); d.className = 'vtap'; d.style.left = x + 'px'; d.style.top = y + 'px'; document.body.append(d); setTimeout(() => d.remove(), 700) }, [bx.x + bx.width / 2, bx.y + bx.height / 2]);
    await wait(250); await el.click(); };
  const scroll = async (y, ms = 1400) => { await p.evaluate(([y, ms]) => new Promise((r) => { const y0 = scrollY, t0 = performance.now();
    const f = (t) => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; scrollTo(0, y0 + (y - y0) * e); k < 1 ? requestAnimationFrame(f) : r() }; requestAnimationFrame(f) }), [y, ms]); };
  const go = async (r) => { await tap(`.tabbar a[href="#${r}"]`); await wait(900); };

  await p.goto('http://nosfalta.local/?demo#inicio');
  await ui();
  await card(`<img src="${LOGO}"><h1>Nos Falta</h1><p>La lista de la compra compartida del piso, con precios reales de los supermercados</p>`);
  await wait(400);
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: W * 2, maxHeight: H * 2 }); rec = true;
  await wait(2500);
  // 1. Inicio
  await card(''); await wait(700);
  await cap('Toda la casa, en una sola app', 'Lo que falta, quién compra y cuánto habéis ahorrado');
  await wait(3200);
  await scroll(430); await wait(1200);
  await cap('Ahorro real de la casa', 'Comparado con los otros súpers de vuestra zona');
  await tap('#tSaveT'); await wait(3200);
  await tap('#sheetRoot .sheet .x'); await wait(600);
  await cap('Bajadas de precio y ofertas cerca de ti', 'Más de 60.000 productos de 9 supermercados');
  await scroll(720, 1600); await wait(2600);
  await scroll(1100, 1600); await wait(2200);
  await cap('');
  // 2. Lista
  await scroll(0, 600);
  await go('lista');
  await cap('La lista que comparte todo el piso', 'Cada uno apunta lo que se acaba, con nota y urgencia');
  await wait(3000);
  await scroll(340, 1400); await wait(1600);
  await scroll(900, 2200); await wait(1600);
  await scroll(0, 900); await wait(400);
  await cap('Busca y añade en segundos', 'Con el precio más barato de tu zona');
  await tap('#q'); await p.keyboard.type('aceite', { delay: 140 }); await wait(2600);
  await p.locator('#q').fill(''); await p.evaluate(() => document.activeElement && document.activeElement.blur()); await wait(500);
  await cap('');
  // 3. Comparar
  await go('comparar');
  await cap('¿Dónde sale más barata la compra?', 'Toda tu lista, súper a súper, y a cuántos minutos andando');
  await wait(3400);
  await scroll(420, 1600); await wait(2200);
  await scroll(1300, 2400); await wait(2600);
  await cap('');
  // 4. Catálogo
  await scroll(0, 600); await go('catalogo');
  await cap('El catálogo de cada supermercado', 'Precios al día, ofertas y 2×1');
  await wait(3000);
  await scroll(700, 2200); await wait(2000);
  await cap('');
  // 5. Casa y gastos
  await scroll(0, 600); await go('familia');
  await cap('Gastos repartidos, sin discusiones', 'Quién ha pagado qué y a quién le toca comprar');
  await wait(3200);
  await scroll(520, 1800); await wait(2200);
  await scroll(1150, 2000); await wait(2600);
  await cap('');
  // Final
  await card(`<img src="${LOGO}"><h1>Nos Falta</h1><p>Gratis, sin anuncios y para todo el piso</p><div class="url">nosfalta.vibesgoagency.com</div>`);
  await wait(4000);
  // el screencast solo manda cuadros cuando algo cambia: se repite el último para cerrar
  const t1 = Date.now() / 1000; rec = false; await cdp.send('Page.stopScreencast'); await ctx.close(); await b.close();
  const lines = ['ffconcat version 1.0'];
  FR.forEach(([n, t], i) => { const nx = i + 1 < FR.length ? FR[i + 1][1] : Math.max(t + 0.1, FR[0][1] + (t1 - FR[0][1])); lines.push("file '" + n + "'", 'duration ' + Math.max(0.001, nx - t).toFixed(4)); });
  lines.push("file '" + FR[FR.length - 1][0] + "'");
  fs.writeFileSync(__dirname + '/frames.txt', lines.join('\n') + '\n');
  console.log(FR.length + ' cuadros');
  console.log([...new Set(LOG.filter((x) => /ERROR|\?\?|null/.test(x)))].join('\n') || 'ok');
})();
