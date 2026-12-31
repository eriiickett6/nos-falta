/* Puente entre la web de Nos Falta y el móvil (Android / iPhone).
   Se carga en la cabecera, ANTES que la app, y solo dentro de la app nativa (lo mete preparar.mjs).
   La idea: index.html sigue usando lo normal del navegador (navigator.share, SpeechRecognition, wakeLock…)
   y aquí eso se conecta con el móvil. Así no hay dos versiones de la app. */
import { Capacitor, SystemBars, SystemBarsStyle } from '@capacitor/core';
import { App } from '@capacitor/app';
import { Clipboard } from '@capacitor/clipboard';
import { Haptics, ImpactStyle } from '@capacitor/haptics';
import { Keyboard } from '@capacitor/keyboard';
import { Share } from '@capacitor/share';
import { SplashScreen } from '@capacitor/splash-screen';
import { KeepAwake } from '@capacitor-community/keep-awake';
import { SpeechRecognition as Voz } from '@capacitor-community/speech-recognition';

const WEB = __DOMINIO_PUBLICO__;                     // de package.json → dominio.publico. Vacío = la app no enseña ninguna dirección
const plataforma = Capacitor.getPlatform();          // 'android' | 'ios' | 'web' (al probar en el ordenador)
const enMovil = Capacitor.isNativePlatform();
const nada = () => {};
const pon = (obj, k, value) => { try { Object.defineProperty(obj, k, { value, configurable: true, writable: true }); } catch (e) { /* no se puede cambiar: se queda lo del navegador */ } };

// index.html mira esto para saber que está dentro de la app (enlaces de invitación, service worker, lector de tickets)
window.NF_NATIVA = { plataforma, web: WEB, ocr: { workerPath: 'lib/ocr/worker.min.js', corePath: 'lib/ocr', langPath: 'lib/ocr', gzip: false, workerBlobURL: false } };

document.documentElement.classList.add('nativa', 'nativa-' + plataforma);

