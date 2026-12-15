// Cliente PostgREST mínimo (service key, solo en el servidor). Todo pasa por funciones
// RPC pw_* del esquema public (security definer, solo service_role).
export type Job = { id: number; host: string; platform: string; url: string; chain_id: number; tries: number };
export type PriceRow = {
  chain_id: number; gtin13: string; price: number; unit_price?: number | null;
  name?: string; available?: boolean; url?: string; source?: 'scrape';
};
export type Health = { host: string; code: number };

export interface Db {
  claimJobs(n: number): Promise<Job[]>;
  finishJob(id: number, status: 'done' | 'parked' | 'gone' | 'robots' | 'error', hours?: number): Promise<void>;
  pushPrices(rows: PriceRow[]): Promise<void>;
  pushHealth(rows: Health[]): Promise<void>;
  lockHost(host: string, hours: number, reason: string): Promise<void>;
  robotsSnapshot(host: string, hash: string): Promise<string | null>;
  enqueue(rows: { host: string; platform: string; url: string; chain_id: number }[]): Promise<number>;
}

export function makeDb(url = process.env.SUPABASE_URL, key = process.env.SUPABASE_SERVICE_KEY): Db {
  if (!url || !key) throw new Error('Faltan SUPABASE_URL o SUPABASE_SERVICE_KEY (en .env, nunca en el repo)');
  async function rpc<T>(fn: string, args: object): Promise<T> {
    const res = await fetch(`${url}/rest/v1/rpc/${fn}`, {
      method: 'POST',
      headers: { apikey: key!, Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(args),
    });
    if (!res.ok) throw new Error(`rpc ${fn}: ${res.status} ${await res.text()}`);
    const t = await res.text();
    return (t ? JSON.parse(t) : null) as T;
  }
  return {
    claimJobs: n => rpc<Job[]>('pw_claim_jobs', { p_n: n }),
    finishJob: (id, status, hours = 0) => rpc('pw_finish_job', { p_id: id, p_status: status, p_hours: hours }),
    pushPrices: rows => rows.length ? rpc('pw_push_prices', { p_rows: rows }) : Promise.resolve(),
    pushHealth: rows => rows.length ? rpc('pw_push_health', { p_rows: rows }) : Promise.resolve(),
    lockHost: (host, hours, reason) => rpc('pw_lock_host', { p_host: host, p_hours: hours, p_reason: reason }),
    robotsSnapshot: (host, hash) => rpc<string | null>('pw_robots_snapshot', { p_host: host, p_hash: hash }),
    enqueue: rows => rpc<number>('pw_enqueue', { p_rows: rows }),
  };
}
