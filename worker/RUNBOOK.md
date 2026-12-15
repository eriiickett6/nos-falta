# RUNBOOK

## «Alcampo (o Bonpreu) vuelve a bloquear»

Es lo esperado de vez en cuando: Alcampo responde HTTP 202 con su página anti-bots cuando le parecemos un robot rápido.

1. **No hacer nada contra el bloqueo.** Ni cambiar de IP, ni proxies, ni navegador, ni otro User-Agent (norma 1).
   El killswitch ya ha parado el host 6 h. Compruébalo:
   ```sql
   select * from ops.host_locks where host = 'compraonline.alcampo.es';
   select code, count(*) from ops.crawl_health
   where host = 'compraonline.alcampo.es' and at > now() - interval '24 hours' group by 1;
   ```
2. Si al volver bloquea otra vez, **bajar el ritmo**: en `src/hosts.ts` subir `intervalMs` (3000 → 6000) y/o
   bajar `BATCH` en `.env`. Redesplegar: `docker compose up -d --build`.
3. Si bloquea 3 días seguidos incluso despacio: dejar el host apagado (`platform: 'off'`) y apuntarlo en
   `AGENTS.md` («Descartados»). Los precios de esa cadena salen de tickets y Open Prices.
4. Avisar a Eric. Para seguir leyendo con normalidad, la vía buena es **pedir permiso o un feed a la cadena**
   (para un proyecto de FP suelen contestar; plantilla en `DECISIONS.md`).

## El robots.txt de un súper ha cambiado

El log dice `AVISO: el robots.txt de X ha cambiado`. Mirar el nuevo robots.txt a mano. Si ahora prohíbe las fichas,
el worker ya no las pide (marca los trabajos como `robots`). Apuntarlo en `AGENTS.md`.

## Las fichas de Consum/BM/Masymas llegan sin precio

Es lo que vimos el 04/12/2026: el precio va por `/api/` y su robots.txt lo prohíbe. El parser devuelve `null` y el trabajo
queda aparcado 24 h. **No se lee la API.** Hace falta su permiso.

## El contenedor se reinicia o gasta mucha memoria

`docker compose logs --tail 200 precios`. Límite 512 MB; el worker no lanza navegador, debería ir por debajo de 150 MB.

## Ver cómo va

```sql
select host, status, count(*) from ops.price_jobs group by 1, 2 order by 1, 2;
select chain_id, count(*), max(created_at) from prices where source = 'scrape' group by 1;
select * from ops.host_locks where locked_until > now();
```
