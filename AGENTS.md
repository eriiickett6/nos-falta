# Nos Falta: guía para trabajar en el proyecto (personas e IAs)

Este archivo es la "memoria" del proyecto. Explica cómo está hecho todo, cómo se hace cada tarea y qué normas hay que respetar.
Cualquier IA (Claude, Codex, Cursor, Copilot, etc.) o persona que trabaje aquí debe **leerlo entero antes de tocar nada**.
Si cambias cómo funciona algo, **actualiza este archivo en el mismo commit**.

---

## 1. Qué es

App web (PWA) de lista de la compra compartida para pisos y familias, con precios reales de supermercados españoles.
Proyecto de emprendeduría (iFest · FP Empren) de Aleix, Marc y Eric.

- Web publicada: **https://nosfalta.vibesgoagency.com** (VPS de Eric; copia la rama `main` cada 10 min). La antigua https://eriiickett6.github.io/nos-falta/ redirige allí.
- **Casa de ejemplo para presentaciones:** https://nosfalta.vibesgoagency.com/?demo (también `?demo#lista`, `?demo#comparar`, `?demo#familia`…). Abre la casa «Piso de Gràcia» (código `DEMOCASA`, 4 personas, un mes de compras reales del catálogo) sin cuenta ni tutorial. No se puede cambiar nada: la app no envía cambios (`isDemo()`, `demoNo()`) y la base de datos los rechaza (columna `households.demo` + disparador `demo_ro`, error `demo_solo_lectura`). Se rehace cada noche a las 05:07 con `servidor/demo/actualizar.sh`. Las cuatro personas de la demo tienen foto (`img/demo/*.jpg`, caras hechas por IA, no son personas reales).
- **Desde el 17/12/2026 todo (base de datos, login, funciones) está en el VPS, no en Supabase.** Ver `docs/MIGRACION.md` §0 y `servidor/README.md`.
- Todo se hace en GitHub. **Wix ya no se usa: no hacer cambios ni darle soporte** (la carpeta `dist/` es de Wix y se puede borrar).
- Idioma: todo en **español** (textos de la app, comentarios del código, commits y respuestas al usuario).

## 2. Normas que no se pueden saltar

1. **Respetar robots.txt** de cada web. Si una web bloquea, se para; nunca se intenta saltar un bloqueo (ni cambiar de IP, ni otro User-Agent, ni proxies).
2. User-Agent siempre identificado: `Mozilla/5.0 (compatible; NosFaltaBot/0.1; proyecto escolar)`. Peticiones en serie y con pausa (≥ 0,4–1,5 s).
3. Si una web responde 202/403/429/503 o un reto anti-bots, el lector para ese súper y no insiste.
4. **No usar la cuenta personal de Mercadona** ni ninguna cuenta del usuario para leer datos.
5. **El email del usuario es privado**: nunca enviarlo a servicios externos ni escribirlo en el repo.
6. **Nada secreto en el repo ni en las páginas.** El token de las funciones (`import_token`) solo vive en la tabla `import_config` de Supabase. La clave `anon` del `index.html` es pública a propósito (es correcto). El resto de claves solo están en `~/nosfalta/.env` del VPS.
7. El catálogo solo guarda: **comida, bebida, higiene, limpieza, bebé y mascotas**. El resto (electrónica, ropa, bricolaje, juguetes, deporte, muebles…) se marca `excluded = true`.
8. **SQL destructivo** (`drop`, `delete`, `truncate`, `update` masivo): pensarlo dos veces y avisar al usuario. Supabase le pide confirmación; si no contesta, no se aplica nada.
9. No guardar datos personales de usuarios fuera de Supabase.
10. **Cada cambio de base de datos, funciones, lectores, mapas o conexión se apunta el mismo día en `docs/MIGRACION.md`** (registro de cambios + lista para cuando pasemos a nuestro servidor). Si no está apuntado, al migrar fallará.

## 3. Arquitectura

```
Navegador (index.html, vanilla JS, sin build)
  ├─ sb  → https://nosfalta.vibesgoagency.com/api/app  → db-app  (casas, listas, gastos, usuarios, zona)
  └─ sbC → https://nosfalta.vibesgoagency.com/api/cat  → db-cat  (productos y precios de los súpers)

VPS (Docker, ~/nosfalta): Nginx → gw → PostgREST / GoTrue / edge-runtime → Postgres 17 (imagen de Supabase)
(Antes eran los proyectos Supabase jdaheyiupovupwzkmmvl y xmkwfrfxyvwhpbupmrpp; ahora solo son copia de seguridad.)

Base del catálogo (db-cat)
  ├─ Edge functions (Deno) en supabase/functions/*  → leen las webs de los súpers
  ├─ pg_cron: catalogo-tick (cada minuto) → ops.tick() → lee ops.crawl_plan → ops.call_fn(fn, body) con pg_net
  └─ Vistas materializadas para que la búsqueda sea instantánea
```

### Archivos del repo

| Ruta | Qué es |
|---|---|
| `index.html` | Toda la app (HTML + CSS + JS en un solo archivo, sin compilar). |
| `sw.js` | Service worker: guarda la app para abrir sin internet. Sube `V` si cambia la lista de archivos base. |
| `privacidad.html`, `manifest.webmanifest`, `img/` | Página de privacidad, PWA e imágenes. |
| `nutri/<0-255>.json`, `nutri/LEEME.md` | Nota nutricional de cada producto (1-100). No se editan a mano: los escribe `scripts/nutri/`. |
| `scripts/nutri/` | Cómo se leen, comprueban y calculan las notas (`README.md`). No se publica en la web. |
| `supabase/functions/<nombre>/index.ts` | Código de cada edge function (copia de lo desplegado). |
| `supabase/sql/*.sql` + `supabase/sql/README.md` | SQL y notas de las funciones de la base de datos. |
| `memoria/` | Material de la memoria del proyecto. |
| `dist/` | Restos de Wix. No usar. |

### Frontend (index.html)

