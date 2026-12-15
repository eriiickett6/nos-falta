// Petición educada: robots.txt → limitador → fetch con UA fijo → salud → killswitch.
// Escalera de fallback permitida: (1) error de red o 5xx no-bloqueo → un reintento tras 10 s
// en la MISMA IP → (2) se aparca el SKU y se sigue. Nunca otra IP, nunca navegador (norma 1).
import { UA } from './lib/ua.ts';
import { Robots } from './lib/robots.ts';
import { HostLimiter, type Sleep } from './lib/limiter.ts';
import { KillSwitch, BLOCK_CODES, looksLikeChallenge } from './lib/killswitch.ts';
import type { Health } from './lib/db.ts';

export type FetchOutcome =
  | { kind: 'ok'; status: number; html: string }
  | { kind: 'robots' } | { kind: 'blocked'; status: number } | { kind: 'gone'; status: number }
  | { kind: 'park'; reason: string };

export type FetcherDeps = {
  fetch: typeof fetch; robots: Robots; limiter: HostLimiter; kill: KillSwitch;
  health: Health[]; sleep?: Sleep; retryPauseMs?: number; timeoutMs?: number;
};

export async function politeFetch(url: string, d: FetcherDeps): Promise<FetchOutcome> {
  const host = new URL(url).host;
  if (d.kill.isLocked(host)) return { kind: 'blocked', status: 0 };
  if (!(await d.robots.isAllowed(url))) return { kind: 'robots' };
  const sleep = d.sleep ?? (ms => new Promise(r => setTimeout(r, ms)));
  for (let attempt = 0; attempt < 2; attempt++) {
    if (attempt === 1) await sleep(d.retryPauseMs ?? 10_000);
    // Petición, lectura y killswitch van en el MISMO turno del limitador: si una respuesta
    // bloquea el host, las que esperan en cola ya no salen.
    const r = await d.limiter.run(host, async (): Promise<FetchOutcome | 'retry'> => {
      if (d.kill.isLocked(host)) return { kind: 'blocked', status: 0 };
      let status = 0, html = '';
      try {
        const res = await d.fetch(url, {
          headers: { 'User-Agent': UA, 'Accept-Language': 'es-ES,es;q=0.9', Accept: 'text/html' },
          redirect: 'follow', signal: AbortSignal.timeout(d.timeoutMs ?? 20_000),
        });
        status = res.status;
        html = await res.text();
      } catch {
        d.health.push({ host, code: 0 });
        return 'retry'; // error de red: un reintento con pausa
      }
      d.health.push({ host, code: status });
      const challenge = status === 200 && looksLikeChallenge(html);
      if (BLOCK_CODES.has(status) || challenge) {
        await d.kill.record(host, status, challenge);
        return { kind: 'blocked', status };
      }
      await d.kill.record(host, status);
      if (status === 404 || status === 410) return { kind: 'gone', status };
      if (status >= 500) return 'retry';
      if (status >= 200 && status < 300) return { kind: 'ok', status, html };
      return { kind: 'park', reason: `HTTP ${status}` };
    });
    if (r !== 'retry') return r;
  }
  return { kind: 'park', reason: 'falló dos veces' };
}
