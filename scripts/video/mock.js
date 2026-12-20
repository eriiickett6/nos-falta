// Datos de ejemplo para grabar el vídeo sin conexión con el VPS
const now = Date.now();
const ago = (d, h = 0) => new Date(now - d * 864e5 - h * 36e5).toISOString();
const STORES = [
  ['mercadona', 'Mercadona'], ['aldi', 'Aldi'], ['lidl', 'Lidl'], ['dia', 'Dia'], ['condis', 'Condis'],
  ['bonpreu', 'Bonpreu i Esclat'], ['bonarea', 'bonÀrea'], ['alcampo', 'Alcampo'], ['ametller', 'Ametller Origen'],
].map(([id, name]) => ({ id, name, active: true }));
const CATS = [
  { id: 'fresco', name: 'Fruta y verdura', parent_id: null, sort: 1 },
  { id: 'lacteos', name: 'Lácteos y huevos', parent_id: null, sort: 2 },
  { id: 'despensa', name: 'Despensa', parent_id: null, sort: 3 },
  { id: 'bebidas', name: 'Bebidas', parent_id: null, sort: 4 },
  { id: 'limpieza', name: 'Limpieza y hogar', parent_id: null, sort: 5 },
  { id: 'higiene', name: 'Higiene', parent_id: null, sort: 6 },
];
const COL = ['#FDE68A', '#BBF7D0', '#BFDBFE', '#FBCFE8', '#DDD6FE', '#FED7AA', '#A7F3D0', '#FECACA'];
// id, nombre, emoji, cat, marca, tamaño, precios por súper
const P = [
  [101, 'Leche semidesnatada', '🥛', 'lacteos', 'Hacendado', '1 L', { mercadona: 0.89, aldi: 0.87, lidl: 0.88, dia: 0.95, condis: 1.05, bonpreu: 0.99 }],
  [102, 'Huevos camperos L', '🥚', 'lacteos', 'Hacendado', '12 ud', { mercadona: 3.10, aldi: 2.99, lidl: 3.05, dia: 3.39, condis: 3.65, bonpreu: 3.45 }],
  [103, 'Papel higiénico doble capa', '🧻', 'higiene', 'Bosque Verde', '12 rollos', { mercadona: 4.20, aldi: 3.89, lidl: 3.99, dia: 4.49, condis: 4.95 }],
  [104, 'Plátano de Canarias', '🍌', 'fresco', null, '1 kg', { mercadona: 2.15, aldi: 1.99, lidl: 2.09, dia: 2.29, bonpreu: 2.35, ametller: 2.60 }],
  [105, 'Café molido natural', '☕', 'despensa', 'Marcilla', '250 g', { mercadona: 3.45, aldi: 2.99, lidl: 3.19, dia: 3.65, condis: 3.99 }],
  [106, 'Lavavajillas a mano', '🧽', 'limpieza', 'Fairy', '650 ml', { mercadona: 2.30, aldi: 1.95, lidl: 2.05, dia: 2.59, condis: 2.85 }],
  [107, 'Hummus clásico', '🫘', 'despensa', 'Hacendado', '240 g', { mercadona: 1.60, aldi: 1.49, lidl: 1.39, dia: 1.79, bonpreu: 1.95 }],
  [108, 'Tomate en rama', '🍅', 'fresco', null, '1 kg', { mercadona: 2.49, aldi: 2.29, lidl: 2.39, dia: 2.69, bonpreu: 2.79, ametller: 2.95 }],
  [109, 'Pan de molde integral', '🍞', 'despensa', 'Bimbo', '450 g', { mercadona: 1.95, aldi: 1.69, lidl: 1.75, dia: 2.15, condis: 2.29 }],
  [110, 'Aceite de oliva virgen extra', '🫒', 'despensa', 'Carbonell', '1 L', { mercadona: 8.95, aldi: 8.49, lidl: 8.59, dia: 9.45, condis: 9.89, bonpreu: 9.60 }],
  [111, 'Yogur natural', '🍶', 'lacteos', 'Danone', '4 ud', { mercadona: 1.35, aldi: 1.25, lidl: 1.29, dia: 1.49, condis: 1.65 }],
  [112, 'Agua mineral', '💧', 'bebidas', 'Font Vella', '6 × 1,5 L', { mercadona: 2.10, aldi: 1.89, lidl: 1.95, dia: 2.25, condis: 2.59 }],
  [113, 'Manzana golden', '🍎', 'fresco', null, '1 kg', { mercadona: 1.99, aldi: 1.79, lidl: 1.85, bonpreu: 2.25, ametller: 2.49 }],
  [114, 'Detergente líquido', '🫧', 'limpieza', 'Ariel', '40 lavados', { mercadona: 9.50, aldi: 8.99, lidl: 8.79, dia: 10.25, condis: 11.20 }],
  [115, 'Pasta espaguetis', '🍝', 'despensa', 'Gallo', '500 g', { mercadona: 1.15, aldi: 0.99, lidl: 1.05, dia: 1.25, condis: 1.39 }],
  [116, 'Queso rallado', '🧀', 'lacteos', 'Hacendado', '200 g', { mercadona: 1.85, aldi: 1.79, lidl: 1.69, dia: 2.05 }],
  [117, 'Champú suave', '🧴', 'higiene', 'H&S', '400 ml', { mercadona: 3.90, aldi: 3.49, lidl: 3.59, dia: 4.20, condis: 4.65 }],
  [118, 'Zumo de naranja', '🍊', 'bebidas', 'Don Simón', '1 L', { mercadona: 1.75, aldi: 1.59, lidl: 1.65, dia: 1.89, condis: 2.05 }],
  [119, 'Arroz redondo', '🍚', 'despensa', 'SOS', '1 kg', { mercadona: 1.95, aldi: 1.79, lidl: 1.85, dia: 2.09, condis: 2.29 }],
  [120, 'Pechuga de pollo', '🍗', 'fresco', null, '500 g', { mercadona: 3.95, aldi: 3.79, lidl: 3.69, dia: 4.29, bonpreu: 4.45, bonarea: 3.55 }],
  [121, 'Aguacate', '🥑', 'fresco', null, '2 ud', { mercadona: 2.50, aldi: 2.29, lidl: 2.19, bonpreu: 2.79, ametller: 2.99 }],
  [122, 'Chocolate negro 70%', '🍫', 'despensa', 'Valor', '100 g', { mercadona: 1.95, aldi: 1.59, lidl: 1.65, dia: 2.15, condis: 2.35 }],
];
const img = (id) => 'http://nosfalta.local/mockimg/' + id + '.svg';
const prod = {};
for (const [id, name, emo, cat, brand, size, pr] of P) prod[id] = { id, name, emo, cat, brand, size, pr };
const cheapest = (p) => Object.entries(p.pr).sort((a, b) => a[1] - b[1])[0];
// item del catálogo (una fila por súper → usamos id*100+índice para la variante de cada súper)
const storeIds = STORES.map((s) => s.id);
function citem(p, store, extra = {}) {
  store = store || cheapest(p)[0];
  const price = p.pr[store];
  return Object.assign({ id: p.id, name: p.name, brand: p.brand, size_label: p.size, image_url: img(p.id), store, price,
    old_price: null, promo_text: null, unit_price: null, unit: null, loose: false, nm: 0, active: true, cat: p.cat,
    net_quantity: null, net_unit: null }, extra);
}
function svg(id) {
  const p = prod[id];
  const bg = COL[id % COL.length];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400"><rect width="400" height="400" fill="${bg}"/><circle cx="200" cy="200" r="130" fill="#ffffff" opacity=".55"/><text x="200" y="250" font-size="160" text-anchor="middle" font-family="Noto Color Emoji, sans-serif">${p ? p.emo : '🛒'}</text></svg>`;
}
const M = [
  { id: 'm1', name: 'Laura', tag: null, app: true },
  { id: 'm2', name: 'Pau', tag: null, app: true },
  { id: 'm3', name: 'Marta', tag: null, app: true },
  { id: 'm4', name: 'Iker', tag: null, app: true },
];
let iid = 1;
function litem(pid, by, o = {}) {
  const p = prod[pid];
  const [bs, bp] = cheapest(p);
  return Object.assign({ id: iid++, name: p.name, img: img(pid), qty: 1, done: false, urgent: false, note: null, by, cid: pid, pid: null,
    gid: null, generic: false, store: null, brand: p.brand, best: bp, best_store: bs, cat: p.cat, loose: false, unit: null, at: ago(0, 3) }, o);
}
const items = [
  litem(101, 'm3', { urgent: true, qty: 2 }), litem(103, 'm1', { urgent: true, note: 'El paquete grande' }), litem(102, 'm4', { note: 'Docena' }),
  litem(104, 'm2'), litem(105, 'm3'), litem(106, 'm4'), litem(107, 'm1', { note: 'Para la cena del viernes' }), litem(108, 'm2'),
  litem(109, 'm1'), litem(111, 'm4', { qty: 2 }),
  litem(113, 'm2', { done: true, done_by: 'm2', paid: 1.79 }), litem(115, 'm3', { done: true, done_by: 'm1', paid: 0.99 }),
];
const exp = [];
let eid = 1;
const ex = (d, who, total, store, note) => exp.push({ id: 'e' + eid++, who, total, store, note, at: ago(d, 4), status: 'confirmed', img: null, cat: null });
ex(1, 'm2', 18.65, 'aldi', 'Compra de la semana'); ex(3, 'm1', 8.90, null, 'Bombillas y pilas'); ex(5, 'm4', 24.30, 'lidl', 'Fruta, pasta y limpieza');
ex(8, 'm3', 31.20, 'mercadona', 'Cena de piso'); ex(11, 'm1', 15.75, 'bonpreu', 'Fruta y verdura'); ex(14, 'm2', 22.40, 'aldi', 'Compra grande del finde');
ex(17, 'm4', 12.10, 'dia', 'Desayunos'); ex(21, 'm3', 27.85, 'lidl', 'Limpieza y higiene');
const STATE = {
  household: { id: 'h1', name: 'Piso de Gràcia', code: 'DEMOCASA', postcode: '08012', place: 'Gràcia, Barcelona', lat: 41.4036, lon: 2.1564,
    radius_km: 5, stores: ['mercadona', 'aldi', 'lidl', 'dia', 'condis', 'bonpreu', 'bonarea', 'alcampo', 'ametller'], settled_at: ago(31), turn: 'm2', admin: false, demo: true },
  members: M, items, expenses: exp,
};
const offers = [104, 110, 114, 120, 122, 118, 121, 117, 112, 116].map((id, k) => {
  const p = prod[id]; const [s, pr] = cheapest(p); const old = Math.round(pr * (1.18 + (k % 4) * 0.07) * 100) / 100;
  return citem(p, s, { price: pr, old_price: old, deal_old: old });
});
const drops = [110, 105, 122, 114, 119, 102, 121, 117].map((id, k) => {
  const p = prod[id]; const [s, pr] = cheapest(p); const prev = Math.round(pr * (1.12 + (k % 3) * 0.08) * 100) / 100;
  return Object.assign(citem(p, s), { prev, since: ago(k % 3), pct: Math.round((1 - pr / prev) * 100) });
});
const near = { cp: '08012', shops: [
  { store: 'aldi', km: 0.4, name: 'Aldi Gràcia', lat: 41.404, lon: 2.157 }, { store: 'mercadona', km: 0.3, name: 'Mercadona Travessera', lat: 41.403, lon: 2.155 },
  { store: 'lidl', km: 0.9, name: 'Lidl Sagrada Família', lat: 41.405, lon: 2.17 }, { store: 'dia', km: 0.2, name: 'Dia Verdi', lat: 41.404, lon: 2.157 },
  { store: 'condis', km: 0.5, name: 'Condis Gràcia', lat: 41.402, lon: 2.158 }, { store: 'bonpreu', km: 1.1, name: 'Bonpreu', lat: 41.4, lon: 2.16 },
  { store: 'bonarea', km: 0.8, name: 'bonÀrea', lat: 41.401, lon: 2.15 }, { store: 'ametller', km: 0.6, name: 'Ametller Origen', lat: 41.405, lon: 2.152 },
  { store: 'alcampo', km: 2.4, name: 'Alcampo', lat: 41.41, lon: 2.18 } ] };
