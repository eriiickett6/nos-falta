// Fichas de Aktios (Consum, BM, Masymas): /es/p/<slug>/<id>, EAN y precio en el HTML.
// OJO (AGENTS.md, 04/12/2026): la prueba anterior vio la ficha VACÍA y el precio solo en
// /api/, que robots.txt prohíbe. Si la ficha llega sin precio, devolvemos null y punto:
// no se llama a /api/.
import { isValidEan13 } from '../lib/ean.ts';

export type Parsed = { gtin13: string; price: number; unitPrice: number | null; name: string; available: boolean };

const num = (s: string) => Number(s.replace(/\./g, '').replace(',', '.'));
const strip = (s: string) => s.replace(/<[^>]+>/g, ' ').replace(/&nbsp;|&#160;/g, ' ').replace(/&euro;/g, '€').replace(/\s+/g, ' ').trim();

export function parseAktios(html: string): Parsed | null {
  const ean = html.match(/EAN:\s*(?:<[^>]+>\s*)*(\d{13})/i)?.[1];
  if (!ean || !isValidEan13(ean)) return null;
  // Bloque de precio: primer elemento cuya clase contiene "price".
  const block = html.match(/<[^>]+class="[^"]*price[^"]*"[^>]*>([\s\S]{0,400}?)<\/(?:div|span|p)>/i)?.[1];
  const priceText = strip(block ?? '');
  const pm = priceText.match(/([\d.]*\d,\d{2})\s*€/);
  if (!pm) return null;
  const price = num(pm[1]);
  if (!(price > 0 && price < 500)) return null;
  const um = strip(html).match(/([\d.]*\d,\d{2,4})\s*€\s*\/\s*(?:kg|l|litro|ud|unidad)/i);
  const name = strip(html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i)?.[1] ?? '');
  const available = !/agotado|no disponible|sin stock/i.test(strip(html));
  return { gtin13: ean, price, unitPrice: um ? num(um[1]) : null, name, available };
}
