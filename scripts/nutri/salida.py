# De final.pkl a los ficheros que lee la app: nutri/<id % 256>.json
# producto → [nota, medida (ver medida()), kcal, azúcar, saturada, sal, fibra, proteína, nº de aditivos, ultraprocesado, de dónde sale, alternativas, huella del nombre]
import pickle,json,sys,os,re,collections
from base import C; from huella import huella; from filtro import *; from reglas import *; from nucleo import nucleo; from ingred import nz
from final import marcas; from clave import palabras,raiz,MADRE
DEST=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../nutri')
MAN=json.load(open('manual.json')); SINF={int(k) for k,v in MAN.items() if isinstance(v,dict) and v.get('fib')==0}      # fibra de la ficha que no puede ser: no se enseña
FOTO={'mercadona','hiperdino','ahorramas'}
nivel=lambda n:5 if n>=80 else 4 if n>=60 else 3 if n>=40 else 2 if n>=20 else 1
def num(v,d):
    if v is None: return None
    v=round(float(v),d); return int(v) if v==int(v) else v
def origen(r,f):
    m=f['modo']
    if m=='agua' or f['tipo']=='agua': return 'w'
    if m in('fresco','basico','corte'): return 'r'
    if m=='otro tamaño': return 'o'
    if m=='propia' or f['src'] in(r['src'],'propia'):
        k=MAN.get(str(r['id'])); return 'e' if r['src'] in FOTO or isinstance(k,dict) and set(k)&{'kcal','sat','az','sal','pro'} else 'f'      # números corregidos a mano mirando el envase
    return f['src']
VOLU=re.compile(r'\d\s*(?:ml|cl|lts?|l|litros?)\b')
SOPA=re.compile(r'^(?:\S+ ){0,4}(?:sopas?|sopes|cremas?|caldos?|brous?|fumets?|consome|sopinstant|avecrem|cubitos?)\b'); SECO=re.compile(r'\bsobres?\b|pastilla|cubito|cacito|avecrem|deshidrat|doble caldo|sopinstant|instantane|maravilla|en polvo|\btang\b|soluble')
def medida(r,f):
    """0 = por 100 g · 1 = por 100 ml · 2 = no se sabe si g o ml · 3 = por 100 ml, ya preparado (sopas de sobre, pastillas de caldo, refrescos en polvo). +4 si es una bebida (sus límites de bajo, medio y alto son otros)"""
    c=C.get(r['id']) or {}; n=nz(r['name']); t=f['t'] or {}; b=f['base']; vol=c.get('net_unit')=='l' or bool(VOLU.search(n+' '+nz(r['size'] or ''))); kc=t.get('kcal'); q=c.get('net_qty') if c.get('net_unit')=='kg' else None
    if f['tipo']=='bebida': return 4+(3 if not vol and re.search(r'polvo|\btang\b|soluble',n) and (kc is None or kc<=30) else 1 if vol or b=='100ml' else 0)
    if not vol and SOPA.search(n) and (kc is not None and kc<=60) and (b=='100ml' or SECO.search(n) or q and float(q)/(c.get('pack_n') or 1)<=.12): return 3
    if f['tipo']=='grasa' and (t.get('gra') or 0)>=85: return 0 if t['gra']>=96 or not vol else 1      # aceites: 100 g son 100 g de grasa; 100 ml, unos 92
    return {'100ml':1,'100g':0}.get(b,2) if vol else 0
def fila(r):
    f=r['fin'][1]; t=f['t'] or {}; o=origen(r,f)
    rob=bool(f.get('rob')) and 'kcal' in (f.get('pon') or [])        # la energía y los nutrientes no cuadran (la nota sale igual sea cual sea el error): no se enseñan ni las kcal ni la proteína
    if f.get('pon'): t={k:(None if k in f['pon'] and (k!='kcal' or rob) else v) for k,v in t.items()}; falta=set(f['pon'])      # lo que no declara la ficha no se enseña
    else: falta=set()
    if o=='w': return [100,5,0,0,0,0,None,0,None,None,'w',[],huella(r['name'])]
    kc=t.get('kcal') if t.get('kcal') is not None else (t['kj']/4.184 if t.get('kj') is not None else 9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0))
    ml=medida(r,f)
    sat=t.get('sat') if t.get('sat') is not None else (0 if (t.get('gra') or 0)<1 and not falta&{'sat','gra'} else None); az=t.get('az') if t.get('az') is not None else (0 if (t.get('hc') or 0)<1.5 and not falta&{'az','hc'} else None)
    fib=None if f['x'].get('fibmala') or r['id'] in SINF or f.get('de') in SINF else t.get('fib')
    up=f.get('up'); up=None if up is None else int(bool(up))
    return [max(1,min(100,int(f['n']))),ml,None if rob else round(kc),num(az,1),num(sat,1),num(t.get('sal'),2),num(fib,1),num(t.get('pro'),1),f.get('ad'),up,o,[],huella(r['name'])]
