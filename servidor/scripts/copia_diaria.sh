#!/usr/bin/env bash
# Copia diaria de las dos bases (se guardan 14 días)
set -euo pipefail
cd "$(dirname "$0")/.."; D=copias/$(date +%F); mkdir -p "$D"; chmod 700 copias
for n in app cat; do docker compose exec -T db-$n pg_dump -U supabase_admin -h localhost -Fc -N cron -N net postgres > "$D/$n.dump"; done
docker compose exec -T db-app pg_dump -U supabase_admin -h localhost -Fc --data-only -n auth postgres > "$D/auth.dump"
find copias -mindepth 1 -maxdepth 1 -type d -mtime +14 -exec rm -rf {} +
