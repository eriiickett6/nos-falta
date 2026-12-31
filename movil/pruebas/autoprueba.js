/* Solo para las pruebas automáticas (NF_PRUEBA=1 npm run sync). Nunca va en la app de verdad.
   Recorre la casa de ejemplo dentro del móvil y enseña en pantalla qué funciona y qué no. */
(() => {
  const paso = Number(sessionStorage.getItem('nf-paso') || 0), sig = () => sessionStorage.setItem('nf-paso', paso + 1);
  if (paso === 0) { setTimeout(() => { sig(); location.href = '/?demo#lista'; }, 9000); return; }        // 1.º la bienvenida
  if (paso > 1) return;
  sig();
  const R = [], ok = (n, v) => R.push((v ? 'OK  ' : 'MAL ') + n);
  setTimeout(() => { location.hash = 'compra'; }, 11000);
  setTimeout(async () => {
    location.hash = 'inicio';
    const P = window.Capacitor.Plugins, t = async (n, f) => { try { ok(n, await f()); } catch (e) { ok(n + ' · ' + String(e && e.message || e).slice(0, 60), false); } };
    ok('plataforma ' + NF_NATIVA.plataforma, ['android', 'ios'].includes(NF_NATIVA.plataforma));
    ok('letra', [...document.fonts].some(f => /Jakarta/.test(f.family) && f.status === 'loaded'));
    ok('datos del servidor', document.querySelectorAll('#listBox .row').length > 2);
    ok('sin service worker', !(navigator.serviceWorker && (await navigator.serviceWorker.getRegistrations()).length));
    const sa = getComputedStyle(document.querySelector('.topbar')).paddingTop; ok('margen de arriba ' + sa, true);
    await t('compartir', async () => typeof navigator.share === 'function' && (await P.Share.canShare()).value);
    await t('invitar sin dirección', async () => {
      const real = navigator.share; let d = null; Object.defineProperty(navigator, 'share', { value: async x => { d = x; }, configurable: true, writable: true });
      document.querySelector('#invite').click(); await new Promise(r => setTimeout(r, 200));
      const hoja = document.querySelector('#sheetRoot .sheet'); hoja.querySelector('.btn-p').click(); await new Promise(r => setTimeout(r, 200));
      const wa = decodeURIComponent(hoja.querySelector('a[href*="wa.me"]').href); document.querySelector('#sheetRoot').replaceChildren(); Object.defineProperty(navigator, 'share', { value: real, configurable: true, writable: true });
      return d && !d.url && !/https?:|vibes/i.test(d.text) && !/vibes|casa=/i.test(wa);
    });
    await t('privacidad dentro de la app', async () => {
      const a = document.createElement('a'); a.href = 'privacidad.html'; document.body.append(a); a.click(); a.remove(); await new Promise(r => setTimeout(r, 1500));
      const f = document.querySelector('#nf-pagina iframe'), x = f.contentDocument.body.innerText; document.querySelector('#nf-pagina button').click();
      return x.length > 2000 && !/vibes/i.test(x) && !document.querySelector('#nf-pagina');
    });
    await t('copiar', async () => { await navigator.clipboard.writeText('NF-1234'); return true; });
    await t('vibrar', async () => navigator.vibrate(8));
    await t('pantalla encendida', async () => { const w = await navigator.wakeLock.request('screen'); const s = (await P.KeepAwake.isKeptAwake()).isKeptAwake; await w.release(); return s; });
    await t('dictado (permiso ' + (await P.SpeechRecognition.checkPermissions()).speechRecognition + ')', async () => !!window.SpeechRecognition);
    await t('ticket', async () => {
      const c = document.createElement('canvas'); c.width = 700; c.height = 300; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 700, 300); x.fillStyle = '#000'; x.font = 'bold 40px monospace';
      x.fillText('MERCADONA S.A.', 40, 70); x.fillText('TOTAL     23,45', 40, 200);
      await new Promise((a, b) => { const s = document.createElement('script'); s.src = 'lib/ocr/tesseract.min.js'; s.onload = a; s.onerror = b; document.head.append(s); });
      const T = Tesseract.recognize(c, 'spa', NF_NATIVA.ocr), r = await Promise.race([T, new Promise((_, b) => setTimeout(() => b(new Error('tarda más de 60 s')), 60000))]);
      return /23,45/.test(r.data.text);
    });
    const d = document.createElement('pre'); d.id = 'autoprueba'; d.textContent = R.join('\n');
    d.style.cssText = 'position:fixed;left:12px;right:12px;top:30%;z-index:99;background:#111;color:#fff;padding:14px;border-radius:12px;font:600 14px/1.6 monospace;white-space:pre-wrap;margin:0';
    document.body.append(d); console.log('AUTOPRUEBA\n' + R.join('\n'));
  }, 20000);
})();
