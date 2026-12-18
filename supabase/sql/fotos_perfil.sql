-- Fotos de perfil (18/12/2026) · base de la APP (db-app)
-- Cada persona puede poner una foto en su cuenta. La app la recorta a 256×256 y la manda en JPEG
-- (unos 10-25 KB) como texto «data:image/jpeg;base64,…»: no hace falta guardar archivos aparte.
-- Las personas de la casa sin cuenta (por ejemplo, las de la casa de ejemplo) llevan la foto en members.photo;
-- la de ejemplo apunta a una imagen de la web (img/demo/*.jpg).
-- Aplicar en el VPS:  docker compose exec -T db-app psql -U supabase_admin -h localhost -v ON_ERROR_STOP=1 < fotos_perfil.sql

begin;

alter table public.profiles add column if not exists photo text;
alter table public.members  add column if not exists photo text;

alter table public.profiles drop constraint if exists profiles_photo_ok;
alter table public.profiles add constraint profiles_photo_ok check (
  photo is null or (length(photo) <= 60000 and photo ~ '^data:image/(jpeg|webp|png);base64,[A-Za-z0-9+/=]+$'));

alter table public.members drop constraint if exists members_photo_ok;
alter table public.members add constraint members_photo_ok check (
  photo is null
  or photo ~ '^img/demo/[a-z0-9_-]+\.(jpg|webp)$'
  or (length(photo) <= 60000 and photo ~ '^data:image/(jpeg|webp|png);base64,[A-Za-z0-9+/=]+$'));

-- Poner o quitar mi foto (null = quitar). Devuelve lo mismo que me_get().
create or replace function public.me_photo(p_photo text default null)
returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u uuid := me_uid(); f text := nullif(trim(coalesce(p_photo, '')), '');
begin
  if u is null then raise exception 'sin_sesion'; end if;
  if not exists (select 1 from profiles where user_id = u) then raise exception 'falta_perfil'; end if;
  if f is not null and (length(f) > 60000 or f !~ '^data:image/(jpeg|webp|png);base64,[A-Za-z0-9+/=]+$') then
    raise exception 'foto_no_valida';
  end if;
  update profiles set photo = f where user_id = u;
  return me_get();
end $$;

-- Fotos de las personas de una casa: {"<member_id>": "<foto>"}. Solo las que tienen foto.
-- Va aparte de hh_state para que la lista (que se pide cada pocos segundos) no cargue las imágenes cada vez.
create or replace function public.hh_photos(p_code text)
returns jsonb language sql stable security definer set search_path to 'public', 'extensions' as $$
  select coalesce(jsonb_object_agg(mm.id, coalesce(pf.photo, mm.photo)), '{}')
  from members mm left join profiles pf on pf.user_id = mm.user_id
  where mm.household_id = hh_id(p_code) and coalesce(pf.photo, mm.photo) is not null
$$;

revoke all on function public.me_photo(text) from public;
grant execute on function public.me_photo(text) to authenticated;
grant execute on function public.hh_photos(text) to anon, authenticated;

commit;

-- PostgREST lee las funciones nuevas al recargar el esquema:
notify pgrst, 'reload schema';
