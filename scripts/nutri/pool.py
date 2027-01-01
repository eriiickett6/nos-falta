# Todo lo que tiene tabla comprobada, con su clave: fichas de los súpers, etiquetas de Mercadona y Open Food Facts
import json,re,os,collections,pickle
from base import carga as base_carga, C, F, limpia
from elige import *
from clave import *; from ingred import valida
import offlib
from huella import huella
def racion_mal(d,L):
    """la columna «por ración» de la misma etiqueta no cuadra con algún número y nada más lo confirma: posible columna equivocada"""
    if not d: return False
    por=d.get('_por') or {}
    for q in L or []:      # una coma «recuperada» sin que otra lectura la viera
        for k in q.get('_coma') or []:
            if q.get(k)==d.get(k) and not any(z is not q and z.get(k)==d[k] and k not in (z.get('_coma') or []) for z in L) and 'O' not in (por.get(k) or '') and 'R' not in (por.get(k) or ''): return True
    for k in KS:
        if k in('kj','kcal') or d.get(k) is None or 'O' in (por.get(k) or ''): continue
        Q=[q for q in L or [] if q.get(k)==d[k] and (q.get('_cols') or 0)>=2]
        if Q and any(k in (q.get('_racmal') or []) for q in Q) and not any(k in (q.get('_rac') or []) for q in Q): return True
    return False
MARCA_SUPER={'mercadona':'hacendado','bonarea':'bonarea','lasirena':'la sirena','dia':'','condis':''}
def mejor(r):
    """bloque de 100 g/ml más fiable de una ficha"""
    best=None
    for b in r['B']:
        if b['base']=='racion' : continue
        b2,no=arregla(b); f,kc,m=coherente(b2,r['ing']); q=(len(f),b['base']=='?',b.get('prep') is True)
        if best is None or q<best[0]: best=(q,b2,f,kc,m,no)
    return best
def vacia(t): return not any((t.get(k) or 0)>0 for k in('kj','kcal','gra','hc','pro','az','sal'))
def propios():
    out=[]
    for r in base_carga().values():
        m=mejor(r)
        if not m: continue
        q,t,f,kc,av,no=m
        out.append(dict(id=r['id'],src=r['store'],name=r['name'],brand=r['brand'],cat=r['cat'],size=r['size'],ean=[e.lstrip('0') for e in r['ean']],t={k:t.get(k) for k in KS},base=t['base'],prep=t.get('prep'),fallos=f,aviso=av,arreglo=no,ing=r['ing'],legal=r['legal'],info=r['info']))
    return out
def etiquetas():
    M={}
    for l in open('raw_mercadona.jsonl'):
        x=json.loads(l)
        if not x.get('err'): M[x['ext']]=x
    P={r['ext_id']:r for r in C.values() if r['store']=='mercadona'}; out=[]
    for k in range(4):
        if not os.path.exists(f'etq_mercadona_{k}.jsonl'): continue
        for l in open(f'etq_mercadona_{k}.jsonl'):
            try: d=json.loads(l)
            except Exception: continue
            x=M.get(d['ext']); p=P.get(d['ext'])
            if not x or not p: continue
            R=[r for r in d['R'] if r.get('d')]; ok=[r for r in R if r['e']=='ok']; r=(ok or R or [None])[0]
            if not r: continue
            t={k:r['d'].get(k) for k in KS}; f,kc,av=coherente(t,x.get('ing'))
            out.append(dict(id=p['id'],src='mercadona',name=p['name'],brand=p.get('brand'),cat=p['cat_id'],size=p['size_label'],ean=[str(x['ean']).lstrip('0')] if x.get('ean') else [],t=t,base=r['d']['base'],prep=None,fallos=f+([] if r['e']=='ok' and not racion_mal(r['d'],r.get('L')) else ['etiqueta dudosa']),aviso=av,arreglo=[],ing=limpia(x.get('ing')),legal=limpia(x.get('legal')),info=limpia(x.get('desc'))))
    return out
