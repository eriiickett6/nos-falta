# Pasar NOS FALTA a nuestro propio servidor

Qué hay que tocar cuando la base de datos y todo lo demás esté en nuestro servidor, en vez de en Supabase gratis.
**Norma:** cada cambio de base de datos, funciones, lectores, mapas o de cómo se conecta la app se apunta abajo, en «Registro de cambios», el mismo día. Así, al migrar no se olvida nada y no salen fallos.

---

## 0. Estado: migrado al VPS de Eric (17/12/2026)

Todo funciona ahora en el VPS (Contabo, `95.111.245.157`), en la carpeta `~/nosfalta`. Supabase queda como copia de seguridad, con las tareas programadas paradas.

- **Web:** https://nosfalta.vibesgoagency.com (Nginx; se copia sola de `main` cada 10 min con `servidor/scripts/publicar_web.sh`). GitHub Pages redirige allí.
- **API:** `https://nosfalta.vibesgoagency.com/api/app/…` (app) y `/api/cat/…` (catálogo), con las mismas rutas que Supabase (`rest/v1`, `auth/v1`, `functions/v1`). La app usa `supabase-js` igual que antes.
- **Docker** (`servidor/docker-compose.yml`): dos Postgres 17 de Supabase (`db-app`, `db-cat`, separados como antes), GoTrue (login), dos PostgREST, dos edge-runtime (Deno) y un Nginx interno (`gw`).
- **Datos:** copiados con `pg_dump` completos, también `auth.users` con sus contraseñas cifradas (los usuarios entran con la misma contraseña). Los `uid` son los mismos.
- **Claves:** la clave pública (`anon`) está en `index.html` (es pública, como antes). El secreto JWT, la clave `service_role` y la contraseña de Postgres solo están en `~/nosfalta/.env` del VPS (permisos 600). **Nunca al repo.**
- **Tareas:** pg_cron igual que en Supabase (`catalogo-tick`, `estadisticas-supers`, `catalogo-emparejar`, `catalogo-emparejar-diario`, `bajadas-de-precio`). `ops.call_fn` llama a `http://gw:8000/cat/functions/v1/…`. En el crontab del VPS: web cada 10 min, copia diaria (14 días, `~/nosfalta/copias`), tiendas OSM el día 3 de cada mes.
- **Mapa:** `shops_osm` cargada desde Geofabrik (11.080 tiendas de las cadenas, España + Canarias) con `servidor/scripts/tiendas_mensual.sh`. `near_get` usa primero `shops_osm` y solo si no hay tiendas en 10 km la caché vieja. Overpass sigue sin responder también desde el VPS (406): no se usa.
- **Tiempos máximos:** `anon` 5 s, `authenticated` 8 s.
- Cómo se rehace todo desde cero: ver `servidor/README.md`.

## 1. Pendiente (lo marcado [x] ya está hecho en el VPS) para cuando migremos (lista de comprobación)

### Mapa de tiendas (Mi zona)
- [ ] **Overpass:** overpass-api.de tiene bloqueadas para siempre las IPs de Supabase. En nuestro servidor (IP propia) se podría volver a usar, pero lo bueno es **no depender de Overpass**.
- [x] **Tabla `shops_osm`** (ahora en el proyecto app): rellenarla una vez al mes con `scripts/tiendas_osm.py` desde el extracto de Geofabrik (España + Canarias). En el servidor, ponerlo en un cron mensual.
- [x] `near_get(cp)` ya usa `shops_osm` si no hay caché. Al migrar: copiar `shops_osm`, `near_cache` y `pc_geo` (códigos postales de GeoNames).
- [ ] Función `near` (edge function): con IP propia puede volver a preguntar a Overpass. Si no, quitarla.
- [ ] En `index.html`, `fetchShops()` pregunta a Overpass desde el navegador. Cuando `shops_osm` esté llena, se puede quitar esa consulta.
- [x] Atribución obligatoria: «© colaboradores de OpenStreetMap (ODbL)» en el mapa y en `privacidad.html` (Aviso legal → Datos de terceros). La pantalla «Sobre Nos Falta» se quitó el 17/12/2026.

