#!/usr/bin/env bash
# Cambios del 18 al 23/12/2026: fotos de perfil, precios de Lidl (folletos y revista de Navidad) y Primaprix.
# Uso (en el VPS):  cd ~/nosfalta && git -C repo pull && bash repo/servidor/scripts/aplicar_2026-12-23.sh
# Se puede repetir sin problema. Si algo falla, se para y no sigue.
set -euo pipefail
cd "${NOSFALTA:-$HOME/nosfalta}"; R=repo; Q=$R/supabase/sql
q(){ echo "== $2"; docker compose exec -T "db-$1" psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 < "$Q/$2"; }
echo "== copia de seguridad"; [ -x scripts/copia_diaria.sh ] && scripts/copia_diaria.sh || echo "(no encuentro copia_diaria.sh: sigo sin copia)"
q app fotos_perfil.sql
q app primaprix_app.sql
q cat lidl_precios.sql
q cat lidl_revista_navidad_2026.sql
q cat primaprix_cat.sql
echo "== funciones"; bash scripts/desplegar_funciones.sh
echo "== primera lectura de Primaprix"
docker compose exec -T db-cat psql -U supabase_admin -h localhost -c "select ops.call_fn('catalog-nuevos', '{\"action\":\"seed\",\"store\":\"primaprix\",\"reset\":true}'::jsonb)"
echo "== casa de ejemplo"; cp $R/servidor/demo/generar.py demo/generar.py; bash demo/actualizar.sh || echo "La demo no se ha podido rehacer: se intentará esta noche"
echo "== tiendas del mapa (tarda unos minutos)"; cp $R/servidor/scripts/tiendas_mensual.sh scripts/; bash scripts/tiendas_mensual.sh || echo "El mapa no se ha actualizado: repite scripts/tiendas_mensual.sh"
echo "== estado de los lectores (pásaselo a Claude)"
docker compose exec -T db-cat psql -U supabase_admin -h localhost -c "select store, status, count(*), max(last_at)::timestamp(0) ultima, max(left(err,60)) error from c_queue where store in ('dia','froiz','ahorramas','lidl','mercadona','primaprix') group by 1,2 order by 1,2"
echo "LISTO"
