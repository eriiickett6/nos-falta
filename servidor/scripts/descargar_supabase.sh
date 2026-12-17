#!/usr/bin/env bash
# Descarga las dos bases de Supabase (solo lectura) a dumps/AAAA-MM-DD_HHMM/
set -euo pipefail
cd "$(dirname "$0")/.."
PW=$(cat secretos/mudanza_pw); H=aws-0-eu-west-3.pooler.supabase.com
D="dumps/$(date +%F_%H%M)"; mkdir -p "$D"; chmod 700 dumps "$D"
EXC="-N auth -N storage -N realtime -N _realtime -N extensions -N graphql -N graphql_public -N vault -N pgsodium -N pgsodium_masks -N supabase_functions -N net -N cron -N pgbouncer -N supabase_migrations -N _analytics -N _supavisor"
for x in app:jdaheyiupovupwzkmmvl cat:xmkwfrfxyvwhpbupmrpp; do
  n=${x%%:*}; r=${x##*:}
  U="postgresql://mudanza_vps.$r:$PW@$H:5432/postgres?sslmode=require"
  docker run --rm -v "$PWD/$D:/out" postgres:17 pg_dump "$U" -Fc $EXC -f /out/$n.dump
  docker run --rm -v "$PWD/$D:/out" postgres:17 psql "$U" -tAc "select jobname, schedule, command, active from cron.job" -F $'\t' -o /out/$n.cron.tsv
done
U="postgresql://mudanza_vps.jdaheyiupovupwzkmmvl:$PW@$H:5432/postgres?sslmode=require"
docker run --rm -v "$PWD/$D:/out" postgres:17 pg_dump "$U" -Fc --data-only -t auth.users -t auth.identities -t auth.sessions -t auth.refresh_tokens -t auth.mfa_factors -t auth.mfa_amr_claims -f /out/auth.dump
ls -lh "$D"; echo "$D" > dumps/ULTIMO