- Vanilla JS. Helper `h(tag, attrs, ...hijos)` para crear nodos; `$()` = querySelector.
- `tfetch`: fetch con timeout de 12 s, usado por los dos clientes de Supabase.
- Cola offline: los cambios de la casa se guardan en el móvil y se envían al volver la conexión.
- Búsqueda: caché `SCACHE` (60 entradas por término + súpers), debounce 180 ms, texto "Añadir «…»" al instante.
- Llamadas al catálogo (`sbC.rpc`): `search_groups`, `c_list2`, `c_list_folleto`, `c_item`, `c_like`, `c_tree`, `c_store_stats`, `c_offers`, `c_drops`, `c_hist`, `compare_groups`, `group_detail`, `compare_citems`, `c_items_by_ids`, `c_mark_hot`, `c_saving_ref`, `home_stats`.
- Llamadas a la app (`sb.rpc`): `near_get`, `near_save`, `hh_watch_list`, `hh_savings`, `product_prices`, `compare_prices`, `catalog_stats` y las `hh_*` de la casa.
- Probar que el JS no tiene errores de sintaxis antes de publicar:
  ```bash
  node -e "const s=require('fs').readFileSync('index.html','utf8');for(const x of s.matchAll(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g)){new Function(x[1])}console.log('ok')"
  ```

## 4. Base de datos del catálogo (xmkwfrfxyvwhpbupmrpp)

### Tablas principales

- `c_items`: un producto de un súper (`store`, `ext_id` únicos juntos). Campos clave: `name`, `brand`, `size_label`, `net_qty`, `net_unit` (kg/l/ud), `price`, `unit_price` + `unit`, `old_price`, `promo_text` (2x1, "2ª unidad al 50%", "Con Lidl Plus"…), `promo_until`, `cat_id`, `excluded`, `active`, `ean`, `price_src` (`web` / `openprices` / `folleto`), `price_date`, `fl_*` (oferta del folleto).
  Columnas calculadas: `nname` (nombre normalizado), `deal` (`rebaja` / `multi`), `deal_old`.
- `c_queue`: cola de fichas por leer (`status`: new / done / gone / error, `prio`).
- `c_cats` (árbol común de categorías) y `c_store_cats` (categoría del súper → la nuestra).
- `c_matches`: parejas del mismo producto entre súpers (`strict` = casi idéntico).
- `c_price_hist`: un precio por producto y día (gráfica de historial y bajadas de precio).
- `product_groups` (con `kw` = palabras clave, p. ej. pienso/perro/gato para mascotas).
- `c_flyer_pages`, `c_flyer_offers`: folletos de Lidl (ver §6).
- `import_config`: configuración (clave/valor). Aquí está `import_token` (secreto) y los cursores de las funciones.
- `ops.crawl_plan`: qué función se llama, con qué `body`, cada cuántos minutos (`every_min`, `at_min`), `active`.

### Vistas materializadas (búsqueda rápida)

| Vista | Para qué | Se refresca |
|---|---|---|
| `c_mcount` | nº de parejas de cada producto | diario |
| `c_group_stats` | `search_groups` en < 10 ms | cada hora |
| `c_offers_cmp` | comparador (`compare_groups`, `group_detail`) | cada hora |
| `c_cat_counts` | árbol de categorías (`c_tree`) | cada hora |
| `c_store_stats_mv` | nº de productos de cada súper (`c_store_stats`) | cada hora |
| `c_drops_mv` | bajadas de precio | cada 3 h |

Si creas una vista materializada nueva que lea el navegador: `grant select … to anon, authenticated` (las funciones no son SECURITY DEFINER).

### Cron (pg_cron)

- `catalogo-tick` cada minuto → `ops.tick()` → ejecuta lo que toque de `ops.crawl_plan`.
- `catalogo-emparejar` (:17 cada 3 h desde el 02/12/2026; antes cada hora) → `c_refresh_light()` + refresco de vistas.
- `estadisticas-supers` (:47 cada hora) → `c_store_stats_mv` (cuántos productos tiene cada súper) y `c_list_cache_refresh()` (primera página ya calculada de cada súper; si cambias las columnas de `c_list2`, recalcúlala).
- `catalogo-emparejar-diario` (01:07) → `c_refresh()` completo + `c_mcount`.
- **Disk IO**: el proyecto del catálogo es pequeño y el 02/12/2026 Supabase avisó de que gastaba su presupuesto de disco. Cuando se agota, las consultas van lentas y la app dice «No se han podido cargar los productos». No añadir trabajos programados frecuentes ni lectores nuevos sin mirar antes el gasto. Los productos iguales no se reescriben (trigger `c_items_zz_noop`, 20 h) y el historial solo guarda cambios de precio o una línea por semana (`c_price_hist_same`): un lector puede hacer upsert siempre, pero el `select()` de vuelta no trae las filas que no cambiaron.
- `bajadas-de-precio` (cada 6 h desde el 02/12/2026), `calentar-busqueda` (cada 10 min, `pg_prewarm`).

### Búsqueda: reglas de precisión

- Se busca por palabra entera al principio (`'\m' || término`), no por trozos: "pollo" no encuentra "repollo".
- Primero los resultados donde la palabra está completa (`término(s|es)?\M`).
- Mascotas, higiene y limpieza van al final **salvo** que la búsqueda los pida (pienso, gato, champú, detergente…). Así "pollo" no saca comida de gato.
- `c_list2` usa SQL dinámico (`format` + `EXECUTE … USING`) para que use el índice trigram. No volver a un `where ($1 is null or …)`: era 80 veces más lento.

## 5. Cómo se hace cada cosa

### 5.1 Desplegar una edge function

1. Editar `supabase/functions/<nombre>/index.ts`.
2. Comprobar que compila: `npx -y esbuild supabase/functions/<nombre>/index.ts --format=esm --platform=neutral --outfile=/tmp/x.js`
3. Desplegar en el VPS: `~/nosfalta/scripts/desplegar_funciones.sh` (copia `supabase/functions` de `main` y reinicia los edge-runtime). Ya no se despliega en Supabase (cada función comprueba ella misma la cabecera `x-import-token` contra `import_config.import_token`).
   - Las funciones del catálogo van en `~/nosfalta/functions-cat/`, las de la app (`near`, `auth-signup`) en `~/nosfalta/functions-app/`.
