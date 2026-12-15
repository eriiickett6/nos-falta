import { readFileSync } from 'node:fs';
export const fx = (n: string) => readFileSync(new URL(`../fixtures/${n}`, import.meta.url), 'utf8');
export const noSleep = async () => {};
export function mockFetch(routes: (url: string) => { status: number; body: string }) {
  const calls: string[] = [];
  const f = (async (input: any) => {
    const url = String(input); calls.push(url);
    const r = routes(url);
    return new Response(r.body, { status: r.status });
  }) as typeof fetch;
  return { f, calls };
}
