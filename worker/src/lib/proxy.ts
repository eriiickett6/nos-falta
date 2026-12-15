// Salida de red. Norma 1 de AGENTS.md: nunca se cambia de IP para saltar un bloqueo.
// Por eso todas las peticiones salen con la IP fija del VPS y no hay rotación.
// PROXY_URL_TEMPLATE se ignora a propósito (ver DECISIONS.md).
export function egressFor(_host: string): { proxy: null } {
  return { proxy: null };
}