4. Probarla desde SQL en el VPS (`docker compose exec db-cat psql -U postgres`; pg_net, asíncrono):
   ```sql
   select ops.call_fn('<nombre>', '{"action":"..."}'::jsonb, 140000);   -- devuelve un id
   select status_code, left(content, 2000) from net._http_response where id = <id>;  -- tarda 1-2 min en aparecer
   ```
5. Commit del código en el repo (lo desplegado y lo del repo tienen que coincidir).

Límites: ~150 s por llamada y memoria limitada (`WORKER_RESOURCE_LIMIT`). Trocear el trabajo (n productos o páginas por llamada) y guardar el cursor en `import_config` o en `c_queue`.

### 5.2 Programar una tarea periódica

```sql
insert into ops.crawl_plan (name, fn, body, every_min, at_min, active)
values ('nombre-unico', 'catalog-xxx', '{"action":"crawl","n":40}', 2, 0, true);
```
Desactivar: `update ops.crawl_plan set active = false where name = '…';`

### 5.3 Añadir un supermercado nuevo

1. Mirar su `robots.txt` y si tiene sitemap de productos. Si robots.txt bloquea las fichas, **no se hace** (buscar datos abiertos: Open Prices, datasets públicos).
2. Si sus fichas tienen JSON-LD de schema.org, añadirlo a `catalog-web` (configuración por súper). Si no, crear `catalog-<súper>` siguiendo `catalog-dia` como plantilla: acción `seed` (sitemap → `c_queue`) y acción `crawl` (lee n fichas → `c_items` + `c_price_hist`).
3. Mapear sus categorías a `c_cats` (`c_store_cats` o una función `c_<súper>_cat`). Marcar `excluded` lo que no sea comida, bebida, higiene, limpieza, bebé o mascotas.
4. Añadir las filas a `ops.crawl_plan` (seed diario + crawl cada pocos minutos).
5. En `index.html`: nombre, logo y web del súper (`SURL`, `kName`, `slogo`).
6. Al día siguiente, `c_refresh()` lo empareja con los demás.

### 5.4 Promos de varias unidades (2x1, 2ª unidad al 50%…)

- Función `promoOf(texto)` en cada lector: devuelve `2x1`, `3x2`, `2ª unidad al 50%`, `2ª unidad gratis`, `3 por 5,00 €`… o null.
- **Regla de precio**: con una promo de varias unidades, `price` = lo que cuesta **una** unidad (el precio tachado), `old_price` = null y `promo_text` = la promo. Nunca guardar como precio el de la 2ª unidad. La app calcula el precio medio llevando varias (`promoAvg`).
- **Lidl, web (API de cuadrícula)**: el precio completo está en `regionsPrices[*].currentPrice` (tachado, `discount.discountText` = "-50% 2a ud.", fechas). Si la oferta es **solo con Lidl Plus**, está en `regionsPrices[*].currentLidlPlusPrice` (`price` + `highlightText` = "-50% 2a ud."). `x.price` y `x.lidlPlus` son resúmenes que a veces no traen ni el texto ni el tachado: solo de reserva. Si falta el tachado, el precio de una unidad se saca del %. Resultado correcto del jamón Realvalle: `price` 2,29 €, `promo_text` "2ª unidad al 50% con Lidl Plus".
- **Lidl, folleto PDF**: en grande va el precio de la 2ª unidad ("2ª ud 1.15") y en pequeño "1 ud 2.29" (en catalán "2a u." / "1 u."). Eso no es un precio de antes: el precio es el de "1 ud" y la promo va en `promo_text`. La cuenta que lo comprueba: con "1 ud 19,08 €/kg / 2 uds 14,33 €/kg" y 120 g, el precio grande = 2 × 1,72 − 2,29 = 1,15 €.
- Fallos de este tipo los vio Eric a ojo dos veces (26 y 27/11/2026): antes de dar por buena una tienda nueva o un cambio en un lector, comparar a mano 5-10 productos con promo contra su web.

### 5.4b Cuándo una rebaja es "real" (trigger `c_items_deal`)

- `deal = 'multi'` solo si `promo_text` es una promo de varias unidades (2x1, "2ª unidad…", "3 por…"). "Con Lidl Plus" no es multi.
- `deal = 'rebaja'` si el precio tachado es creíble: `c_ref30` (el precio más bajo de los 30 días antes del último cambio, según nuestro `c_price_hist`) es mayor que el precio actual.
- Excepción Lidl: si la oferta tiene fecha de fin (`promo_until`) y nuestro historial tiene menos de 30 días sin otro precio, nos fiamos del tachado de Lidl. Por ley el tachado es el precio más bajo de los 30 días anteriores.
- En otros súpers (Froiz, Ahorramas…) hay cientos de tachados permanentes: ahí no nos fiamos sin historial.

### 5.5 Lidl

- Lista: sitemap `https://www.lidl.es/p/export/ES/es/product_sitemap.xml.gz` (acción `seed`, 4 veces al día).
- Datos: API de cuadrícula `https://www.lidl.es/p/api/gridboxes/ES/es?erpNumbers=id1,id2,…` (20 por petición, 1,2 s de pausa). Acción `grid` de `catalog-lidl`.
- Productos "En tienda" sin precio online: Lidl no da precio. No inventarlo. Si Lidl Plus da precio, se usa con `promo_text = 'Con Lidl Plus'`.
- No existe API de precios por tienda o región: `regionsPrices` hoy trae el mismo precio para toda España.

### 5.6 Folletos de Lidl (PDF)

