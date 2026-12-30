#!/usr/bin/env bash
# App de Android/iPhone y «Borrar mi cuenta» (31/12/2026). Si aún no se habían pasado los cambios del 23/12, los pasa antes.
# Uso (en el VPS):  cd ~/nosfalta && git -C repo pull && bash repo/servidor/scripts/aplicar_2026-12-31.sh
# Se puede repetir sin problema. Si algo falla, se para y no sigue.
set -euo pipefail
cd "${NOSFALTA:-$HOME/nosfalta}"; R=repo
app(){ docker compose exec -T db-app psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 "$@"; }
if [ "$(app -Atc "select count(*) from pg_proc where proname='hh_photos'")" = 0 ]; then
  echo "== faltaban los cambios del 23/12"; bash $R/servidor/scripts/aplicar_2026-12-23.sh
else
  echo "== copia de seguridad"; [ -x scripts/copia_diaria.sh ] && scripts/copia_diaria.sh || echo "(no encuentro copia_diaria.sh: sigo sin copia)"
fi
echo "== borrar_cuenta.sql"; app < $R/supabase/sql/borrar_cuenta.sql
echo "== la carpeta de la app no se publica en la web"; cp $R/servidor/scripts/publicar_web.sh scripts/ && bash scripts/publicar_web.sh
echo "== comprobación"; app -Atc "select 'me_delete: '||count(*) from pg_proc where proname='me_delete'"
echo "LISTO"
