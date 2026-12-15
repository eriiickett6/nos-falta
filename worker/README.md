# worker/ — capa de precios de Nos Falta

Lector de precios para el VPS (Node 20 + TypeScript) y página de tickets (`../web/ticket.html`).
Cumple la norma 1–3 de `AGENTS.md`: robots.txt, UA identificado, una petición a la vez por host con pausa,
y **si un súper bloquea, se para** (no hay rotación de IP, ni navegador, ni reintentos contra el bloqueo).

## Arranque

```bash
# 1) Base de datos (proyecto catálogo): aplicar una vez, después de revisarlo
#    supabase/sql/precios_capa.sql   (solo crea objetos nuevos, nada destructivo)

# 2) Local
cd worker
npm ci
npm test                 # 31 tests: robots, limitador, parsers, tickets, killswitch, SQL (PGlite)
cp .env.example .env     # poner SUPABASE_SERVICE_KEY (nunca al repo)
npm run seed -- consum   # sitemap → cola ops.price_jobs (también: bm, masymas, alcampo, bonpreu)
npm start                # bucle: reclama trabajos, lee fichas, sube precios

# 3) VPS
docker compose up -d --build
docker compose logs -f precios
```

## Piezas

| Archivo | Qué hace |
|---|---|
| `src/lib/robots.ts` | robots.txt por host, caché 24 h, hash en `ops.robots_snapshots`, aviso si cambia. Si el host responde 401/403/429/5xx al robots.txt, el host queda bloqueado. |
| `src/lib/limiter.ts` | Una petición a la vez por host y pausa mínima (1 s; Aktios 1,5 s; Ocado 3 s). |
| `src/lib/killswitch.ts` | 202/403/429/503 o página de reto → host bloqueado 6 h (`ops.host_locks` + `ops.crawl_plan.locked_until`). |
| `src/lib/proxy.ts` | Sin rotación: IP fija del VPS (norma 1). |
| `src/lib/db.ts` | PostgREST con service key; todo por RPC `pw_*`. |
| `src/fetcher.ts` | robots → limitador → fetch → salud → killswitch. Error de red/5xx: un reintento a los 10 s y se aparca. |
| `src/parsers/aktios.ts`, `ocado.ts` | Fichas → EAN (con dígito de control), precio, €/unidad, nombre, disponible. |
| `src/hosts.ts` | Cadenas, ritmo y cuáles están apagadas y por qué. |
| `../web/ticket.html` + `ticket.js` + `receipt.js` | OCR del ticket en el móvil, tarjeta/socio ocultos, revisión obligatoria, `pw_submit_receipt`. |
| `../supabase/sql/precios_capa.sql` | Tablas, reglas de publicación/votos, RPC del worker, vista `prices_fresh`. |

Ver `RUNBOOK.md`, `DECISIONS.md` y `PROGRESS.md`.
