# Tablas a las que les falta algún dato: si la nota sale casi igual con CUALQUIER valor posible de ese dato, la tabla vale (y ese dato no se enseña).
import re,itertools
from ingred import nz,corta,leyenda
from calcula import calcula,SALOK,SALNO
from elige import cal
MARGEN=4        # puntos de diferencia que se admiten entre el mejor y el peor caso (el error es, como mucho, la mitad)
FECULA=[(re.compile(r'garbanz|cigro|alubia|lentej|llent|judion|fabes|mongete|judias? (?:blanca|pinta|roja|negra)'),.2),(re.compile(r'\barroz|\barros\b|pasta|harina|farina|macarr|espagu|spagh|fideo|fideu|cuscus|cous|penne|fusilli|galets|lasa|semola'),.08),(re.compile(r'\bpan\b|\bpa\b|picos|colines|rega[nñ]|tosta|cracker|biscot|panecill|baguette|chapata|hogaza'),.15)]
CARNE=re.compile(r'pollo|pavo|ternera|vacuno|cerdo|jamon|lomo|chorizo|salchich|fuet|merluza|atun|bacalao|salmon|sardin|anchoa|gamba|langostin|calamar|mejillon')
VERDURA=re.compile(r'salte|salsa|frit|rebozad|empanad|crema|sofrit|plato|arroz|pasta|pollo|jamon|atun|queso|bechamel|asad|\bsal\b|salad|al natural|frasco|lata|bote|conserva')
SALADA=re.compile(r'tomate|isoton|gazpach|sport|sales|vegetal|avena|civada|\barroz|soja|almendra|leche|llet|batido|yogur|kefir|caldo|consome|suero')
CONSAL=re.compile(r'(?:^|[ ,(:;])sal(?:$|[ ,.):;])|sales |salmuera|sodic|sodio|glutamat|salaz|salad[oa]|soja (?:salsa|\()|salsa de soja|bicarbonat|e-?\s?(?:250|251|316|500|450|451|331|339)')
def sin_sal(r,ti):
    """¿puede afirmarse que casi no lleva sal? → sal máxima posible, o None si no se sabe"""
    n=nz(r['name']); c=str(r['cat'] or ''); ing=r.get('ing'); i=nz(corta(ing)) if ing and not leyenda(ing) else None
    if i and len(i)>=5:
        if CONSAL.search(i): return None
        return .25
    if SALNO.search(n) or re.search(r'\bsal\b(?<!sin sal)|salad[oa]|salat',n): return None
    if SALOK.search(n): return .2
    if c.startswith('congelados.verdura') and not VERDURA.search(n): return .15
    if ti=='bebida' and not SALADA.search(n): return .1
    return None
def completa(r,t):
    """→ (tabla con los huecos puestos en el centro del margen, lista de datos puestos por nosotros) o None"""
    t=dict(t); fal=[m for m in('gra','hc','pro') if t.get(m) is None]; pon=[]; OP=[]
    k=t.get('kcal') if t.get('kcal') is not None else (t['kj']/4.184 if t.get('kj') is not None else None)
    if k is None:
        if fal or t.get('gra') is None: return None
        t['kcal']=round(cal(t),1); pon.append('kcal')
    elif len(fal)>1: return None
    elif fal:
        m=fal[0]; f=9 if m=='gra' else 4; c=9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0); fi=t.get('fib')
        b=(k-c-(2*fi if fi is not None else 0))/f; a=b if fi is not None else max(0.,(k-c-14)/f)
        if b<-.6: return None
        OP.append([(m,round(max(0.,a),1)),(m,round(max(0.,b),1))]); pon.append(m)
    if not fal and not pon and t.get('sat') is not None and t.get('az') is not None and t.get('sal') is not None: return None
    ti=calcula(r['name'],r['cat'],r['size'],{'kcal':100.,'gra':1.,'sat':.3,'hc':10.,'az':1.,'pro':1.,'sal':.1},r.get('ing'),r.get('base') or '100g').get('tipo'); n=nz(r['name'])
    g=max([t.get('gra') or 0]+[v for o in OP for q,v in o if q=='gra']); h=max([t.get('hc') or 0]+[v for o in OP for q,v in o if q=='hc'])
    if t.get('sat') is None: OP.append([('sat',round(.03*g,2)),('sat',round(.7*g,2))]); pon.append('sat')
    if t.get('az') is None:
        q=next((u for p,u in FECULA if p.search(n)),1.); OP.append([('az',0.),('az',round(h*q,2))]); pon.append('az')
    if t.get('sal') is None:
        s=sin_sal(r,ti)
        if s is None: return None
        OP.append([('sal',0.),('sal',s)]); pon.append('sal')
    N=[]
    for z in itertools.product(*OP):
        u=dict(t); u.update(z); x=calcula(r['name'],r['cat'],r['size'],u,r.get('ing'),r.get('base') or '100g')
        if x.get('n') is None: return None
        N.append(x['n'])
    if max(N)-min(N)>MARGEN: return None
    for o in OP: t[o[0][0]]=round((o[0][1]+o[1][1])/2,2)
    return t,pon
def sobran(t):
    """kcal declaradas que no salen de los nutrientes (+) o que faltan (−), con la fibra que declara; y las kcal declaradas"""
    k=t.get('kcal') if t.get('kcal') is not None else (t['kj']/4.184 if t.get('kj') is not None else None)
    return (None,None) if k is None or any(t.get(m) is None for m in('gra','hc','pro')) else (k-cal(t),k)
def hipotesis(t,ing=None):
    """la energía y los nutrientes no cuadran: las tablas que saldrían si el número equivocado fuese cada uno de ellos, o si unos vinieran por ración"""
    d,k=sobran(t); g=lambda m:t.get(m) or 0; c=cal(t); H=[dict(t),dict(t,kcal=round(c,1),kj=None)]
    for m,f,tope in(('gra',9,g('sat')),('hc',4,g('az')),('pro',4,0)):
        v=t[m]+d/f
        if max(0,tope-.1)<=v and v+sum(g(q) for q in('gra','hc','pro','sal') if q!=m)<=101: H.append(dict(t,**{m:round(v,1)}))
    if c>0 and k>0:
        f=k/c; u={q:(round(v*f,2) if q not in('kcal','kj') and v is not None else v) for q,v in t.items()}
        if sum(u.get(q) or 0 for q in('gra','hc','pro','sal'))<=101: H.append(u)
    if d>0 and t.get('fib') is None and ing:
        from fibmax import techo
        m=min(d/2,techo(ing,t.get('sal')))
        if m>=.5: H.append(dict(t,fib=round(m,1)))
    return H
def robusta(r,t,margen=MARGEN):
    """una tabla que no cuadra vale si la nota sale casi igual sea cual sea el número equivocado → (nota menor, nota mayor) o None"""
    if sobran(t)[0] is None or t.get('sat') is None and t['gra']>=1 or t.get('az') is None and t['hc']>=1.5 or t.get('sal') is None: return None
    N=[]
    for h in hipotesis(t,r.get('ing')):
        x=calcula(r['name'],r['cat'],r['size'],h,r.get('ing'),r.get('base') or '100g')
        if x.get('n') is None: return None
        N.append(x['n'])
    return (min(N),max(N)) if max(N)-min(N)<=margen else None
