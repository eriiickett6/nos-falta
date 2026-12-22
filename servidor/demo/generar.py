#!/usr/bin/env python3
"""Genera demo/demo.sql: la casa de ejemplo «Piso de Gràcia» (solo lectura) con un mes de compras reales del catálogo."""
import json, datetime as dt, random
random.seed(7)
A = {x['ord']: x for x in json.load(open('demo/cesta2.json'))}
B = {x['ord']: x for x in json.load(open('demo/cesta.json'))}
cesta = [A[k] for k in sorted(A) if k not in (21, 40)] + [dict(B[k], qty=1) for k in (2, 9, 10, 32, 40) if k in B]
for x in cesta: x.setdefault('qty', 1)
by = {x['name']: x for x in cesta}
ahora = dt.datetime.now().replace(second=0, microsecond=0)
hoy = ahora.date()
ts = lambda d: q(d.isoformat()) + '::timestamp'
M = ['Laura', 'Pau', 'Marta', 'Iker']
q = lambda s: "'" + str(s).replace("'", "''") + "'" if s is not None else 'null'
n = lambda v: 'null' if v is None else str(v)
out = ["begin;", "set local nf.seed = 'on';",
 "do $$ declare h uuid; begin select id into h from households where invite_code='DEMOCASA'; if h is not null then delete from receipt_splits where receipt_id in (select id from receipts where household_id=h); update households set turn_member=null where id=h; delete from households where id=h; end if; end $$;",
 "insert into households(name, invite_code, postcode, place, lat, lon, radius_km, stores, settled_at, demo) select 'Piso de Gràcia', 'DEMOCASA', postcode, place, lat, lon, 5, array['mercadona','lidl','aldi','dia','condis','bonpreu','bonarea','alcampo','ametller'], (now() - interval '31 days'), true from pc_geo where postcode='08012';",
 "create temp table dm(nombre text, id uuid) on commit drop;"]
for i, m in enumerate(M):
    foto = q('img/demo/' + m.lower() + '.jpg')  # caras hechas por IA (no son personas reales)
    out.append(f"with x as (insert into members(household_id, display_name, role, photo, created_at) select id, {q(m)}, {q('admin' if i==0 else 'member')}, {foto}, (now() - interval '32 days' + interval '{i} minutes') from households where invite_code='DEMOCASA' returning id) insert into dm select {q(m)}, id from x;")
out.append("update households set turn_member=(select id from dm where nombre='Pau') where invite_code='DEMOCASA';")
H = "(select id from households where invite_code='DEMOCASA')"
mid = lambda m: f"(select id from dm where nombre={q(m)})"
# compras: (día, quién, productos)
viajes = [(29,'Laura'),(26,'Pau'),(23,'Marta'),(20,'Iker'),(17,'Laura'),(14,'Pau'),(11,'Marta'),(8,'Iker'),(5,'Laura'),(2,'Pau')]
random.shuffle(cesta)
grupos = [cesta[i::len(viajes)] for i in range(len(viajes))]
for (d, quien), prods in zip(viajes, grupos):
    cuando = dt.datetime.combine(hoy - dt.timedelta(days=d), dt.time(random.choice([12,13,18,19,20]), random.randint(0,59)))
    for p in prods:
        qty = p['qty']; tot = round(p['price']*qty, 2)
        ref = p.get('ref'); saved = round((ref-p['price'])*qty, 2) if ref and ref > p['price'] else 0
        raw = {'name': p['name'], 'img': p['img']}
        raw.update({'saved': saved, 'ref': ref, 'n': random.randint(2,5), 'paid_unit': p['price']} if ref else {'saved': 0, 'ref': None, 'n': 0})
        anyadio = random.choice(M)
        out.append(f"""with r as (insert into receipts(household_id, store_id, paid_by, total, status, raw, note, purchased_at, created_at)
  values ({H}, {q(p['store'])}, {mid(quien)}, {tot}, 'confirmed', {q(json.dumps(raw, ensure_ascii=False))}::jsonb, {q(p['name'] + (' ×'+str(qty) if qty>1 else ''))}, {ts(cuando)}, {ts(cuando)}) returning id)
insert into list_items(household_id, c_item_id, custom_name, c_name, c_img, c_cat, c_size, c_store, c_price, c_loose, c_unit, qty, added_by, bought_by, bought_at, receipt_id, created_at)
  select {H}, {p['id']}, {q(p['name'][:80])}, {q(p['name'])}, {q(p['img'])}, {q(p.get('cat'))}, {q(p.get('size'))}, {q(p['store'])}, {p['price']}, {str(bool(p.get('loose'))).lower()}, {q(p.get('unit'))}, {qty}, {mid(anyadio)}, {mid(quien)}, {ts(cuando)}, id, {ts(cuando-dt.timedelta(days=random.randint(1,3)))} from r;""")
