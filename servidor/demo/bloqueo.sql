-- Casa de ejemplo (demo): nadie puede cambiar nada. Solo el script de la demo (con nf.seed = on) puede escribir.
alter table households add column if not exists demo boolean not null default false;
create or replace function demo_ro() returns trigger language plpgsql as $$
declare h uuid;
begin
  if coalesce(current_setting('nf.seed', true), '') = 'on' then return coalesce(new, old); end if;
  if tg_table_name = 'households' then h := coalesce(old.id, new.id);
  elsif tg_table_name = 'receipt_splits' then select household_id into h from receipts where id = coalesce(new.receipt_id, old.receipt_id);
  else h := coalesce(new.household_id, old.household_id); end if;
  if exists (select 1 from households where id = h and demo) then raise exception 'demo_solo_lectura'; end if;
  return coalesce(new, old);
end $$;
do $$ declare t text; begin
  foreach t in array array['households','members','list_items','receipts','receipt_splits','pantry','hh_watch','invites'] loop
    execute format('drop trigger if exists zz_demo_ro on %I', t);
    execute format('create trigger zz_demo_ro before insert or update or delete on %I for each row execute function demo_ro()', t);
  end loop; end $$;
