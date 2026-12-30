-- Borrar mi cuenta (31/12/2026) · base de la APP (db-app)
-- Apple y Google exigen que se pueda borrar la cuenta desde la propia app; también es un derecho del RGPD.
-- Solo borra a quien la llama (me_uid()). Qué hace con cada una de sus casas:
--   · si en la casa hay alguien más con cuenta: la casa sigue igual. Se quita a esta persona y lo que apuntó o pagó
--     se queda sin nombre (la app lo enseña como «Alguien»).
--   · si no hay nadie más con cuenta: se borra la casa entera (lista, gastos, despensa…), porque nadie podría volver a entrar.
-- Después borra perfil, foto, invitaciones y el usuario de auth (email y contraseña). No se puede deshacer.
-- Aplicar en el VPS:  docker compose exec -T db-app psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 < borrar_cuenta.sql

begin;

create or replace function public.me_delete()
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u uuid := me_uid(); m record; casas int := 0;
begin
  if u is null then raise exception 'sin_sesion'; end if;

  for m in select mm.id, mm.household_id as h from members mm join households hh on hh.id = mm.household_id
           where mm.user_id = u and not hh.demo order by mm.household_id
  loop
    perform 1 from households where id = m.h for update;   -- si dos personas de la casa se borran a la vez, una espera a la otra
    if exists (select 1 from members where household_id = m.h and id <> m.id and user_id is not null) then
      delete from receipt_splits where member_id = m.id;
      update receipts   set paid_by   = null where paid_by   = m.id;
      update list_items set added_by  = null where added_by  = m.id;
      update list_items set bought_by = null where bought_by = m.id;
      update households set turn_member = null where id = m.h and turn_member = m.id;
      delete from members where id = m.id;
      -- que la casa no se quede sin nadie que la lleve
      if not exists (select 1 from members where household_id = m.h and role = 'admin') then
        update members set role = 'admin' where id = (select id from members where household_id = m.h and user_id is not null order by created_at limit 1);
      end if;
    else
      update households set turn_member = null where id = m.h;
      update price_reports set household_id = null where household_id = m.h;
      delete from receipt_splits where receipt_id in (select id from receipts where household_id = m.h);
      delete from receipt_lines  where receipt_id in (select id from receipts where household_id = m.h);
      delete from list_items where household_id = m.h;
      delete from receipts   where household_id = m.h;
      delete from pantry     where household_id = m.h;
      delete from hh_watch   where household_id = m.h;
      delete from invites    where household_id = m.h;
      delete from members    where household_id = m.h;
      delete from households where id = m.h;
      casas := casas + 1;
    end if;
  end loop;

  delete from invites    where to_user = u or from_user = u;
  delete from app_admins where user_id = u;
  delete from profiles   where user_id = u;
  delete from auth.users where id = u;                     -- arrastra sesiones e identidades
  return jsonb_build_object('ok', true, 'casas_borradas', casas);
end $$;

revoke all on function public.me_delete() from public, anon;
grant execute on function public.me_delete() to authenticated;

commit;

notify pgrst, 'reload schema';
