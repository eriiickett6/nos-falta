# PROGRESS

Peticiones reales a los súpers: **0**. El entorno de desarrollo no tiene red hacia esas webs, así que todo se ha probado
con fixtures sintéticos y un Postgres en memoria. Las cifras de 200/202/403 saldrán del primer arranque en el VPS (`ops.crawl_health`).

| Fase | Estado | Peticiones | 200/202/403 | Notas |
|---|---|---|---|---|
| 0 Andamiaje | Hecha | 0 | – | robots, limitador, killswitch, db, salud. Tests verdes (robots allow/disallow, ≤1 req/s, job claim→fetch→push). |
| 1 Aktios | Código hecho, sin verificar | 0 | – | Parser contra fixture. AGENTS.md (04/12) dice que la ficha llega vacía y el precio va por `/api/` (prohibida): si se confirma, estas 3 cadenas dan 0 precios y hace falta su permiso. |
| 2 Tickets | Hecha | – | – | OCR en el móvil, revisión obligatoria, dedupe, publicación ±2 %, votos → suspect. Probado en SQL real. Faltan tickets reales en `fixtures/`. |
| 3 Ocado | Hecha en versión educada | 0 | – | JSON-LD + EAN. Sin rotación de IP; al primer 202 para 6 h. «Tasa de 202 < 20 %» no aplica: el objetivo es 0 % yendo despacio. |
| 4 Cloudflare | No se hace | 0 | – | Carrefour, MAS y Familia apagadas (saltar el reto va contra la norma 1). |
| 5 Eroski | No se hace | 0 | – | reCAPTCHA y 403 al robots.txt → apagada. |
| 6 Salud | Hecha (sin la parte de index.html) | – | – | `ops.crawl_health`, `prices_fresh` (age_h, stale >72 h), docker-compose con reinicio y 512 MB. |

## Cadenas que quedan en pie

| Cadena | Vía | Tasa de éxito |
|---|---|---|
| Alcampo | HTML + JSON-LD, 1 ficha / 3 s, para si hay 202 | sin medir (el lector actual de Supabase ya funciona así) |
| Bonpreu | igual | sin medir |
| Consum, BM, Masymas | HTML, 1 / 1,5 s | sin medir; probable 0 % si la ficha sigue vacía |
| Carrefour, MAS, Familia, Eroski | apagadas | – (tickets, Open Prices o permiso) |
| Todas | Tickets de usuarios | lista para usar cuando se aplique el SQL |
