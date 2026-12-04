#!/usr/bin/env bash
# Copia de las dos bases de datos de Supabase a un PostgreSQL propio (VPS de Codex).
# Supabase NO se toca: pg_dump solo lee. Hazlo de noche (03:00-06:00) para no gastar el Disk IO del plan gratis.
#
# Las URLs de conexión NO van en el repo. Eric te las pasa en privado y las pones como variables:
#   Usuario de SOLO LECTURA creado para ti: codex_lectura (no puede escribir nada; máx. 2 conexiones).
#   export SB_APP_URL='postgresql://codex_lectura.jdaheyiupovupwzkmmvl:CONTRASEÑA_APP@aws-0-eu-west-3.pooler.supabase.com:5432/postgres?sslmode=require'
#   export SB_CAT_URL='postgresql://codex_lectura.xmkwfrfxyvwhpbupmrpp:CONTRASEÑA_CAT@aws-0-eu-west-3.pooler.supabase.com:5432/postgres?sslmode=require'
#   (si el host no conecta, el bueno sale en Supabase → Connect → "Session pooler"; a veces es aws-1-eu-west-3)
# Y la base de datos de destino en el VPS:
#   export DEST_URL='postgresql://nosfalta:CONTRASEÑA@127.0.0.1:5432/nosfalta'
#
# Uso:  bash scripts/exportar_bd.sh            -> solo descarga los .dump en ./copias/AAAA-MM-DD/
#       bash scripts/exportar_bd.sh --cargar   -> además los carga en DEST_URL (esquemas app y catalogo)
set -euo pipefail
: "${SB_APP_URL:?Falta SB_APP_URL}"; : "${SB_CAT_URL:?Falta SB_CAT_URL}"
D="copias/$(date +%F)"; mkdir -p "$D"; chmod 700 copias "$D"
# pg_dump 17 o más nuevo (Supabase va en Postgres 17)
pg_dump --version
echo "1/2 App (casas, listas, gastos, despensa, cuentas)…"
pg_dump "$SB_APP_URL" -Fc --no-owner --no-privileges --schema=public \
  --exclude-table-data='public.c_*' --exclude-table-data='public.products' --exclude-table-data='public.store_products' \
  -f "$D/app.dump"
# auth.users solo con lo necesario (id, email, fechas): sin contraseñas ni tokens
psql "$SB_APP_URL" -c "\copy (select id, email, created_at, last_sign_in_at, raw_user_meta_data from auth.users) to '$D/app_usuarios.csv' csv header"
echo "2/2 Catálogo (productos, precios, historial, emparejados)…"
pg_dump "$SB_CAT_URL" -Fc --no-owner --no-privileges --schema=public --schema=ops \
  --exclude-table-data='public.import_config' -f "$D/catalogo.dump"
ls -lh "$D"
if [[ "${1:-}" == "--cargar" ]]; then
  : "${DEST_URL:?Falta DEST_URL}"
  psql "$DEST_URL" -c 'create schema if not exists app; create schema if not exists catalogo;'
  # se restaura cada copia en una base temporal y se mueve a su esquema para que no choquen los nombres (c_items está en las dos)
  for x in app catalogo; do
    createdb --maintenance-db="$DEST_URL" "nf_tmp_$x" 2>/dev/null || true
    T="${DEST_URL%/*}/nf_tmp_$x"
    pg_restore -d "$T" --no-owner --no-privileges --clean --if-exists "$D/$x.dump" || true
    echo "Restaurado en nf_tmp_$x. Revisa y renombra el esquema public a $x cuando quieras: ALTER SCHEMA public RENAME TO $x;"
  done
fi
echo "Hecho. Las copias tienen datos personales (emails, casas): no las subas a GitHub ni las compartas."
