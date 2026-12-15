// Un ciclo: claim → fetch → parse → push. Separado de run.ts para poder probarlo.
import type { Db, Job, PriceRow } from './lib/db.ts';
import { politeFetch, type FetcherDeps } from './fetcher.ts';
import { parseAktios } from './parsers/aktios.ts';
import { parseOcado } from './parsers/ocado.ts';

export type Stats = { requests: number; ok: number; prices: number; byCode: Record<string, number>; parked: number; locked: string[] };

export async function cycle(db: Db, deps: Omit<FetcherDeps, 'health'>, n: number, stats: Stats): Promise<number> {
  const jobs: Job[] = await db.claimJobs(n);
  const prices: PriceRow[] = [];
  const health: FetcherDeps['health'] = [];
  for (const job of jobs) {
    if (deps.kill.isLocked(job.host)) { await db.finishJob(job.id, 'parked', 6); continue; }
    const before = health.length;
    const out = await politeFetch(job.url, { ...deps, health });
    for (const h of health.slice(before)) { stats.requests++; stats.byCode[h.code] = (stats.byCode[h.code] ?? 0) + 1; }
    if (out.kind === 'robots') { await db.finishJob(job.id, 'robots'); continue; }
    if (out.kind === 'gone') { await db.finishJob(job.id, 'gone'); continue; }
    if (out.kind === 'blocked') {
      if (!stats.locked.includes(job.host)) stats.locked.push(job.host);
      await db.finishJob(job.id, 'parked', 6); continue;
    }
    if (out.kind === 'park') { stats.parked++; await db.finishJob(job.id, 'parked', 24); continue; }
    stats.ok++;
    const p = job.platform === 'ocado' ? parseOcado(out.html) : parseAktios(out.html);
    if (!p) { stats.parked++; await db.finishJob(job.id, 'parked', 24); continue; }
    prices.push({ chain_id: job.chain_id, gtin13: p.gtin13, price: p.price, unit_price: p.unitPrice,
                  name: p.name, available: p.available, url: job.url, source: 'scrape' });
    await db.finishJob(job.id, 'done');
  }
  await db.pushPrices(prices);
  await db.pushHealth(health);
  stats.prices += prices.length;
  return jobs.length;
}
