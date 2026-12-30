#!/usr/bin/env bash
# Copia la web del repo a /var/www/nosfalta apuntando a la API de este servidor.
set -euo pipefail
cd "$(dirname "$0")/.."; set -a; . ./.env; set +a
API=https://nosfalta.vibesgoagency.com/api
git -C repo pull -q --ff-only || true
[ -w /var/www/nosfalta ] || { sudo mkdir -p /var/www/nosfalta && sudo chown "$USER": /var/www/nosfalta; }
rsync -a --delete --exclude .git --exclude dist --exclude memoria --exclude docs --exclude supabase --exclude scripts --exclude movil --exclude .github --exclude '*.md' repo/ /var/www/nosfalta/
cd /var/www/nosfalta
python3 - "$API" "$ANON_KEY" <<'PY'
import sys,re
api,key=sys.argv[1],sys.argv[2]
s=open('index.html').read()
s=re.sub(r"const SUPABASE_URL='[^']*';", f"const SUPABASE_URL='{api}/app';", s)
s=re.sub(r"const SUPABASE_KEY='[^']*';", f"const SUPABASE_KEY='{key}';", s)
s=re.sub(r"const CAT_URL='[^']*',CAT_KEY='[^']*';", f"const CAT_URL='{api}/cat',CAT_KEY='{key}';", s)
s=re.sub(r'<link rel="preconnect" href="https://[a-z]+\.supabase\.co" crossorigin>\n','',s)
assert s.count(api)==2, 'no se encontraron las URLs'
open('index.html','w').write(s)
w=open('sw.js').read()
if "/api/" not in w:
    w=w.replace("if (u.hostname.endsWith('supabase.co')) return;","if (u.hostname.endsWith('supabase.co') || u.pathname.startsWith('/api/')) return;")
    w=re.sub(r"const V = '([^']+)';", lambda m: f"const V = '{m.group(1)}-vps';", w)
open('sw.js','w').write(w)
PY
grep -c "$API" index.html; grep -n "api/" sw.js | head -2
