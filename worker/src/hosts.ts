// Cadenas y estado de cada host. "off" = no se lee: tiene reto anti-bots y la norma 1
// de AGENTS.md prohíbe saltarlo. Se deja aquí para que quede documentado.
export type Platform = 'aktios' | 'ocado' | 'off';
export type HostConf = { chain: string; chain_id: number; host: string; platform: Platform;
  intervalMs: number; sitemaps: string[]; maxSkus: number; why?: string };

export const HOSTS: HostConf[] = [
  { chain: 'Consum', chain_id: 1, host: 'tienda.consum.es', platform: 'aktios', intervalMs: 1500, sitemaps: ['/sitemap.xml'], maxSkus: 8000 },
  { chain: 'BM', chain_id: 2, host: 'tienda.bmsupermercados.es', platform: 'aktios', intervalMs: 1500, sitemaps: ['/sitemap.xml'], maxSkus: 8000 },
  { chain: 'Masymas', chain_id: 3, host: 'tienda.masymas.com', platform: 'aktios', intervalMs: 1500, sitemaps: ['/sitemap.xml'], maxSkus: 8000 },
  // Ocado: ya nos frenaron a más velocidad (AGENTS.md §5.7). Una ficha cada 3 s como el lector actual.
  { chain: 'Alcampo', chain_id: 4, host: 'compraonline.alcampo.es', platform: 'ocado', intervalMs: 3000,
    sitemaps: ['/sitemaps/sitemap-products-part1.xml', '/sitemaps/sitemap-products-part2.xml'], maxSkus: 8000 },
  { chain: 'Bonpreu', chain_id: 5, host: 'compraonline.bonpreuesclat.cat', platform: 'ocado', intervalMs: 3000,
    sitemaps: ['/sitemaps/sitemap-products-part1.xml', '/sitemaps/sitemap-products-part2.xml'], maxSkus: 8000 },
  { chain: 'Carrefour', chain_id: 6, host: 'www.carrefour.es', platform: 'off', intervalMs: 0, sitemaps: [], maxSkus: 0, why: 'Cloudflare: reto anti-bots' },
  { chain: 'MAS', chain_id: 7, host: 'www.supermercadosmas.com', platform: 'off', intervalMs: 0, sitemaps: [], maxSkus: 0, why: 'Cloudflare: 403' },
  { chain: 'Familia', chain_id: 8, host: 'www.familia.es', platform: 'off', intervalMs: 0, sitemaps: [], maxSkus: 0, why: 'Cloudflare: reto anti-bots' },
  { chain: 'Eroski', chain_id: 9, host: 'supermercado.eroski.es', platform: 'off', intervalMs: 0, sitemaps: [], maxSkus: 0, why: 'reCAPTCHA y 403 al robots.txt' },
];

export const byHost = (h: string) => HOSTS.find(x => x.host === h);