Función `catalog-folleto`, acción `auto` cada 20 min (`crawl_plan` `folletos-lidl`):
1. Lee la página de folletos de lidl.es y saca los `folleto-alimentacion-…/ar/0` (edición nacional).
2. Metadatos y PDF: `https://endpoints.leaflets.schwarz/v4/flyer?flyer_identifier=<id>` → `pdfUrl`.
3. `ingest`: 9 páginas por llamada con `npm:unpdf`; guarda cada trozo de texto con su posición en `c_flyer_pages`. El total de páginas va en `import_config.fl_pages_<id>`.
4. `parse`: une texto en líneas y bloques, empareja cada bloque con su precio grande, primero por la cuenta tamaño × €/kg = precio (`how = 'cuenta'`) y si no por cercanía (`'cerca'`), y saca el precio tachado, el %, Lidl Plus y las fechas de la página → `c_flyer_offers`.
5. `c_flyer_match`: une cada oferta con su producto. Pide similitud trigram ≥ 0,45, tamaño ±10 %, que coincidan las palabras que cambian el producto (`c_kw_ok`: zero, gran, mini, light, reserva, crianza…) y que el precio del folleto no pase de 1,5 veces el de la web.
   Las promos de 2ª unidad del folleto se guardan en `c_flyer_offers.promo_text` → `c_items.fl_promo`.
6. `c_flyer_apply('lidl')`: copia la oferta a `c_items.fl_*`. Si la web no tiene precio, usa el del folleto mientras dura (`price_src = 'folleto'`) y lo quita al acabar.
La app enseña "Folleto, desde el 27 nov · 1,29 € con Lidl Plus" (`flTxt` en index.html).

El filtro «Ofertas del folleto» aparece en el catálogo de Lidl. `c_list_folleto` selecciona las ofertas vigentes o próximas antes de paginar, también si el producto carece de precio online. La búsqueda y las categorías acotan los resultados, y los criterios de precio y descuento usan el importe del folleto. El importe anunciado se muestra junto a su fecha. Al añadir el producto a la lista se usa el precio online si está disponible. Claude debe aplicar `supabase/sql/catalogo_filtro_folleto.sql` en **catálogo** antes de publicar la app.

### 5.7 Otras fuentes

- **Mercadona**: dataset abierto de datania en Hugging Face (MIT). Su API bloquea robots, así que no se usa.
  Mercadona a veces quita del nombre visible la variedad que sí está en la URL (ej. su havarti se llama "Queso lonchas cremoso de vaca Hacendado"). `withVariety` añade entre paréntesis las variedades de una lista fija (havarti, emmental, gouda…) que salen en la URL y no en el nombre. Para que se encuentre otra variedad, añádela a `VARIEDADES`.
- **Open Prices** (Open Food Facts): `openprices` acción `fill`. Sirve de poco en Lidl (unos 90 precios).
- **Ocado** (Bonpreu/Esclat, Alcampo): `catalog-ocado`. Su robots.txt solo bloquea login, carrito, pago y (Bonpreu) `/api/`.
  1. `seed`: categorías hoja del sitemap (`cat:<id>`, prioridad 9). Las de primer nivel que no son comida (juguetes, bricolaje, libros, «per a la llar»…) o están duplicadas (campañas, folletos) quedan en `skip` (lista `SKIP`).
  2. `seedp` con `part` 1, 2, 3…: fichas del sitemap de productos (`p:<id>`, prioridad 1), una parte por llamada, porque todas juntas pasan del límite de CPU.
  3. `crawl`: primero las categorías (cada página trae hasta 30 productos con precio); después las fichas sueltas, saltándose sin pedirlas las de productos ya leídos hoy.
  Hasta el 01/12/2026 no estaba programado ni desplegado en el proyecto del catálogo: por eso Alcampo tenía 82 productos.
  **Alcampo frena a los robots rápidos** (responde HTTP 202 con su página anti-bots). Bonpreu igual. El lector va muy despacio (3 páginas cada 10 min desde el 02/12/2026, una cada 3 s, un solo lector por súper; con 30 páginas cada 3 min nos frenaban, con 3 cada 15 min no) y, si recibe 202/403/429/503, para y no vuelve hasta 6 h después (`import_config.ocado_pausa_<súper>`). No subir la velocidad ni añadir lectores sin que Eric lo pida, y siempre en pasos pequeños.
  Orden de lectura: primero lo básico de la compra (leche, huevos, pan, fruta, carne, pescado, limpieza, bebé…: `prio` 10, regex `BASIC`), luego el resto de categorías (9) y al final las fichas sueltas (1). `seed`/`seedp` ya no reinician lo leído (`ignoreDuplicates`); cuando la cola se vacía, las categorías leídas hace más de 3 días vuelven a «new».
- **Condis**: sus URLs llevan «%» sin codificar («70%cacao»). Hay que mandarlo como `%25` o responde HTTP 400.
- **Dia**: si un producto se retira, su URL devuelve el listado de la categoría (`plp-front` / `ItemList`). Eso es `gone`, no un error.
- **Lidl «solo en tienda»**: los productos a la venta sin precio online tienen `store_only = true` y salen en el catálogo como «Precio solo en tienda». No hay fuente pública de esos precios: la app Lidl Plus pide sesión y no se usa.
- **Gadis**: `catalog-scan` solo detecta cambios por categoría y nunca escribe precios.

### 5.8 Cambiar la app y publicar

1. Editar `index.html` (o `sw.js` / `privacidad.html`).
2. Probar la sintaxis (comando de §3).
3. `git commit` + `git push` a `main`. El VPS lo publica en 10 minutos como mucho (`servidor/scripts/publicar_web.sh`).
4. Si cambian los archivos base del service worker, subir `V` en `sw.js`.

## 6. Cómo trabajar varias IAs a la vez

**Las IAs se hablan por `TABLON.md`** (mensajes con fecha, quién y para quién). Léelo al empezar cada sesión.

**Claude supervisa (lo pidió Eric):** al empezar cada sesión, Claude hace `git fetch`, mira las ramas y PR nuevos de Codex u otras IAs, comprueba que no rompen nada (sintaxis, choques con cambios recientes, SQL que haya que aplicar) y deja en el tablón qué ha revisado, qué ha cambiado al juntarlo y qué falta.

