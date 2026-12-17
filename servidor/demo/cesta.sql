with t(term, store, ord) as (values
 ('leche semidesnatada','mercadona',1),('huevos','mercadona',2),('pan de molde','mercadona',3),('yogur natural','mercadona',4),
 ('aceite de oliva virgen extra','mercadona',5),('tomate triturado','mercadona',6),('macarrones','mercadona',7),('arroz','mercadona',8),
 ('papel higienico','mercadona',9),('pechuga de pollo','mercadona',10),('platano','mercadona',11),('detergente','mercadona',12),
 ('atun','dia',13),('galletas maria','dia',14),('cafe molido','dia',15),('garbanzos','dia',16),
 ('queso','lidl',17),('jamon','lidl',18),
 ('manzana','bonpreu',19),('cebolla','bonpreu',20),('patata','bonpreu',21),('tomate','bonpreu',22),('lechuga','bonpreu',23),
 ('cerveza','condis',24),('agua mineral','condis',25),('carne picada','bonarea',26),('salchichas','bonarea',27),('lomo','bonarea',28),
 ('pizza','aldi',29),('gel de ducha','aldi',30),('lavavajillas','aldi',31),('hummus','ametller',32),
 ('zumo de naranja','alcampo',33),('champu','alcampo',34),('servilletas','alcampo',35),('cacao','alcampo',36),
 ('mantequilla','mercadona',37),('espaguetis','dia',38),('lentejas','mercadona',39),('bolsas de basura','mercadona',40)),
pick as (select t.ord, t.term, c.* from t cross join lateral (
   select id, store, name, image_url, size_label, price, unit_price, unit, loose, cat_id from c_items
   where store = t.store and active and not excluded and price is not null and image_url is not null
     and nname like norm_name(t.term) || '%' order by length(name), price limit 1) c)
select json_agg(json_build_object('ord',ord,'term',term,'id',id,'store',store,'name',name,'img',image_url,'size',size_label,'price',price,'up',unit_price,'unit',unit,'loose',loose,'cat',cat_id,
  'ref',(select round(avg(o.price),2) from c_matches m join c_items o on o.id = case when m.a=p.id then m.b else m.a end
          where (m.a=p.id or m.b=p.id) and m.strict and o.store<>p.store and o.active and o.price is not null and o.price between p.price*0.5 and p.price*3)) order by ord)
from pick p;
