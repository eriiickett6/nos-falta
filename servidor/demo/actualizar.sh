#!/usr/bin/env bash
# Rehace cada noche la casa de ejemplo (DEMOCASA) con el último mes y los precios del día
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose exec -T db-cat psql -U supabase_admin -h localhost -tA < demo/cesta.sql > demo/cesta.json
docker compose exec -T db-cat psql -U supabase_admin -h localhost -tA < demo/cesta2.sql > demo/cesta2.json
python3 demo/generar.py
docker compose exec -T db-app psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 -q < demo/demo.sql
echo "demo rehecha $(date)"
