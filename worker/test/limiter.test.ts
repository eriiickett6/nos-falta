import { test } from 'node:test';
import assert from 'node:assert/strict';
import { HostLimiter } from '../src/lib/limiter.ts';

test('limiter: nunca pasa de 1 petición por segundo por host (reloj simulado)', async () => {
  let t = 0;
  const lim = new HostLimiter({}, 1000, () => t, async ms => { t += ms; });
  const times: number[] = [];
  await Promise.all(Array.from({ length: 10 }, () => lim.run('a.test', async () => { times.push(t); })));
  for (let i = 1; i < times.length; i++) assert.ok(times[i] - times[i - 1] >= 1000, `hueco ${times[i] - times[i - 1]}`);
  assert.equal(times.length, 10);
});

test('limiter: en serie (nunca dos a la vez en el mismo host) y hosts independientes', async () => {
  const lim = new HostLimiter({ 'b.test': 30 }, 30);
  let active = 0, maxActive = 0;
  const job = () => lim.run('b.test', async () => { active++; maxActive = Math.max(maxActive, active); await new Promise(r => setTimeout(r, 5)); active--; });
  const t0 = Date.now();
  await Promise.all([job(), job(), job(), lim.run('c.test', async () => {})]);
  assert.equal(maxActive, 1);
  assert.ok(Date.now() - t0 >= 55);
});