const savings = { month: 14.82, total: 38.47, items: [101, 105, 110, 114, 102, 122].map((id, k) => {
  const p = prod[id]; const [s, pr] = cheapest(p); const ref = Math.round(pr * 1.14 * 100) / 100;
  return { img: img(id), name: p.name, store: s, paid: pr, pu: pr, n: 4, ref, saved: Math.round((ref - pr) * 100) / 100, at: ago(k * 3 + 1) };
}) };
function compareRows(ids) {
  const out = [];
  for (const id of ids) { const p = prod[id]; if (!p) continue;
    for (const [s, pr] of Object.entries(p.pr)) out.push({ c_item_id: id, store_id: s, price: pr, product_name: p.name, size_label: p.size, seen_at: ago(0, 5), approx: false }); }
  return out;
}
function search(q) {
  const n = (q || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  return P.map((x) => prod[x[0]]).filter((p) => !n || p.name.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').includes(n.split('|')[0]));
}
function rpc(fn, a) {
  a = a || {};
  switch (fn) {
    case 'hh_state': return STATE;
    case 'hh_savings': return savings;
    case 'hh_spend': { const m = new Date(); m.setDate(1); m.setHours(0, 0, 0, 0); const e = exp.filter((x) => new Date(x.at) >= m), st = {};
      e.forEach((x) => { st[x.store || ''] = (st[x.store || ''] || 0) + x.total });
      return { total: e.reduce((s, x) => s + x.total, 0), n: e.length, items: e, cats: [],
        stores: Object.entries(st).map(([store, total]) => ({ store: store || null, total })).sort((a, b) => b.total - a.total) }; }
    case 'hh_pantry_list': return [];
    case 'hh_watch_list': return [];
    case 'near_get': return near;
    case 'casa_free_members': return [];
    case 'is_app_admin': return false;
    case 'compare_prices': return [];
    case 'compare_groups': return [];
    case 'compare_citems': return compareRows(a.cids || []);
    case 'c_items_by_ids': return (a.p_ids || []).filter((i) => prod[i]).map((i) => citem(prod[i]));
    case 'c_offers': return offers;
    case 'c_offers_fresh': return [];
    case 'c_drops': return { items: drops, total: drops.length };
    case 'home_stats': return { drops: 1843, offers: 2210, products: 61520 };
    case 'c_store_stats': return Object.fromEntries(storeIds.map((s, k) => [s, { n: 4200 + k * 731, offers: 180 + k * 23, updated: ago(0, 2) }]));
    case 'search_groups': return [];
    case 'c_list2': case 'c_list_folleto': { const r = search(a.p_q); const items = [];
      for (const p of r) for (const s of Object.keys(p.pr)) if (!a.p_store || a.p_store === s) items.push(citem(p, s));
      items.sort((x, y) => x.price - y.price); return { items: items.slice(a.p_off || 0, (a.p_off || 0) + (a.p_lim || 30)), total: items.length }; }
    case 'c_tree': return CATS.map((c) => ({ id: c.id, name: c.name, n: 120, children: [] }));
    case 'c_item': { const p = prod[a.p_id || a.p_item || a.id]; return p ? citem(p) : null; }
    case 'c_like': case 'c_best_alt': case 'c_hist': case 'c_own': case 'c_own_flags': case 'c_mark_hot': return [];
    default: return null;
  }
}
module.exports = { rpc, svg, STORES, CATS };
