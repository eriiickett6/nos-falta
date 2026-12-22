-- Más precios de Lidl (23/12/2026) · base del CATÁLOGO (db-cat)
-- Lidl solo publica en su web el precio de ~1 de cada 4 productos. El resto sale de sus folletos:
--  · mientras dura la oferta, el precio de la oferta (price_src = 'folleto');
--  · cuando acaba, el precio normal que venía tachado («antes 1,99»), con su fecha (price_src = 'folleto_normal', 60 días como mucho).
-- Arregla también c_flyer_match: tardaba ~17 s, se cortaba a los 8 s y desde el folleto del 14/12 no emparejaba nada.
-- Aplicar en el VPS:  docker compose exec -T db-cat psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 < lidl_precios.sql

begin;

-- ¿Es el mismo producto? Todas las palabras del folleto (sin la marca ni palabras vacías) tienen que estar en la ficha,
-- y la ficha puede decir como mucho una palabra más. Así «Lasaña prémium» no se une con «Pizza premium» ni Rexona con Axe.
create or replace function public.c_flyer_words(t text)
returns text[] language sql immutable set search_path to 'public' as $$
  select coalesce(array_agg(distinct left(w, 5)), '{}') from regexp_split_to_table(public.norm_name(t), '[^a-z0-9ñ]+') w
   where length(w) > 2 and w not in ('con','sin','del','los','las','para','por','una','uno','colocado','mano','producto','pack','realvalle','deluxe','fresco','fresca') $$;
create or replace function public.c_flyer_same(f text, i text)
returns boolean language sql immutable set search_path to 'public' as $$
  select cardinality(a) > 0 and a <@ b and cardinality(b) - cardinality(a) <= 1 from (select public.c_flyer_words(f) a, public.c_flyer_words(i) b) z $$;

create or replace function public.c_flyer_match(p_store text, p_flyer text)
returns jsonb language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare n int; t int;
begin
  update c_flyer_offers set item_id = null, match_score = null where store = p_store and flyer = p_flyer and item_id is not null;
  with l as materialized (  -- solo los productos de este súper (~1.300), no los 120.000 del catálogo
    select id, nname, net_qty, net_unit, price, ext_id from c_items where store = p_store and not excluded
  ), o as materialized (
    select id, public.norm_name(name_es) nn, net_qty, net_unit, price from c_flyer_offers
     where store = p_store and flyer = p_flyer and coalesce(name_es, '') <> ''
  ), p as materialized (
    select o.id oid, l.id iid, similarity(l.nname, o.nn) sc, l.nname, o.nn, o.net_qty oq, l.net_qty iq, o.net_unit ou, l.net_unit iu, o.price op, l.price ip
      from o cross join l where similarity(l.nname, o.nn) >= 0.45
  ), m as (
    select distinct on (oid) oid, iid, round(sc::numeric, 3) sc from p
     where (oq is null or iq is null or ou is distinct from iu or abs(iq - oq) <= greatest(oq, iq) * 0.1)
       and public.c_kw_ok(nname, nn) and public.c_flyer_same(nn, nname)
       and (ip is null or op <= ip * 1.5)
     order by oid, sc desc, (oq is not null and iq is not null and abs(iq - oq) <= oq * 0.02) desc, iid
  )
  update c_flyer_offers f set item_id = m.iid, match_score = m.sc from m where f.id = m.oid;
  select count(*) filter (where item_id is not null), count(*) into n, t from c_flyer_offers where store = p_store and flyer = p_flyer;
  return jsonb_build_object('emparejadas', n, 'total', t);
end $$;

-- Ofertas del folleto sin ficha en la web: se crea el producto, solo si la cuenta tamaño × €/kg confirma el precio.
create or replace function public.c_flyer_new(p_store text, p_flyer text)
returns integer language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare n int;
begin
  insert into c_items (store, ext_id, name, brand, size_label, net_qty, net_unit, cat_id, active, updated_at)
  select distinct on (k) p_store, 'fl-' || k, nm, brand, size_label, net_qty, net_unit, cat, false, now()
    from (select md5(public.norm_name(name_es) || '|' || coalesce(net_qty::text, '')) k, name_es nm, brand, size_label, net_qty, net_unit,
                 public.c_kw_cat(name_es) cat, id
            from c_flyer_offers where store = p_store and flyer = p_flyer and item_id is null and how = 'cuenta' and length(name_es) between 6 and 90) x
   where cat is not null and cat <> '-' and not public.c_nonfood(cat)
   order by k, id
  on conflict (store, ext_id) do nothing;
  get diagnostics n = row_count;
  update c_flyer_offers o set item_id = i.id, match_score = 1 from c_items i
   where o.store = p_store and o.flyer = p_flyer and o.item_id is null and o.how = 'cuenta' and i.store = p_store and not i.excluded
     and i.ext_id = 'fl-' || md5(public.norm_name(o.name_es) || '|' || coalesce(o.net_qty::text, ''));
  return n;
end $$;

