// Catálogo de súpers con tienda online Ocado (Bonpreu/Esclat, Alcampo).
// Leemos las páginas de categoría públicas (robots.txt las permite: solo bloquean login, carrito, pago y /api/) y,
// para los productos que no salen en las primeras 30 de su categoría, la ficha de cada producto del sitemap.
import { createClient } from 'npm:@supabase/supabase-js@2.45.4';

const SITES: Record<string, string> = {
  bonpreu: 'https://www.compraonline.bonpreuesclat.cat',
  alcampo: 'https://www.compraonline.alcampo.es',
};
const UA = 'Mozilla/5.0 (compatible; NosFaltaBot/0.1; proyecto escolar)';
// Lo básico de la compra se lee primero (prio 10); el resto después (prio 9).
const BASIC = /(leche|llet|huevo|ou[s-]|lact|yogur|iogurt|pan[-/]|pa-|fleca|panader|fruta|fruit|verdur|carn|pollo|pollastre|pescad|peix|aceite|oli[-/]|arroz|arròs|pasta|legumbre|llegum|caf[eè]|agua|aigua|limpieza|neteja|drogu|papel-higi|paper-higi|detergent|higiene|bebe|nadons|pañal|bolquer|conserva|embutid|charcut|xarcut|queso|formatge|congel)/i;
const PAUSE = 3000; // una página cada 3 s; además el plan solo pide 3 páginas cada 15 min: con más, Alcampo y Bonpreu responden 202 (protección anti-bots)
const sleep = (ms: number) => new Promise(r => setTimeout(r, ms));
// primer nivel de categoría que NO leemos (no es comida, bebida, higiene, limpieza, bebé ni mascotas, o repite otras)
const SKIP: Record<string, string[]> = {
  alcampo: ['folletos-y-promociones', 'hogar-y-decoración', 'juguetes', 'campañas', 'electrodomésticos', 'bricolaje', 'papelería',
    'jardín-y-terraza', 'tecnología', 'automóvil', 'libros', 'deportes-y-maletas', 'textil'],
  bonpreu: ['per-la-llar', 'nadal', 'ofertes', 'novetats', 'avança-t-a-nadal', 'acció-solidària', 'productes-km0'],
};
const topOf = (u: string) => decodeURIComponent(u).replace(/^https:\/\/[^/]+\/categories\//, '').split('/')[0];
const n = (v: unknown) => { const x = parseFloat(String(v ?? '')); return isFinite(x) ? x : null; };

function state(html: string): any {
  const k = html.indexOf('window.__INITIAL_STATE__=');
  if (k < 0) return null;
  const start = k + 'window.__INITIAL_STATE__='.length;
  const end = html.indexOf('</script>', start);
  let s = html.slice(start, end).trim();
  if (s.endsWith(';')) s = s.slice(0, -1);
  return JSON.parse(s);
}
// 16/12/2026: las fichas de producto ya no traen productEntities; el producto va en window.__QUERY_INITIAL_STATE__
function objAt(s: string, start: number): any {
  let d = 0, inStr = false;
  for (let i = start; i < s.length; i++) {
    const c = s[i];
    if (inStr) { if (c === '\\') i++; else if (c === '"') inStr = false; continue; }
    if (c === '"') inStr = true; else if (c === '{') d++; else if (c === '}') { d--; if (d === 0) { try { return JSON.parse(s.slice(start, i + 1)); } catch { return null; } } }
  }
  return null;
}
function qProduct(html: string, pid: string): any {
  const k = html.indexOf('window.__QUERY_INITIAL_STATE__='); if (k < 0) return null;
  const st = objAt(html, html.indexOf('{', k)); if (!st) return null;
  const ps = (st.queries || []).map((x: any) => x?.state?.data?.product).filter(Boolean);
  return ps.find((p: any) => String(p.retailerProductId) === pid) || null;
}
function toItemQ(store: string, base: string, q: any) {
  const price = n(q.price?.amount ?? q.price?.current?.amount);
  const up = q.unitPrice; const uu = String(up?.unit || up?.label || '').toLowerCase();
  const unit = /kg|kilo/.test(uu) ? 'kg' : /litre|liter|litro|\bl\b/.test(uu) ? 'l' : null;
  const unitAmt = n(up?.price?.amount ?? up?.current?.amount);
  const sizeTxt = q.packSizeDescription || (typeof q.size === 'string' ? q.size : q.size?.value) || null;
  const sz = parseSize(sizeTxt);
  let net_qty = sz.q, net_unit = sz.u;
  if (price && unitAmt && unit && (!net_qty || net_unit !== unit)) { net_qty = +(price / unitAmt).toFixed(3); net_unit = unit; }
  const was = n(q.originalPrice?.amount ?? q.previousPrice?.amount ?? q.wasPrice?.amount ?? q.price?.was?.amount);
  const img = q.image?.src || q.images?.[0]?.src || (typeof q.image === 'string' ? q.image : null) || null;
  const path = Array.isArray(q.categoryPath) ? q.categoryPath.join(' > ') : null;
  return {
    store, ext_id: String(q.retailerProductId), url: base + '/products/' + String(q.name || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '/' + q.retailerProductId,
    name: String(q.name || '').trim(), brand: q.brand || null, image_url: img,
    size_label: sizeTxt, net_qty, net_unit, pack_n: sz.n,
    price, unit_price: unit ? unitAmt : null, unit, loose: false,
    old_price: was && price && was > price ? was : null, promo_until: null,
    store_cat: path ? path.split(' > ').map(slug).join('/') : null, store_cat_path: path,
    excluded: false, active: q.available !== false && price != null,
  };
}
function findKey(o: any, key: string, depth = 0): any {
  if (!o || typeof o !== 'object' || depth > 6) return null;
  if (o[key] && typeof o[key] === 'object') return o[key];
  for (const k of Object.keys(o)) { const r = findKey(o[k], key, depth + 1); if (r) return r; }
  return null;
}

export function parseSize(label: string | null): { q: number | null, u: string | null, n: number | null } {
  if (!label) return { q: null, u: null, n: null };
  const s = label.toLowerCase().replace(/(\d),(\d)/g, '$1.$2');
  const conv = (q: number, u: string): [number, string] =>
    u === 'kg' ? [q, 'kg'] : (u === 'g' || u === 'gr') ? [q / 1000, 'kg'] :
    u === 'l' || u === 'lt' ? [q, 'l'] : u === 'ml' ? [q / 1000, 'l'] : u === 'cl' ? [q / 100, 'l'] : [q, u];
  let m = s.match(/(\d+)\s*(?:x|×)\s*(\d+(?:\.\d+)?)\s*(kg|gr|g|lt|l|ml|cl)\b/);
  if (m) { const [q, u] = conv(+m[2], m[3]); return { q: +(q * +m[1]).toFixed(4), u, n: +m[1] }; }
  m = s.match(/(\d+(?:\.\d+)?)\s*(kg|gr|g|lt|l|ml|cl)\b/);
  if (m) { const [q, u] = conv(+m[1], m[2]); return { q: +q.toFixed(4), u, n: 1 }; }
  m = s.match(/(\d+)\s*(?:u|ud|uds|unitats|unidades)\b/);
  if (m) return { q: +m[1], u: 'ud', n: +m[1] };
  return { q: null, u: null, n: null };
}

const slug = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '');
function catFromUrl(u: string) {
  const parts = decodeURIComponent(new URL(u).pathname).split('/').filter(Boolean); // categories/a/b/c/<uuid>
  const segs = parts.slice(1, -1);
  return { code: segs.map(slug).join('/'), path: segs.map(x => x.replace(/-/g, ' ').replace(/^./, c => c.toUpperCase())).join(' > ') };
}
function toItem(store: string, base: string, e: any, ctx?: { code: string, path: string }) {
  const price = n(e.price?.current?.amount);
  const unitAmt = n(e.price?.unit?.current?.amount);
  const lbl = String(e.price?.unit?.label || '').toLowerCase();
  const unit = /kg|kilo/.test(lbl) ? 'kg' : /litre|liter|litro|\.l$|per\.l\b/.test(lbl) ? 'l' : null;
  const sizeTxt = (typeof e.size === 'string' ? e.size : (e.size?.value || e.size?.label)) || e.packSizeDescription || null;
  const sz = parseSize(typeof sizeTxt === 'string' ? sizeTxt : null);
  const loose = !!(e.weightedProduct || e.isWeighted || e.pricingUnit === 'KG' || /aprox|granel/i.test(String(sizeTxt || '')));
  let net_qty = sz.q, net_unit = sz.u;
  if (!loose && price && unitAmt && unit && (!net_qty || net_unit !== unit)) { net_qty = +(price / unitAmt).toFixed(3); net_unit = unit; }
  const was = n(e.price?.was?.amount ?? e.price?.original?.amount);
  const pslug = String(e.name || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  return {
    store, ext_id: String(e.retailerProductId || e.productId), url: base + '/products/' + pslug + '/' + (e.retailerProductId || e.productId),
    name: String(e.name || '').trim(), brand: e.brand || null, image_url: e.image?.src || null,
    size_label: typeof sizeTxt === 'string' ? sizeTxt : null, net_qty: loose ? null : net_qty, net_unit: loose ? null : net_unit, pack_n: sz.n,
    price, unit_price: unit ? (loose ? (unitAmt ?? price) : unitAmt) : null, unit, loose,
    old_price: was && price && was > price ? was : null, promo_until: null,
    store_cat: ctx ? ctx.code : ((e.categoryPath || []).map((x: string) => slug(x)).join('/') || null),
    store_cat_path: ctx ? ctx.path : ((e.categoryPath || []).join(' > ') || null),
    excluded: false, active: e.available !== false && price != null,
  };
}

// 01/01/2027 · nota nutricional: ingredientes y tabla de la ficha, en HTML sin atributos (los interpreta scripts/nutri/ocado_lee.py)
export function section(html: string, titles: string[]): string | null {
  for (const t of titles) {
    const m = new RegExp('<h2[^>]*>\\s*' + t + '\\s*</h2>', 'i').exec(html); if (!m) continue;
    const start = m.index + m[0].length, end = html.indexOf('<h2', start);
    const x = html.slice(start, Math.min(end < 0 ? start + 20000 : end, start + 20000)).replace(/<!--[\s\S]*?-->/g, '').replace(/<(\/?[a-z0-9]+)[^>]*>/gi, '<$1>').replace(/<\/?(div|span|a|svg|path|button|section)>/gi, ' ').replace(/\s+/g, ' ').trim();
    if (x.replace(/<[^>]+>/g, '').trim()) return x.slice(0, 6000);
  }
  return null;
}

Deno.serve(async (req) => {
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!);
  const { data: cfg } = await sb.from('import_config').select('value').eq('key', 'import_token').single();
  if (!cfg || req.headers.get('x-import-token') !== cfg.value) return new Response('forbidden', { status: 403 });
  const body = await req.json().catch(() => ({}));
  const store: string = body.store;
  const base = SITES[store];
  const J = (o: unknown) => new Response(JSON.stringify(o), { headers: { 'Content-Type': 'application/json' } });
  if (!base) return J({ error: 'store' });
  const get = (u: string) => fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'es-ES,es;q=0.9,ca;q=0.8' } });

  if (body.action === 'robots') {
    const r = await get(base + '/robots.txt');
    return J({ status: r.status, txt: (await r.text()).slice(0, 4000) });
  }

  if (body.action === 'test') {
    const r = await get(body.url); const html = await r.text();
    let st: any = null; try { st = state(html); } catch { st = null; } const ents = findKey(st, 'productEntities') || {};
    const vals = Object.values(ents) as any[];
    const cat = findKey(st, 'currentCategory');
    const out: any = { status: r.status, url: body.url, n: vals.length, cat: cat ? { productCount: cat.productCount, name: cat.name, keys: Object.keys(cat).slice(0, 30) } : null,
      pag: findKey(st, 'pagination') || findKey(st, 'pageInfo') || null, item: vals[0] ? toItem(store, base, vals[0]) : null,
      qitem: (() => { const pid = (body.url.match(/\/(\d+)$/) || [])[1]; const q = pid ? qProduct(html, pid) : null; return q ? toItemQ(store, base, q) : null; })() };
    await sb.from('import_config').upsert({ key: 'dbg_ocado_' + store, value: JSON.stringify(out).slice(0, 6000) }, { onConflict: 'key' });
    return J(out);
  }

  if (body.action === 'seed') {
    // 1) categorías hoja (las que no tienen subcategorías). Lineal: se apuntan todos los «padres» y se quitan.
    const r = await get(base + '/sitemaps/sitemap-categories-part1.xml');
    const xml = await r.text();
    const locs: string[] = [];
    for (const m of xml.matchAll(/<loc>\s*([^<\s]+\/categories\/[^<\s]+)\s*<\/loc>/g)) locs.push(m[1]);
    const pathOf = (u: string) => u.replace(/\/[0-9a-f-]{36}$/, '');
    const parents = new Set<string>();
    for (const u of locs) { const p = pathOf(u); let k = p.lastIndexOf('/'); while (k > 0) { parents.add(p.slice(0, k)); k = p.lastIndexOf('/', k - 1); } }
    const rows = locs.filter(u => !parents.has(pathOf(u))).map(u => ({ store, ext_id: 'cat:' + u.split('/').pop(), url: u, status: (SKIP[store] || []).includes(topOf(u)) ? 'skip' : 'new', prio: BASIC.test(decodeURIComponent(pathOf(u))) ? 10 : 9 }));
    for (let i = 0; i < rows.length; i += 500) {
      // las que ya están en cola no se tocan (si no, cada día volverían a «new» y no se avanzaría nunca)
      const { error } = await sb.from('c_queue').upsert(rows.slice(i, i + 500), { onConflict: 'store,ext_id', ignoreDuplicates: true });
      if (error) return J({ error: error.message });
    }
    return J({ ok: true, categories: locs.length, leaves: rows.length, skip: rows.filter(r => r.status === 'skip').length });
  }

  if (body.action === 'seedp') {
    // 2) fichas de producto, una parte del sitemap por llamada (body.part = 1, 2, 3…), para no pasarnos de CPU.
    // Todas a la cola con prioridad baja; las que ya salieron hoy en su categoría se saltan sin pedirlas.
    const part = body.part ?? 1;
    const rp = await get(base + '/sitemaps/sitemap-products-part' + part + '.xml');
    if (!rp.ok) return J({ ok: true, part, done: true, status: rp.status });
    const px = await rp.text();
    const pr: any[] = [];
    for (const m of px.matchAll(/<loc>\s*([^<\s]+\/products\/[^<\s]+\/([0-9A-Za-z]+))\s*<\/loc>/g)) pr.push({ store, ext_id: 'p:' + m[2], url: m[1], status: 'new', prio: 1 });
    for (let i = 0; i < pr.length; i += 1000) {
      const { error } = await sb.from('c_queue').upsert(pr.slice(i, i + 1000), { onConflict: 'store,ext_id', ignoreDuplicates: true });
      if (error) return J({ error: error.message, part });
    }
    return J({ ok: true, part, products: pr.length });
  }

  if (body.action === 'crawl') {
    const t0 = Date.now();
    // si el súper nos frenó (202/403/429/503), no se vuelve a intentar hasta que pase la espera
    const bkey = 'ocado_pausa_' + store;
    const { data: bl } = await sb.from('import_config').select('value').eq('key', bkey).maybeSingle();
    if (bl?.value && new Date(bl.value) > new Date()) return J({ ok: true, paused_until: bl.value });
    // 16/12/2026: las categorías (30 productos por página) se vuelven a poner en cola cada 3 días AUNQUE haya fichas pendientes;
    // antes solo pasaba con la cola vacía y, con 96.000 fichas en cola, Alcampo y Bonpreu dejaron de refrescarse el 08/12
    const { count: catNew } = await sb.from('c_queue').select('ext_id', { count: 'exact', head: true }).eq('store', store).eq('status', 'new').like('ext_id', 'cat:%');
    if (!catNew) await sb.from('c_queue').update({ status: 'new' }).eq('store', store).eq('status', 'done').like('ext_id', 'cat:%').lt('last_at', new Date(Date.now() - 3 * 86400e3).toISOString());
    const total = body.n ?? 30;
    let saved = 0, bad = 0, skipped = 0, nutri = 0, blocked = false;
    // fichas que faltan para la nota nutricional: 1 página de cada ronda, o todas si no quedan categorías. Salen del mismo cupo: NO se piden más páginas
    const { data: nq } = await sb.from('c_nutri_cola').select('item_id, tries, c_items!inner(ext_id, url, name, loose)').eq('store', store).eq('estado', 'new').order('tries').order('item_id').limit(catNew ? 1 : total);
    for (const j of (nq || []) as any[]) {
      if (Date.now() - t0 > 90000) break;
      const it = Array.isArray(j.c_items) ? j.c_items[0] : j.c_items; let estado = 'hecho', err: string | null = null;
      nutri++;
      try {
        const r = await get(it.url);
        if ([202, 403, 429, 503].includes(r.status)) {
          blocked = true;
          await sb.from('import_config').upsert({ key: bkey, value: new Date(Date.now() + 6 * 3600e3).toISOString() }, { onConflict: 'key' });
          break;
        }
        if (r.status === 404) estado = 'sin ficha';
        else if (!r.ok) throw new Error('HTTP ' + r.status);
        else {
          const html = await r.text(); const p = qProduct(html, String(it.ext_id));
          if (!p) throw new Error('sin producto');
          const ing = section(html, ['Ingredientes', 'Ingredients']), tab = section(html, ['Datos nutricionales', 'Dades nutricionals']);
          const { error } = await sb.from('c_nutri_raw').upsert({ item_id: j.item_id, store, name: String(p.name || it.name).trim(), ing, tab, read_at: new Date().toISOString() }, { onConflict: 'item_id' });
          if (error) throw new Error(error.message);
          if (!ing && !tab) estado = 'sin tabla';
        }
      } catch (e) { err = String(e).slice(0, 200); estado = j.tries >= 2 ? 'error' : 'new'; bad++; }
      await sb.from('c_nutri_cola').update({ estado, err, tries: err ? j.tries + 1 : j.tries, last_at: new Date().toISOString() }).eq('item_id', j.item_id);
      await sleep(PAUSE);
    }
    if (blocked || nutri >= total) return J({ ok: true, nutri, errors: bad, blocked, ms: Date.now() - t0 });
    let { data: q } = await sb.from('c_queue').select('*').eq('store', store).eq('status', 'new').order('prio', { ascending: false }).order('last_at', { ascending: true, nullsFirst: true }).limit(total - nutri);
    if (!q?.length) {
      // cola vacía: las categorías leídas hace más de 3 días vuelven a la cola para refrescar precios
      await sb.from('c_queue').update({ status: 'new' }).eq('store', store).eq('status', 'done').like('ext_id', 'cat:%').lt('last_at', new Date(Date.now() - 3 * 86400e3).toISOString());
      return J({ ok: true, picked: 0, nutri, refilled: true });
    }
    // fichas cuyo producto ya se leyó hoy desde su categoría: no hace falta pedirlas
    const pids = (q || []).filter((j: any) => String(j.ext_id).startsWith('p:')).map((j: any) => String(j.ext_id).slice(2));
    const fresh = new Set<string>();
    if (pids.length) {
      const { data: f } = await sb.from('c_items').select('ext_id').eq('store', store).in('ext_id', pids).gt('updated_at', new Date(Date.now() - 20 * 3600e3).toISOString());
      for (const x of f || []) fresh.add(String(x.ext_id));
    }
    for (const job of q || []) {
      if (Date.now() - t0 > 100000) break;
      let status = 'done', err: string | null = null;
      if (String(job.ext_id).startsWith('p:') && fresh.has(String(job.ext_id).slice(2))) {
        skipped++; await sb.from('c_queue').update({ status: 'done', err: null, last_at: new Date().toISOString(), tries: 0 }).eq('store', store).eq('ext_id', job.ext_id); continue;
      }
      try {
        const r = await get(job.url);
        if (r.status === 404) status = 'gone';
        else if ([202, 403, 429, 503].includes(r.status)) {
          // protección anti-bots: paramos, dejamos la ficha en cola y esperamos 6 h (no se intenta saltar)
          blocked = true;
          await sb.from('import_config').upsert({ key: bkey, value: new Date(Date.now() + 6 * 3600e3).toISOString() }, { onConflict: 'key' });
          break;
        }
        else if (!r.ok) { status = 'error'; err = 'HTTP ' + r.status; }
        else {
          const html = await r.text();
          let st: any = null; try { st = state(html); } catch { st = null; }
          const isCat = String(job.ext_id).startsWith('cat:');
          if (!st && (isCat || html.indexOf('__QUERY_INITIAL_STATE__') < 0)) { status = 'error'; err = 'sin datos'; throw new Error('sin datos'); }
          const ents = findKey(st, 'productEntities') || {};
          const ctx = isCat ? catFromUrl(job.url) : undefined;
          let list = (Object.values(ents) as any[]).filter(e => e?.name && (e.retailerProductId || e.productId));
          let items: any[];
          if (!isCat) {
            const pid = String(job.ext_id).slice(2); const one = list.find(e => String(e.retailerProductId) === pid);
            const qp = one ? null : qProduct(html, pid);
            items = one ? [{ ...toItem(store, base, one), updated_at: new Date().toISOString() }] : qp ? [{ ...toItemQ(store, base, qp), updated_at: new Date().toISOString() }] : [];
            if (!items.length) { status = 'error'; err = 'sin producto'; }
          } else items = list.map(e => ({ ...toItem(store, base, e, ctx), updated_at: new Date().toISOString() }));
          const cat = isCat ? findKey(st, 'currentCategory') : null;
          if (cat?.productCount && cat.productCount > items.length) err = 'faltan ' + (cat.productCount - items.length);
          const seen = new Set<string>(); const uniq = items.filter(i => !seen.has(i.ext_id) && seen.add(i.ext_id));
          if (uniq.length) {
            const { data: rows, error } = await sb.from('c_items').upsert(uniq, { onConflict: 'store,ext_id' }).select('id,price,unit_price');
            if (error) { status = 'error'; err = error.message; bad++; }
            else {
              saved += rows!.length;
              const hist = rows!.filter((x: any) => x.price != null).map((x: any) => ({ item_id: x.id, price: x.price, unit_price: x.unit_price }));
              if (hist.length) await sb.from('c_price_hist').upsert(hist, { onConflict: 'item_id,seen_on' });
            }
          }
        }
      } catch (e) { status = 'error'; err = String(e).slice(0, 300); bad++; }
      await sb.from('c_queue').update({ status, err, last_at: new Date().toISOString(), tries: status === 'error' ? job.tries + 1 : 0 }).eq('store', store).eq('ext_id', job.ext_id);
      await sleep(PAUSE);
    }
    return J({ ok: true, picked: (q || []).length, nutri, saved, skipped, errors: bad, blocked, ms: Date.now() - t0 });
  }
  return J({ error: 'action' });
});
