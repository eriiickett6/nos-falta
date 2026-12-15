import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Robots } from '../src/lib/robots.ts';
import { HostLimiter } from '../src/lib/limiter.ts';
import { KillSwitch } from '../src/lib/killswitch.ts';
import { politeFetch } from '../src/fetcher.ts';
import { cycle, type Stats } from '../src/worker.ts';
import type { Db, Job, PriceRow, Health } from '../src/lib/db.ts';
import { fx, mockFetch, noSleep } from './helpers.ts';

function memDb(jobs: Job[]) {
  const s = { prices: [] as PriceRow[], health: [] as Health[], finished: [] as [number, string][], locks: [] as string[] };
  const db: Db = {
    claimJobs: async n => jobs.splice(0, n),
    finishJob: async (id, st) => { s.finished.push([id, st]); },
    pushPrices: async r => { s.prices.push(...r); },
    pushHealth: async r => { s.health.push(...r); },
    lockHost: async h => { s.locks.push(h); },
    robotsSnapshot: async () => null,
    enqueue: async r => r.length,
  };
  return { db, s };
}
const newStats = (): Stats => ({ requests: 0, ok: 0, prices: 0, byCode: {}, parked: 0, locked: [] });
const robotsOk = 'User-agent: *\nDisallow: /api/\n';

test('Job de prueba: claim → fetch → push sin error (Aktios + Ocado)', async () => {
  const { f } = mockFetch(u => u.endsWith('/robots.txt') ? { status: 200, body: robotsOk }
    : u.includes('/products/') ? { status: 200, body: fx('ocado-ficha.html') } : { status: 200, body: fx('aktios-ficha.html') });
  const { db, s } = memDb([
    { id: 1, host: 'tienda.consum.es', platform: 'aktios', url: 'https://tienda.consum.es/es/p/leche/1', chain_id: 1, tries: 0 },
    { id: 2, host: 'compraonline.alcampo.es', platform: 'ocado', url: 'https://compraonline.alcampo.es/products/aceite/2', chain_id: 4, tries: 0 },
    { id: 3, host: 'tienda.consum.es', platform: 'aktios', url: 'https://tienda.consum.es/api/rest/x', chain_id: 1, tries: 0 },
  ]);
  const kill = new KillSwitch(db.lockHost);
  const st = newStats();
  await cycle(db, { fetch: f, robots: new Robots({ fetch: f }), limiter: new HostLimiter({}, 0), kill, sleep: noSleep }, 10, st);
  assert.deepEqual(s.prices.map(p => [p.chain_id, p.gtin13, p.price]), [[1, '8480000123459', 0.95], [4, '8437000111221', 6.49]]);
  assert.deepEqual(s.finished, [[1, 'done'], [2, 'done'], [3, 'robots']]);
  assert.equal(s.health.length, 2);
});

test('Killswitch: ráfaga de 20 peticiones con 202 → se para al primer 202 y no insiste', async () => {
  const { f, calls } = mockFetch(u => u.endsWith('/robots.txt') ? { status: 200, body: '' } : { status: 202, body: 'waf' });
  const locks: string[] = [];
  const kill = new KillSwitch(async h => { locks.push(h); });
  const deps = { fetch: f, robots: new Robots({ fetch: f }), limiter: new HostLimiter({}, 0), kill, health: [], sleep: noSleep };
  const outs = await Promise.all(Array.from({ length: 20 }, (_, i) => politeFetch(`https://compraonline.alcampo.es/products/x/${i}`, deps)));
  assert.ok(outs.every(o => o.kind === 'blocked'));
  assert.deepEqual(locks, ['compraonline.alcampo.es']);
  assert.equal(calls.filter(c => !c.endsWith('robots.txt')).length, 1, 'solo se hace UNA petición a la ficha');
});

test('Killswitch: reto con HTTP 200 también para el host', async () => {
  const { f } = mockFetch(u => u.endsWith('/robots.txt') ? { status: 200, body: '' } : { status: 200, body: fx('reto-cloudflare.html') });
  const locks: string[] = [];
  const out = await politeFetch('https://h.test/p/1', { fetch: f, robots: new Robots({ fetch: f }), limiter: new HostLimiter({}, 0),
    kill: new KillSwitch(async h => { locks.push(h); }), health: [], sleep: noSleep });
  assert.equal(out.kind, 'blocked'); assert.deepEqual(locks, ['h.test']);
});

test('Fallback: 500 → un reintento con pausa en la misma IP → aparcar; nunca otra vía', async () => {
  let n = 0;
  const { f } = mockFetch(u => u.endsWith('/robots.txt') ? { status: 200, body: '' } : (n++, { status: 500, body: '' }));
  const pauses: number[] = [];
  const out = await politeFetch('https://h.test/p/1', { fetch: f, robots: new Robots({ fetch: f }), limiter: new HostLimiter({}, 0),
    kill: new KillSwitch(async () => {}), health: [], sleep: async ms => { pauses.push(ms); } });
  assert.equal(out.kind, 'park'); assert.equal(n, 2); assert.deepEqual(pauses, [10_000]);
});
