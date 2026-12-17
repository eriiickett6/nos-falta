-- near_get: primero las tiendas de shops_osm (OpenStreetMap, se carga cada mes); la caché vieja de Overpass solo si no hay ninguna
CREATE OR REPLACE FUNCTION public.near_get(p_cp text)
 RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path TO 'public'
AS $function$
  with g as (select * from pc_geo where postcode = p_cp),
  c as (select * from near_cache where postcode = p_cp),
  o as (
    select s.store, s.name, s.lat, s.lon, s.addr, s.hours,
      round((6371 * 2 * asin(sqrt(power(sin(radians(s.lat - g.lat) / 2), 2) + cos(radians(g.lat)) * cos(radians(s.lat)) * power(sin(radians(s.lon - g.lon) / 2), 2))))::numeric, 2) km
    from g join shops_osm s on s.lat between g.lat - 0.1 and g.lat + 0.1 and s.lon between g.lon - 0.14 and g.lon + 0.14),
  o2 as (select *, row_number() over (partition by store order by km) rn from o where km <= 10),
  oj as (select jsonb_agg(jsonb_build_object('store', store, 'name', name, 'lat', lat, 'lon', lon, 'addr', addr, 'hours', hours, 'km', km) order by km) j from o2 where rn <= 12)
  select case when g.postcode is null then null else jsonb_build_object('cp', g.postcode, 'place', g.place, 'lat', g.lat, 'lon', g.lon,
    'shops', coalesce((select j from oj), case when c.postcode is not null and jsonb_array_length(c.shops) > 0 then c.shops end),
    'stale', (select j from oj) is null and (c.updated_at is null or c.updated_at < now() - interval '30 days')) end
  from g left join c on true
$function$;
