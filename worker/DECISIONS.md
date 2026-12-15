# DECISIONS

Una línea por decisión. La regla de desempate fue: **cuando el encargo choca con `AGENTS.md`, gana `AGENTS.md`**
(normas 1–3: «Si una web bloquea, se para; nunca se intenta saltar un bloqueo (ni cambiar de IP, ni otro User-Agent, ni proxies)»).

## Lo que NO se ha hecho (y por qué)

- **Fase 3, rotación de proxies / nueva IP cada 40 / reintento en otra IP ante 202**: no. Es saltar el WAF de Alcampo y Bonpreu. Se lee con IP fija, una ficha cada 3 s, y al primer 202 se para 6 h.
- **Fase 4 (Carrefour, MAS, Familia) con Playwright, `--disable-blink-features=AutomationControlled` y espera a que pase «Just a moment»**: no. Es ocultar que somos un robot para pasar el reto de Cloudflare. Hosts en `platform: 'off'`.
- **Fase 5 (Eroski/Caprabo) con cookies persistentes para el reCAPTCHA invisible**: no. Eroski ya responde 403 hasta al robots.txt; el worker lo trata como bloqueo.
- **Escalera de fallback, pasos (1) «otra IP» y (3) «Playwright aunque fuera HTTP plano»**: quitados. Quedan (2) reintento con pausa de 10 s en la misma IP (solo para errores de red y 5xx, nunca para 202/403/429/503) y (4) aparcar el SKU.
- **`PROXY_URL_TEMPLATE`**: no se usa. `lib/proxy.ts` deja la IP fija.
- **Concurrencia 8 en Ocado**: 1 (norma 2 «peticiones en serie»; AGENTS.md §5.7 dice que a 30 páginas cada 3 min ya nos frenaban).
- **Killswitch a las 3 respuestas**: al primer 202/403/429/503 o página de reto (norma 3 «para ese súper y no insiste»).

## Decisiones tomadas

- Todo en el proyecto **catálogo** (`xmkwfrfxyvwhpbupmrpp`), donde ya están `ops.crawl_plan` y `pg_cron`.
- El SQL está en `supabase/sql/precios_capa.sql` y **no se ha aplicado**: la base es compartida y en vivo (AGENTS.md §6.4) y vigila el Disk IO. Es idempotente y no destructivo; aplicarlo tras revisarlo.
- Cola propia `ops.price_jobs` + RPC `pw_*` (security definer, solo `service_role`) en vez de exponer el esquema `ops` por PostgREST.
- Bloqueos en `ops.host_locks` (el worker no tiene filas en `crawl_plan`) y además `crawl_plan.locked_until` donde `host` coincida (columna `host` añadida).
- UA: el del encargo (`NosFalta/0.1 …`). AGENTS.md norma 2 usa otro; los dos son identificados. Si Eric prefiere el de AGENTS, se cambia en `lib/ua.ts`. **Ojo: `https://nosfalta.es/bot` tiene que existir** y explicar quiénes somos y cómo pedirnos que paremos.
- robots.txt con 401/403/429/5xx = host bloqueado (no «todo permitido» como dice el RFC para 4xx): si nos niegan el robots, es un bloqueo.
- Ritmo: 1 s por defecto, 1,5 s Aktios, 3 s Ocado (el lector actual de Ocado usa 3 s y funciona).
- Precios leídos de la web: `status = 'published'`, `confidence = 3`, una fila por cadena/EAN/día (upsert). La regla de «2 reportes ±2 %» es solo para tickets.
- Columnas extra en `prices`: `created_at` (para la antigüedad en horas) y `name`.
- Tickets: `reporter` = id anónimo guardado en el móvil (`localStorage`), porque el proyecto catálogo no comparte login con el proyecto app. Límite: alguien con dos móviles cuenta como dos. Mejorable cuando haya un solo login (servidor propio).
- `receipt_hash` único por ticket: el mismo ticket desde otro móvil tampoco cuenta dos veces.
- Parser de tickets en `web/receipt.js` (JS del navegador, sin compilar) en vez de `parsers/receipt.ts`; los tests de Node lo importan igual.
- Ocultar tarjeta/socio solo en líneas con TARJETA/VISA/SOCIO/CLIENTE… o con grupos de 4 cifras, para no romper los EAN de producto.
- Lista de 8.000 SKU: tope por cadena; los sitemaps de producto no dicen la categoría, así que la prioridad de alimentación se hará al emparejar con `c_items` (pendiente).
- Fase 6, aviso «actualizado hace X h» en la app: no se toca `index.html` todavía (zona compartida con Codex). La vista `prices_fresh` ya da `age_h` y `stale` (>72 h).
- Tests contra fixtures **sintéticos** (no había `fixtures/` en el repo y desde aquí no hay red hacia los súpers).

## Alternativas para las cadenas apagadas

1. **Pedir permiso / feed** (Consum, BM, Carrefour, Eroski). Para un proyecto de FP con iFest suelen responder. Texto base:
   «Somos alumnos de Monlau (Barcelona) y hacemos Nos Falta, una app de lista de la compra compartida para iFest/FP Empren.
   ¿Nos permitiríais leer los precios públicos de vuestra tienda online a ritmo bajo, o tenéis un feed de productos?»
2. **Tickets** de los usuarios (fase 2, ya hecho).
3. **Open Prices** (función `openprices` existente).
4. **Folletos** cuando la cadena los publique en PDF (como Lidl).