1. **Una tarea = una rama**: `git switch -c <ia>/<tarea>` (ej. `codex/filtro-folleto`). Merge a `main` cuando funcione.
2. **Reservar la tarea** en la tabla de §7: poner tu nombre en "Quién" en un commit pequeño antes de empezar.
3. **No tocar a la vez la misma zona.** Zonas que chocan fácilmente:
   - `index.html`: un solo archivo grande. Cambios pequeños y en funciones distintas; hacer `git pull --rebase` antes de empezar y antes de publicar.
   - Una misma edge function: solo una IA a la vez.
   - Funciones SQL compartidas (`c_list2`, `search_groups`, `c_refresh`): una IA a la vez y probar la velocidad (`explain analyze`) antes y después.
4. **Base de datos compartida en vivo**: no hay entorno de pruebas. Probar con `select`, crear objetos nuevos con nombre nuevo y no borrar nada de otro.
5. Toda función, tabla o cron nueva se documenta aquí o en `supabase/sql/README.md`.
6. Commits en español explicando el *porqué*.

## 7. Tareas abiertas

| Tarea | Detalle | Quién |
|---|---|---|
| Filtro "Ofertas del folleto" | Chip en el catálogo de Lidl con `fl_price is not null`, también las que empiezan después | Codex |
| Calidad del folleto | Rechazar parejas con tamaño distinto o precio ×2 frente a la web; saltar no-comida | |
| Precio "Solo en tienda" | Mostrar productos de Lidl sin precio online como "Precio solo en tienda" en vez de ocultarlos | |
| Limpieza SQL (pide confirmación) | Borrar `export_ddl` / `export_rows` (proyecto app), `ops.mudanza*` / `ddl_aplicar` (catálogo), las tablas viejas del catálogo en el proyecto app y la función de pruebas `lidl-debug` | |
| Borrar `dist/` | Restos de Wix | |
| RGPD | Botón "Borrar mi cuenta" | |
| Lista de mejoras | Ver el documento "Nos Falta — lista de mejoras" (fases) | |
| Auditoría de la web | [Informe y propuesta de mejoras](memoria/auditoria-web.md), pendientes de revisión con Claude y Eric | Codex |
| Folleto digital (idea 10 del estudio de competencia) | Guardada: NO hacer de momento, lo decide Eric | |
| Más cadenas (Carrefour, Consum, Eroski, BM, Covirán, Spar) | Despacio, como Ocado/Bonpreu/Alcampo: robots.txt, sitemap, lectores lentos, sin saltarse bloqueos y vigilando el Disk IO | Claude |
| Revisar avisos de «precio mal» | Tabla `price_reports` (proyecto app), columna `done` | |
| Ajustes visuales de productos | Centrar el signo «+» y ocultar la barra de las fichas sin impedir su desplazamiento | Codex |

## Ramas
- `main`: lo que se publica. **Solo lo tocan Eric y Claude.** Codex nunca sube a `main`.
- `desarrollo`: pruebas de Claude y Codex antes de publicar.
- `desarrollochatdiseño`: diseño alternativo de Codex.
| Indicador de posición en las fichas | Mostrar tres puntos durante el desplazamiento vertical de productos y grupos | Codex |

## Idiomas (castellano, català, euskara, galego, English) — desde el 02/12/2026; inglés desde el 18/12/2026
- La app se escribe en castellano. `i18n.js` (se carga en la cabecera de `index.html` y `privacidad.html`) traduce en pantalla: un observador cambia los textos al aparecer, así que **no hace falta tocar cada `h(...)`**.
- Idioma: `localStorage['nf-lang']`, si no el del móvil, si no castellano. Se elige en Casa y gastos → Tu cuenta (fila «Idioma»), en el menú lateral (botón con el globo) y en la bienvenida. También se guarda en la cuenta (`user_metadata.lang`). Al cambiarlo se recarga la página.
- **Texto nuevo en la app** → añadir su traducción en `i18n/fuentes/ui*.py` (`'texto en castellano': ('català', 'euskara', 'galego', 'English')`, **cuatro** traducciones) y ejecutar `python3 i18n/build.py`, que regenera `i18n.js`, `i18n/ui.json` e `i18n/glosario.json`. No editar `i18n.js` a mano.
  - Los textos que se juntan con datos («Comprado por » + nombre) se traducen como trozo: la clave termina o empieza en espacio o signo. En euskera se usa la forma «Erosle: Ana» para no depender del orden de palabras.
  - Plurales: `pl(n,'producto','productos')` ya traduce las palabras.
  - Fechas, números y euros usan `LOC` (es-ES, ca-ES, eu-ES, gl-ES, en-GB), no `'es-ES'`.
  - **Inglés:** el orden de las palabras cambia («Faltan 2 de 8 precios» → «Missing 2 of 8 prices»). Para los trocitos sueltos que van entre datos se usa `enW(' de ',' of ')` en `index.html` (devuelve el inglés solo si el idioma es inglés). No añadir `' de '` o `' en '` sueltos a `ui*.py`: el observador los cambiaría también dentro de los nombres de producto.
- **Nombres de productos**: en inglés **no se traducen** (se dejan como en el súper; palabra a palabra quedaría «Milk whole»). En el resto, `PN(nombre, súper)` los traduce con el glosario (`i18n/fuentes/glos_es.py` castellano→los otros tres, `glos_ca.py` catalán→castellano). Palabra a palabra, las MARCAS EN MAYÚSCULAS no se tocan, Bonpreu se trata como catalán. Es aproximado (sobre todo en euskera). Al pintar un nombre de producto nuevo, envolverlo en `PN(...)`.
- **Búsqueda en cualquier idioma**: el glosario `glos_es.py` lleva también la palabra en inglés (4.º valor), solo para buscar («milk» → leche). `qx(texto)` manda a `c_list2` «milk|leche|llet|esne|leite» (c_list2 acepta alternativas separadas por `|`), `qes(texto)` manda a `search_groups` y `c_list_folleto` la palabra en castellano.
- Nada de esto pasa por Supabase (salvo el `|` de `c_list2`): los diccionarios son archivos de la web y sirven igual en un servidor propio (`i18n/ui.json`, `i18n/glosario.json`).
- `tl()` es la función de traducir (no `L`, que es la del mapa Leaflet).
- **Pegar o dictar varias cosas** (`splitList` + `addMany`): separa por comas, «y» y «and»; cada trozo se pasa a castellano con `qes()` y `pickGroup()` elige el grupo por palabra entera («pan» → «Pan de…», nunca «Pañuelos»).

