// Fichas Ocado (Alcampo, Bonpreu): /products/<slug>/<id> con JSON-LD Product.
// EAN: gtin13 del JSON-LD si viene; si no, la tabla "Características".
import { isValidEan13 } from '../lib/ean.ts';
import type { Parsed } from './aktios.ts';

function findProduct(node: unknown): Record<string, any> | null {
  if (!node || typeof node !== 'object') return null;
  if (Array.isArray(node)) { for (const n of node) { const p = findProduct(n); if (p) return p; } return null; }
  const o = node as Record<string, any>;
  const t = o['@type'];
  if (t === 'Product' || (Array.isArray(t) && t.includes('Product'))) return o;
  return findProduct(o['@graph']);
}

export function parseOcado(html: string): (Parsed & { sku: string }) | null {
  let prod: Record<string, any> | null = null;
  for (const m of html.matchAll(/<script[^>]+type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/gi)) {
    try { prod = findProduct(JSON.parse(m[1])); } catch { /* JSON roto: siguiente */ }
    if (prod) break;
  }
  if (!prod) return null;
  const offer = Array.isArray(prod.offers) ? prod.offers[0] : prod.offers;
  const price = Number(String(offer?.price ?? '').replace(',', '.'));
  if (!(price > 0 && price < 500)) return null;
  let ean = String(prod.gtin13 ?? prod.gtin ?? '').replace(/\D/g, '');
  if (!isValidEan13(ean)) {
    const txt = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    const sec = txt.slice(Math.max(0, txt.search(/Caracter[ií]stiques|Características/i)));
    ean = sec.match(/\b(?:EAN|GTIN|Codi de barres|Código de barras)\D{0,20}(\d{13})\b/i)?.[1] ?? '';
  }
  if (!isValidEan13(ean)) return null;
  return {
    gtin13: ean, price, unitPrice: null, name: String(prod.name ?? '').trim(),
    available: !/OutOfStock|SoldOut|Discontinued/i.test(String(offer?.availability ?? '')),
    sku: String(prod.sku ?? ''),
  };
}