### Base de datos
- [ ] Dos proyectos ahora: **app** (`jdaheyiupovupwzkmmvl`: casas, listas, gastos, despensa, cuentas) y **catálogo** (`xmkwfrfxyvwhpbupmrpp`: productos, precios, emparejados). En nuestro servidor pueden ser una sola base de datos con dos esquemas (`app` y `catalogo`). OJO: `c_items` existe en los dos (en app son tablas viejas: no copiar sus datos).
- [x] Copia: `scripts/exportar_bd.sh` (pg_dump, PostgreSQL 17). Usuario de solo lectura `codex_lectura` en los dos proyectos.
- [x] Extensiones que usamos: `pg_trgm` (búsqueda), `pg_cron` (lectores cada minuto), `pg_net` (llamar a las funciones desde SQL), `unaccent`/`norm_name` (nombres normalizados).
- [ ] **Quitar los parches del plan gratis (Disk IO)** cuando tengamos disco propio:
  - `c_list_cache` + `c_list_cache_refresh()` (primera página precalculada cada hora).
  - Disparadores `c_items_zz_noop` y `c_price_hist_same` (evitan escribir si nada cambia; se pueden dejar, no molestan).
  - Ritmo lento de lectores (`ops.crawl_plan`): en el servidor se puede leer más a menudo, **pero siempre respetando robots.txt y las pausas** (norma 2 de AGENTS.md).
- [x] **Tiempos máximos** de Supabase: `anon` 3 s, `authenticated` 8 s. En nuestro servidor poner algo parecido (5–8 s) para que una consulta lenta no bloquee todo.
- [x] Índices importantes: `c_items_trgm` (gin trigram de `nname`), `c_matches_pkey (a,b)` + `c_matches_b (b)`, `c_items_toks`, `c_queue_pick`.

