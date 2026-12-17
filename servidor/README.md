# Servidor de NOS FALTA (VPS)

Copia de la configuración que corre en el VPS de Eric, en `~/nosfalta`. **Sin secretos**: el archivo `.env` (contraseña de Postgres, secreto JWT, claves `anon` y `service_role`) solo existe en el VPS, con permisos 600.

## Qué hay

| Servicio | Qué hace |
|---|---|
| `db-app` | Postgres 17 (imagen de Supabase): casas, listas, gastos, usuarios (`auth`), zona. Puerto local 5433. |
| `db-cat` | Postgres 17: catálogo, precios, `ops.crawl_plan`, pg_cron. Puerto local 5434. |
| `auth` | GoTrue (el login de Supabase). |
| `rest-app`, `rest-cat` | PostgREST de cada base. |
| `functions-app`, `functions-cat` | edge-runtime de Supabase (Deno) con las funciones de `supabase/functions`. |
| `gw` | Nginx interno (127.0.0.1:8085): `/app/{rest,auth,functions}/v1` y `/cat/{rest,functions}/v1`, con CORS. |

El Nginx del sistema (`nginx-sitio.conf`) sirve la web en `/var/www/nosfalta` y pasa `/api/` al `gw`, con HTTPS de Let's Encrypt.

## Scripts (`scripts/`)

- `descargar_supabase.sh` + `restaurar.sh` + `ajustes.sh`: copia completa desde Supabase (solo para la migración).
- `publicar_web.sh`: copia `main` del repo a `/var/www/nosfalta` (cron cada 10 min).
- `desplegar_funciones.sh`: copia `supabase/functions` de `main` a `functions-*` y reinicia.
- `tiendas_mensual.sh`: tiendas de OpenStreetMap (Geofabrik) → `shops_osm` (cron el día 3).
- `copia_diaria.sh`: `pg_dump` de las dos bases cada noche, guarda 14 días (cron 04:23).
- `sql_near_get.sql`: versión de `near_get` que usa primero `shops_osm`.

## Comandos útiles (en el VPS)

```bash
cd ~/nosfalta
docker compose ps                         # estado
docker compose logs -f functions-cat      # registros de los lectores
docker compose exec db-cat psql -U postgres          # SQL del catálogo
docker compose exec db-app psql -U postgres          # SQL de la app
```