CIERRE=re.compile(r'(?i)informaci[oó]n nutricional|valor(?:es)? (?:energ|nutri|medio)|energ[ií]a|conservar |cons[eé]rvese|mantener |modo de |consumir |una vez abierto|peso neto|fabricado|elaborado por|envasado|n[uú]mero de lote|puede contener|traz[ao]s? de|tama[ñn]o de ref|por 100|ingredients:|ingr[eé]dients')
def ing_de_texto(tx):
    """lista de ingredientes dentro del texto de una foto de etiqueta (menos fiable: solo sirve para el tipo de producto)"""
    m=re.search(r'(?i)ingredientes?\s*[:.]?\s*',tx or '')
    if not m: return None
    r=tx[m.end():m.end()+900]; q=CIERRE.search(r,8); r=r[:q.start()] if q else r[:500]
    return re.sub(r'\s+',' ',r).strip(' .,;') or None
def lineas(pat):
    R={}
    for k in range(4):
        f=pat.format(k)
        if not os.path.exists(f): continue
        for l in open(f):
            try: d=json.loads(l)
            except Exception: continue
            R[d['id']]=d
        if '{' not in pat: break
    return R
def eia():
    """etiquetas en foto de HiperDino y Ahorramas: 1.ª lectura, 2.ª oportunidad (dos motores que dan exactamente lo mismo) y, en HiperDino, la foto 3"""
    R1,R3,S1,S3=lineas('eial_{}.jsonl'),lineas('eial3_{}.jsonl'),lineas('seg_eial.jsonl'),lineas('seg_eial3.jsonl'); out=[]
    for i in sorted(set(R1)|set(R3)):
        p=C.get(i)
        if not p: continue
        d=R1.get(i) or R3[i]; fia=d.get('modo')=='limpia'; ing=d.get('ing')
        if ing: ing=re.sub(r'(?i)^\W*(?:lista de )?ingredientes?\W*(?:ingredientes?\W*)?','',ing)
        elif not fia: ing=ing_de_texto(d.get('tx'))
        if not ing and i in R3: ing=ing_de_texto(R3[i].get('tx')); fia=False
        eans=[]
        for z in (R1.get(i),R3.get(i)):
            e=re.search(r'(?<!\d)(84\d{11})(?!\d)',re.sub(r'(?<=\d) (?=\d)','',(z or {}).get('tx') or ''))
            if e: eans.append(e.group(1))
        r=dict(id=p['id'],src=p['store'],name=p['name'],brand=p.get('brand'),cat=p['cat_id'],size=p['size_label'],ean=eans[:1],ing=ing or None,ingok=fia,legal=None,info=None,arreglo=[],prep=None,modo=d.get('modo') or 'foto3',e=d.get('e'))
        op=[]      # (preferencia, tabla, base, fallos de lectura, de dónde, detalle)
        for pr,R,S,de in((0,R1,S1,'2'),(2,R3,S3,'3')):
            z=R.get(i); w=S.get(i)
            if z and z.get('d'):
                bien=z['e']=='ok' and not racion_mal(z['d'],z.get('L')); op.append((pr if bien else 8+pr,{k:z['d'].get(k) for k in KS},z['d']['base'],[] if bien else ['etiqueta dudosa'],de,z['d']))
            if w and w.get('t'): op.append((pr+1,{k:w['t'].get(k) for k in KS},w['t']['base'],[],de+'s',{}))
        if op:
            op.sort(key=lambda q:q[0]); _,t,base,fl,de,dd=op[0]; t,_=arregla(t); f,kc,av=coherente(t,ing); r.update(t=t,base=base,fallos=f+fl,aviso=av,falta=dd.get('_falta'),flojos=dd.get('_flojos'),de=de)
        else: r.update(t={k:None for k in KS},base='?',fallos=['sin tabla'],aviso=None)
        out.append(r)
    return out
def off():
    out=[]
    for l in open('off_sub.jsonl'):
        r=json.loads(l); v=offlib.valores(r)
        if v['gra'] is None and v['hc'] is None and v['pro'] is None: continue
        v,no=arregla(v); f,kc,av=coherente(v,r.get('ingredients_text'))
        out.append(dict(id='off:'+r['code'],src='off',name=r.get('product_name') or '',brand=re.sub(r'(?:xx|en|es|fr|ca):','',(r.get('brands') or r.get('brands_tags') or '')).replace(',',' '),cat=r.get('main_category'),cats=r.get('categories_tags'),size=r.get('quantity') or (r.get('product_quantity') and r['product_quantity']+' g'),ean=[r['code'].lstrip('0')],t=v,base='100g',prep=None,fallos=f,aviso=av,arreglo=no,ing=r.get('ingredients_text'),es='en:spain' in (r.get('countries_tags') or ''),ns=r.get('nutriscore_score'),ng=r.get('nutriscore_grade'),fg=r.get('food_groups_en'),mod=r.get('last_modified_datetime'),im=r.get('last_image_datetime'),nova=r.get('nova_group'),nadd=r.get('additives_n')))
    return out