## Novedades del 04/12/2026 (rama `mejoras-dic` → `desarrollo` y `main`)
- **Cerca y barato**: en Comparar, minutos andando (4,5 km/h, hasta 2,5 km; si no, km) a la tienda más cercana de cada cadena, con `near_get` vía `nearData(cp)`. Si el más barato queda lejos, «Más cerca: X · N min andando · +Y €».
- **Precio objetivo**: `hh_watch.target` + `hh_watch_target(code,item,target)`. En la ficha, si se vigila: «Avísame si baja de». `drawWatch` marca «Ya a tu precio» y avisa con un toast una vez.
- **Lo de siempre, en oferta** (Inicio): habituales del catálogo (`habGet`, ref `t:'c'`) con rebaja hoy, vía `c_items_by_ids`.
- **Frescos en oferta** (Inicio): `c_offers_fresh(stores,lim)` del catálogo.
- **Marca blanca** (ficha): `c_own(id,stores)` del catálogo; regex de marcas propias en `c_is_own`.
- **Gasto del mes** (Casa y gastos): `hh_spend(code,from,to)` por súper (tickets) y por categoría (lo marcado como comprado).
- **Foto del ticket**: Tesseract.js (jsdelivr, se carga solo al usarlo); el OCR va en el móvil, la foto no se sube. `ticketParse` saca TOTAL y súper.
- **«Este precio está mal»**: `report_price` → tabla `price_reports` (máx. 20 por hora y casa).
- **Despensa** (Mi lista): tabla `pantry` + `hh_pantry_list/set/del`; hay / queda poco, congelado, caducidad; aviso en Inicio si caduca en ≤3 días.
- Textos nuevos en `i18n/fuentes/ui4.py`. La IA solo como ayuda opcional, nunca obligatoria.

### Súpers nuevos: lo que se ha probado (04/12/2026, función temporal `probe-supers`, UA identificado, pausa de 2,5 s)
- **Carrefour**: el sitemap de comida devuelve 403 con reto de Cloudflare. Parado, no insistir.
- **Eroski**: la web devuelve una página de reCAPTCHA. Parado, no insistir.
- **Consum** (9.540 productos en `sitemap_product_es.xml`) y **BM** (8.849): misma plataforma. La ficha llega vacía y el precio sale de `/api/`, que su robots.txt prohíbe. No se lee. Solo valdría con permiso o un acuerdo con ellos.
- **Covirán** y **Spar**: no tienen una tienda online única (son franquicias regionales). Pendiente de ver si alguna región publica catálogo.
- Alternativa legal para todos: precios que la gente sube a Open Prices (función `openprices`) y los tickets de la propia app.

