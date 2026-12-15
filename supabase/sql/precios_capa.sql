-- Capa de precios (rama claude/capa-precios, 15/12/2026). Proyecto CATÁLOGO (xmkwfrfxyvwhpbupmrpp).
-- Sin drop/delete/truncate: solo crea objetos nuevos y añade columnas (norma 8).
-- NO APLICADO TODAVÍA: aplicarlo cuando Eric lo revise (ver worker/DECISIONS.md).

create schema if not exists ops;

-- ── Fase 0: robots, salud, bloqueos y cola del worker ─────────────────────────
create table if not exists ops.robots_snapshots (
  host text primary key, hash text not null, fetched_at timestamptz default now());

alter table ops.crawl_plan add column if not exists platform text;
alter table ops.crawl_plan add column if not exists host text;
alter table ops.crawl_plan add column if not exists locked_until timestamptz;

create table if not exists ops.crawl_health (
  id bigint generated always as identity primary key,
  host text not null, code smallint not null, at timestamptz default now());
create index if not exists crawl_health_host_at on ops.crawl_health (host, at desc);

-- Bloqueos por host (el worker del VPS no siempre tiene fila en crawl_plan).
create table if not exists ops.host_locks (
  host text primary key, locked_until timestamptz not null, reason text, at timestamptz default now());

create table if not exists ops.price_jobs (
  id bigint generated always as identity primary key,
  host text not null, platform text not null, chain_id smallint not null,
  url text not null unique,
  status text not null default 'new'
    check (status in ('new','claimed','done','parked','gone','robots','error')),
  tries smallint not null default 0,
  next_at timestamptz not null default now(),
  claimed_at timestamptz);
create index if not exists price_jobs_pick on ops.price_jobs (next_at) where status in ('new','parked','done','claimed');

-- ── Fase 2: precios ───────────────────────────────────────────────────────────
do $$ begin
  create type price_source as enum ('scrape','receipt','openprices','leaflet','feed');
exception when duplicate_object then null; end $$;

create table if not exists public.prices (
  id bigint generated always as identity primary key,
  chain_id smallint not null, store_id bigint,
  gtin13 text not null check (gtin13 ~ '^\d{13}$'),
  price numeric(8,2) not null check (price > 0 and price < 500),
  unit_price numeric(10,4), source price_source not null,
  observed_at date not null default current_date,
  created_at timestamptz not null default now(),
  name text,
  receipt_hash text, reporter uuid, confidence smallint default 1,
  status text default 'pending'
    check (status in ('pending','published','suspect','rejected')),
  unique (receipt_hash, gtin13));
create unique index if not exists prices_scrape_day on public.prices (chain_id, gtin13, observed_at) where source = 'scrape';
create index if not exists prices_lookup on public.prices (gtin13, chain_id, observed_at desc);

create table if not exists public.price_votes (
  id bigint generated always as identity primary key,
  price_id bigint not null references public.prices(id) on delete cascade,
  reporter uuid not null, motivo text, at timestamptz default now(),
  unique (price_id, reporter));

-- Nadie lee ni escribe estas tablas directamente: solo por las funciones de abajo.
alter table public.prices enable row level security;
alter table public.price_votes enable row level security;

-- Publicación: mismo producto/cadena/tienda/día, 2 reporteros distintos que coinciden ±2 %.
create or replace function public.pw_reconcile(p_chain smallint, p_store bigint, p_gtin text, p_day date)
returns void language sql as $$
  with c as (
    select id, reporter, price from public.prices
    where source = 'receipt' and chain_id = p_chain and store_id is not distinct from p_store
      and gtin13 = p_gtin and observed_at = p_day and status in ('pending','published'))
  update public.prices p set status = 'published', confidence = 2
  where p.status = 'pending' and p.id in (
    select a.id from c a join c b
      on a.reporter <> b.reporter and abs(a.price - b.price) <= 0.02 * least(a.price, b.price));
$$;

