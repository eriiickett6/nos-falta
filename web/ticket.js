// Ticket → OCR en el móvil (Tesseract.js, spa) → revisión obligatoria → pw_submit_receipt.
import { parseReceipt, receiptHash, isValidEan13 } from './receipt.js';

const CAT_URL = 'https://xmkwfrfxyvwhpbupmrpp.supabase.co';
const CAT_KEY = 'sb_publishable_gjlVs4CT8RpDwdZNJK8nAg_f5SkzYlr'; // clave pública a propósito (norma 6)
const sbC = window.supabase.createClient(CAT_URL, CAT_KEY, { auth: { persistSession: false } });
const $ = s => document.querySelector(s);

// Id anónimo del reportero, solo en este móvil.
function reporterId() {
  try {
    let id = localStorage.getItem('nf-reporter');
    if (!id) { id = crypto.randomUUID(); localStorage.setItem('nf-reporter', id); }
    return id;
  } catch { return crypto.randomUUID(); }
}

// Escala de grises + binarizado simple (umbral por la media) antes del OCR.
async function preprocess(file) {
  const img = await createImageBitmap(file);
  const scale = Math.min(1, 2000 / Math.max(img.width, img.height));
  const c = document.createElement('canvas');
  c.width = Math.round(img.width * scale); c.height = Math.round(img.height * scale);
  const ctx = c.getContext('2d');
  ctx.drawImage(img, 0, 0, c.width, c.height);
  const d = ctx.getImageData(0, 0, c.width, c.height), p = d.data;
  let sum = 0;
  for (let i = 0; i < p.length; i += 4) { const g = 0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2]; p[i] = g; sum += g; }
  const thr = (sum / (p.length / 4)) * 0.85;
  for (let i = 0; i < p.length; i += 4) { const v = p[i] > thr ? 255 : 0; p[i] = p[i + 1] = p[i + 2] = v; }
  ctx.putImageData(d, 0, 0);
  return c;
}

let current = null;

$('#foto').addEventListener('change', async e => {
  const file = e.target.files?.[0];
  if (!file) return;
  $('#revision').hidden = true;
  $('#estado').textContent = 'Leyendo el ticket en tu móvil…';
  try {
    const canvas = await preprocess(file);
    const { data } = await Tesseract.recognize(canvas, 'spa');
    const parsed = parseReceipt(data.text);
    current = { parsed, hash: await receiptHash(parsed.text) };
    draw(parsed.lines);
    $('#estado').textContent = `${parsed.lines.length} líneas con precio. Revísalas.`;
  } catch (err) {
    $('#estado').textContent = 'No se ha podido leer la foto. Prueba con más luz y el ticket recto.';
  }
});

function draw(lines) {
  const tb = $('#lineas');
  tb.replaceChildren();
  lines.forEach((l, i) => {
    const tr = document.createElement('tr');
    if (l.manual) tr.className = 'manual';
    tr.innerHTML = `<td><input type="checkbox" ${l.manual ? '' : 'checked'} data-i="${i}" class="ok"></td>
      <td><input type="text" class="name" value=""></td>
      <td><input type="text" class="ean" inputmode="numeric" maxlength="13" placeholder="Código de barras" value="${l.gtin13 ?? ''}"></td>
      <td><input type="number" class="price" step="0.01" min="0.01" max="499" value="${l.price.toFixed(2)}"></td>`;
    tr.querySelector('.name').value = l.name; // como texto, nunca como HTML
    tb.append(tr);
  });
  $('#revision').hidden = false;
}

$('#enviar').addEventListener('click', async () => {
  if (!current) return;
  const out = [];
  for (const tr of document.querySelectorAll('#lineas tr')) {
    if (!tr.querySelector('.ok').checked) continue;
    const ean = tr.querySelector('.ean').value.trim();
    const price = Number(tr.querySelector('.price').value);
    if (isValidEan13(ean) && price > 0 && price < 500) out.push({ gtin13: ean, price });
  }
  if (!out.length) { $('#estado').textContent = 'No hay líneas marcadas con código de barras válido.'; return; }
  $('#enviar').disabled = true;
  const { data, error } = await sbC.rpc('pw_submit_receipt', {
    p_chain: Number($('#cadena').value), p_store: null, p_hash: current.hash,
    p_reporter: reporterId(), p_lines: out,
  });
  $('#enviar').disabled = false;
  $('#estado').textContent = error ? 'No se ha podido enviar. Inténtalo más tarde.'
    : data === 0 ? 'Este ticket ya estaba subido. ¡Gracias!' : `Enviados ${data} precios. ¡Gracias!`;
});
