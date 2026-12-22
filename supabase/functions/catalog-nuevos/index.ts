// Súpers nuevos (04/12/2026): Veritas, Clarel, La Sirena (JSON-LD de schema.org) y SPAR Gran Canaria (__NEXT_DATA__ de Next.js).
// Mismas normas que el resto: solo fichas que su robots.txt permite (comprobado con probe-supers), UA identificado,
// una ficha cada ~1,5 s, y si el servidor responde 202/403/429/503 o un reto, paramos ese súper (pausa_<store>) y no insistimos.
import { createClient } from 'npm:@supabase/supabase-js@2.45.4';

// index: el mapa es un índice y se siguen los que casan · dias: solo lo cambiado en los últimos N días (outlet que renueva productos)
type Cfg = { base: string; maps: string[]; re: RegExp; kind: 'ld' | 'next'; index?: RegExp; dias?: number };
const S: Record<string, Cfg> = {
  veritas: { base: 'https://www.veritas.es', kind: 'ld', re: /veritas\.es\/compra\/[a-z0-9-]+-(\d+)$/, maps: ['https://www.veritas.es/media/sitemap/sitemap_es.xml'] },
  clarel: { base: 'https://www.clarel.es', kind: 'ld', re: /clarel\.es\/es\/[a-z0-9-]+-(\d{5,})$/, maps: ['https://www.clarel.es/sitemap.xml'] },
  lasirena: { base: 'https://www.lasirena.es', kind: 'ld', re: /lasirena\.es\/es\/[a-z0-9-]+-(\d+)\/p$/, maps: ['https://www.lasirena.es/es/sitemap/product-0.xml'] },
  spargc: { base: 'https://www.spargrancanariaonline.es', kind: 'next', re: /\/product\/[^\/<\s]+\/([0-9a-f-]{36})$/, maps: ['https://www.spargrancanariaonline.es/server-sitemap/products.xml'] },
  // Primaprix (23/12/2026): outlet de marcas. Su web guarda fichas de hace años, así que solo se lee lo publicado hace poco y con la oferta sin caducar.
  primaprix: { base: 'https://primaprix.eu', kind: 'ld', re: /primaprix\.eu\/es\/producto\/([a-z0-9%-]+)\/?$/, maps: ['https://primaprix.eu/sitemap_index.xml'], index: /product-sitemap\d+\.xml$/, dias: 45 },
};
const UA = 'Mozilla/5.0 (compatible; NosFaltaBot/0.1; proyecto escolar)';
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const unent = (s: string) => s.replace(/&amp;|&#38;/g, '&').replace(/&quot;/g, '"').replace(/&#39;|&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>');
const num = (s: any) => { if (s == null || s === '') return null; const n = parseFloat(String(s).replace(',', '.')); return isFinite(n) ? n : null; };
function parseNet(t: string): { q: number | null; u: string | null; n: number } {
  const s = (t || '').toLowerCase();
  const pk = s.match(/(\d{1,2})\s*x\s*(\d+(?:[.,]\d+)?)\s*(kg|g|gr|l|ml|cl)\b/);
  const m = pk ? [pk[0], pk[2], pk[3]] : s.match(/(\d+(?:[.,]\d+)?)\s*(kg|kilos?|g|gr|grs|gramos|l|lt|litros?|ml|cl)\b/);
  if (!m) return { q: null, u: null, n: 1 };
  const n = pk ? parseInt(pk[1]) : 1;
  let q = parseFloat(String(m[1]).replace(',', '.')); const u = String(m[2]);
  if (/^(g|gr|grs|gramos)$/.test(u) || u === 'ml') q /= 1000; else if (u === 'cl') q /= 100;
  if (!q) return { q: null, u: null, n: 1 };
  return { q: +(q * n).toFixed(4), u: /^(kg|kilo|g|gr|grs|gramos)/.test(u) ? 'kg' : 'l', n };
}
const fmt = (q: number, u: string) => (u === 'kg' && q < 1 ? Math.round(q * 1000) + ' g' : u === 'l' && q < 1 ? Math.round(q * 1000) + ' ml' : String(+q.toFixed(3)).replace('.', ',') + ' ' + u);
function ldAll(html: string): any[] {
  const out: any[] = [];
  for (const m of html.matchAll(/<script[^>]*application\/ld\+json[^>]*>([\s\S]*?)<\/script>/g)) {
    try { const j = JSON.parse(m[1].replace(/[\u0000-\u001f]+/g, ' ')); const add = (x: any) => { if (Array.isArray(x)) x.forEach(add); else if (x && x['@graph']) add(x['@graph']); else if (x) out.push(x); }; add(j); } catch { /* sigue */ }
  }
  return out;
}
const isType = (x: any, t: string) => x && (x['@type'] === t || (Array.isArray(x['@type']) && x['@type'].includes(t)));
function promoOf(t: string | null): string | null {
  if (!t) return null; const s = t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  let m = s.match(/(?:^|[^\w.,])([2-5])\s*[xX×]\s*([1-4])(?![\w.,]|\s*(?:cl|ml|gr?|kg|l|uds?)\b)/); if (m && +m[1] > +m[2]) return m[1] + 'x' + m[2];
  m = s.match(/([23])\s*[ªaº]\s*(?:ud\.?|unidad)\s*(?:al|a)?\s*-?\s*(\d{1,3})\s*%/i); if (m) return m[1] + 'ª unidad al ' + m[2] + '%';
  return null;
}
// migas de pan en HTML (<nav class="breadcrumbs">...<li><a>Texto</a>)
function htmlCrumbs(html: string, name: string): string | null {
  const k = html.search(/class="[^"]*breadcrumb|aria-label="(?:Breadcrumb|breadcrumb|Migas)/); if (k < 0) return null;
  const blk = html.slice(k, k + 12000); const end = blk.search(/<\/(ol|ul|nav)>/); const b = end > 0 ? blk.slice(0, end) : blk;
  const t = [...b.matchAll(/<li[^>]*>([\s\S]*?)<\/li>/g)].map((m) => unent(m[1].replace(/<svg[\s\S]*?<\/svg>/g, '').replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim())
    .filter((x) => x && x.length < 70 && !/^(inicio|home|veritas|clarel|la sirena)$/i.test(x) && x !== name);
  return t.length ? t.join(' > ') : null;
}
// categorías del dataLayer (GA4: item_category, item_category2...) o de VTEX ("categories":["/A/B/"]), con \uXXXX ya decodificado
function dataCats(html: string): string | null {
  const d = html.replace(/\\u([0-9a-fA-F]{4})/g, (_, h) => String.fromCharCode(parseInt(h, 16))).replace(/\\\//g, '/');
  const g = [...d.matchAll(/"item_category(\d?)"\s*:\s*"([^"]{2,60})"/g)].slice(0, 5).map((m) => m[2]);
  if (g.length) return [...new Set(g)].join(' > ');
  const v = d.match(/"categories"\s*:\s*\[\s*"(\/[^"]+\/)"/); if (v) return v[1].split('/').filter(Boolean).join(' > ');
  return null;
}
const sv = (v: any): string | null => typeof v === 'string' ? v : v && typeof v === 'object' ? (v.es || v.es_ES || v.value || v.text || Object.values(v).find((x) => typeof x === 'string') as string || null) : null;
// SPAR Gran Canaria: Next.js; el producto viene en el JSON de __NEXT_DATA__
function findProduct(o: any, depth = 0): any {
  if (!o || typeof o !== 'object' || depth > 9) return null;
  if (o.name && (o.price != null || o.prices || o.pvp != null || o.salePrice != null)) return o;
  for (const k of Object.keys(o)) { const r = findProduct(o[k], depth + 1); if (r) return r; }
  return null;
}
function parse(store: string, cfg: Cfg, html: string, url: string, id: string) {
  let name = '', price: number | null = null, old: number | null = null, brand: string | null = null, img: string | null = null, path: string | null = null, size: string | null = null, gtin: string | null = null, promo: string | null = null;
  if (cfg.kind === 'ld') {
    const lds = ldAll(html); const ld = lds.find((x) => isType(x, 'Product')); if (!ld?.name) return null;
    const off = Array.isArray(ld.offers) ? ld.offers[0] : ld.offers || {};
    price = num(off.price ?? off.lowPrice ?? off.priceSpecification?.price);
    name = unent(String(ld.name)).replace(/\s+/g, ' ').trim();
    brand = typeof ld.brand === 'string' ? ld.brand : ld.brand?.name || null;
    img = Array.isArray(ld.image) ? (typeof ld.image[0] === 'string' ? ld.image[0] : ld.image[0]?.url) : (typeof ld.image === 'string' ? ld.image : ld.image?.url || null);
    gtin = ld.gtin13 || ld.gtin || ld.gtin8 || null; size = ld.size || ld.weight?.value && (ld.weight.value + ' ' + (ld.weight.unitText || ld.weight.unitCode || '')) || null;
    const bc = lds.find((x) => isType(x, 'BreadcrumbList'));
    if (bc?.itemListElement) path = bc.itemListElement.map((e: any) => e?.item?.name || e?.name).filter((x: any) => x && !/^(inicio|home|veritas|clarel|la sirena)$/i.test(x) && x !== ld.name).join(' > ') || null;
    if (!path && ld.category) path = String(ld.category).replace(/\s*[\/|]\s*/g, ' > ');
    if (!path) path = dataCats(html);
    if (!path) { const c = htmlCrumbs(html, name); if (c && c !== name) path = c; }
    const op = html.match(/class="[^"]*(?:old-price|price-old|precio-anterior|line-through|strike)[^"]*"[^>]*>[\s\S]{0,200}?(\d+[.,]\d{2})\s*(?:€|&euro;)/i); if (op) old = num(op[1]);
    promo = promoOf((html.match(/class="[^"]*(?:promo|offer|oferta|badge|label)[^"]*"[^>]*>([^<]{2,60})</i) || [])[1] || null);
  } else {
    const k = html.indexOf('id="__NEXT_DATA__"'); if (k < 0) return null;
    let data: any = null; try { data = JSON.parse(html.slice(html.indexOf('>', k) + 1, html.indexOf('</script>', k))); } catch { return null; }
    const ap = data?.props?.pageProps?.__APOLLO_STATE__ || data?.props?.pageProps?.apolloState || data?.props?.apolloState || {};
    const pk = Object.keys(ap).find((k) => k.startsWith('Product:') && sv(ap[k]?.name));
    const p = pk ? ap[pk] : (findProduct(data?.props?.pageProps) || findProduct(data)); if (!p) return null;
    (globalThis as any).__raw = p;
    name = unent(sv(p.name) || '').trim(); if (!name) return null;
    const pr = p.prices || p.price; price = num(typeof pr === 'object' && pr ? (pr.clicksUnitPrice ?? pr.bricksUnitPrice ?? pr.final ?? pr.current ?? pr.price ?? pr.sale ?? pr.value) : pr ?? p.pvp ?? p.salePrice);
    const cp = pr?.comparisonPrices?.[0]; if (cp?.unitValue && /KG|LT|L/.test(cp.measurementUnitName || '')) size = cp.unitValue + (/KG/.test(cp.measurementUnitName) ? ' kg' : ' l');
    const o = typeof pr === 'object' ? (pr.original ?? pr.previous ?? pr.regular ?? pr.old) : (p.originalPrice ?? p.oldPrice ?? p.regularPrice); old = num(o);
    const md = (p.media || []).filter((m: any) => m?.mediaTypeCode === 'PICTURE').map((m: any) => m.mediaStorageKey);
    brand = p.brandName || sv(p.languageSpecificBrandName) || sv(p.brand?.name) || sv(p.brand) || null; img = md.find((u: string) => /width=320/.test(u)) || md[0] || p.image?.url || p.images?.[0]?.url || p.images?.[0]?.src || p.images?.[0] || p.imageUrl || p.image || null; if (typeof img !== 'string') img = null;
    const cats = p.categories || p.category || p.breadcrumbs; path = (cats ? [].concat(cats).map((c: any) => sv(c?.name) || sv(c)).filter((x: any) => typeof x === 'string').join(' > ') : null) || htmlCrumbs(html, name);
    gtin = p.ean || p.gtin || p.eans?.[0] || null; size = size || sv(p.format) || sv(p.size) || null; promo = promoOf(JSON.stringify(p.promotions || p.promotion || p.offers || ''));
    if (!price) { const t = html.replace(/<script[\s\S]*?<\/script>/g, ' ').match(/(\d{1,3},\d{2})\s*€/); price = t ? num(t[1]) : null; }
  }
  if (store === 'primaprix') {
    const ld = ldAll(html).find((x) => isType(x, 'Product')); const vu = String((Array.isArray(ld?.offers) ? ld.offers[0] : ld?.offers)?.priceValidUntil || '').slice(0, 10);
    if (vu && vu < new Date().toISOString().slice(0, 10)) price = null;   // oferta caducada: ya no está en tienda
    // «GALLO» + «DISNEY MICKEY 290G» → «Gallo disney mickey 290g»; la categoría sale de la descripción («Pasta Gallo…»)
    const b = brand && !name.toLowerCase().includes(brand.toLowerCase()) ? brand + ' ' : ''; const n0 = unent((b + name).replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim().toLowerCase();
    name = n0.charAt(0).toUpperCase() + n0.slice(1);
    path = unent(String(ld?.description || '').replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim().replace(/^pack de \d+ (?:unidades de )?/i, '').split(/[.,]\s| en (?:formato|envase|botella|paquete|bolsa|pack|lata|bote|tarrina|caja|pieza)\b| de \d/)[0].slice(0, 70) || null;
    old = null; promo = null;   // su «precio medio de mercado» no es un precio anterior
  }
  if (img && img.startsWith('/')) img = cfg.base + img;
  const net = parseNet((size || '') + ' ' + name);
  const kgp = /\/\s*kg\b|al peso|a granel|peso variable/i.test(name + ' ' + (size || ''));
  return {
    store, ext_id: id, url, name, brand: brand ? unent(String(brand)).trim() : null, image_url: img,
    size_label: net.q && net.u ? (net.n > 1 ? net.n + ' x ' + fmt(net.q / net.n, net.u) : fmt(net.q, net.u)) : (size || null),
    net_qty: kgp && !net.q ? 1 : net.q, net_unit: kgp && !net.q ? 'kg' : net.u, pack_n: net.n > 1 ? net.n : null,
    price, unit_price: price && net.q && net.u ? +(price / net.q).toFixed(2) : null, unit: net.u, loose: kgp && !net.q,
    old_price: old && price && old > price ? old : null, promo_until: null, promo_text: promo,
    store_cat: path && store !== 'primaprix' ? path.toLowerCase().replace(/\s*>\s*/g, '*').slice(0, 300) : null, store_cat_path: path, active: price != null,
    ...(gtin ? { gtin: String(gtin) } : {}),
  };
}
Deno.serve(async (req) => {
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!);
  const { data: tk } = await sb.from('import_config').select('value').eq('key', 'import_token').single();
  if (!tk || req.headers.get('x-import-token') !== tk.value) return new Response('forbidden', { status: 403 });
  const body = await req.json().catch(() => ({}));
  const J = (o: unknown) => new Response(JSON.stringify(o), { headers: { 'Content-Type': 'application/json' } });
  const store = String(body.store || ''); const cfg = S[store]; if (!cfg) return J({ error: 'store' });
  const get = (u: string) => fetch(u, { headers: { 'User-Agent': UA, Accept: 'text/html,application/xml', 'Accept-Language': 'es-ES,es;q=0.9' }, signal: AbortSignal.timeout(25000) });
  const abs = (u: string) => (u.startsWith('/') ? cfg.base + u : u);
  const idOf = (u: string) => (u.match(cfg.re) || [])[1];
  const save = async (k: string, v: unknown) => { await sb.from('import_config').upsert({ key: k, value: JSON.stringify(v) }, { onConflict: 'key' }); };

  if (body.action === 'test') {
    const r = await get(body.url); const html = await r.text(); const dbg: any = {};
    if (body.grep) { const rx = new RegExp(body.grep, 'g'); let m; const a: string[] = []; while ((m = rx.exec(html)) && a.length < 4) a.push(html.slice(Math.max(0, m.index - 300), m.index + 700)); dbg.grep = a; }
    (globalThis as any).__raw = null;
    const out = { status: r.status, len: html.length, item: parse(store, cfg, html, body.url, idOf(body.url) || ''), raw: JSON.stringify((globalThis as any).__raw || null).slice(0, 2500), crumbs: htmlCrumbs(html, ''), ...dbg };
    await save('test_' + store, out); return J(out);
  }
  if (body.action === 'seed') {
    const seen = new Set<string>(); const rows: any[] = [];
    let maps = cfg.maps; const min = cfg.dias ? new Date(Date.now() - cfg.dias * 864e5).toISOString().slice(0, 10) : '';
    if (cfg.index) {
      const r = await get(cfg.maps[0]); if (!r.ok) { await save('seed_' + store, { error: 'HTTP ' + r.status }); return J({ error: r.status }); }
      maps = [...(await r.text()).matchAll(/<loc>\s*([^<\s]+)/g)].map((m) => m[1]).filter((u) => cfg.index!.test(u)); await sleep(1500);
    }
    for (const mu of maps) {
      const r = await get(mu); if (!r.ok) { await save('seed_' + store, { error: 'HTTP ' + r.status }); return J({ error: r.status }); }
      const xml = await r.text();
      for (const m of xml.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>(?:\s*<lastmod>([^<]+))?/g)) { if (min && !(m[2] && m[2].slice(0, 10) >= min)) continue; const loc = abs(unent(m[1])); const id = idOf(loc); if (!id || seen.has(id)) continue; seen.add(id); rows.push({ store, ext_id: id, url: loc, status: 'new' }); }
      await sleep(1500);
    }
    for (let i = 0; i < rows.length; i += 1000) { const { error } = await sb.from('c_queue').upsert(rows.slice(i, i + 1000), { onConflict: 'store,ext_id', ignoreDuplicates: !body.reset }); if (error) return J({ error: error.message }); }
    if (cfg.dias && rows.length > 300) {   // lo que ya no es reciente se retira del catálogo
      const { data: act } = await sb.from('c_items').select('ext_id').eq('store', store).eq('active', true).limit(20000);
      const gone = (act || []).map((x: any) => x.ext_id).filter((x: string) => !seen.has(x));
      for (let i = 0; i < gone.length; i += 100) await sb.from('c_items').update({ active: false }).eq('store', store).in('ext_id', gone.slice(i, i + 100));
    }
    await save('seed_' + store, { ok: true, products: rows.length, at: new Date().toISOString() });
    return J({ ok: true, products: rows.length });
  }
  if (body.action === 'crawl') {
    const t0 = Date.now(); const budget = body.ms ?? 100000; const pause = body.pause ?? 1500; const pk = 'pausa_' + store;
    const { data: pz } = await sb.from('import_config').select('value').eq('key', pk).maybeSingle();
    if (pz && new Date(pz.value).getTime() > Date.now()) return J({ ok: true, store, paused_until: pz.value });
    const { data: q } = await sb.from('c_queue').select('*').eq('store', store).eq('status', 'new').order('prio', { ascending: false }).limit(body.n ?? 40);
    let saved = 0, bad = 0, blocked = false, skipped = 0;
    for (const job of q || []) {
      if (Date.now() - t0 > budget) break;
      let status = 'done', err: string | null = null;
      try {
        const r = await get(job.url);
        if (r.status === 404 || r.status === 410) status = 'gone';
        else if (r.status !== 200) { status = 'error'; err = 'HTTP ' + r.status; if ([202, 403, 405, 429, 503].includes(r.status)) blocked = true; }
        else {
          const html = await r.text();
          if (/<title>\s*just a moment|recaptcha\/challengepage|cf-chl|challenge-platform/i.test(html.slice(0, 6000))) { status = 'error'; err = 'reto'; blocked = true; }
          else {
            const it: any = parse(store, cfg, html, job.url, job.ext_id);
            if (!it) { status = 'error'; err = 'sin datos'; }
            else {
              delete it.gtin;
              const { data: rows, error } = await sb.from('c_items').upsert({ ...it, updated_at: new Date().toISOString() }, { onConflict: 'store,ext_id' }).select('id,price,unit_price,excluded');
              if (error) { status = 'error'; err = error.message.slice(0, 200); bad++; }
              else { const x: any = rows![0]; if (x?.excluded) skipped++; else saved++; if (x?.price != null && !x.excluded) await sb.from('c_price_hist').upsert({ item_id: x.id, price: x.price, unit_price: x.unit_price }, { onConflict: 'item_id,seen_on' }); }
            }
          }
        }
      } catch (e) { status = 'error'; err = String(e).slice(0, 300); bad++; }
      if (blocked) status = 'new';
      await sb.from('c_queue').update({ status, err, last_at: new Date().toISOString(), tries: status === 'error' ? (job.tries || 0) + 1 : 0 }).eq('store', store).eq('ext_id', job.ext_id);
      if (blocked) break;
      await sleep(pause);
    }
    if (blocked) await sb.from('import_config').upsert({ key: pk, value: new Date(Date.now() + (body.backoff_h ?? 24) * 3600e3).toISOString() }, { onConflict: 'key' });
    return J({ ok: true, store, picked: (q || []).length, saved, excluded: skipped, errors: bad, blocked, ms: Date.now() - t0 });
  }
  return J({ error: 'action' });
});