# lo que NUNCA puede perderse al proponer otro producto
GUARDA=[(k,re.compile(p)) for k,p in [('sin gluten',r'(?:sin|sense|s/) ?gluten|gluten free|celiac'),('sin lactosa',r'(?:sin|sense|s/) ?lactosa|lactose'),('vegano',r'vegan|100 ?% vegetal|vegetal|plant|soja|avena|almendra|arroz'),('eco',r'\beco\b|ecolog|\bbio\b|organic'),('sin azúcar',r'(?:sin|sense|s/|0 ?%|zero|cero) ?(?:de )?(?:azucar|sucre)|\bzero\b|\bcero\b|0,0'),('integral',r'integral'),('sin cafeína',r'(?:sin|sense) cafe|descafe'),('halal',r'halal'),('sin sal',r'(?:sin|sense|baj\w+ en) sal\b'),('infantil',r'infantil|nin[oy]s|kids'),('sin alcohol',r'(?:sin|sense) alcohol|0,0')]]
def guarda(n,r):
    n=nz(n); s={k for k,p in GUARDA if p.search(n)}
    if 'vegano' in s and nucleo(r['name']) not in('beb','yog','ques','emb','pizz','post') and not re.search(r'vegan|vegetal|plant',n): s.discard('vegano')
    return s
# palabras que no dicen qué es el producto: calidad, dieta, línea del súper, envase
CALI={raiz(w) for w in 'ecologico ecologica eco bio extra natural naturales integral light premium seleccion especial clasico tradicional artesano artesana casero casera original nuevo receta mini maxi fino fina finas lonchas suave intenso sabor estilo salseo naturmundo vegecampo lactea laktea mari marinera diante punto molino galleteca snack maniac alacena temptation eliges hacendado vitalday zero proteina protein proteinas fresco fresca congelado fibra vitaminas calcio digestiva familiar vaca cerdo gourmet tierno tierna'.split()}|{'~az0','~light','~prem','~prot','~fino','~artes','~tova','~desn','sinlactos','singluten','sinsal','bajosal','eco','extr','integral','sinhues','sinpiel'}
GENE=norm({raiz(w) for w in 'refresco galleta galletas salsa pasta bebida helado chocolate barrita barritas caramelo caramelos snack aperitivo aperitivos cereales turron bombon bombones pizza crema postre zumo nectar bizcocho tarta pan ensalada sopa caldo surtido golosina golosinas gominolas queso embutido preparado infusion pastel mermelada natillas batido patatas copa mousse paté pate agua'.split()})
# lo que cambia el producto aunque el resto del nombre se parezca: solo se propone otro que tenga lo mismo
FORM=[(k,re.compile(p)) for k,p in [('polvo',r'polvo|\bpols\b|soluble|instantane|a la taza|preparad[oa]|preparat|\bmix\b|mezcla para|sobres?\b|pastillas|cubitos|deshidrat|deshidratad'),('vasito',r'vasito|microondas|\bvaso\b'),('congelado',r'congelad|ultracong'),('concentrado',r'concentrad'),('untar',r'para untar|untable|crema'),('rallado',r'rallad|ratllat|en polvo'),('beber',r'liquid|para beber|bebible|\bbeber\b'),('helado',r'helad|gelat\b|sorbete|polo\b'),('barrita',r'barrit'),
 ('surtido',r'surtid|assort'),('relleno',r'rellen|farcit|con relleno'),('te',r'\bte\b|nestea|fuze ?tea|lipton|\btea\b'),('cafe',r'\bcafe|cappuccin|capuchin|latte|espresso|macchiato'),('kombucha',r'kombucha|kefir'),('energia',r'energetic|energy|monster|red bull|isoton|aquarius|powerade|gatorade'),
 ('frito',r'\bfrit[oa]?s?\b|frita|fregid|churrer'),('crujiente',r'crujient|crunch|cruixent|crispy'),('asado',r'\basad|rostit|barbacoa|a la brasa'),('encurtido',r'encurtid|vinagr|escabech|alin'),('caramelizado',r'carameliz|garrapin|con miel|con azucar|azucarad'),('maiz',r'\bmaiz|blat de moro|nacho|tortita|panizo'),('wok',r'\bwok\b'),('arroz',r'sushi|risotto|basmati|jazmin|jasmin|\bbomba\b|arborio|carnaroli|\bthai\b'),
 ('ahumado',r'ahumad|fumat'),('rebozado',r'rebozad|empanad|arrebossad|a la romana|nugget'),('coco',r'coco\b'),('picante',r'picant'),
 ('dentro',r'kit ?kat|oreo|lacasitos|milka|filipinos|nocilla|nutella|conguitos|m&m|kinder|\blion\b|smarties|toblerone|\bdaim\b|huesitos|lotus|galleta|cookie|brownie|chocolat|cacao|choco|caramel|vainilla|vanilla|nata\b|fresa|maduix|platano|banana')]]
