// Parser de tickets (se ejecuta en el móvil; también lo usan los tests de Node).
// Por línea: EAN (13 dígitos) y el último importe como precio. Sin EAN → asociación manual.

export const SKIP_RE = /\b(TOTAL|CAMBIO|IVA|DTO|EFECTIVO|TARJETA|SUBTOTAL|ENTREGADO|BASE|CUOTA)\b/i;
const SENSITIVE_RE = /TARJETA|VISA|MASTERCARD|MAESTRO|AMEX|SOCIO|N[º°O.]?\s*CLIENTE|CLUB/i;
const DATE_RE = /\b\d{1,2}[\/.-]\d{1,2}[\/.-]\d{2,4}\b|\b\d{1,2}:\d{2}(:\d{2})?\b/g;

export function isValidEan13(code) {
  if (!/^\d{13}$/.test(code)) return false;
  let s = 0;
  for (let i = 0; i < 12; i++) s += Number(code[i]) * (i % 2 ? 3 : 1);
  return (10 - (s % 10)) % 10 === Number(code[12]);
}

// Oculta tarjeta y número de socio: deja ****1234. Los EAN de producto no se tocan.
export function maskSensitive(text) {
  return text.split(/\r?\n/).map(line => {
    let l = line.replace(/\b(?:\d{4}[ -]){3}\d{1,7}\b/g, m => '****' + m.replace(/\D/g, '').slice(-4));
    l = l.replace(/[*Xx]{4,}[ -]?\d{4}\b/g, m => '****' + m.slice(-4));
    if (SENSITIVE_RE.test(l)) l = l.replace(/\d{6,}/g, m => '****' + m.slice(-4));
    return l;
  }).join('\n');
}

export function parseReceipt(rawText) {
  const text = maskSensitive(rawText);
  const lines = [];
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim().replace(/\s+/g, ' ');
    if (!line || SKIP_RE.test(line)) continue;
    const prices = [...line.matchAll(/-?\d{1,3}[.,]\d{2}\b/g)];
    if (!prices.length) continue;
    const last = prices[prices.length - 1][0];
    if (last.startsWith('-')) continue; // descuentos sueltos
    const price = Number(last.replace(',', '.'));
    if (!(price > 0 && price < 500)) continue;
    const eanM = line.match(/\b(\d{13})\b/);
    const gtin13 = eanM && isValidEan13(eanM[1]) ? eanM[1] : null;
    const name = line.replace(/\b\d{13}\b/, '').replace(/-?\d{1,3}[.,]\d{2}\b/g, '').replace(/\s+/g, ' ').trim();
    lines.push({ raw: line, gtin13, price, name, manual: !gtin13 });
  }
  return { text, lines };
}

// Texto normalizado para el hash: sin fechas, horas ni totales, todo en mayúsculas.
export function normalizeForHash(maskedText) {
  return maskedText.split(/\r?\n/)
    .map(l => l.normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().replace(DATE_RE, '').replace(/\s+/g, ' ').trim())
    .filter(l => l && !SKIP_RE.test(l))
    .join('\n');
}

export async function receiptHash(maskedText) {
  const data = new TextEncoder().encode(normalizeForHash(maskedText));
  const buf = await globalThis.crypto.subtle.digest('SHA-256', data);
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}
