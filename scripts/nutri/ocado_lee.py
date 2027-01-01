# Alcampo y Bonpreu: baja de NUESTRO catálogo (tabla c_nutri_raw) los ingredientes y la tabla que el lector del servidor va guardando.
# No abre ninguna página de los súpers. Se ejecuta en trabajo/ después de catalogo.py y antes de pool.py.
import json,re,collections
from huella import huella
def sin_titulo(t):
    """«<h4>Ingredientes:</h4> …», «SECALLONA.<br>INGREDIENTS: …»: la lista empieza después"""
    return re.sub(r'(?is)^.{0,160}?\bingredient(?:e?s)?\s*:(?:\s|</?(?:h4|p|b|strong)>|<br>)*','',t) if t else t
def filas(rows,C):
    """solo sirve si la ficha leída se llamaba igual que el producto de hoy"""
    for d in rows:
        p=C.get(d['item_id'])
        if not p or p['store']!=d['store']: continue
        if huella(p['name'])!=huella(d['name']): yield d['store'],{'id':p['id'],'err':'otro nombre'}; continue
        yield d['store'],{'id':p['id'],'tit':d['name'],'ing':sin_titulo(d['ing']),'nut':d['tab']}
def baja():
    from api import call
    last=0; R=[]
    while True:
        d,_=call(f'/rest/v1/c_nutri_raw?select=item_id,store,name,ing,tab&item_id=gt.{last}&order=item_id&limit=1000')
        if not d: return R
        R+=d; last=d[-1]['item_id']
if __name__=='__main__':
    import urllib.error
    try: R=baja()
    except urllib.error.HTTPError as e:
        if e.code==404: raise SystemExit('El servidor aún no tiene c_nutri_raw: falta ejecutar servidor/scripts/aplicar_2027-01-01.sh')
        raise
    C={}
    for l in open('catalogo.jsonl'): r=json.loads(l); C[r['id']]=r
    O={s:open(f'raw_{s}.jsonl','w') for s in('alcampo','bonpreu')}; c=collections.Counter()
    for s,d in filas(R,C): O[s].write(json.dumps(d,ensure_ascii=False)+'\n'); c[s,'con tabla' if d.get('nut') else d.get('err') or 'sin tabla']+=1
    print(dict(c))
