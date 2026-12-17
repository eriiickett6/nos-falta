#!/usr/bin/env python3
"""Cambia index.html y sw.js del repo para usar la API del VPS y redirigir GitHub Pages a nosfalta.vibesgoagency.com."""
import re, sys
repo, key = sys.argv[1], sys.argv[2]
API = 'https://nosfalta.vibesgoagency.com/api'
p = f'{repo}/index.html'; s = open(p).read()
s = re.sub(r"const SUPABASE_URL='[^']*';", f"const SUPABASE_URL='{API}/app';", s)
s = re.sub(r"const SUPABASE_KEY='[^']*';", f"const SUPABASE_KEY='{key}';", s)
s = re.sub(r"const CAT_URL='[^']*',CAT_KEY='[^']*';", f"const CAT_URL='{API}/cat',CAT_KEY='{key}';", s)
s = re.sub(r'<link rel="preconnect" href="https://[a-z]+\.supabase\.co" crossorigin>\n', '', s)
red = "<script>/* la app vive ahora en nuestro servidor */if(/github\\.io$/.test(location.hostname))location.replace('https://nosfalta.vibesgoagency.com'+location.pathname.replace(/^\\/nos-falta/,'')+location.search+location.hash)</script>\n"
if 'nosfalta.vibesgoagency.com\'+location.pathname' not in s:
    s = s.replace('<head>\n', '<head>\n' + red, 1)
assert s.count(API) == 2
open(p, 'w').write(s)
p2 = f'{repo}/privacidad.html'; t = open(p2).read()
if 'nosfalta.vibesgoagency.com\'+location.pathname' not in t and '<head>' in t:
    t = re.sub(r'<head>\s*\n', lambda m: m.group(0) + red, t, count=1); open(p2, 'w').write(t)
w = open(f'{repo}/sw.js').read()
if "/api/" not in w:
    w = w.replace("if (u.hostname.endsWith('supabase.co')) return;", "if (u.hostname.endsWith('supabase.co') || u.pathname.startsWith('/api/')) return;   // datos en vivo (API del servidor)")
    w = re.sub(r"const V = 'nf-app-v(\d+)';", lambda m: f"const V = 'nf-app-v{int(m.group(1))+1}';", w)
    w = w.replace("preguntar siempre a GitHub Pages", "preguntar siempre al servidor")
open(f'{repo}/sw.js', 'w').write(w)
print('ok')