if (enMovil) {
  /* ---------- Compartir, copiar y vibrar ---------- */
  pon(navigator, 'share', async d => {
    try { await Share.share({ title: d.title, text: d.text, url: d.url, dialogTitle: d.title }); }
    catch (e) { const x = new Error('cancelado'); x.name = 'AbortError'; throw x; }   // cerrar el menú de compartir no es un error
  });
  pon(navigator, 'clipboard', { writeText: string => Clipboard.write({ string }) });
  pon(navigator, 'vibrate', () => { Haptics.impact({ style: ImpactStyle.Light }).catch(nada); return true; });

  /* ---------- Modo súper: que no se apague la pantalla ---------- */
  pon(navigator, 'wakeLock', { request: async () => {
    await KeepAwake.keepAwake();
    return { addEventListener: nada, release: () => KeepAwake.allowSleep() };
  } });

  /* ---------- Dictado por voz ----------
     Los WebView no traen reconocimiento de voz. Esta clase se porta como la del navegador (start, stop, onresult, onerror, onend).
     Android avisa solo cuando dejas de hablar; el iPhone no, así que ahí se corta tras 1,6 s sin palabras nuevas. */
  class Dictado {
    constructor() { this.lang = 'es-ES'; this._t = 0; this._txt = ''; this._fin = false; this._oye = null; }
    async start() {
      try {
        let p = await Voz.checkPermissions();
        if (p.speechRecognition !== 'granted') p = await Voz.requestPermissions();
        if (p.speechRecognition !== 'granted') throw new Error('permiso');
        if (this._fin) return;
        const o = { language: this.lang, maxResults: 1, popup: false };
        if (plataforma === 'ios') {
          const espera = ms => { clearTimeout(this._t); this._t = setTimeout(() => this.stop(), ms); };
          this._oye = await Voz.addListener('partialResults', r => { this._txt = (r.matches && r.matches[0]) || this._txt; espera(1600); });
          await Voz.start({ ...o, partialResults: true });
          espera(7000);                                  // si no dice nada en 7 s, se cierra
        } else {
          const r = await Voz.start({ ...o, partialResults: false });
          this._txt = (r && r.matches && r.matches[0]) || '';
          this._acaba();
        }
      } catch (e) { this._acaba(e); }
    }
    async stop() {
      clearTimeout(this._t);
      try { await Voz.stop(); } catch (e) { /* ya estaba parado */ }
      if (plataforma === 'ios') setTimeout(() => this._acaba(), 350);   // deja llegar la última palabra
      else setTimeout(() => this._acaba(), 1500);                       // Android suele contestar antes con el texto
    }
    _acaba(error) {
      if (this._fin) return;
      this._fin = true; clearTimeout(this._t);
      if (this._oye) { this._oye.remove(); this._oye = null; }
      const t = this._txt.trim();
      if (t && this.onresult) this.onresult({ results: [[{ transcript: t }]] });
      else if (error && this.onerror) this.onerror({ error: String(error.message || error) });
      if (this.onend) this.onend();
    }
  }
  window.SpeechRecognition = window.webkitSpeechRecognition = Dictado;

  /* ---------- Enlaces ----------
     La página de privacidad va dentro de la app y se abre encima, sin perder lo que estabas escribiendo y sin enseñar ninguna dirección.
     WhatsApp, mapas y webs de los súpers los abre el móvil en su app o en el navegador. */
  const cierraPagina = () => { const p = document.getElementById('nf-pagina'); if (p) p.remove(); return !!p; };
  const abrePagina = h => {
    cierraPagina();
    const p = document.createElement('div'), b = document.createElement('button'), f = document.createElement('iframe');
    p.id = 'nf-pagina'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'Privacidad y condiciones');
    b.type = 'button'; b.className = 'btn btn-s btn-sm'; b.textContent = 'Cerrar'; b.onclick = cierraPagina;
    f.src = h; f.title = 'Privacidad y condiciones';
    p.append(b, f); document.body.append(p); b.focus();
  };
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    const h = a.getAttribute('href');
    if (/^privacidad\.html/.test(h)) { e.preventDefault(); abrePagina(h); }
  }, true);

  // Abren la app con un enlace: nosfalta://casa/CODIGO  (y https://DOMINIO/?casa=CODIGO cuando haya dominio propio)
  const casaDe = u => { try { const x = new URL(u); const c = x.searchParams.get('casa') || (/^\/*casa\/([A-Za-z0-9-]+)/.exec((x.host || '') + x.pathname) || [])[1]; return (c || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 12); } catch (e) { return ''; } };
  App.addListener('appUrlOpen', ({ url }) => {
    const c = casaDe(url);
    if (c && !location.search.includes('casa=' + c)) location.href = location.pathname + '?casa=' + c;
  });

  /* ---------- Botón «atrás» de Android ----------
     Primero cierra lo que esté abierto (privacidad, tutorial, ficha); luego vuelve a la pantalla anterior; en Inicio, sale. */
  if (plataforma === 'android') App.addListener('backButton', () => {
    const coach = document.getElementById('coach'), hoja = document.querySelector('#sheetRoot .scrim');
    if (cierraPagina()) return;
    if (coach && !coach.hidden && coach.children.length) { document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); return; }
    if (hoja) { hoja.click(); return; }
    const volver = document.querySelector('#s-bienvenida.on .back');        // registro: «← Volver»
    if (volver) { volver.click(); return; }
    if (/^#?(inicio|bienvenida|facil)?$/.test(location.hash.replace(/^#/, '')) || history.length <= 1) App.minimizeApp();
    else history.back();
  });

  /* ---------- Teclado: con él abierto se esconde el menú de abajo ---------- */
  Keyboard.addListener('keyboardWillShow', () => document.documentElement.classList.add('teclado')).catch(nada);
  Keyboard.addListener('keyboardWillHide', () => document.documentElement.classList.remove('teclado')).catch(nada);

  /* ---------- Hora y batería: letras claras u oscuras según el tema de la app ---------- */
  const barras = () => {
    const dk = document.documentElement.classList.contains('dk');
    if (barras.dk === dk) return; barras.dk = dk;
    SystemBars.setStyle({ style: dk ? SystemBarsStyle.Dark : SystemBarsStyle.Light }).catch(nada);
  };
  barras();
  new MutationObserver(barras).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });

  /* ---------- Pantalla de carga: se quita cuando ya hay algo pintado (o a los 4 s como mucho) ---------- */
  const lista = () => { SplashScreen.hide({ fadeOutDuration: 250 }).catch(nada); };
  const tope = setTimeout(lista, 4000);
  addEventListener('DOMContentLoaded', () => {
    const mira = setInterval(() => {
      const s = document.querySelector('.screen.on');
      if (s && s.getBoundingClientRect().height > 80) { clearInterval(mira); clearTimeout(tope); requestAnimationFrame(() => setTimeout(lista, 80)); }
    }, 60);
    setTimeout(() => clearInterval(mira), 4500);
  });
}
