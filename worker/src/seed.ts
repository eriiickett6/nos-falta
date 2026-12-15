// Semilla: lee los sitemaps de una cadena y mete las fichas en ops.price_jobs.
// Uso: npm run seed -- consum
import { makeDb } from './lib/db.ts';
import { Robots } from './lib/robots.ts';
import { HostLimiter } from './lib/limiter.ts';
import { KillSwitch } from './lib/killswitch.ts';
import { HOSTS } from './hosts.ts';
import { politeFetch } from './fetcher.ts';
import { sitemapLocs, PRODUCT_RE } from './sitemap.ts';

const name = (process.argv[2] ?? '').toLowerCase();
const conf = HOSTS.find(h => h.chain.toLowerCase() === name);
if (!conf) { console.error(`Cadena desconocida. Opciones: ${HOSTS.map(h => h.chain.toLowerCase()).join(', ')}`); process.exit(1); }
if (conf.platform === 'off') { console.error(`${conf.chain} está apagada: ${conf.why}. No se lee (norma 1).`); process.exit(0); }

const db = makeDb();
const robots = new Robots({ fetch, saveSnapshot: db.robotsSnapshot, log: console.log });
const limiter = new HostLimiter({ [conf.host]: conf.intervalMs });
const kill = new KillSwitch((h, hrs, r) => db.lockHost(h, hrs, r));
const health: { host: string; code: number }[] = [];
const deps = { fetch, robots, limiter, kill, health };

const queue = conf.sitemaps.map(p => `https://${conf.host}${p}`);
const entry = await robots.get(conf.host);
for (const s of entry.sitemaps) if (new URL(s).host === conf.host && !queue.includes(s)) queue.push(s);
const urls = new Set<string>();
while (queue.length && urls.size < conf.maxSkus) {
  const sm = queue.shift()!;
  const out = await politeFetch(sm, deps);
  if (out.kind === 'blocked') { console.error(`Bloqueado leyendo ${sm}: se para.`); break; }
  if (out.kind !== 'ok') continue;
  const { sitemaps, urls: found } = sitemapLocs(out.html);
  queue.push(...sitemaps.filter(s => /product|producto/i.test(s)));
  for (const u of found) if (PRODUCT_RE[conf.platform].test(new URL(u).pathname)) urls.add(u);
}
const rows = [...urls].slice(0, conf.maxSkus).map(url => ({ host: conf.host, platform: conf.platform, url, chain_id: conf.chain_id }));
const n = rows.length ? await db.enqueue(rows) : 0;
await db.pushHealth(health);
console.log(`${conf.chain}: ${urls.size} fichas encontradas, ${n} nuevas en la cola`);
