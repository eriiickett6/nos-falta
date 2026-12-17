with t(term, ord, qty) as (values
 ('leche semidesnatada',1,6),('huevos frescos',2,1),('pan de molde',3,1),('yogur natural',4,1),('aceite de oliva virgen extra',5,1),('tomate triturado',6,2),
 ('macarrones',7,2),('arroz redondo',8,1),('papel higienico',9,1),('pechuga de pollo',10,1),('platano de canarias',11,1),('detergente',12,1),
 ('atun claro',13,1),('galletas',14,1),('cafe molido',15,1),('garbanzos cocidos',16,2),('queso rallado',17,1),('jamon serrano',18,1),
 ('manzana',19,1),('cebolla',20,1),('patatas',21,1),('tomate',22,1),('lechuga',23,1),('cerveza',24,1),('agua mineral',25,2),
 ('carne picada',26,1),('salchichas',27,1),('pizza',28,1),('gel de ducha',29,1),('lavavajillas',30,1),('hummus',31,1),
 ('zumo de naranja',32,1),('champu',33,1),('mantequilla',34,1),('espaguetis',35,2),('lentejas',36,1),('bolsas de basura',37,1),('cafe en capsulas',38,1),('fregasuelos',39,1),('pasta de dientes',40,1)),
pool as (select t.ord, t.term, t.qty, c.* from t cross join lateral (
   select id, store, name, image_url, size_label, price, unit_price, unit, loose, cat_id from c_items
   where store in ('mercadona','lidl','aldi','dia','condis','bonpreu','bonarea','alcampo','ametller') and active and not excluded and price is not null and image_url is not null
     and nname like norm_name(t.term) || '%' and length(name) < 60 order by price limit 60) c),
r as (select p.*, (select round(avg(o.price),2) from c_matches m join c_items o on o.id = case when m.a=p.id then m.b else m.a end
          where (m.a=p.id or m.b=p.id) and m.strict and o.store<>p.store and o.active and o.price is not null and o.price between p.price*0.7 and p.price*2) ref from pool p),
best as (select distinct on (ord) * from r where ref > price order by ord, (ref-price)/price between 0.04 and 0.6 desc, length(name), price)
select json_agg(json_build_object('ord',ord,'term',term,'qty',qty,'id',id,'store',store,'name',name,'img',image_url,'size',size_label,'price',price,'up',unit_price,'unit',unit,'loose',loose,'cat',cat_id,'ref',ref) order by ord) from best;
