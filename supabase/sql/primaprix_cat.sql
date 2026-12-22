-- Primaprix (23/12/2026) · base del CATÁLOGO (db-cat). Después, desplegar la función catalog-nuevos.
begin;
do $$ declare d text; n text; begin
  -- c_items_prep: Primaprix saca la categoría como los demás súpers leídos de su web
  d := pg_get_functiondef('public.c_items_prep()'::regprocedure);
  if position('''primaprix''' in d) = 0 then
    n := replace(d, '''lasirena'',''spargc'')', '''lasirena'',''spargc'',''primaprix'')');
    if n = d then raise exception 'c_items_prep ha cambiado: añadir primaprix a mano'; end if;
    execute n;
  end if;
  -- c_item: la ficha dice de dónde sale el precio (web, folleto, folleto_normal)
  d := pg_get_functiondef('public.c_item(bigint)'::regprocedure);
  if position('price_src' in d) = 0 then
    n := replace(d, 'fl_promo, store_only,', 'fl_promo, store_only, price_src, price_date,');
    if n = d then raise exception 'c_item ha cambiado: añadir price_src a mano'; end if;
    execute n;
  end if;
end $$;
-- semilla completa los lunes, novedades cada día, y lectura cada 15 min (40 fichas, 1,5 s entre fichas)
delete from ops.crawl_plan where name in ('seed-primaprix', 'seed-primaprix-nuevos', 'primaprix-w1');
insert into ops.crawl_plan (name, fn, body, every_min, at_min, dow, timeout_ms, active) values
  ('seed-primaprix', 'catalog-nuevos', '{"action":"seed","store":"primaprix","reset":true}', 1440, 290, 1, 140000, true),
  ('seed-primaprix-nuevos', 'catalog-nuevos', '{"action":"seed","store":"primaprix"}', 1440, 310, null, 140000, true),
  ('primaprix-w1', 'catalog-nuevos', '{"action":"crawl","store":"primaprix","n":40,"ms":100000,"pause":1500}', 15, 7, null, 140000, true);
commit;
notify pgrst, 'reload schema';