def principal(r,MK):
    """la palabra que dice qué es (la primera que no es marca ni envase)"""
    for w in palabras(r['name'],r['src']=='bonpreu'):
        for z in ([raiz(w)] if isinstance(w,str) else []):
            z=next(iter(norm({z})))
            if len(z)<3 or MK.get(z,0)>=.5 or z in CALI or not re.search('[a-zñ]',z): continue
            return z
    return None
PESCA=re.compile(r'\b(?:atun|tonyina|bonito|sardin\w*|caballa|melva|ventresca|mejillon\w*|musclos|anchoa\w*|calamar\w*|pulpo|pop|zamburin\w*|chipiron\w*|berberech\w*)\b')
def precio_ok(c,q):
    """el precio por kilo o litro cuadra con el precio y el tamaño (si no, la comparación de precio no vale)"""
    p,u=c.get('price'),c.get('unit_price')
    if p is None or not u or float(p)<=0: return False
    if not q or c.get('unit') not in('kg','l'): return True
    T={x for x in(q[0],q[2],q[0]*q[1]) if x}; return any(abs(float(p)/(x/1000)/float(u)-1)<=.12 for x in T)
def alternativas(T,MK,N):
    G=collections.defaultdict(list)
    for r in T:
        if r['id'] not in N or N[r['id']][10]=='w': continue
        c=C.get(r['id'])
        if not c or c.get('unit_price') is None or not c.get('active',True) or c.get('loose') or c.get('excluded'): continue
        if not precio_ok(c,r['q']): continue
        k=norm({w for w in r['k'] if MK.get(w,0)<.5 and w not in NEUT and not es_neutra(w) and not re.fullmatch(r'[\d.%x+-]+',w)})
        r['_k']=k-CALI; r['_m']={w for w in r['k'] if MK.get(w,0)>=.5}-MADRE; r['_p']=principal(r,MK); r['_u']=(c['unit'],float(c['unit_price'])); r['_g']=guarda(r['name'],r); r['_f']={k for k,p in FORM if p.search(nz(r['name']))}|{m.group(0) for m in FORM[-1][1].finditer(nz(r['name']))}; r['_n']=nucleo(r['name']); G[(r['src'],r['cat'],c['unit'],r['_p'],r['_n'],r['fin'][1]['tipo'])].append(r)
    alt=0
    for (st,cat,un,p,nu,ti),L in G.items():
        if not p: continue
        for r in L:
            n=N[r['id']][0]; B=[]
            for s in L:
                m=N[s['id']][0]
                if s is r or m<n+10 or nivel(m)<=nivel(n) or s['_u'][1]>r['_u'][1]*1.05 or s['_u'][1]<r['_u'][1]*.2 or not r['_g']<=s['_g'] or r['_f']!=s['_f'] or ('vegano' in s['_g'])!=('vegano' in r['_g']): continue
                if PESCA.search(nz(r['name'])) and re.search(r'aceite|\boli\b|escabeche|escabetx',nz(r['name']+' '+s['name'])): continue      # unas etiquetas dan el pescado con el aceite y otras escurrido
                x,y=r['_k']-{p},s['_k']-{p}
                if x or y:
                    j=len(x&y)/len(x|y)
                    if j<.34: continue
                else:
                    j=1.
                    if p in GENE and not r['_m']&s['_m']: continue
                B.append((-round(j,1),-m,s['_u'][1],s['id']))
            if B: B.sort(); N[r['id']][11]=[b[3] for b in B[:5]]; alt+=1
    return alt
if __name__=='__main__':
    T,conf=pickle.load(open('final.pkl','rb')); P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O)
    N={r['id']:fila(r) for r in T if r['fin'][0]=='nota'}
    print('con nota',len(N),'con alternativa',alternativas(T,MK,N)); print(collections.Counter(v[10] for v in N.values()).most_common(30))
    os.makedirs(DEST,exist_ok=True); S=collections.defaultdict(dict)
    for i,v in N.items(): S[int(i)%256][str(i)]=v
    tot=0
    for k in range(256):
        b=json.dumps({i:S[k][i] for i in sorted(S[k],key=int)},ensure_ascii=False,separators=(',',':')); tot+=len(b); open(f'{DEST}/{k}.json','w').write(b)
    print('ficheros 256, total KB',tot//1024,'media KB',round(tot/1024/256,1)); pickle.dump(N,open('salida.pkl','wb'))