create or replace function public.pw_prices_after_ins() returns trigger language plpgsql as $$
begin
  if new.source = 'receipt' then
    perform public.pw_reconcile(new.chain_id, new.store_id, new.gtin13, new.observed_at);
  end if;
  return null;
end $$;
drop trigger if exists prices_reconcile on public.prices;
create trigger prices_reconcile after insert on public.prices
  for each row execute function public.pw_prices_after_ins();

-- Votos «precio mal»: el del propio reportero no cuenta; 2 votos distintos → suspect.
create or replace function public.pw_votes_before_ins() returns trigger language plpgsql as $$
begin
  if exists (select 1 from public.prices where id = new.price_id and reporter = new.reporter) then
    return null;
  end if;
  return new;
end $$;
create or replace function public.pw_votes_after_ins() returns trigger language plpgsql as $$
begin
  if (select count(distinct reporter) from public.price_votes where price_id = new.price_id) >= 2 then
    update public.prices set status = 'suspect' where id = new.price_id and status <> 'rejected';
  end if;
  return null;
end $$;
drop trigger if exists votes_skip_own on public.price_votes;
create trigger votes_skip_own before insert on public.price_votes
  for each row execute function public.pw_votes_before_ins();
drop trigger if exists votes_suspect on public.price_votes;
create trigger votes_suspect after insert on public.price_votes
  for each row execute function public.pw_votes_after_ins();

-- Subida de un ticket (desde web/ticket.html, rol anon). reporter = id anónimo del móvil.
-- p_lines: [{"gtin13":"…","price":1.23}, …]. Máx. 80 líneas y 10 tickets por reportero y día.
create or replace function public.pw_submit_receipt(p_chain smallint, p_store bigint, p_hash text,
                                                    p_reporter uuid, p_lines jsonb)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if p_hash !~ '^[0-9a-f]{64}$' then raise exception 'hash no válido'; end if;
  if jsonb_typeof(p_lines) <> 'array' or jsonb_array_length(p_lines) > 80 then raise exception 'líneas no válidas'; end if;
  if (select count(distinct receipt_hash) from prices
      where reporter = p_reporter and source = 'receipt' and created_at > now() - interval '1 day') >= 10 then
    raise exception 'demasiados tickets hoy';
  end if;
  insert into prices (chain_id, store_id, gtin13, price, source, receipt_hash, reporter)
  select p_chain, p_store, l->>'gtin13', (l->>'price')::numeric, 'receipt', p_hash, p_reporter
  from jsonb_array_elements(p_lines) l
  where (l->>'gtin13') ~ '^\d{13}$' and (l->>'price')::numeric > 0 and (l->>'price')::numeric < 500
  on conflict (receipt_hash, gtin13) do nothing;
  get diagnostics n = row_count;
  return n;
end $$;

create or replace function public.pw_vote_price(p_price_id bigint, p_reporter uuid, p_motivo text)
returns void language sql security definer set search_path = public as $$
  insert into price_votes (price_id, reporter, motivo) values (p_price_id, p_reporter, left(p_motivo, 200))
  on conflict (price_id, reporter) do nothing;
$$;

-- ── Funciones del worker (solo service_role) ─────────────────────────────────
create or replace function public.pw_claim_jobs(p_n int)
returns table (id bigint, host text, platform text, url text, chain_id smallint, tries smallint)
language sql security definer set search_path = public, ops as $$
  update ops.price_jobs j set status = 'claimed', claimed_at = now(), tries = j.tries + 1
  where j.id in (
    select q.id from ops.price_jobs q
    where q.next_at <= now()
      and (q.status in ('new','parked','done') or (q.status = 'claimed' and q.claimed_at < now() - interval '1 hour'))
      and not exists (select 1 from ops.host_locks l where l.host = q.host and l.locked_until > now())
    order by q.status = 'new' desc, q.next_at
    limit least(p_n, 200)
    for update skip locked)
  returning j.id, j.host, j.platform, j.url, j.chain_id, j.tries;
$$;

