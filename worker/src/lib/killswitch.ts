// Killswitch: si un host responde con un código de bloqueo, se para ese host y se
// bloquea en ops.crawl_plan (locked_until). Norma 3: no se insiste ni se cambia de IP.
export const BLOCK_CODES = new Set([202, 403, 429, 503]);

export class KillSwitch {
  private streak = new Map<string, number>();
  private locked = new Set<string>();
  constructor(private lock: (host: string, hours: number, reason: string) => Promise<void>,
              private threshold = 1, private hours = 6) {}

  isLocked(host: string) { return this.locked.has(host); }

  // Devuelve true si el host queda bloqueado tras esta respuesta.
  async record(host: string, status: number, challenge = false): Promise<boolean> {
    if (this.locked.has(host)) return true;
    if (!BLOCK_CODES.has(status) && !challenge) { this.streak.set(host, 0); return false; }
    const n = (this.streak.get(host) ?? 0) + 1;
    this.streak.set(host, n);
    if (n >= this.threshold) {
      this.locked.add(host);
      await this.lock(host, this.hours, challenge ? `reto anti-bots (HTTP ${status})` : `HTTP ${status}`);
      return true;
    }
    return false;
  }
}

// Páginas de reto aunque lleguen con 200.
export function looksLikeChallenge(html: string): boolean {
  return /<title>\s*Just a moment|cf-chl-|challenge-platform|g-recaptcha|awswaf|captcha-delivery/i.test(html);
}
