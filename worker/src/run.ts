// Bucle del VPS. Lee trabajos de ops.price_jobs y para cuando no quedan.
import { makeDb } from './lib/db.ts';
import { Robots } from './lib/robots.ts';
import { HostLimiter } from './lib/limiter.ts';
import { KillSwitch } from './lib/killswitch.ts';
import { HOSTS } from './hosts.ts';
import { cycle, type Stats } from './worker.ts';

const db = makeDb();
const log = (m: string) => console.log(new Date().toISOString(), m);
const robots = new Robots({ fetch, saveSnapshot: db.robotsSnapshot, log });
const limiter = new HostLimiter(Object.fromEntries(HOSTS.map(h => [h.host, h.intervalMs])), 1000);
const kill = new KillSwitch(async (host, hours, reason) => { log(`[killswitch] ${host} parado ${hours} h: ${reason}`); await db.lockHost(host, hours, reason); });
const stats: Stats = { requests: 0, ok: 0, prices: 0, byCode: {}, parked: 0, locked: [] };
const BATCH = Number(process.env.BATCH ?? 20);
const IDLE_MS = Number(process.env.IDLE_MS ?? 300_000);

for (;;) {
  try {
    const n = await cycle(db, { fetch, robots, limiter, kill }, BATCH, stats);
    log(`ciclo: ${n} trabajos · ${JSON.stringify(stats)}`);
    if (n === 0) await new Promise(r => setTimeout(r, IDLE_MS));
  } catch (e) {
    log(`error de ciclo: ${(e as Error).message}`);
    await new Promise(r => setTimeout(r, 60_000));
  }
}