def guardadas(ya):
    """lo leído otras veces (datos/tablas.jsonl.gz). Si el producto ha cambiado de nombre desde entonces no vale: hay que volver a leer su ficha"""
    out=[]
    if not os.path.exists('tablas.jsonl'): return out
    for l in open('tablas.jsonl',encoding='utf8'):
        d=json.loads(l)
        if d.get('sin') or d['id'] in ya: continue
        p=C.get(d['id'])
        if p and huella(p['name'])!=huella(d['name']): continue
        g=lambda k,c:p[c] if p else d.get(k)
        r=dict(id=d['id'],src=d['src'],name=g('name','name'),brand=(p or {}).get('brand') or d.get('brand'),cat=g('cat','cat_id'),size=g('size','size_label'),ean=d.get('ean') or [],t=dict(zip(KS,d['t'])),base=d['base'],prep=d.get('prep'),fallos=d.get('fallos') or [],aviso=d.get('aviso'),arreglo=[],ing=d.get('ing'),legal=None,info=None)
        for k in('ingok','modo','e','falta','flojos','de','co','ra'):
            if k in d: r[k]=d[k]
        out.append(r)
    return out
def a_ojo(L):
    """tablas leídas a ojo en la foto de la etiqueta (datos/leidas.json): mandan sobre lo que leyó el programa. Si el súper ha cambiado el nombre del producto, ya no valen"""
    if not os.path.exists('leidas.json'): return L
    M={}; D={r['id']:r for r in L}; n=0
    if os.path.exists('raw_mercadona.jsonl'):
        for l in open('raw_mercadona.jsonl'):
            x=json.loads(l)
            if not x.get('err'): M[x['ext']]=x
    for i,v in json.load(open('leidas.json')).items():
        i=int(i); p=C.get(i)
        if not p or huella(p['name'])!=v[0]: continue
        r=D.get(i)
        if not r:
            x=M.get(p.get('ext_id')) or {}; r=dict(id=i,src=p['store'],name=p['name'],brand=p.get('brand'),cat=p['cat_id'],size=p['size_label'],ean=[str(x['ean']).lstrip('0')] if x.get('ean') else [],ing=x.get('ing'),legal=None,info=None,arreglo=[],prep=None); L.append(r)
        r.update(t=dict(zip(KS,[None]+v[2:])),base=v[1],prep=None,fallos=[],aviso=None,e='ok',ojo=1); r.pop('falta',None); r.pop('flojos',None); n+=1
    print('leídas a ojo',n); return L
def pon_clave(L):
    for r in L:
        if r.get('ing') and r['src']!='off': r['ing0']=r['ing']; r['ing']=valida(r['ing'],r['name'])
        if r['src']=='off': r['k']=clave(r['name'],r['brand'])
        else: r['k']=clave(r['name'],r['brand'] or MARCA_SUPER.get(r['src']) or None,r['src']=='bonpreu')
        r['q']=cantidad(r['name'],r.get('size')) if r['src']!='off' else cantidad(r.get('size'),r['name'])
    return L
if __name__=='__main__':
    N=propios()+(etiquetas() if os.path.exists('raw_mercadona.jsonl') else [])+eia(); V=guardadas({r['id'] for r in N}); print('guardadas',len(V),'recién leídas',len(N))
    P=pon_clave(a_ojo(V+N)); O=pon_clave(off()) if os.path.exists('off_sub.jsonl') else []      # sin Open Food Facts se usan las confirmaciones guardadas ('co')
    pickle.dump((P,O),open('pool.pkl','wb')); 
    c=collections.Counter((r['src'],not r['fallos'] and not vacia(r['t'])) for r in P); print(c); print('off',len(O),sum(not r['fallos'] and not vacia(r['t']) for r in O))