create or replace function public.pw_finish_job(p_id bigint, p_status text, p_hours int default 0)
returns void language sql security definer set search_path = public, ops as $$
  update ops.price_jobs set status = p_status, claimed_at = null,
    next_at = now() + case p_status when 'done' then interval '1 day'
                                    when 'gone' then interval '30 days'
                                    when 'robots' then interval '7 days'
                                    else make_interval(hours => greatest(p_hours, 1)) end
  where id = p_id;
$$;

create or replace function public.pw_push_prices(p_rows jsonb)
returns void language sql security definer set search_path = public as $$
  insert into prices (chain_id, gtin13, price, unit_price, source, name, status, confidence)
  select (r->>'chain_id')::smallint, r->>'gtin13', (r->>'price')::numeric, (r->>'unit_price')::numeric,
         'scrape', r->>'name', 'published', 3
  from jsonb_array_elements(p_rows) r
  on conflict (chain_id, gtin13, observed_at) where source = 'scrape'
  do update set price = excluded.price, unit_price = excluded.unit_price, created_at = now();
$$;

create or replace function public.pw_push_health(p_rows jsonb)
returns void language sql security definer set search_path = public, ops as $$
  insert into ops.crawl_health (host, code)
  select r->>'host', (r->>'code')::smallint from jsonb_array_elements(p_rows) r;
$$;

create or replace function public.pw_lock_host(p_host text, p_hours int, p_reason text)
returns void language sql security definer set search_path = public, ops as $$
  insert into ops.host_locks (host, locked_until, reason) values (p_host, now() + make_interval(hours => p_hours), p_reason)
  on conflict (host) do update set locked_until = excluded.locked_until, reason = excluded.reason, at = now();
  update ops.crawl_plan set locked_until = now() + make_interval(hours => p_hours) where host = p_host;
$$;

create or replace function public.pw_robots_snapshot(p_host text, p_hash text)
returns text language plpgsql security definer set search_path = public, ops as $$
declare prev text;
begin
  select hash into prev from ops.robots_snapshots where host = p_host;
  insert into ops.robots_snapshots (host, hash) values (p_host, p_hash)
  on conflict (host) do update set hash = excluded.hash, fetched_at = now();
  return prev;
end $$;

create or replace function public.pw_enqueue(p_rows jsonb)
returns int language plpgsql security definer set search_path = public, ops as $$
declare n int;
begin
  insert into ops.price_jobs (host, platform, chain_id, url)
  select r->>'host', r->>'platform', (r->>'chain_id')::smallint, r->>'url' from jsonb_array_elements(p_rows) r
  on conflict (url) do nothing;
  get diagnostics n = row_count;
  return n;
end $$;

-- ── Fase 6: frescura ─────────────────────────────────────────────────────────
create or replace view public.prices_fresh as
select distinct on (chain_id, gtin13)
  chain_id, gtin13, name, price, unit_price, source, observed_at,
  round(extract(epoch from now() - created_at) / 3600)::int as age_h,
  (now() - created_at) > interval '72 hours' as stale
from public.prices
where status = 'published'
order by chain_id, gtin13, created_at desc;

-- Permisos
revoke all on function public.pw_claim_jobs(int), public.pw_finish_job(bigint, text, int),
  public.pw_push_prices(jsonb), public.pw_push_health(jsonb), public.pw_lock_host(text, int, text),
  public.pw_robots_snapshot(text, text), public.pw_enqueue(jsonb) from public;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    grant execute on function public.pw_claim_jobs(int), public.pw_finish_job(bigint, text, int),
      public.pw_push_prices(jsonb), public.pw_push_health(jsonb), public.pw_lock_host(text, int, text),
      public.pw_robots_snapshot(text, text), public.pw_enqueue(jsonb) to service_role;
  end if;
  if exists (select 1 from pg_roles where rolname = 'anon') then
    grant execute on function public.pw_submit_receipt(smallint, bigint, text, uuid, jsonb),
      public.pw_vote_price(bigint, uuid, text) to anon, authenticated;
    grant select on public.prices_fresh to anon, authenticated;
  end if;
end $$;
