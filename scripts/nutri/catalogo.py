# Baja el catálogo completo (solo lectura, API pública de la app) por id, de 1000 en 1000
from api import *
import time,collections
C='id,store,ext_id,url,name,brand,image_url,size_label,net_qty,net_unit,pack_n,price,unit_price,unit,loose,store_cat,store_cat_path,cat_id,nname,active,excluded,updated_at,crit,nbrands,group_id,ean,store_only'
last=0; n=0; c=collections.Counter()
with open('catalogo.jsonl','w') as o:
    while True:
        for k in range(5):
            try: d,_=call(f'/rest/v1/c_items?select={C}&id=gt.{last}&order=id&limit=1000&excluded=eq.false&active=eq.true'); break
            except Exception as e: print('reintento',e,getattr(e,'read',lambda:b'')()[:200],flush=True); time.sleep(4*(k+1))
        else: raise SystemExit('no responde')
        if not d: break
        for r in d: o.write(json.dumps(r,ensure_ascii=False)+'\n'); c[r['store']]+=1
        n+=len(d); last=d[-1]['id']; time.sleep(.35)
print(n,c)
