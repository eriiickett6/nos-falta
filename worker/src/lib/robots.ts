// robots.txt: descarga, caché 24 h por host, hash SHA-256 y isAllowed(url).
import { createHash } from 'node:crypto';
import { UA, UA_TOKEN } from './ua.ts';

type Rule = { allow: boolean; path: string };
export type RobotsEntry = { rules: Rule[]; blockedAll: boolean; hash: string; fetchedAt: number; sitemaps: string[] };

const DAY = 24 * 3600 * 1000;

export function parseRobots(txt: string, token = UA_TOKEN): { rules: Rule[]; sitemaps: string[] } {
  const groups: { agents: string[]; rules: Rule[] }[] = [];
  const sitemaps: string[] = [];
  let cur: { agents: string[]; rules: Rule[] } | null = null;
  let lastWasAgent = false;
  for (const raw of txt.split(/\r?\n/)) {
    const line = raw.replace(/#.*$/, '').trim();
    const m = line.match(/^([A-Za-z-]+)\s*:\s*(.*)$/);
    if (!m) continue;
    const key = m[1].toLowerCase(), val = m[2].trim();
    if (key === 'sitemap') { sitemaps.push(val); continue; }
    if (key === 'user-agent') {
      if (!cur || !lastWasAgent) { cur = { agents: [], rules: [] }; groups.push(cur); }
      cur.agents.push(val.toLowerCase());
      lastWasAgent = true;
      continue;
    }
    lastWasAgent = false;
    if (!cur) continue;
    if (key === 'allow' || key === 'disallow') {
      if (key === 'disallow' && val === '') continue; // "Disallow:" vacío = todo permitido
      cur.rules.push({ allow: key === 'allow', path: val });
    }
  }
  const mine = groups.filter(g => g.agents.some(a => a !== '*' && token.includes(a.replace(/\/.*$/, ''))));
  const chosen = mine.length ? mine : groups.filter(g => g.agents.includes('*'));
  return { rules: chosen.flatMap(g => g.rules), sitemaps };
}

function toRegex(p: string): RegExp {
  const end = p.endsWith('$');
  const body = (end ? p.slice(0, -1) : p).replace(/[.+?^{}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*');
  return new RegExp('^' + body + (end ? '$' : ''));
}

// RFC 9309: gana la regla más larga; en empate, allow.
export function allowedBy(rules: Rule[], pathAndQuery: string): boolean {
  let best: Rule | null = null;
  for (const r of rules) {
    if (!toRegex(r.path).test(pathAndQuery)) continue;
    if (!best || r.path.length > best.path.length || (r.path.length === best.path.length && r.allow)) best = r;
  }
  return best ? best.allow : true;
}

export type RobotsDeps = {
  fetch: typeof fetch;
  // Guarda el hash y devuelve el anterior (o null) para avisar si cambia.
  saveSnapshot?: (host: string, hash: string) => Promise<string | null>;
  log?: (msg: string) => void;
  now?: () => number;
};

export class Robots {
  private cache = new Map<string, RobotsEntry>();
  private inflight = new Map<string, Promise<RobotsEntry>>();
  constructor(private deps: RobotsDeps) {}

  async get(host: string): Promise<RobotsEntry> {
    const now = (this.deps.now ?? Date.now)();
    const hit = this.cache.get(host);
    if (hit && now - hit.fetchedAt < DAY) return hit;
    // Una sola descarga aunque lleguen muchas peticiones a la vez.
    const running = this.inflight.get(host);
    if (running) return running;
    const p = this.load(host, now).finally(() => this.inflight.delete(host));
    this.inflight.set(host, p);
    return p;
  }

  private async load(host: string, now: number): Promise<RobotsEntry> {
    let entry: RobotsEntry;
    try {
      const res = await this.deps.fetch(`https://${host}/robots.txt`, { headers: { 'User-Agent': UA }, redirect: 'follow' });
      const txt = res.ok ? await res.text() : '';
      const hash = createHash('sha256').update(`${res.status}\n${txt}`).digest('hex');
      if (res.ok) {
        const p = parseRobots(txt);
        entry = { rules: p.rules, sitemaps: p.sitemaps, blockedAll: false, hash, fetchedAt: now };
      } else if (res.status === 401 || res.status === 403 || res.status === 429 || res.status >= 500) {
        // Si nos niegan hasta el robots.txt, es un bloqueo: no se lee nada de ese host (norma 3).
        entry = { rules: [], sitemaps: [], blockedAll: true, hash, fetchedAt: now };
        this.deps.log?.(`[robots] ${host} responde ${res.status} al robots.txt: host bloqueado`);
      } else {
        entry = { rules: [], sitemaps: [], blockedAll: false, hash, fetchedAt: now }; // 404 = sin restricciones
      }
    } catch (e) {
      entry = { rules: [], sitemaps: [], blockedAll: true, hash: 'error', fetchedAt: now };
      this.deps.log?.(`[robots] ${host} sin respuesta (${(e as Error).message}): host bloqueado hasta reintentar`);
    }
    if (this.deps.saveSnapshot) {
      const prev = await this.deps.saveSnapshot(host, entry.hash);
      if (prev && prev !== entry.hash) this.deps.log?.(`[robots] AVISO: el robots.txt de ${host} ha cambiado`);
    }
    this.cache.set(host, entry);
    return entry;
  }

  async isAllowed(url: string): Promise<boolean> {
    const u = new URL(url);
    const e = await this.get(u.host);
    if (e.blockedAll) return false;
    return allowedBy(e.rules, u.pathname + u.search);
  }
}
