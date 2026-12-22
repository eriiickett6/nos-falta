#!/usr/bin/env python3
"""Tiendas de las cadenas que comparamos, sacadas de un extracto de OpenStreetMap (ODbL), sin usar Overpass.

Para Codex (en el VPS), una vez al mes:
  sudo apt install osmium-tool python3
  wget https://download.geofabrik.de/europe/spain-latest.osm.pbf
  wget https://download.geofabrik.de/africa/canary-islands-latest.osm.pbf
  for f in spain canary-islands; do
    osmium tags-filter $f-latest.osm.pbf nwr/shop=supermarket,convenience,department_store,chemist,frozen_food,variety_store -o $f-shops.osm.pbf --overwrite
    osmium export $f-shops.osm.pbf -f geojsonseq --add-unique-id=type_id -o $f-shops.geojsonseq --overwrite
  done
  python3 scripts/tiendas_osm.py spain-shops.geojsonseq canary-islands-shops.geojsonseq > data/tiendas_osm.csv
Después sube data/tiendas_osm.csv a la rama `desarrollo` y avisa en TABLON.md: Claude lo carga en la tabla shops_osm.
Datos © colaboradores de OpenStreetMap, licencia ODbL (hay que citarlo en la app, ya está en «Sobre Nos Falta»).
"""
import csv, json, re, sys

BRANDS = [  # mismo orden y reglas que la función near y BRANDRE de index.html
    ('mercadona', r'mercadona'), ('lidl', r'\blidl\b'), ('aldi', r'\baldi\b'), ('bonarea', r'bon\s*[àa]rea'),
    ('clarel', r'cl[aà]rel'), ('veritas', r'veritas'), ('lasirena', r'la sirena'), ('spargc', r'\bspar\b'),
    ('condis', r'condis'), ('carrefour', r'carrefour'), ('dia', r'^(dia|dia\s*%|dia market|dia maxi|la plaza de dia)\b'),
    ('alcampo', r'alcampo|simply|sabeco'), ('bonpreu', r'bonpreu|esclat'), ('ahorramas', r'ahorramas'), ('gadis', r'\bgadis\b'),
    ('ametller', r'ametller'), ('froiz', r'froiz'), ('hiperdino', r'hiper\s*dino'), ('primaprix', r'prima\s*prix'),
]
BR = [(i, re.compile(r, re.I)) for i, r in BRANDS]

def centro(geom):
    t, c = geom['type'], geom['coordinates']
    if t == 'Point': return c[1], c[0]
    pts = c[0] if t == 'Polygon' else (c[0][0] if t == 'MultiPolygon' else c)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return sum(ys) / len(ys), sum(xs) / len(xs)

w = csv.writer(sys.stdout); w.writerow(['osm_id', 'store', 'name', 'lat', 'lon', 'addr', 'hours'])
seen = set()
for fn in sys.argv[1:]:
    for line in open(fn, encoding='utf8'):
        line = line.strip().lstrip('\x1e')
        if not line: continue
        f = json.loads(line); t = f.get('properties') or {}
        txt = ' | '.join(x for x in (t.get('brand'), t.get('name'), t.get('operator')) if x)
        store = next((i for i, r in BR if r.search(txt)), None)
        if not store or not f.get('geometry'): continue
        la, lo = centro(f['geometry'])
        if store == 'spargc' and not (27.6 < la < 28.25 and -15.9 < lo < -15.3): continue
        oid = str(f.get('id') or t.get('@id') or f'{la:.6f},{lo:.6f}')
        if oid in seen: continue
        seen.add(oid)
        addr = ' · '.join(x for x in (', '.join(y for y in (t.get('addr:street'), t.get('addr:housenumber')) if y), t.get('addr:city')) if x)
        w.writerow([oid, store, t.get('name') or t.get('brand') or store, f'{la:.6f}', f'{lo:.6f}', addr or '', t.get('opening_hours') or ''])
