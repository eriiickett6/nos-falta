// Prepara la web para meterla dentro de la app (carpeta www/). Se ejecuta solo con «npm run sync».
// Parte de la misma index.html que se publica en la web y cambia solo lo imprescindible:
//  - lo que la web baja de otras direcciones (librerías, letra, mapa, lector de tickets) va dentro de la app, para que abra sin internet;
//  - se añade nativo.js, que conecta la web con el móvil.
import { build } from 'esbuild';
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';

const AQUI = dirname(fileURLToPath(import.meta.url)), RAIZ = join(AQUI, '..'), W = join(AQUI, 'www'), NM = join(AQUI, 'node_modules');
rmSync(W, { recursive: true, force: true });
mkdirSync(join(W, 'lib/ocr'), { recursive: true });

// --- dominio: se cambia SOLO en package.json ---
//  servidor: con quién habla la app por dentro (no se ve en ningún sitio)
//  publico:  dirección que se enseña en las invitaciones, acabada en «/». Vacío = se invita solo con el código
const PKG = JSON.parse(readFileSync(join(AQUI, 'package.json'), 'utf8')), SERV = PKG.dominio.servidor.replace(/\/$/, ''), PUB = PKG.dominio.publico;
if (!/^https:\/\/[a-z0-9.-]+$/.test(SERV) || !/^(https:\/\/[a-z0-9.-]+\/)?$/.test(PUB)) throw new Error('package.json → dominio está mal escrito');

// --- archivos de la web ---
for (const f of ['i18n.js', 'img', 'privacidad.html']) cpSync(join(RAIZ, f), join(W, f), { recursive: true });

// --- librerías que la web baja de fuera ---
const lib = (de, a) => cpSync(join(NM, de), join(W, 'lib', a), { recursive: true });
lib('@supabase/supabase-js/dist/umd/supabase.js', 'supabase.js');
lib('leaflet/dist/leaflet.js', 'leaflet/leaflet.js');
lib('leaflet/dist/leaflet.css', 'leaflet/leaflet.css');
lib('leaflet/dist/images', 'leaflet/images');
lib('tesseract.js/dist/tesseract.min.js', 'ocr/tesseract.min.js');
lib('tesseract.js/dist/worker.min.js', 'ocr/worker.min.js');
for (const f of ['tesseract-core-lstm.wasm.js', 'tesseract-core-simd-lstm.wasm.js']) lib('tesseract.js-core/' + f, 'ocr/' + f);
// Android descomprime solo los .gz y les cambia el nombre: va ya descomprimido (nativo.js pone gzip:false)
writeFileSync(join(W, 'lib/ocr/spa.traineddata'), gunzipSync(readFileSync(join(NM, '@tesseract.js-data/spa/4.0.0_best_int/spa.traineddata.gz'))));
const LETRAS = ['latin', 'latin-ext', 'extra'];
for (const f of LETRAS) lib(`@fontsource-variable/plus-jakarta-sans/files/plus-jakarta-sans-${f}-wght-normal.woff2`, `letra/${f}.woff2`);

// --- puente con el móvil ---
await build({ entryPoints: [join(AQUI, 'nativo.js')], bundle: true, minify: true, format: 'iife', target: ['chrome111', 'safari16'], define: { __DOMINIO_PUBLICO__: JSON.stringify(PUB) }, outfile: join(W, 'nativo.js') });

// --- index.html ---
let s = readFileSync(join(RAIZ, 'index.html'), 'utf8');
const cambia = (que, por) => { const n = s.split(que).length - 1; if (n !== 1) throw new Error(`preparar.mjs: esperaba encontrar una vez y hay ${n}: ${que.slice(0, 90)}\nHa cambiado index.html: actualiza movil/preparar.mjs.`); s = s.replace(que, () => por); };
// la letra: se copian las reglas del propio paquete (latín y signos; el resto de alfabetos no se usan)
const LETRA = readFileSync(join(NM, '@fontsource-variable/plus-jakarta-sans/index.css'), 'utf8').match(/@font-face \{[^}]+\}/g)
  .map(r => [r, (/plus-jakarta-sans-([a-z-]+)-wght-normal\.woff2/.exec(r) || [])[1]]).filter(([, f]) => LETRAS.includes(f))
  .map(([r, f]) => r.replace(/font-family: [^;]+/, 'font-family:"Plus Jakarta Sans"').replace(/src: [^;]+/, `src:url(lib/letra/${f}.woff2) format("woff2")`).replace(/\s+/g, ' ')).join('\n');
