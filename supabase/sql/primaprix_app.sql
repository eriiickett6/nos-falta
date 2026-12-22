-- Primaprix (23/12/2026) · base de la APP (db-app)
insert into stores (id, name, notes, web_url, price_source) values
  ('primaprix', 'Primaprix', 'Outlet de marcas. Fichas públicas de su web (sitemap y JSON-LD), solo lo publicado en los últimos 45 días.', 'https://primaprix.eu', 'web')
on conflict (id) do nothing;
notify pgrst, 'reload schema';