### Cuentas y seguridad
- [x] Login: ahora Supabase Auth (email). Al migrar: o seguimos con Supabase solo para el login, o pasamos a otro (Keycloak, Authentik, GoTrue propio). Hay que migrar `auth.users` y que los `uid` sigan siendo los mismos (`profiles`, `members`, `app_admins` dependen de ellos).
- [x] Las funciones `hh_*` comprueban la casa con el código de invitación (`hh_id(p_code)`); las `admin_*` con `auth.uid()` en `app_admins`. Mantener `security definer` y los `grant` a anon/authenticated.
- [ ] `import_token` (tabla `import_config` del catálogo): token de las funciones de lectura. Al migrar, pasarlo a una variable de entorno del servidor. **Nunca al repo** (es público).
- [ ] Panel de admin (`#admin`): cuentas en `app_admins` (ahora las 3 de Eric: #4695, #2319, #3984; falta que Eric diga cuál es la buena).

### Lectores de los súpers (edge functions de Deno)
- [x] Están en `supabase/functions/*` (copia del código desplegado). En el servidor: Deno o Node con cron, mismas normas (robots.txt, UA identificado, pausas, parar si bloquean).
- [ ] Funciones: `catalog` (Aldi, bonÀrea), `catalog-dia`, `catalog-condis`, `catalog-lidl`, `catalog-mercadona` (datania), `catalog-ocado` (Alcampo, Bonpreu), `catalog-web` (Ahorramas, Gadis, Ametller, Froiz, HiperDino), `catalog-nuevos` (Veritas, Clarel, La Sirena, SPAR Gran Canaria), `catalog-folleto`, `catalog-scan`, `openprices`.
- [ ] Temporales que se pueden borrar: `probe-supers`, `lidl-debug` (catálogo); `probe`, `probe2`, `probe-shops` (app).
- [x] Programación: tabla `ops.crawl_plan` + `ops.tick()` cada minuto (pg_cron `catalogo-tick`). Otros cron: `estadisticas-supers` (:47 cada hora), `catalogo-emparejar`, `catalogo-emparejar-diario`, `bajadas-de-precio`.

### App (index.html)
- [x] Las dos URLs y claves públicas de Supabase (`sb`, `sbC`) están en `index.html`. Al migrar, cambiarlas por las de nuestro servidor (PostgREST o API propia).
- [x] Las llamadas `rpc` (lista en AGENTS.md §3) deben existir igual en el servidor, con los mismos nombres y parámetros, o cambiar la app a la vez.
- [ ] Traducciones de nombres de productos: ahora en `i18n.js` (glosario en el navegador). Plan: guardarlas en la base de datos cuando no haya límite de disco.

---

## 2. Registro de cambios (lo más nuevo arriba)

| Fecha | Dónde | Cambio | Qué tener en cuenta al migrar |
|---|---|---|---|
| 01/01/2027 | Catálogo (`c_nutri_raw`, `c_nutri_cola`, `catalog-ocado`) + nginx | Ingredientes y tabla nutricional de Alcampo y Bonpreu: 14.550 fichas sin nota en `c_nutri_cola`; el lector dedica 1 de sus 3 páginas por ronda (las 3 si no quedan categorías) y guarda lo que pone en `c_nutri_raw` (lectura pública). No se piden más páginas que antes; a cambio, los precios de esos dos súpers se repasan más despacio (de 4-5 días a unos 6-7) hasta que acabe. nginx: CORS en `/nutri/` para la app móvil. | `supabase/sql/nutri_ocado_cat.sql` y desplegar `catalog-ocado`. **Pendiente de ejecutar en el VPS:** `servidor/scripts/aplicar_2027-01-01.sh`. |
| 01/01/2027 | App (`index.html`, `nutri/`) + nginx | **Nota nutricional 1-100.** 256 ficheros fijos en `nutri/` (2,3 MB), que copia `publicar_web.sh` con el resto de la web. Sin cambios en la base de datos ni en las funciones. Los avisos usan `report_price`, que ya existía. En `servidor/nginx-sitio.conf` hay un bloque nuevo, `location /nutri/` (permiso CORS y caché de 7 días). **Pendiente de aplicar en el VPS.** La web funciona sin él; hace falta para la app móvil, que pide los ficheros desde otra dirección. | Copiar `nutri/` y el bloque de nginx. Si cambian los `id` o los nombres de `c_items`, hay que regenerarlos (`scripts/nutri/README.md`). Primaprix aún no tiene notas. |
| 23/12/2026 | Catálogo (`c_flyer_match`, `c_flyer_new`, `c_flyer_apply`, `c_flyer_words`, `c_flyer_same`) + `catalog-folleto` + `catalog-lidl` | **Más precios de Lidl.** `c_flyer_match` tardaba ~17 s y se cortaba a los 8 s (límite de `authenticator`): desde el folleto del 14/12 no emparejaba nada y nadie lo veía. Ahora tarda ~1,5 s, es más estricto y la función avisa si falla. Al acabar una oferta se guarda el precio normal que venía tachado (`price_src='folleto_normal'`, 60 días). Se crean los productos que solo salen en el folleto (`ext_id` `fl-…`). Fechas de fin de año arregladas. Revista de Navidad cargada a mano. En la prueba local: de 184 a 547 productos con precio. **Pendiente de aplicar en el VPS.** | `supabase/sql/lidl_precios.sql`, `lidl_revista_navidad_2026.sql`. |
| 23/12/2026 | Catálogo + App + `catalog-nuevos` + `near` | **Súper nuevo: Primaprix** (`primaprix`, ~1.000 productos vigentes). `c_items_prep` y `c_item` (añade `price_src`, `price_date`) se cambian con `replace`. Tiendas: ahora también `shop=variety_store`. **Pendiente de aplicar en el VPS.** | `supabase/sql/primaprix_cat.sql`, `primaprix_app.sql`. Todo junto: `servidor/scripts/aplicar_2026-12-23.sh`. |
| 23/12/2026 | Froiz | `supermercado.froiz.com` responde 403 a los robots (también su robots.txt): por eso no se actualiza desde el 11/12. Parado, no insistir (norma 3). | Pedir permiso a Froiz. |
| 18/12/2026 | App DB + index.html + demo | **Fotos de perfil.** Columnas `profiles.photo` y `members.photo` (JPEG 256×256 en `data:` o `img/demo/*.jpg`, máx. 60.000 caracteres), funciones `me_photo(p_photo)` y `hh_photos(p_code)`. La casa de ejemplo lleva fotos (`img/demo/`, caras hechas por IA). SQL: `supabase/sql/fotos_perfil.sql`. **Pendiente de aplicar en el VPS (lo hace Eric)**; hasta entonces la app sigue con las iniciales. | Aplicar `fotos_perfil.sql` en `db-app` y rehacer la demo (`servidor/demo/actualizar.sh`). |
| 17/12/2026 | App DB + index.html | **Casa de ejemplo** (`?demo`): `households.demo`, función `demo_ro()` y disparadores `zz_demo_ro` en households, members, list_items, receipts, receipt_splits, pantry, hh_watch e invites (solo escribe quien pone `set local nf.seed = 'on'`). Se rehace cada noche (`servidor/demo/`). | `servidor/demo/bloqueo.sql` + crontab. |
| 17/12/2026 | App DB (`near_get`) + index.html | `near_get`: si no hay tiendas a 10 km busca hasta 30 km (los pueblos sin súper cerca salían vacíos; ahora el 98 % de los códigos postales tiene tiendas). Quitada la pantalla «Sobre Nos Falta» (las licencias pasan a `privacidad.html`). | `servidor/scripts/sql_near_get.sql`. |
| 17/12/2026 | Todo | **Migración al VPS** (ver §0). Copia completa de las dos bases y de los usuarios; funciones en edge-runtime propio; `ops.call_fn` apunta al `gw` interno; `near_get` prefiere `shops_osm`; `shops_osm` cargada (11.080 tiendas); `index.html` y `sw.js` apuntan a `nosfalta.vibesgoagency.com/api`; GitHub Pages redirige. | Supabase ya no es la base buena: no aplicar cambios allí. |
| 16/12/2026 | Catálogo (`c_queue_prio`) | La causa de fondo: el disparador `c_queue_prio` ponía prioridad 0 a todo lo que volvía a la cola, y las 96.000 fichas sin leer iban antes que las 2.458 categorías. Ahora las filas `cat:` siempre tienen prioridad 10. | Copiar el disparador tal cual. |
| 16/12/2026 | Catálogo (`catalog-ocado`) | Alcampo y Bonpreu llevaban sin guardar precios desde el 08/12: las categorías solo volvían a la cola con la cola vacía (había 96.000 fichas pendientes) y las fichas de producto cambiaron (ahora el producto va en `window.__QUERY_INITIAL_STATE__`). Arreglado: categorías a la cola cada 3 días siempre; fichas leídas del QUERY state. | En el servidor, mismo lector y misma regla de refresco. |
| 16/12/2026 | Catálogo (`ops.crawl_plan`) | Veritas, Clarel, La Sirena y SPAR solo se leían una vez: la semilla semanal ahora lleva `reset:true` (vuelven a la cola cada miércoles). Veritas, Clarel y SPAR cada 15 min. | Repaso semanal de todos los súpers. |
| 16/12/2026 | App DB (`near` v8) | Overpass desde Supabase: overpass-api.de nos tiene bloqueados, kumi y private.coffee devuelven una página de error con código 200 y mail.ru da 504 con consultas reales. `near` ahora solo acepta JSON con `elements` y, si falla, devuelve lo guardado. Acción nueva `fill` (con `x-import-token`) para rellenar `shops_osm` por recuadros de hasta 2°, pero hoy no funciona porque ningún espejo responde. El mapa depende de cargar `shops_osm` con `scripts/tiendas_osm.py` (Geofabrik). | En el servidor propio: cargar `shops_osm` con el script y, si se quiere, un Overpass propio. |
| 11/12/2026 | App DB + index.html | Mapa: overpass-api.de bloquea Supabase; espejos rotos. Consulta del navegador más ligera (tipos de tienda, filtro en el navegador, 35 s, ignora páginas de error). Nueva tabla `shops_osm` y `near_get` la usa. Script `scripts/tiendas_osm.py` para Codex. | Copiar `shops_osm`; cron mensual del script; con IP propia se puede volver a Overpass. |
| 11/12/2026 | Catálogo | `c_list2`: búsqueda con `like 'x%' / '% x%'` antes de la expresión regular (2,6 s → 0,09 s). Lectores nuevos a cada 30 min. | Copiar la función tal cual (está en la BD; `pg_get_functiondef('c_list2'::regproc)`). |
| 11/12/2026 | Catálogo + index.html | Marcas: `c_own_of`, `c_own_flags`, `c_is_own` ampliada; `c_best_alt` devuelve misma marca y marca blanca. Ficha en 3 bloques. `c_items_prep` limpia marcas basura («LocaleField», `&apos;`). | Funciones nuevas a copiar: `c_own_of`, `c_own_flags`, `c_best_alt`. |
| 11/12/2026 | Catálogo | `c_best_alt(ids, stores)` + índice `c_matches_b` para las etiquetas de las tarjetas. | Índice `c_matches_b (b)`. |
| 04/12/2026 | Catálogo + App DB | Súpers nuevos: Veritas, Clarel, La Sirena, SPAR Gran Canaria (lector `catalog-nuevos`, planes en `ops.crawl_plan`, filas en `stores`). `near` detecta chemist y frozen_food. | Lector nuevo; `c_items_prep` incluye esas tiendas. |
| 04/12/2026 | App DB | Usuario `codex_lectura` (solo lectura) en los dos proyectos. Script `scripts/exportar_bd.sh`. | Borrarlo de Supabase cuando ya no haga falta. |
| 04/12/2026 | App DB + index.html | Panel de admin: `app_admins`, `is_app_admin`, `admin_overview`, `admin_reports`, `admin_report_set`. | Depende de `auth.uid()`. |
| 04/12/2026 | App DB + Catálogo | Despensa (`pantry`, `hh_pantry_*`), precio objetivo (`hh_watch.target`, `hh_watch_target`), gasto del mes (`hh_spend`), «precio mal» (`price_reports`, `report_price`), frescos (`c_offers_fresh`), marca blanca (`c_own`, `c_is_own`). | Tablas y funciones nuevas. |
| 03/12/2026 | Catálogo | Disk IO agotado: `c_list_cache`, disparadores que evitan escrituras inútiles, lectores en modo ligero. | Quitar o relajar con disco propio (ver arriba). |