create or replace function public.c_flyer_apply(p_store text)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare a int; b int; c int; d int; hoy date := (now() at time zone 'Europe/Madrid')::date;
begin
  update c_items i set fl_price = null, fl_old = null, fl_from = null, fl_to = null, fl_plus = null, fl_promo = null
   where i.store = p_store and i.fl_price is not null and (i.fl_to < hoy
     or not exists (select 1 from c_flyer_offers o where o.item_id = i.id and o.valid_to >= hoy));
  -- si hay varias, manda la que vale hoy (y de esas, la más barata); si no, la próxima
  update c_items i set fl_price = o.price, fl_old = o.old_price, fl_from = o.valid_from, fl_to = o.valid_to, fl_plus = o.lidl_plus, fl_promo = o.promo_text,
         size_label = coalesce(i.size_label, o.size_label), net_unit = case when i.net_qty is null then o.net_unit else i.net_unit end, net_qty = coalesce(i.net_qty, o.net_qty)
    from (select distinct on (item_id) * from c_flyer_offers where store = p_store and item_id is not null and valid_to >= hoy
          order by item_id, (valid_from <= hoy) desc, case when valid_from > hoy then valid_from end, price) o
   where i.id = o.item_id and (i.net_qty is null or o.net_qty is null or i.net_unit is distinct from o.net_unit or abs(i.net_qty - o.net_qty) <= i.net_qty * 0.1)
     and (i.fl_price, i.fl_old, i.fl_from, i.fl_to, i.fl_plus, i.fl_promo) is distinct from (o.price, o.old_price, o.valid_from, o.valid_to, o.lidl_plus, o.promo_text);
  get diagnostics a = row_count;
  -- 1) acabó la oferta: fuera el precio de folleto
  update c_items set price = null, unit_price = null, old_price = null, promo_until = null, promo_text = null, active = false, price_src = null, price_date = null
   where store = p_store and price_src = 'folleto' and (fl_to is null or fl_to < hoy or fl_from > hoy);
  get diagnostics c = row_count;
  update c_items set price = null, unit_price = null, active = false, price_src = null, price_date = null
   where store = p_store and price_src = 'folleto_normal' and price_date < hoy - 60;
  -- 2) oferta en marcha: ese es su precio (con su promo de 2ª unidad / Lidl Plus)
  update c_items set price = fl_price, old_price = fl_old, promo_until = fl_to,
         promo_text = case when fl_promo is not null then fl_promo || case when fl_plus then ' con Lidl Plus' else '' end
                           when fl_plus then 'Con Lidl Plus' else null end,
         unit_price = case when net_qty > 0 and net_unit in ('kg','l') then round(fl_price / net_qty, 2) else null end,
         unit = case when net_qty > 0 and net_unit in ('kg','l') then net_unit else null end,
         active = true, price_src = 'folleto', price_date = fl_from
   where store = p_store and not excluded and fl_price is not null and hoy between fl_from and fl_to
     and (price is null or price_src in ('folleto', 'folleto_normal'))
     and ((price, price_src, promo_text) is distinct from (fl_price, 'folleto', case when fl_promo is not null then fl_promo || case when fl_plus then ' con Lidl Plus' else '' end when fl_plus then 'Con Lidl Plus' else null end) or not active);
  get diagnostics b = row_count;
  -- 3) sin oferta ni precio en la web: el precio normal del último folleto (el «antes», o el de una unidad si era promo de 2ª unidad)
  update c_items i set price = x.p, old_price = null, promo_until = null, promo_text = null,
         size_label = coalesce(i.size_label, x.s), net_qty = coalesce(i.net_qty, x.q), net_unit = case when i.net_qty is null then x.u else i.net_unit end,
         unit_price = case when coalesce(i.net_qty, x.q) > 0 and (case when i.net_qty is null then x.u else i.net_unit end) in ('kg','l') then round(x.p / coalesce(i.net_qty, x.q), 2) end,
         unit = case when coalesce(i.net_qty, x.q) > 0 and (case when i.net_qty is null then x.u else i.net_unit end) in ('kg','l') then (case when i.net_qty is null then x.u else i.net_unit end) end,
         active = true, price_src = 'folleto_normal', price_date = x.d
    from (select distinct on (item_id) item_id, coalesce(old_price, price) p, valid_to d, size_label s, net_qty q, net_unit u from c_flyer_offers
           where store = p_store and item_id is not null and valid_to < hoy and valid_to >= hoy - 60
             and (how = 'cuenta' or size_label is not null)  -- sin tamaño no se sabe a qué corresponde
             and (old_price is not null or (promo_text is not null and not lidl_plus))
           order by item_id, valid_to desc, match_score desc nulls last) x
   where i.id = x.item_id and (i.net_qty is null or x.q is null or i.net_unit is distinct from x.u or abs(i.net_qty - x.q) <= i.net_qty * 0.1) and not i.excluded and (i.price is null or i.price_src = 'folleto_normal')
     and ((i.price, i.price_date) is distinct from (x.p, x.d) or not i.active);
  get diagnostics d = row_count;
  perform public.c_store_only_refresh();
  return jsonb_build_object('con_folleto', a, 'precio_desde_folleto', b, 'retiradas', c, 'precio_normal', d);
end $$;

commit;

-- Folletos ya guardados que se quedaron sin emparejar, y todo al catálogo
select f.flyer, public.c_flyer_match('lidl', f.flyer) as emparejado, public.c_flyer_new('lidl', f.flyer) as nuevos
  from (select flyer from c_flyer_offers where store = 'lidl' group by flyer order by min(valid_from)) f;
select public.c_flyer_apply('lidl') as aplicado;
select count(*) filter (where price is not null and active) as con_precio, count(*) filter (where store_only) as solo_en_tienda from c_items where store = 'lidl' and not excluded;
notify pgrst, 'reload schema';
