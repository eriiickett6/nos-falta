#!/usr/bin/env bash
# Nota nutricional: lectura de las fichas de Alcampo y Bonpreu, y permiso de nginx para la app móvil.
# Uso (en el VPS):  cd ~/nosfalta && git -C repo pull && bash repo/servidor/scripts/aplicar_2027-01-01.sh
# Se puede repetir sin problema. Si algo falla, se para y no sigue.
set -euo pipefail
cd "${NOSFALTA:-$HOME/nosfalta}"; R=repo
sql(){ docker compose exec -T db-cat psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 "$@"; }
if [ "$(sql -tAc "select count(*) from ops.crawl_plan where name='primaprix-w1'")" = 0 ]; then
  echo "== faltaban los cambios del 23/12: se aplican antes"; bash $R/servidor/scripts/aplicar_2026-12-23.sh
else echo "== copia de seguridad"; [ -x scripts/copia_diaria.sh ] && scripts/copia_diaria.sh || echo "(no encuentro copia_diaria.sh: sigo sin copia)"; fi
echo "== tablas de la nota nutricional"; sql < $R/supabase/sql/nutri_ocado_cat.sql
echo "== funciones"; bash scripts/desplegar_funciones.sh
echo "== nginx (para la app móvil)"
F=$(sudo grep -rls "root /var/www/nosfalta" /etc/nginx/sites-available /etc/nginx/conf.d 2>/dev/null | head -1 || true)
if [ -z "$F" ]; then echo "No encuentro el archivo de nginx: sáltalo, la web no lo necesita"
elif sudo grep -q "location /nutri/" "$F"; then echo "ya estaba"
else
  B="$HOME/nginx-nosfalta.$(date +%F_%H%M).bak"; sudo cp "$F" "$B"
  sudo python3 - "$F" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); a="    location / { try_files"
b='''    location /nutri/ {
        add_header Access-Control-Allow-Origin "*";
        add_header Cache-Control "public, max-age=604800";
        try_files $uri =404;
    }
'''
if s.count(a)>=1: open(p,'w').write(s.replace(a,b+a))
else: print('nginx ha cambiado: no lo toco')
PY
  if sudo nginx -t; then sudo systemctl reload nginx; else sudo cp "$B" "$F"; echo "nginx daba error: se ha dejado como estaba"; fi
fi
echo "== fichas por leer"; sql -c "select store, estado, count(*) from c_nutri_cola group by 1,2 order by 1,2"
echo "LISTO"
