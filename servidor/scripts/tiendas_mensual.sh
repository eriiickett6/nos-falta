#!/usr/bin/env bash
# Una vez al mes: tiendas de OpenStreetMap (Geofabrik, ODbL) -> tabla shops_osm. Sin Overpass.
set -euo pipefail
cd "$(dirname "$0")/../osm"
wget -q -N https://download.geofabrik.de/europe/spain-latest.osm.pbf
wget -q -N https://download.geofabrik.de/africa/canary-islands-latest.osm.pbf
for f in spain canary-islands; do
  osmium tags-filter $f-latest.osm.pbf nwr/shop=supermarket,convenience,department_store,chemist,frozen_food,variety_store -o $f-shops.osm.pbf --overwrite
  osmium export $f-shops.osm.pbf -f geojsonseq --add-unique-id=type_id -o $f-shops.geojsonseq --overwrite
done
python3 ../repo/scripts/tiendas_osm.py spain-shops.geojsonseq canary-islands-shops.geojsonseq > tiendas_osm.csv
N=$(($(wc -l < tiendas_osm.csv)-1)); echo "tiendas: $N"; [ "$N" -gt 1000 ] || { echo "Muy pocas tiendas, no se carga"; exit 1; }
cd ..; docker compose cp osm/tiendas_osm.csv db-app:/tmp/tiendas_osm.csv >/dev/null
docker compose exec -T db-app psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 -q <<'SQL'
begin;
create temp table t (osm_id text, store text, name text, lat float8, lon float8, addr text, hours text);
\copy t from '/tmp/tiendas_osm.csv' csv header
delete from shops_osm where osm_id not in (select osm_id from t);
insert into shops_osm (osm_id, store, name, lat, lon, addr, hours, updated_at)
  select distinct on (osm_id) osm_id, store, name, lat, lon, nullif(addr,''), nullif(hours,''), now() from t
  on conflict (osm_id) do update set store=excluded.store, name=excluded.name, lat=excluded.lat, lon=excluded.lon, addr=excluded.addr, hours=excluded.hours, updated_at=now();
commit;
select store, count(*) from shops_osm group by 1 order by 2 desc;
SQL
