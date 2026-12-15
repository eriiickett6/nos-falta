// Lee sitemaps (índice o urlset) y devuelve las URLs de fichas que encajen con el patrón.
export function sitemapLocs(xml: string): { sitemaps: string[]; urls: string[] } {
  const locs = [...xml.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)].map(m => m[1].replace(/&amp;/g, '&'));
  return /<sitemapindex/i.test(xml) ? { sitemaps: locs, urls: [] } : { sitemaps: [], urls: locs };
}
export const PRODUCT_RE: Record<string, RegExp> = {
  aktios: /\/es\/p\/[^/]+\/[^/?#]+\/?$/,
  ocado: /\/products\/[^/]+\/[^/?#]+\/?$/,
};