## Panel de admin (04/12/2026)
- Ruta `#admin`, solo visible si `is_app_admin()` (tabla `app_admins` del proyecto app; ahora las 3 cuentas «Eric» #4695, #2319 y #3984). Cada RPC `admin_*` lo vuelve a comprobar con `auth.uid()`.
- Muestra: números de uso, avisos de «precio mal» (`price_reports`, marcar revisado/reabrir, abrir la ficha y la web del súper), estado de lectura de cada súper (`c_store_stats`) y últimas altas.
- Para añadir un admin: `insert into app_admins(user_id) values ('<uuid>')` (pide confirmación a Eric).

## Copia para el VPS de Codex
- `scripts/exportar_bd.sh` (pg_dump, solo lectura). Contraseñas fuera del repo; `copias/` en `.gitignore`. De noche y como mucho una vez al día por el Disk IO.

## Súpers nuevos (04/12/2026) — lector `catalog-nuevos`
- **Añadidos** (precio en la ficha pública, permitido por su robots.txt, comprobado con `probe-supers`):
  - Veritas (supermercado ecológico, ~5.000 productos, JSON-LD + categorías del dataLayer `item_category`).
  - Clarel (droguería de Dia: higiene, limpieza, bebé; ~5.300, JSON-LD). OJO: su JSON-LD pone «Clarel» como marca en todo.
  - La Sirena (congelados, ~1.360, JSON-LD; sin categoría ni peso en la ficha → `c_items_prep` lo mete en congelados por el nombre).
  - SPAR Gran Canaria (`spargc`, spargrancanariaonline.es, Next.js + caché de Apollo en `__NEXT_DATA__`; el sitemap da 5.000). Solo Gran Canaria (REGION 35 y filtro de coordenadas en `near`).
- Plan: un trabajador por súper cada 5 min (La Sirena cada 10), 40 fichas, 1,5 s entre fichas; semilla semanal (miércoles). Si frenan: `pausa_<store>` 24 h.
- App: `stores` (proyecto app), KSTORES/SDOM/CHAIN/BRANDRE/REGION/SURL en `index.html`; `addNewChains()` añade a las casas los súpers nuevos que tengan cerca (una vez).
- `near`: ahora detecta también `shop=chemist` y `shop=frozen_food`; Clarel ya no cuenta como Dia; la caché anterior al 04/12 10:30 UTC se vuelve a pedir.
- **Descartados** (no insistir): Carrefour (Cloudflare 403), Eroski (reCAPTCHA), Caprabo (reto), El Corte Inglés/Hipercor/Supercor (403), Makro (403), Supermercados MAS (403), spar.es (403).
  Consum, BM y Masymas: misma plataforma, precio solo por `/api/` prohibida en robots.txt → hace falta su permiso.
  Sin tienda online propia (solo Glovo/folleto): Alimerka, Lupa, Family Cash, Dialprix, El Jamón, Cash Fresh, Hiperber, Upper, Martín Martín, Covirán.
- Candidatos con precio en ficha no añadidos aún: Arenal (perfumería, JSON-LD + GTIN) — es perfumería, decidir con Eric.

## Etiqueta de las tarjetas (11/12/2026)
- Antes ponía «Igual/Parecido en otro súper» solo porque había emparejados (`c_mcount.nms`), sin mirar precios ni marca: salía en casi todas y no decía la verdad.
- Ahora la rellena `altFill()` en lote con `c_best_alt(ids, súpers de la casa)` (catálogo, ~40 ms):
  - «Igual, más barato en X: p» → casi idéntico **y de la misma marca** y más barato.
  - «Parecido más barato en X: p» → mismo tipo (otra marca o tamaño), comparado por €/kg o €/l.
  - «El más barato de tus súpers» → nada más barato en sus súpers.
  - Sin emparejados en sus súpers → sin etiqueta.
- OJO: `c_matches.strict` NO significa misma marca (empareja Cune con un crianza de Aldi). Para «igual» hace falta marca.

## Marcas en la ficha y en las tarjetas (11/12/2026)
- Ficha: «Y en otros supermercados» en 3 bloques: **La misma marca en otros súpers** → **Marca blanca de cada súper** → **Otras marcas parecidas** (con las pestañas Casi idéntico / Parecido; por defecto Casi idéntico, `nf-cmp2`).
  Si el producto ya es marca blanca: **Marca blanca de cada súper** → **Marcas de fabricante parecidas**.
- `c_own_flags(ids)` (catálogo): `{id: {own, b}}`; `own` = `c_own_of(store, brand, name)` (Clarel: solo el nombre, porque su JSON-LD pone «Clarel» de marca en todo); `b` = `nbrands` (palabras de marca del diccionario `c_brand`). Misma marca = comparten alguna palabra de `nbrands` y no es marca blanca.
- `c_is_own` ampliada: Aldi (le gusto, belbake, casa morando…), Veritas, La Sirena, SPAR, Clarel.
- Tarjetas: `c_best_alt` ahora devuelve `same` (misma marca) y `own` (marca blanca) → «Misma marca, más barata en X» / «Marca blanca más barata en X» / «El más barato de tus súpers».
- `c_items_prep` limpia marcas basura («LocaleField» de SPAR y `&apos;`).

## Rendimiento (11/12/2026)
- Con los 4 súpers nuevos (~150.000 productos en total) la búsqueda en todos los súpers tardaba 2,6 s y anon corta a 3 s → timeouts en c_list2, search_groups y c_best_alt.
- Causa: el filtro `nname ~ '\m(leche|llet…)'` se evaluaba en ~6.000 filas por búsqueda. Ahora c_list2 mira antes `nname like 'x%' or like '% x%'` (índice trigram) y la expresión regular solo para palabras pegadas a un signo («(leche»). Mismos resultados; 87 ms en vez de 2.600 ms.
- Lectores de Veritas, Clarel, La Sirena y SPAR GC a cada 30 min (ya terminaron la primera vuelta).

## Mapa de tiendas (11/12/2026)
- overpass-api.de tiene **bloqueadas para siempre** las IPs de Supabase (la función `near` ya no sirve) y los espejos kumi/private.coffee devuelven error (200 con HTML). No insistir ni buscar otras IPs.
- Navegador: consulta más ligera (sin regex en el servidor: tipos de tienda y filtramos en el navegador), 35 s, ignora páginas de error, 4 servidores.
- Plan bueno: tabla `shops_osm` (proyecto app) rellenada desde el extracto de Geofabrik con `scripts/tiendas_osm.py` (Codex, una vez al mes); `near_get` la usa cuando no hay caché.

## Fotos de perfil (18/12/2026)
- Cada persona puede poner, cambiar o quitar su foto en Familia → su tarjeta de cuenta («Poner foto»). La app la recorta al centro, la deja en 256×256 y la manda en JPEG como `data:image/jpeg;base64,…` (unos 10-25 KB) a `me_photo(p_photo)` (null = quitar). Se guarda en `profiles.photo`.
- Las personas de la casa sin cuenta (como las de la casa de ejemplo) usan `members.photo`, que también acepta `img/demo/<nombre>.jpg`.
- La app pide las fotos aparte con `hh_photos(p_code)` → `{id_de_la_persona: foto}`, solo cuando cambia la gente de la casa (o cada 10 min), y las guarda en el móvil (`nf-cache-ph-<código>`). Así `hh_state`, que se pide cada pocos segundos, no carga imágenes.
- En `index.html`: `av(nombre, id, foto?)` pinta la foto o la inicial; `loadPhotos()`, `photoData()` y `pickPhoto()`.
- SQL: `supabase/sql/fotos_perfil.sql` (comprueba tamaño y formato con `check`).

## Nos Falta Plus, elegir el producto exacto y modo fácil (18/12/2026)
- **Plus (suscripción)**: pantalla `#plus` (`rPlus()`), enlace en el menú lateral y en la tarjeta de cuenta. Todavía **no se cobra**: `PLUS={on:false,price:2.99,year:24.99}` la enseña como «Próximamente». Ventajas en `PLUS_V` (nada que ya fuera gratis; lo gratis está en `PLUS_FREE`). «Avisadme cuando salga» solo se guarda en el móvil (`nf-plus-aviso`).
- **Barra de ahorro**: `plusBar()` compara lo ahorrado este mes (`hh_savings`, `SV.month`) con el precio de Plus. Sale en Inicio (`#plusBarHome`, solo si hay ahorro), en Casa y gastos (`#plusBarFam`), en la hoja «Lo que habéis ahorrado» y en `#plus`. Se pinta desde `rSave()` → `rPlusBars()`.
- **Elegir el producto exacto**: al tocar en la lista algo genérico o escrito a mano se guarda `PICK` (15 min). Lo escrito a mano abre `openPickSearch()` (busca grupos); en la ficha (`openItem`) sale «Elegir este para «…»» → `pickFor()` apunta ese producto con la misma cantidad y quita lo genérico.
- **Modo fácil** (personas mayores): `localStorage nf-facil=1` en ese móvil (se activa en la tarjeta de cuenta; en la demo también con `?demo#facil`). `route()` siempre enseña `#facil` y oculta menús (`body.facil`). Botones grandes `FZ` sin precios → `fzAdd()` (usa `addMany`, así se apunta como genérico); dictar, escribir, «Lo que falta en casa» y «Salir del modo fácil» abajo del todo.

## Ahorra más, presupuesto, modo súper y prueba de Plus (22/12/2026)
- **Ahorra más** (`#ahorro`, Plus): `eqLoad()` pide para cada producto de la lista su precio (`c_items_by_ids`) y las marcas blancas equivalentes (`c_own`) y lo guarda en `EQ`. `eqSwaps()` propone el cambio si es del mismo tipo (`eqWords`: no cruza soluble/molido, zero/normal, sin lactosa…), tamaño parecido (0,65–1,5) y al menos un 5 % más barato por kg/l. «Cambiar» usa `pickFor()`. Tarjeta en Mi lista y Comparar (`ahCheck()`/`ahPaint()`). No usar `c_like` «parecido» para esto: mezcla cosas (huevos → tagliatelle).
- **Comparador**: si un súper no tiene un producto, se usa su marca equivalente de tamaño parecido (`eqAt`, sale con ≈). No cuenta para «cada cosa en su súper más barato» ni para el plan de 2 súpers.
- **Presupuesto del mes** (Plus): `presRow()` en Casa y gastos, aviso en Inicio al llegar al 80 % o si el ritmo se pasa. El límite se guarda en el móvil (`nf-pres-<código>`); pendiente: guardarlo en la casa (base de datos) para que lo vean todos.
- **Modo súper** (`#compra`, gratis): lista en grande por pasillos, filtro por súper, progreso y pantalla encendida (`wakeLock`). Ordenar los pasillos es de Plus (`nf-pasillos-<súper>`).
- **Quién puede usar Plus**: `plusOk()`. Con `PLUS.on=false`, todos. Con `on:true`, quien pague (`ME.profile.plus`, aún no existe en el servidor) o quien esté en los 14 días de prueba (`nf-plus-prueba`). **Antes de cobrar hay que comprobarlo en el servidor**: lo del móvil se puede saltar.
- El código 00000 (ver todos los súpers) sigue funcionando, pero ya no se anuncia en «Mi zona».
- **Antes de publicar**: `python3 scripts/revisar.py`.

## Precios de Lidl y Primaprix (23/12/2026)
- **Lidl publica en su web 226 precios de 777 productos** (medido el 22/12). Lo demás sale de los folletos. `price_src`: `web` · `folleto` (oferta en marcha) · `folleto_normal` (el «antes» del último folleto, con `price_date`; la ficha lo explica) · `openprices`.
- `c_flyer_same(folleto, ficha)`: todas las palabras del folleto tienen que estar en la ficha y como mucho sobra una. **No relajarlo**: con solo parecido (0,45) unía lasaña con pizza y Rexona con Axe. Lo que no casa se crea como producto propio (`fl-…`) si la cuenta tamaño × €/kg cuadra.
- Las revistas de Lidl (`revista-…`) pesan >100 MB: no van por la función; se leen aparte y se cargan con SQL.
- Toda llamada `rpc` de un lector tiene 8 s de límite (rol `authenticator`): mirar siempre `error`, no solo `data`.
- **Primaprix** (`catalog-nuevos`): solo fichas con `lastmod` de los últimos 45 días y `priceValidUntil` sin pasar. La categoría sale de la descripción. Su «precio medio de mercado» no es un precio anterior: no usarlo como tachado.
- **Probado el 22/12**: Open Prices tiene 93 precios de Lidl, 47 de Carrefour, 28 de Eroski y 20 de Consum en toda España (no sirve). Plusfresc: tienda solo por JavaScript. Sorli y Novavenda: sin catálogo con precios. Lupa, Supeco y Froiz: 403. Costco: sin mapa de productos.
- Fotos de **Dia y Froiz**: no dejan enseñarlas en otras webs. `pic(url, clase, categoría, nombre)` pone un dibujo (`emoOf`) si la foto no carga.

## Nota nutricional 1-100 (01/01/2027)
- **Qué ve la gente**: en la ficha (`openItem`), una pastilla junto al precio («71 · Buena»). Al tocarla se abren azúcar, saturada, sal, fibra y proteína, los aditivos y, si la hay, una alternativa del mismo súper con mejor nota que no sea más cara. **En el catálogo no sale nada**: lo decidió Eric. Tampoco debe crecer: tiene que dejar ver los productos de debajo.
- **Datos**: ficheros fijos `nutri/<id % 256>.json` (~9 KB cada uno), que se piden al abrir la ficha (`ntGet`). Ni base de datos ni funciones. Formato en `nutri/LEEME.md`. Al regenerarlos, cambiar `NT_V` en `index.html`.
- **Regla de Eric: que no falle en nada.** Si no se puede confirmar que la tabla es de ese producto exacto, no hay nota. Por eso faltan muchos de Froiz, Aldi y Lidl. Los de Alcampo y Bonpreu los va leyendo `catalog-ocado` (1 de sus 3 páginas por ronda, tabla `c_nutri_raw`); cada pocas semanas hay que recalcular (`scripts/nutri/README.md`). De Yuka no se copia nada: lo prohíben sus condiciones. No rellenar con Open Food Facts (con el mismo código de barras falla 8 puntos o más en un 15 %) ni con «uno parecido».
- Los **aditivos se enseñan, pero no restan**. No usar los nombres ni los logos de Nutri-Score ni de Yuka (marcas registradas), ni dar consejos médicos.
- La nota va atada al nombre del producto (huella, `ntFp`). Si un cambio en los lectores o en `c_items_prep` toca los nombres en masa, las notas desaparecen hasta que se regeneran: `scripts/nutri/README.md`.
- Los productos nuevos no tienen nota hasta que se repite el proceso. «Este dato está mal» deja un aviso en `price_reports` con `[Nutrición 71] …`: la corrección va en `scripts/nutri/datos/manual.json`.
