import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Robots, parseRobots, allowedBy } from '../src/lib/robots.ts';
import { mockFetch } from './helpers.ts';

const TXT = `User-agent: *\nDisallow: /api/\nDisallow: /checkout\nAllow: /api/public/\nDisallow: /*?sort=\nSitemap: https://x.test/sitemap.xml\n\nUser-agent: OtroBot\nDisallow: /\n`;

test('robots: allow / disallow con regla más larga y comodines', () => {
  const { rules, sitemaps } = parseRobots(TXT);
  assert.deepEqual(sitemaps, ['https://x.test/sitemap.xml']);
  assert.equal(allowedBy(rules, '/es/p/leche/123'), true);
  assert.equal(allowedBy(rules, '/api/prices/1'), false);
  assert.equal(allowedBy(rules, '/api/public/x'), true);
  assert.equal(allowedBy(rules, '/checkout/pay'), false);
  assert.equal(allowedBy(rules, '/cat?sort=asc'), false);
});

test('robots: un grupo propio para NosFalta manda sobre *', () => {
  const { rules } = parseRobots('User-agent: *\nDisallow:\n\nUser-agent: NosFalta\nDisallow: /\n');
  assert.equal(allowedBy(rules, '/es/p/x/1'), false);
});

test('robots: caché 24 h, hash y aviso si cambia', async () => {
  let body = TXT; let now = 0;
  const { f, calls } = mockFetch(() => ({ status: 200, body }));
  const saved = new Map<string, string>(); const logs: string[] = [];
  const r = new Robots({ fetch: f, now: () => now, log: m => logs.push(m),
    saveSnapshot: async (h, hash) => { const p = saved.get(h) ?? null; saved.set(h, hash); return p; } });
  assert.equal(await r.isAllowed('https://x.test/es/p/a/1'), true);
  assert.equal(await r.isAllowed('https://x.test/api/x'), false);
  assert.equal(calls.length, 1);
  body = TXT.replace('Disallow: /api/', 'Disallow: /api/\nDisallow: /es/'); now = 25 * 3600 * 1000;
  assert.equal(await r.isAllowed('https://x.test/es/p/a/1'), false);
  assert.equal(calls.length, 2);
  assert.ok(logs.some(l => l.includes('ha cambiado')));
});

test('robots: 403 al propio robots.txt = host bloqueado; 404 = todo permitido', async () => {
  const { f } = mockFetch(u => u.includes('bloq') ? { status: 403, body: '' } : { status: 404, body: '' });
  const r = new Robots({ fetch: f });
  assert.equal(await r.isAllowed('https://bloq.test/x'), false);
  assert.equal(await r.isAllowed('https://libre.test/x'), true);
});
