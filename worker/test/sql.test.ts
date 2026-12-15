// Prueba precios_capa.sql en un Postgres real en memoria (PGlite).
import { test, before } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PGlite } from '@electric-sql/pglite';

const db = new PGlite();
const A = '11111111-1111-1111-1111-111111111111', B = '22222222-2222-2222-2222-222222222222', C = '33333333-3333-3333-3333-333333333333';
const H1 = 'a'.repeat(64), H2 = 'b'.repeat(64);
const lines = (p: number) => JSON.stringify([{ gtin13: '8480000123459', price: p }, { gtin13: '8410000123456', price: 0.95 }]);
const status = async () => (await db.query<{ status: string }>(`select status from prices order by id`)).rows.map(r => r.status);

before(async () => {
  // Lo que ya existe en el proyecto catálogo.
  await db.exec(`create schema ops; create table ops.crawl_plan (id serial primary key, fn text, body jsonb, every_min int, active bool default true);`);
  await db.exec(readFileSync(new URL('../../supabase/sql/precios_capa.sql', import.meta.url), 'utf8'));
  await db.exec(readFileSync(new URL('../../supabase/sql/precios_capa.sql', import.meta.url), 'utf8')); // idempotente
});

test('SQL: el mismo ticket subido dos veces no duplica', async () => {
  const q = `select pw_submit_receipt(1::smallint, 10::bigint, $1, $2::uuid, $3::jsonb) n`;
  assert.equal((await db.query<{ n: number }>(q, [H1, A, lines(1.25)])).rows[0].n, 2);
  assert.equal((await db.query<{ n: number }>(q, [H1, A, lines(1.25)])).rows[0].n, 0);
  assert.equal((await db.query<{ n: number }>(q, [H1, B, lines(1.25)])).rows[0].n, 0); // otro móvil, mismo ticket
  assert.deepEqual(await status(), ['pending', 'pending']);
});

test('SQL: dos reporteros distintos que coinciden ±2 % → published; fuera de margen no', async () => {
  await db.query(`select pw_submit_receipt(1::smallint, 10::bigint, $1, $2::uuid, $3::jsonb)`, [H2, B, lines(1.27)]);
  const r = (await db.query<{ gtin13: string; status: string }>(`select gtin13, status from prices order by id`)).rows;
  assert.deepEqual(r.map(x => x.status), ['published', 'published', 'published', 'published']);
  await db.query(`select pw_submit_receipt(1::smallint, 10::bigint, $1, $2::uuid, $3::jsonb)`,
    ['c'.repeat(64), C, JSON.stringify([{ gtin13: '8437000111221', price: 6.49 }])]);
  await db.query(`select pw_submit_receipt(1::smallint, 10::bigint, $1, $2::uuid, $3::jsonb)`,
    ['d'.repeat(64), A, JSON.stringify([{ gtin13: '8437000111221', price: 7.20 }])]);
  assert.deepEqual((await status()).slice(4), ['pending', 'pending']);
});

test('SQL: voto del propio reportero no cuenta; uno ajeno no cambia; dos ajenos → suspect', async () => {
  const id = (await db.query<{ id: number }>(`select id from prices where reporter = $1 and gtin13 = '8437000111221'`, [C])).rows[0].id;
  const vote = (who: string) => db.query(`select pw_vote_price($1, $2::uuid, 'no cuadra')`, [id, who]);
  await vote(C);
  assert.equal((await db.query<{ n: number }>(`select count(*)::int n from price_votes where price_id = $1`, [id])).rows[0].n, 0);
  await vote(A);
  assert.equal((await db.query<{ status: string }>(`select status from prices where id = $1`, [id])).rows[0].status, 'pending');
  await vote(A); // repetir no suma
  await vote(B);
  assert.equal((await db.query<{ status: string }>(`select status from prices where id = $1`, [id])).rows[0].status, 'suspect');
});

test('SQL: worker — encolar, reclamar, publicar precios, bloquear host y frescura', async () => {
  const rows = [1, 2, 3].map(i => ({ host: 'tienda.consum.es', platform: 'aktios', chain_id: 1, url: `https://tienda.consum.es/es/p/x/${i}` }));
  assert.equal((await db.query<{ n: number }>(`select pw_enqueue($1::jsonb) n`, [JSON.stringify(rows)])).rows[0].n, 3);
  assert.equal((await db.query<{ n: number }>(`select pw_enqueue($1::jsonb) n`, [JSON.stringify(rows)])).rows[0].n, 0);
  const jobs = (await db.query<{ id: number }>(`select * from pw_claim_jobs(2)`)).rows;
  assert.equal(jobs.length, 2);
  await db.query(`select pw_finish_job($1, 'done')`, [jobs[0].id]);
  await db.query(`select pw_push_prices($1::jsonb)`, [JSON.stringify([{ chain_id: 1, gtin13: '8480000123459', price: 0.95, name: 'Leche' }])]);
  await db.query(`select pw_push_prices($1::jsonb)`, [JSON.stringify([{ chain_id: 1, gtin13: '8480000123459', price: 0.99, name: 'Leche' }])]);
  const sc = (await db.query<{ price: string }>(`select price from prices where source = 'scrape'`)).rows;
  assert.deepEqual(sc.map(r => r.price), ['0.99']);
  await db.query(`select pw_lock_host('tienda.consum.es', 6, 'HTTP 202')`);
  assert.equal((await db.query(`select * from pw_claim_jobs(10)`)).rows.length, 0);
  const f = (await db.query<{ age_h: number; stale: boolean }>(`select age_h, stale from prices_fresh where chain_id = 1 and gtin13 = '8480000123459'`)).rows[0];
  assert.equal(f.age_h, 0); assert.equal(f.stale, false);
  assert.equal((await db.query<{ p: string | null }>(`select pw_robots_snapshot('h', 'x') p`)).rows[0].p, null);
  assert.equal((await db.query<{ p: string | null }>(`select pw_robots_snapshot('h', 'y') p`)).rows[0].p, 'x');
});
