#!/usr/bin/env bash
# Ajustes después de restaurar: URLs internas, tiempos máximos y tareas programadas.
set -euo pipefail
cd "$(dirname "$0")/.."; set -a; . ./.env; set +a; D=$(cat dumps/ULTIMO)
q(){ docker compose exec -T -e PGPASSWORD="$POSTGRES_PASSWORD" db-$1 psql -U supabase_admin -h localhost -d postgres -v ON_ERROR_STOP=1 -v anon="$ANON_KEY" -v svc="$SERVICE_ROLE_KEY" -q; }
for n in app cat; do
  q $n <<SQL
create or replace function ops.call_fn(fn text, body jsonb, timeout_ms integer default 140000)
 returns bigint language sql security definer set search_path to 'public','extensions' as \$f\$
  select net.http_post(
    url := 'http://gw:8000/$n/functions/v1/' || fn,
    headers := jsonb_build_object('Content-Type','application/json','Authorization','Bearer ' || current_setting('app.anon_key'),
      'x-import-token', (select value from public.import_config where key = 'import_token')),
    body := body, timeout_milliseconds := timeout_ms);
\$f\$;
alter database postgres set app.anon_key = :'anon';
alter role anon set statement_timeout = '5s';
alter role authenticated set statement_timeout = '8s';
select cron.unschedule(jobid) from cron.job;
SQL
done
# Tareas del catálogo: las mismas que en Supabase (solo las activas)
while IFS=$'\t' read -r name sched cmd active; do
  [ "$active" = t ] || continue
  printf "select cron.schedule(%s, %s, %s);\n" "\$n\$$name\$n\$" "\$s\$$sched\$s\$" "\$c\$$cmd\$c\$"
done < "$D/cat.cron.tsv" | q cat
q cat <<<"select jobname, schedule from cron.job order by 1;" 
docker compose exec -T db-cat psql -U postgres -h localhost -c "notify pgrst, 'reload schema'" >/dev/null 2>&1 || true