if (LETRA.split('@font-face').length - 1 !== LETRAS.length) throw new Error('preparar.mjs: el paquete de la letra ha cambiado');
cambia("@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');", LETRA);
cambia('https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.min.js', 'lib/supabase.js');
cambia('https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css', 'lib/leaflet/leaflet.css');
cambia('https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js', 'lib/leaflet/leaflet.js');
cambia('https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js', 'lib/ocr/tesseract.min.js');
const unaVez = (texto, re, por) => { if ((texto.match(re) || []).length !== 1) throw new Error('preparar.mjs: no encuentro (una sola vez) ' + re); return texto.replace(re, por); };
const REDIR = /<script>\/\* la app vive ahora[\s\S]*?<\/script>\n/g;                       // el salto desde GitHub Pages no pinta nada en la app
s = unaVez(s, REDIR, '');
s = unaVez(s, /const SUPABASE_URL='[^']*';/g, `const SUPABASE_URL='${SERV}/api/app';`);
s = unaVez(s, /const CAT_URL='[^']*',/g, `const CAT_URL='${SERV}/api/cat',`);
// privacidad: se abre encima de la app con su propio botón de cerrar
writeFileSync(join(W, 'privacidad.html'), unaVez(unaVez(readFileSync(join(W, 'privacidad.html'), 'utf8'), REDIR, ''), /<\/style>/g, 'body>main>header{display:none}\n</style>'));
cambia('<link rel="manifest" href="manifest.webmanifest">\n', '');
cambia('<script src="i18n.js"></script>\n', '<script src="i18n.js"></script>\n<script src="nativo.js"></script>\n');
cambia('</head>', `<style>
/* solo en la app: sin selección de texto ni menús del navegador al mantener pulsado, y sin menú de abajo con el teclado abierto */
.nativa body{-webkit-touch-callout:none;-webkit-user-select:none;user-select:none;overscroll-behavior-y:none}
.nativa input,.nativa textarea,.nativa .code,.nativa .bigcode b{-webkit-user-select:text;user-select:text}
.nativa.teclado .tabbar{display:none}
#nf-pagina{position:fixed;inset:0;z-index:95;display:flex;flex-direction:column;background:var(--bg);padding-top:env(safe-area-inset-top,0px)}
#nf-pagina .btn{align-self:flex-end;margin:10px 14px}
#nf-pagina iframe{flex:1;width:100%;border:0}
/* el iPhone amplía la pantalla si la letra de un campo mide menos de 16 px */
.nativa-ios input,.nativa-ios select,.nativa-ios textarea{font-size:max(16px,1em)}
</style>
</head>`);
if (process.env.NF_PRUEBA) { cpSync(join(AQUI, 'pruebas/autoprueba.js'), join(W, 'autoprueba.js')); cambia('</body>', '<script src="autoprueba.js"></script>\n</body>'); }
// no puede quedar ninguna librería cargándose desde fuera (Apple y Google no dejan bajar código)
const fuera = s.match(/<script[^>]+src="https?:[^"]+"|(?:src|href):'https?:[^']+\.(?:js|css)'|@import url\('https?:[^']+/g);
if (fuera) throw new Error('preparar.mjs: la app cargaría código de fuera: ' + fuera.join(' · '));
writeFileSync(join(W, 'index.html'), s);
// en la app no puede salir Vibes Go en ningún sitio: solo se admite la dirección interna del servidor (2 veces en index.html) mientras no haya dominio propio
for (const f of ['index.html', 'privacidad.html', 'i18n.js', 'nativo.js']) {
  const t = readFileSync(join(W, f), 'utf8').replaceAll(SERV + '/api/', '');
  if (/vibes/i.test(t)) throw new Error('preparar.mjs: sale «Vibes Go» en ' + f + ': ' + t.match(/.{0,60}vibes.{0,40}/i)[0]);
}


// --- la versión de iPhone sale de package.json, igual que la de Android ---
const v = PKG.version, [a, b, c] = v.split('.').map(Number);
const PBX = join(AQUI, 'ios/App/App.xcodeproj/project.pbxproj'), x = readFileSync(PBX, 'utf8');
const y = x.replace(/MARKETING_VERSION = [^;]+;/g, `MARKETING_VERSION = ${v};`).replace(/CURRENT_PROJECT_VERSION = [^;]+;/g, `CURRENT_PROJECT_VERSION = ${a * 10000 + b * 100 + c};`);
if (x !== y) writeFileSync(PBX, y);

const peso = d => readdirSync(d).reduce((n, f) => { const p = join(d, f), e = statSync(p); return n + (e.isDirectory() ? peso(p) : e.size); }, 0);
console.log(`www/ lista: ${(peso(W) / 1048576).toFixed(1)} MB · versión ${v}`);
