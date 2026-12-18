/* Nos Falta · idiomas (castellano, català, euskara, galego, English).
   - LANG: idioma elegido (localStorage «nf-lang») o el del móvil; si no es ninguno de los cinco, castellano.
   - L(texto): traduce un texto exacto de la interfaz.
   - TX(texto): como L, y además traduce los trozos de frase («Comprado por », « en la lista»…).
   - PN(nombre): traduce el nombre de un producto con el glosario (palabra a palabra; las marcas en MAYÚSCULAS no se tocan).
   - Un observador traduce solo todo lo que aparece en pantalla, así el código de la app sigue escrito en castellano.
   Los textos están en i18n/ui.json y el glosario en i18n/glosario.json; este archivo se genera con i18n/build.py. */
(function () {
  var LOCS = { es: 'es-ES', ca: 'ca-ES', eu: 'eu-ES', gl: 'gl-ES', en: 'en-GB' };
  var NAMES = { es: 'Castellano', ca: 'Català', eu: 'Euskara', gl: 'Galego', en: 'English' };
  function pick() {
    try { var s = localStorage.getItem('nf-lang'); if (s && LOCS[s]) return s; } catch (e) {}
    var ls = navigator.languages || [navigator.language || 'es'];
    for (var i = 0; i < ls.length; i++) { var c = String(ls[i] || '').toLowerCase().slice(0, 2); if (c === 'va') c = 'ca'; if (LOCS[c]) return c; }
    return 'es';
  }
  var LANG = pick(), IX = { es: -1, ca: 0, eu: 1, gl: 2, en: 3 }[LANG];
  var DATA = window.NF_I18N_DATA || { ui: {}, es: {}, ca: {} };
  document.documentElement.lang = LANG;

  /* ---- interfaz ---- */
  var M = new Map(), F = [];
  var isFrag = function (k) { return k.length >= 18 || /^[\s,.·(»«✓🔔🛒]/.test(k) || /[\s«(:]$/.test(k); };
  if (IX >= 0) for (var k in DATA.ui) {
    var v = DATA.ui[k][IX]; if (v == null || v === k) continue;
    M.set(k, v); if (isFrag(k) && k.trim().length >= 3) F.push([k, v]);
  }
  F.sort(function (a, b) { return b[0].length - a[0].length; });
  function L(s) { if (IX < 0 || typeof s !== 'string') return s; var t = M.get(s); return t === undefined ? s : t; }
  function TX(s) {
    if (IX < 0 || !s || typeof s !== 'string') return s;
    var t = M.get(s); if (t !== undefined) return t;
    var tr = s.trim(); if (tr !== s && tr) { t = M.get(tr); if (t !== undefined) return s.replace(tr, t); }
    var out = s;
    for (var i = 0; i < F.length; i++) if (out.indexOf(F[i][0]) >= 0) out = out.split(F[i][0]).join(F[i][1]);
    return out;
  }

  /* ---- nombres de producto ---- */
  var ES = DATA.es || {}, CA = DATA.ca || {}, TI = { ca: 0, eu: 1, gl: 2, en: 3 };
  var CAMARK = {};
  for (var w in CA) if (CA[w] !== w && !ES[w] && ['all', 'te', 'pal', 'gras', 'per', 'u', 'd', 'l', 'i', 'a', 'o', 'el', 'la', 'de', 'del', 'en', 'al', 'mel', 'gira', 'coca', 'olla', 'fins'].indexOf(w) < 0) CAMARK[w] = 1;
  var WORD = /[A-Za-zÀ-ÿ·]+/g;
  function caseLike(src, dst) {
    if (!dst) return dst;
    if (src.length > 1 && src === src.toUpperCase()) return dst.toUpperCase();
    if (src[0] === src[0].toUpperCase() && src[0] !== src[0].toLowerCase()) return dst[0].toUpperCase() + dst.slice(1);
    return dst;
  }
  function isCat(name) { var m = name.toLowerCase().match(WORD) || []; for (var i = 0; i < m.length; i++) if (CAMARK[m[i]]) return true; return false; }
  // trocea el nombre en palabras y separadores, para no tocar números, tamaños ni signos
  function toks(s) { var out = [], last = 0, m; WORD.lastIndex = 0; while ((m = WORD.exec(s))) { if (m.index > last) out.push({ s: s.slice(last, m.index) }); out.push({ w: m[0] }); last = m.index + m[0].length; } if (last < s.length) out.push({ s: s.slice(last) }); return out; }
  function brand(w) { return w.length > 1 && w === w.toUpperCase(); }
  function caToEs(name) {
    return toks(name).map(function (t) { if (!t.w || brand(t.w)) return t.w || t.s; var r = CA[t.w.toLowerCase()]; return r ? caseLike(t.w, r) : t.w; }).join('');
  }
  function esTo(name, lg) {
    var ti = TI[lg], tk = toks(name), out = [], i = 0;
    var wordsAt = function (j, n) { var ws = [], k = j; while (ws.length < n && k < tk.length) { if (tk[k].w) { if (brand(tk[k].w)) return null; ws.push(tk[k].w.toLowerCase()); k++; } else if (/^\s+$/.test(tk[k].s)) k++; else return null; } return ws.length === n ? { p: ws.join(' '), end: k } : null; };
    while (i < tk.length) {
      var t = tk[i];
      if (!t.w) { out.push(t.s); i++; continue; }
      if (brand(t.w)) { out.push(t.w); i++; continue; }
      var done = false;
      for (var n = 3; n >= 2 && !done; n--) { var g = wordsAt(i, n); if (g && ES[g.p]) { out.push(caseLike(t.w, ES[g.p][ti])); i = g.end; done = true; } }
      if (done) continue;
      var e = ES[t.w.toLowerCase()];
      // euskera: «zumo de naranja» → «laranja zuku» (se da la vuelta a «X de Y» y «X para Y»)
      if (lg === 'eu' && tk[i + 1] && /^\s+$/.test(tk[i + 1].s || '') && tk[i + 2] && tk[i + 2].w && /^(de|del|para|con)$/i.test(tk[i + 2].w) &&
          tk[i + 3] && /^\s+$/.test(tk[i + 3].s || '') && tk[i + 4] && tk[i + 4].w && !brand(tk[i + 4].w)) {
        var b = ES[tk[i + 4].w.toLowerCase()];
        if (e && b && b[1]) { out.push(caseLike(t.w, b[1]) + ' ' + e[1]); i += 5; continue; }
      }
      out.push(e ? caseLike(t.w, e[ti]) : t.w); i++;
    }
    var s = out.join('');
    return s.replace(/\s{2,}/g, ' ').replace(/\s+([,.)])/g, '$1').trim();
  }
  function PN(name, store) {
    if (!name || typeof name !== 'string') return name;
    var ca = store ? store === 'bonpreu' : isCat(name);
    // en inglés los nombres de producto se dejan como en el súper (palabra a palabra quedaría mal: «Leche entera» → «Milk whole»)
    if (LANG === 'es' || LANG === 'en') return ca ? caToEs(name) : name;
    if (LANG === 'ca') return ca ? name : esTo(name, 'ca');
    return esTo(ca ? caToEs(name) : name, LANG);
  }
  // varias formas de una palabra de búsqueda (leche → llet, esne, leite) para buscar en cualquier idioma
  function ALTS(q) {
    var w = String(q || '').toLowerCase().trim(); if (!w) return [];
    var set = {}; set[w] = 1;
    var es = ES[w] ? w : (CA[w] && CA[w] !== w ? CA[w] : null);
    if (!es) for (var k in ES) { var v = ES[k]; if (v[0] === w || v[1] === w || v[2] === w || v[3] === w) { es = k; break; } }
    if (es) { set[es] = 1; var v2 = ES[es]; if (v2) for (var j = 0; j < 4; j++) if (v2[j]) set[v2[j]] = 1; for (var c in CA) if (CA[c] === es) set[c] = 1; }
    return Object.keys(set).filter(function (x) { return x.length >= 2; });
  }

  // la palabra en castellano (los «tipos de producto» de la base están en castellano)
  function TOES(q) {
    var w = String(q || '').toLowerCase().trim(); if (!w) return q;
    if (ES[w]) return w; if (CA[w] && CA[w] !== w) return CA[w];
    for (var k in ES) { var v = ES[k]; if (v[0] === w || v[1] === w || v[2] === w || v[3] === w) return k; }
    return q;
  }

  /* ---- traducir lo que hay en pantalla ---- */
  var DONE = new WeakMap(), ATTRS = ['placeholder', 'aria-label', 'title', 'alt'];
  function doText(n) {
    var p = n.parentNode; if (!p || p.nodeName === 'SCRIPT' || p.nodeName === 'STYLE') return;
    if (p.closest && p.closest('[translate="no"],[data-pn]')) return;
    var v = n.nodeValue; if (!v || !/[A-Za-zÁ-ú]/.test(v) || DONE.get(n) === v) return;
    var t = TX(v); DONE.set(n, t); if (t !== v) n.nodeValue = t;
  }
  function doEl(el) {
    for (var i = 0; i < ATTRS.length; i++) { var a = el.getAttribute && el.getAttribute(ATTRS[i]); if (a) { var t = TX(a); if (t !== a) el.setAttribute(ATTRS[i], t); } }
    if (el.tagName === 'META' && el.name === 'description') { var c = el.getAttribute('content'); var tc = TX(c); if (tc !== c) el.setAttribute('content', tc); }
  }
  function walk(root) {
    if (IX < 0 || !root) return;
    if (root.nodeType === 3) { doText(root); return; }
    if (root.nodeType !== 1) return;
    doEl(root);
    var it = document.createTreeWalker(root, 5, null), n;
    while ((n = it.nextNode())) { if (n.nodeType === 3) doText(n); else doEl(n); }
  }
  function start() {
    if (IX < 0) return;
    walk(document.body); walk(document.head);
    new MutationObserver(function (ms) {
      for (var i = 0; i < ms.length; i++) {
        var m = ms[i];
        if (m.type === 'characterData') doText(m.target);
        else if (m.type === 'attributes') doEl(m.target);
        else for (var j = 0; j < m.addedNodes.length; j++) walk(m.addedNodes[j]);
      }
    }).observe(document.documentElement, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  }
  function setLang(l) {
    if (!LOCS[l]) return;
    try { localStorage.setItem('nf-lang', l); } catch (e) {}
    location.reload();
  }
  window.NF_LANG = { LANG: LANG, LOC: LOCS[LANG], NAMES: NAMES, L: L, TX: TX, PN: PN, ALTS: ALTS, TOES: TOES, start: start, setLang: setLang, walk: walk };
  window.LANG = LANG; window.LOC = LOCS[LANG]; window.tl = L; window.PN = PN; // «tl» y no «L»: el mapa (Leaflet) usa window.L
})();
