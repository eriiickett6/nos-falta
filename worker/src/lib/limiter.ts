// Limitador por host: peticiones en serie (una a la vez por host) y con un mínimo de
// tiempo entre ellas. Por defecto 1 s; los hosts que ya nos han frenado van más lentos.
export type Sleep = (ms: number) => Promise<void>;
const realSleep: Sleep = ms => new Promise(r => setTimeout(r, ms));

export class HostLimiter {
  private next = new Map<string, number>();
  private chain = new Map<string, Promise<unknown>>();
  constructor(private intervals: Record<string, number> = {}, private defaultMs = 1000,
              private now: () => number = Date.now, private sleep: Sleep = realSleep) {}

  intervalFor(host: string): number { return this.intervals[host] ?? this.defaultMs; }

  // Ejecuta fn respetando el ritmo del host. Las llamadas al mismo host se encolan.
  run<T>(host: string, fn: () => Promise<T>): Promise<T> {
    const prev = this.chain.get(host) ?? Promise.resolve();
    const p = prev.catch(() => {}).then(async () => {
      const wait = (this.next.get(host) ?? 0) - this.now();
      if (wait > 0) await this.sleep(wait);
      this.next.set(host, this.now() + this.intervalFor(host));
      return fn();
    });
    this.chain.set(host, p);
    return p;
  }
}