# gastos de la casa que no son de la lista
for d, quien, total, store, nota in [(28,'Marta',23.40,'mercadona','Compra grande del finde'),(19,'Iker',12.75,'bonpreu','Fruta y verdura'),(12,'Laura',8.90,None,'Bombillas y pilas'),(4,'Pau',31.20,'aldi','Cena de piso')]:
    out.append(f"insert into receipts(household_id, store_id, paid_by, total, status, note, purchased_at) values ({H}, {q(store)}, {mid(quien)}, {total}, 'confirmed', {q(nota)}, {ts(dt.datetime.combine(hoy - dt.timedelta(days=d), dt.time(19,30)))});")
# lo que falta ahora (lista pendiente)
for nombre, quien, urg, nota, horas in [('Leche semidesnatada','Marta',True,None,5),('Huevos','Iker',False,'Docena',20),('Papel higiénico','Laura',True,'El paquete grande',30),('Plátano de Canarias','Pau',False,None,26),('Café molido','Marta',False,None,50),('Lavavajillas a mano','Iker',False,None,70),('Hummus','Laura',False,'Para la cena del viernes',8)]:
    p = next((x for x in cesta if x['name'].lower().startswith(nombre.lower()[:8])), None)
    if not p: continue
    cuando = ahora - dt.timedelta(hours=horas)
    out.append(f"insert into list_items(household_id, c_item_id, custom_name, c_name, c_img, c_cat, c_size, c_store, c_price, c_loose, c_unit, qty, added_by, urgent, note, created_at) values ({H}, {p['id']}, {q(p['name'][:80])}, {q(p['name'])}, {q(p['img'])}, {q(p.get('cat'))}, {q(p.get('size'))}, {q(p['store'])}, {p['price']}, {str(bool(p.get('loose'))).lower()}, {q(p.get('unit'))}, 1, {mid(quien)}, {str(urg).lower()}, {q(nota)}, {ts(cuando)});")
# dos marcas conocidas, para que se vea «Ahorra más» (cambiar a la marca equivalente). Precios del 22/12/2026
for k, p in enumerate([{'id': 1149356, 'name': 'NUTELLA Crema al cacao con avellanas 400 g.', 'image_url': 'https://www.compraonline.alcampo.es/images-v3/37ea0506-72ec-4543-93c8-a77bb916ec12/a506a794-d55c-4c29-9bc9-8549897d0837/300x300.jpg', 'size_label': '400g', 'price': 4.94, 'unit': 'kg', 'store': 'alcampo', 'cat_id': 'desayuno.untables'},
  {'id': 1177101, 'name': 'NESCAFÉ CLASSIC Café soluble natural 200 g.', 'image_url': 'https://www.compraonline.alcampo.es/images-v3/37ea0506-72ec-4543-93c8-a77bb916ec12/81d50bf0-36c1-4b11-8b3f-09735e68e38c/300x300.jpg', 'size_label': '200g', 'price': 7.55, 'unit': 'kg', 'store': 'alcampo', 'cat_id': 'desayuno.cafe'}]):
    cuando = ahora - dt.timedelta(hours=8 + k)
    out.append(f"insert into list_items(household_id, c_item_id, custom_name, c_name, c_img, c_cat, c_size, c_store, c_price, c_loose, c_unit, qty, added_by, urgent, note, created_at) values ({H}, {p['id']}, {q(p['name'][:80])}, {q(p['name'])}, {q(p['image_url'])}, {q(p['cat_id'])}, {q(p['size_label'])}, {q(p['store'])}, {p['price']}, false, {q(p['unit'])}, 1, {mid(M[2 + k])}, false, null, {ts(cuando)});")
# despensa
for nombre, st, fz, exp in [('Aceite de oliva','hay',False,None),('Arroz','poco',False,None),('Pasta','hay',False,None),('Tomate triturado','hay',False,None),('Yogures','hay',False,3),('Leche','poco',False,None),('Carne picada','hay',True,24),('Pizza barbacoa','hay',True,None),('Café','poco',False,None),('Garbanzos','hay',False,190)]:
    out.append(f"insert into pantry(household_id, name, status, frozen, expires) values ({H}, {q(nombre)}, {q(st)}, {str(fz).lower()}, {q((hoy+dt.timedelta(days=exp)).isoformat()) if exp else 'null'});")
# productos vigilados (campana)
for nombre, objetivo in [('Aceite de oliva virgen extra',4.2),('Café molido Gold',None),('Detergente',3.2),('Cerveza',None)]:
    p = next((x for x in cesta if x['name'].startswith(nombre)), None)
    if p: out.append(f"insert into hh_watch(household_id, item_id, price0, name, img, store, size_label, target, created_at) values ({H}, {p['id']}, {round(p['price']*1.12,2)}, {q(p['name'])}, {q(p['img'])}, {q(p['store'])}, {q(p.get('size'))}, {n(objetivo)}, (now() - interval '22 days'));")
out.append("commit;")
open('demo/demo.sql','w').write('\n'.join(out)+'\n')
print(len(cesta), 'productos')
