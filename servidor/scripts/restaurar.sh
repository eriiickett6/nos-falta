#!/usr/bin/env bash
# Carga la última copia de dumps/ en las bases locales (db-app y db-cat). Borra lo que haya antes en public y ops.
set -uo pipefail
cd "$(dirname "$0")/.."
D=$(cat dumps/ULTIMO); set -a; . ./.env; set +a
for n in app cat; do
  echo "== $n"
  docker compose exec -T -e PGPASSWORD="$POSTGRES_PASSWORD" db-$n psql -U supabase_admin -h localhost -d postgres -v ON_ERROR_STOP=1 -q <<'SQL'
do $r$ begin if not exists (select 1 from pg_roles where rolname=$q$codex_lectura$q$) then create role codex_lectura nologin; end if; end $r$;
drop schema if exists ops cascade;
drop schema if exists public cascade; create schema public; alter schema public owner to pg_database_owner;
grant usage on schema public to anon, authenticated, service_role, postgres;
create extension if not exists pg_trgm schema public;
create extension if not exists unaccent schema public;
create extension if not exists pg_net;
create extension if not exists pg_cron;
grant usage on schema cron to postgres;
SQL
  if [ $n = app ]; then
    docker compose cp "$D/auth.dump" db-app:/tmp/auth.dump >/dev/null
    docker compose exec -T -e PGPASSWORD="$POSTGRES_PASSWORD" db-app psql -U supabase_admin -h localhost -d postgres -qc "truncate auth.users cascade"
    docker compose exec -T -e PGPASSWORD="$POSTGRES_PASSWORD" db-app pg_restore -U supabase_admin -h localhost -d postgres --data-only --disable-triggers /tmp/auth.dump 2>&1 | grep -E "error" | head
    docker compose exec -T -e PGPASSWORD="$POSTGRES_PASSWORD" db-app psql -U supabase_admin -h localhost -d postgres -tAc "select 'usuarios', count(*) from auth.users"
  fi
  docker compose cp "$D/$n.dump" db-$n:/tmp/$n.dump >/dev/null
  docker compose exec -T -e PGPASSWORD="$POSTGRES_PASSWORD" db-$n pg_restore -U supabase_admin -h localhost -d postgres --no-comments /tmp/$n.dump 2>&1 | grep -E "^pg_restore: (error|warning)" | grep -v -E "codex_lectura|event trigger|supabase_realtime" | sort | uniq -c | head -40
done
