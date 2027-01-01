# Decisión final producto a producto: qué tabla lleva, de dónde sale y qué nota le toca. Lo que no está claro NO lleva nota.
import pickle,sys,json,re,collections,os,time
from reglas import *; from filtro import *; from calcula import calcula; from tipo import tipo; from nucleo import choca; from frescos import fresco; from base import C; from choque import choque,grano; from ingred import leyenda,trocea,corta,nz
T0=time.time(); log=lambda *a:print(f'[{time.time()-T0:.0f}s]',*a,flush=True)
MAN=json.load(open('manual.json')); PAR=json.load(open('pares.json')) if os.path.exists('pares.json') else {}
A,X,N=pickle.load(open('res.pkl','rb')); P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O); OCR={r['id'] for r in P if r.get('modo')}
ING={r['id']:r for r in P}
ANAD=re.compile(r'^(?:sal\b|aceite|azucar|agua\b|especias?|mezcla de especias|hierbas|vinagre|harina|almidon|fecula|patatas?|jarabe|dextrosa|marinad|salmuera|caldo|tomate|queso|nata|huevo|pan |zumo|salsa|miel|relleno|pimenton|ajo)')
def anadidos(i,k=None):
    """lo que la propia ficha dice que lleva además del alimento (sal, aceite, salsa, patatas…). Si hay algo, el valor medio del alimento solo no vale. k: alimento básico"""
    p=ING.get(i); ing=(p or {}).get('ing')
    if not ing or re.search(r'\bno no\b|personas|remojo|minutos|dientes de ajo|\bcocer\b|\bhervir',nz(ing)): return []      # recetas e instrucciones, no ingredientes
    L=[nz(a) for a,_,_ in trocea(corta(ing)) if nz(a)]; X=[a for a in L[1:7] if ANAD.search(a)]
    if X and all(re.match(r'(?:sal|agua)\b',a) for a in X) and p['t'].get('sal') is not None and p['t']['sal']<=.12: return []
    if k: X=[a for a in X if not (a.startswith('miel') and k[0]=='miel' or a.startswith('agua') and re.search(r'congelad|pasta',k[0]) or re.match(r'sal\b',a) and (k[1].get('sal') or 0)>=.25)]
    return X
def lee_par(i):
    """pares.json: «123» esa ficha también vale · «123!» solo esa · «no:1,2» esas nunca · «no» nada por parecido → (ficha, solo esa, prohibidas, nada por parecido)"""
    v=PAR.get(str(i)) or ''; d=None; solo=nada=False; no=set()
    for z in re.findall(r'no:[\d,]+|\bno\b|\d+!?',v):
        if z=='no': nada=True
        elif z.startswith('no:'): no|={int(q) for q in z[3:].split(',') if q}
        else: solo=z.endswith('!'); d=int(z.rstrip('!'))
    return d,solo,no,nada
def cuadra(r,t):
    """si la ficha del súper trae algún número propio, ¿es el de esta tabla? Se admite que esté por ración (todos los números en la misma proporción)"""
    p=ING.get(r['id'])
    if not p or clase(r)<1 or MAN.get(str(r['id']))=='no' or r.get('est') in('buena','sola'): return True
    a=p['t']; n=m=0; R=[]
    for k,ab,re_ in(('kcal',6,.06),('gra',.8,.12),('sat',.5,.15),('hc',1.5,.1),('az',1.,.12),('pro',.8,.15),('sal',.12,.2)):
        x,y=a.get(k),t.get(k)
        if x is None or y is None: continue
        n+=1; m+=abs(x-y)>max(ab,re_*max(x,y))
        if x>.1 and y>.1: R.append(x/y)
    if n<2 or not m or m==1 and n>=5: return True
    if len(R)>=3:
        q=sorted(R)[len(R)//2]
        if abs(q-1)>.12 and sum(abs(z-q)<=.12*q+.02 for z in R)>=.8*len(R): return True
    return False
def estado(r):
    m=MAN.get(str(r['id']))
    if m=='no': return 'mala'
    if isinstance(m,dict):
        for k,v in m.items():
            if k=='tipo': r['tipoM']=v
            elif k=='ing': r['ing']=v
            elif k!='mot': r['t'][k]=v
        if any(k in m for k in('kcal','gra','hc','pro')) and 'kj' not in m: r['t']['kj']=None
        return 'buena'
    if m=='ok' or r['conf'] or r.get('ojo'): return 'buena'
    if r['dudosa']: return 'dudosa'
    if r['al'] or r.get('raro'): return 'rara'
    return 'sola'
NO=('higiene','limpieza','mascotas','bricolaje','bebe','hogar')
def prepara():
    T=[]; own={}
    for r in A: r['est']=estado(r); own[r['id']]=r
    for r in A+N:
        if r['src']!='x' and r.get('_v'): continue
        r['_v']=1; r.setdefault('est','nada')
        if r['est'] in('nada',):
            if tipo(r['name'],r['cat'],None,r['size'],None)[0] is None: r['ex']=True
        T.append(r)
    return T,own
FUERTE={'dia','gadis','condis','mercadona','veritas','lasirena','ametller'}      # fichas al día: menos del 2 % dice otra cosa que la mayoría (frescura.py)
FE={(int(k) if k.isdigit() else k):v for k,v in json.load(open('fechas_etq.json')).items()} if os.path.exists('fechas_etq.json') else {}
# Categorías en las que una etiqueta antigua casi nunca cambia la nota (cal_fecha3.py: ≤ 3-5 % a 8 puntos o más); en las demás, una etiqueta de antes de 2024 sin confirmar no se usa
ESTABLE=re.compile(r'(?:quesos\.|lacteos\.(?:leche|mantequilla|vegetal|yogur)|despensa\.(?:azucar|caldos|legumbres|pasta|conservas-veg|salsas|aceite)|snacks\.(?:golosinas|chocolate|frutos-secos)|congelados\.(?:helados|pescado|marisco|verdura)|desayuno\.(?:barritas|untables)|bebidas\.energeticas|charcuteria\.(?:salchichas|curados)|pescado\.(?:marisco|ahumado))')
FU=lambda s:'eia' if s in('hiperdino','ahorramas') else s        # las dos usan las mismas láminas de etiqueta: cuentan como una sola fuente
def clase(s):
    """2 = ficha al día · 1 = la del propio súper, algo menos al día · 0 = lámina de etiqueta antigua o sin fecha"""
    if s['src'] in FUERTE: return 2
    if s['src'] in('hiperdino','ahorramas'):
        a,b=FE.get(f"{s['id']}:3" if str(s.get('de') or '').startswith('3') else s['id'],(None,None)); d=a or b; return 2 if d and d>='2024' else 0
    return 1
def decl(s):
    """la tabla sin los datos que pusimos nosotros (rango.py): dos fichas solo se comparan por lo que declaran"""
    p=s.get('pon'); return s['t'] if not p else {k:v for k,v in s['t'].items() if k not in p and not(k=='kj' and 'kcal' in p)}
def con_fibra(t,u):
    """a la tabla t le falta la fibra que sí declara u: si sus calorías no salen sin ella, se le pone"""
    if t.get('fib') is not None or not u.get('fib') or u['fib']<1: return t
    k=t.get('kcal') if t.get('kcal') is not None else (t['kj']/4.184 if t.get('kj') is not None else None)
    if k is None or any(t.get(x) is None for x in('gra','hc','pro')): return t
    ex=k-9*t['gra']-4*t['hc']-4*t['pro']; return dict(t,fib=u['fib']) if abs(ex-2*u['fib'])<=max(6.,.03*k) and abs(ex-2*u['fib'])<=abs(ex)+.01*k else t
def fuertes(g,Z):
    """cuántas fuentes al día dicen lo mismo (las de otro tamaño cuentan la mitad)"""
    S={FU(s['src']) for _,s in g if clase(s)==2}; X={FU(s['src']) for _,s in Z if clase(s)==2 and FU(s['src']) not in S and dif(decl(g[0][1]),decl(s))==0}; return len(S)+.5*len(X)
def pesos(g):
    S={FU(s['src']) for _,s in g}; return len(S)+(.5 if any('off=' in s['conf'] for _,s in g) else .3 if any(s['conf'] for _,s in g) else 0)
from ingred import nz as norm_nz
def cubre(r,s):
    """¿alguna ficha con esa misma tabla nombra todo lo que nombra este producto? (si no, puede ser otro sabor)"""
    M=r['par'][1]
    if any(difs(r['k'],x['k'],es_neutra,r['name'],x['name'])==(set(),set()) and not choque(r['name'],x['name']) for x in M): return True
    if choque(r['name'],s['name'],r['cat'],s['cat']): return False
    a,b=difs(r['k'],s['k'],es_neutra,r['name'],s['name']); U=set().union(*[norm(x['k']) for x in M]); return not a-U
def grupos(L):
    G=[]
    for q,s in sorted(L,key=lambda l:bool(l[1].get('pon'))):
        for g in G:
            if dif(decl(g[0][1]),decl(s))==0: g.append((q,s)); break
        else: G.append([(q,s)])
    G.sort(key=lambda g:-pesos(g)); return G
def completa(g,own=None):
    """la tabla más completa del grupo (la propia primero); la fibra y los kJ que falten salen de las otras"""
    L=[s for _,s in g]; L.sort(key=lambda s:(own is None or s['id']!=own['id'],-sum(decl(s).get(k) is not None for k in KS),-len(s['conf']))); t=dict(L[0]['t'])
    for k in L[0].get('pon') or []:         # lo que habíamos puesto nosotros, si otra ficha lo declara, sale de ella
        v=next((s['t'][k] for s in L[1:] if s['t'].get(k) is not None and k not in(s.get('pon') or [])),None)
        if v is not None: t[k]=v
    for s in L[1:]:
        if t.get('fib') is None and s['t'].get('fib') is not None: t['fib']=s['t']['fib']
        if t.get('kj') is None and t.get('kcal') is not None and s['t'].get('kj') is not None and abs(s['t']['kj']-4.184*t['kcal'])<=.03*s['t']['kj']+4: t['kj']=s['t']['kj']
    return t,L[0]
def ingred_de(r,g):
    """la mejor lista de ingredientes: la propia si es texto de la ficha; si no, la del mismo producto en otro súper; la leída de una foto, la última"""
    c=[]
    floja=lambda s:s['id'] in OCR or leyenda(s.get('ing'))
    if r.get('ing') and r.get('est')!='mala': c.append((0 if not floja(r) else 2,-len(r['ing']),r['ing'],floja(r)))
    for _,s in g:
        if s.get('ing') and s['id']!=r['id']: c.append((1 if not floja(s) else 3,-len(s['ing']),s['ing'],floja(s)))
    if not c: return None,False
    c.sort(key=lambda z:z[:2]); return c[0][2],c[0][3]
def main():
    T,own=prepara(); R=[r for r in A if r['est'] in('buena','sola') and len(r['k'])>=2]; B=Banco(R,MK); log('productos',len(T),'con tabla buena',len(R),collections.Counter(r['est'] for r in A))
    byid={r['id']:r for r in A+N}; F={}; conf=[]; c=collections.Counter()
    V=[r for r in T if len(r['k'])>=1]
    for i,ix,d in B.tops([r['k'] for r in V],60):
        r=V[i]; dm,solo,noes,sinp=lee_par(r['id']); mp={w for w in r['k'] if MK.get(w,0)>=.5}-MADRE or {w for w in r['k'] if MK.get(w,0)>=.5}; L=[]
        usa=r['est'] in('buena','sola')
        if usa: L.append((True,r))
        if mp and len(r['k'])>=2 and not r.get('ex'):
            for j,x in zip(ix,d):
                s=R[j]
                if s['id']==r['id'] or s['id'] in noes or float(x)<.5 or not mp&s['k'] or choca(r['name'],s['name']) or choque(r['name'],s['name'],r['cat'],s['cat']) or grano(r['name'],s['name'],r['q'],s['q']) or str(r['id'])+'x' in MAN: continue
                if usa and s['src']==r['src']: continue          # cada ficha con su tabla: solo se contrasta con otros súpers
                a,b=difs(r['k'],s['k'],es_neutra,r['name'],s['name'])
                if a or b: continue
                mc=misma_cant(r['q'],s['q'])
                if mc is False and re.search(r'\b(?:atun|tonyina|bonito|sardin|caballa|melva|ventresca|mejillon|musclos)',norm_nz(r['name'])) and re.search(r'aceite|\boli\b',norm_nz(r['name'])): continue      # en las conservas con aceite la tabla cambia con el envase
                L.append((mc,s))
        if dm in own and own[dm]['est'] in('buena','sola'): L=([l for l in L if l[1]['id']==r['id']] if solo else L)+[(True,own[dm])]
        r['L']=L; M=[l for l in L if l[0] is not False]; Z=[l for l in L if l[0] is False]
        G=grupos(M); modo=None; g=None; mano=MAN.get(str(r['id'])); est=bool(ESTABLE.match(str(r['cat'] or ''))) and not re.search(r'noodle|yakisoba|yatekomo|yarroz|fusian|\bramen\b|(?:fideo|fideu|pasta)s? oriental',norm_nz(r['name']))
        val=lambda g:any(clase(s)>=1 for _,s in g) or est or any(clase(s)>=1 for _,s in Z if dif(decl(g[0][1]),decl(s))==0)      # vale: alguna ficha al día la respalda o es un alimento que no cambia de receta
        if usa and (mano=='ok' or isinstance(mano,dict)): g,modo=next(g for g in G if any(s['id']==r['id'] for _,s in g)),'propia'
        elif usa and clase(r)>=1 and not(r.get('pon') and any(val(g) and not any(s['id']==r['id'] or s.get('pon') for _,s in g) for g in G)):
            go=next(g for g in G if any(s['id']==r['id'] for _,s in g)); s0=fuertes(go,Z); modo='propia'; g=go
            for g1 in sorted((g for g in G if g is not go and val(g)),key=lambda g:-fuertes(g,Z))[:3]:
                n0,n1=notas_de(r,go,g1,M)
                if n0 is None or n1 is None or abs(n0-n1)<8: continue
                s1=fuertes(g1,Z); w1=len({FU(s['src']) for _,s in g1 if clase(s)==1})
                if s0>=1 and (s1==0 and w1<=1 or s0>=2*s1+1 or s0>=2 and s1<1): continue
                if s0<1 and s1==0 and not w1: continue
                if s1>=2 and s0<1 or s1>=3 and s1>=2*s0+1: g,modo=g1,'mayoría'
                else: conf.append((r,go,g1,n0,n1)); modo='conflicto'; g=None
                break
        elif not r.get('ex') or usa:
            VG=sorted((g for g in G if val(g)),key=lambda g:(all(s.get('pon') for _,s in g),-fuertes(g,Z),-pesos(g)))
            if VG:
                g1=VG[0]
                for g2 in VG[1:4]:
                    s1,s2=fuertes(g1,Z),fuertes(g2,Z); w2=len({FU(s['src']) for _,s in g2 if clase(s)==1})
                    if s1>=2*s2+1 and (s2>0 or s1>=2 or w2<=1) and not(s2==0 and w2==0 and s1<1): continue
                    n1,n2=notas_de(r,g1,g2,M)
                    if n1 is not None and n2 is not None and abs(n1-n2)>=8: conf.append((r,g1,g2,n1,n2)); modo='conflicto'; break
                if modo is None: g,modo=g1,'propia' if any(s['id']==r['id'] for _,s in g1) else 'gemelo'
            elif Z:
                G=[g for g in grupos(Z) if any(clase(s)>=1 for _,s in g) or est]; g1=G[0] if G else []
                if len({FU(s['src']) for _,s in g1})>=2 and (len(G)==1 or pesos(G[1])<=pesos(g1)-1): g,modo=g1,'gemelo otro tamaño'
            if modo is None and usa: modo='antigua'
            if modo in(None,'antigua') and str(r['id'])+'x' not in MAN and not sinp and r.get('par') and r['par'][0] in(2,3) and any(s!='off' for s in r['par'][3]):
                q=[s for s in r['par'][1] if s['src']!='off' and s['id'] not in noes and s['id'] in own and own[s['id']]['est'] in('buena','sola') and (clase(own[s['id']])>=1 or est) and not choca(r['name'],s['name']) and cubre(r,s)]
                if q: g,modo=[(True,own[s['id']]) for s in q],'pareja'
        if g and modo in('gemelo','gemelo otro tamaño','pareja') and dm is None and not cuadra(r,completa(g)[0]):
            g2=next((q for q in G if q is not g and val(q) and cuadra(r,completa(q)[0])),None); g,modo=(g2,'gemelo') if g2 else (None,'no cuadra')
        r['fibL']=None
        if g and modo in('propia','gemelo','mayoría'):      # la fibra que no declara y sí declara el mismo producto en otro súper
            t=completa(g,r if modo=='propia' else None)[0]
            if t.get('fib') is None:
                FV=sorted(u['fib'] for u in (con_fibra(t,s['t']) for _,s in L if s['id']!=r['id'] and s['t'].get('fib') is not None and dif(t,decl(s))<=1) if u.get('fib') is not None)
                if FV: r['fibL']=FV[len(FV)//2]; c['fibra de otro súper']+=1
        c[modo]+=1; r['modoF']=modo; r['g']=g
    log(c); pickle.dump((T,conf),open('final1.pkl','wb')); notas(T,conf)
def notas(T,conf):
    for r in T:
        i=str(r['id']); f=None
        if r['modoF']=='gemelo' and r.get('g') and str(r['cat']).startswith('fruta-verdura') and all(s['src']==r['src'] for _,s in r['g']) and fresco(r['name'],r['cat'],r['src'],r.get('brand')): r['g']=None; r['modoF']=None      # verdura fresca: mejor su valor medio que el de un bote del mismo súper
        if r['modoF']=='propia' and r.get('rob') and not r['conf'] and len(r['g'])==1 and str(r['cat']).startswith('fruta-verdura') and fresco(r['name'],r['cat'],r['src'],r.get('brand')): r['g']=None; r['modoF']=None      # su tabla no cuadra y es fruta o verdura fresca: mejor el valor medio
        if r.get('ex') and not r.get('g'): r['fin']=('exento',tipo(r['name'],r['cat'],None,r['size'],None)[1]); continue
        if r['modoF'] in('conflicto','no cuadra'): r['fin']=('conflicto',r['modoF'])
        elif r.get('g'):
            t,s0=completa(r['g'],r if r['est'] in('buena','sola') and r['modoF']=='propia' else None); ing,ocr=ingred_de(r,r['g'] if len(r['g'])>1 or r.get('ing') else [l for l in r.get('L') or [] if l[0] is not False] or r['g']); tm=r.get('tipoM') or next((s.get('tipoM') for _,s in r['g'] if s.get('tipoM')),None)
            if isinstance(MAN.get(i),dict) and MAN[i].get('tipo'): tm=MAN[i]['tipo']
            base=r.get('base') if r['modoF']=='propia' else s0.get('base')
            if tm is None:
                ti0=tipo(r['name'],r['cat'],ing,r['size'],t); FLOJO=('general','sin identificar')
                if ti0[0]!='general' or ti0[1] not in FLOJO: tm=ti0[0]
                else:           # el nombre no lo aclara: lo que digan los nombres del mismo producto en los otros súpers
                    vt=collections.Counter(z[0] for z in (tipo(s['name'],s['cat'],ing,s['size'],t) for _,s in r['g'] if s['id']!=r['id']) if z[1] not in FLOJO and z[0] is not None)
                    tm=vt.most_common(1)[0][0] if vt else ti0[0]
                if tm is None: r['fin']=('exento',tipo(r['name'],r['cat'],ing,r['size'],t)[1]); continue
            fl=r.get('fibL') if t.get('fib') is None else None; x=calcula(r['name'],r['cat'],r['size'],t if fl is None else dict(t,fib=fl),ing,base or '100g',fuerza=tm)
            if 'n' not in x: r['fin']=('sin nota',x.get('no')); continue
            src=('propia' if r['modoF']=='propia' else s0['src']); f=dict(n=x['n'],tipo=x['tipo'],t=t,base=base,ad=x.get('ad') if ing and not ocr else None,up=x.get('up') if ing and not ocr else None,ocr=ocr,src=src,modo=r['modoF'],de=s0['id'],x=x,ing=ing,rob=bool(s0.get('rob')) and all(s.get('rob') for _,s in r['g']),pon=[k for k in s0.get('pon') or [] if not any(s['t'].get(k) is not None and k not in(s.get('pon') or []) for _,s in r['g'])]); r['fin']=('nota',f)
            if fl is not None: f.update(fibm=fl,fibest=True)
        else: r['fin']=('sin datos','')
    # alimentos de un solo ingrediente: la fibra que falta sale de los demás (es el mismo alimento) y los que no traen tabla llevan la mediana de los que sí la traen
    from estandar import familia,medianas
    L=[]; fa={}
    for r in T:
        z=familia(r['name'],str(r['cat'] or ''),r.get('brand'),r.get('size'),r['fin'][0]!='nota')
        if z: fa[r['id']]=z
        if z and r['fin'][0]=='nota' and r['modoF']=='propia': L.append((z[0],r['fin'][1]['t'],r['fin'][1]['n'],r,z[1],z[2]))
    FIB={'avellana sin sal':9.7,'piñones':3.7,'nueces de macadamia sin sal':8.6,'lentejas rojas peladas':10.8,'zanahoria congelada':3.3}
    M={k:v for k,v in medianas(L).items() if v[0].get('gra') is not None and (v[0].get('kcal') or v[0].get('kj'))}; FN={}; err=collections.defaultdict(list)
    for k,(t,Z) in M.items():
        if k in FIB and t.get('fib') is None: t['fib']=FIB[k]
        ti,ing=Z[0][4],Z[0][5]; FN[k]=calcula(k,'despensa',None,t,ing,fuerza=ti)
        for z in Z:
            u=dict(z[1]); u['fib']=u.get('fib') if u.get('fib') is not None else t.get('fib'); q=calcula(k,'despensa',None,u,ing,fuerza=ti).get('n')
            if q is not None and FN[k].get('n') is not None: err[k].append(abs(q-FN[k]['n']))
    from cortes import corte
    CC=collections.defaultdict(list); CT={}
    for r in T:
        if r['fin'][0]=='nota' and r['modoF']=='propia' and str(r['cat']).startswith('carne.'):
            zc=corte(r['name'],r['src'])
            if zc: CC[zc].append(r)
    for zc,L in CC.items():
        import statistics
        if len(L)<4: continue
        t={k:(round(statistics.median(v),2) if len(v)>=.3*len(L) else None) for k in KS for v in [[r['fin'][1]['t'].get(k) for r in L if r['fin'][1]['t'].get(k) is not None]] if v}
        ti='general' if zc[0] in('pollo','pavo','conejo') else 'roja'; x=calcula(zc[1]+' de '+zc[0],'carne.fresca',None,t,None,fuerza=ti)
        if x.get('n') is None: continue
        ok=sum(abs(r['fin'][1]['n']-x['n'])<=8 for r in L)/len(L)
        if ok>=.8: CT[zc]=(x,t,len(L),ok)
    log('cortes de carne con valor estable:',{str(k):(v[0]['n'],v[2],round(v[3],2)) for k,v in CT.items()})
    raros=[]; nu=collections.Counter()
    for r in T:
        z=fa.get(r['id'])
        if r['fin'][0]=='nota' and z and z[0] in M and FN[z[0]].get('n') is not None:
            f=r['fin'][1]; t=dict(f['t']); m=M[z[0]][0]
            kc=lambda q:q.get('kcal') or (q.get('kj') or 0)/4.184
            if kc(t) and kc(m)>=50 and abs(kc(t)-kc(m))>.25*kc(m): continue      # «Alubias» de 90 kcal: son cocidas, no la legumbre seca
            if str(r['id']) in MAN and isinstance(MAN[str(r['id'])],dict) and 'tipo' in MAN[str(r['id'])]: continue
            fib0=t.get('fib'); ing=f['ing'] or z[2]
            if (f['x'] or {}).get('fibmala'): fib0=None      # la fibra que declara no cabe en la tabla: como si no la declarara
            if fib0 is None and m.get('fib') is not None: t['fib']=m['fib']
            x=calcula(r['name'],r['cat'],r['size'],t,ing,f['base'] or '100g',fuerza=z[1])
            if x.get('n') is None: continue
            if abs(x['n']-FN[z[0]]['n'])>8: raros.append((z[0],r['id'],x['n'],FN[z[0]]['n']))
            f.update(n=x['n'],tipo=x['tipo'],x=x,ing=ing); f['ad']=x.get('ad') if not f['ocr'] else None; f['up']=x.get('up') if not f['ocr'] else None; f['fibest']=fib0 is None and m.get('fib') is not None; f['fibm']=m.get('fib') if fib0 is None else None
        elif r['fin'][0]=='sin datos':
            if MAN.get(str(r['id'])+'x')=='nada': continue      # ni por parecido ni valor medio
            ti=tipo(r['name'],r['cat'],None,r['size'],None)
            if ti[0]=='agua': r['fin']=('nota',dict(n=100,tipo='agua',t={},base=None,ad=None,up=None,ocr=False,src='agua',modo='agua',de=None,x={},ing=None)); nu['agua']+=1; continue
            q=fresco(r['name'],r['cat'],r['src'],r.get('brand')); mas=anadidos(r['id'])
            if q and not mas:
                x=calcula(r['name'],r['cat'],r['size'],q['t'],None,'100g',fuerza=q['tipo'],fv=q['fv'])
                if x.get('n') is not None: r['fin']=('nota',dict(n=x['n'],tipo=q['tipo'],t=q['t'],base='100g',ad=0,up=0,ocr=False,src='usda',modo='fresco',de=q['row'],x=x,ing=None)); nu['fresco']+=1; continue
            if str(r['cat']).startswith('carne.') and not z and not mas:
                zc=corte(r['name'],r['src'])
                if zc in CT:
                    x=CT[zc]; r['fin']=('nota',dict(n=x[0]['n'],tipo=x[0]['tipo'],t=x[1],base='100g',ad=0,up=0,ocr=False,src='mediana',modo='corte',de=str(zc),x=x[0],ing=None)); nu['corte '+str(zc)]+=1; continue
            if z and z[0] in FN and not anadidos(r['id'],(z[0],M[z[0]][0])) and FN[z[0]].get('n') is not None and len(err[z[0]])>=3 and sum(e<=8 for e in err[z[0]])/len(err[z[0]])>=.85:
                x=FN[z[0]]; r['fin']=('nota',dict(n=x['n'],tipo=z[1],t=M[z[0]][0],base='100g',ad=0,up=None,ocr=False,src='mediana',modo='basico',de=z[0],x=x,ing=None)); nu['basico '+z[0]]+=1
    otro_tamaño(T,nu)
    log('sin tabla propia que ahora tienen valor medio:',sum(nu.values()),nu.most_common(12)); pickle.dump((M,FN,dict(err),raros),open('basicos.pkl','wb'))
    from unofib import rellena; log('fibra que faltaba en alimentos de un solo ingrediente (puesta, cambia la nota):',rellena(T))
    iguala(T); unificar(T)
    for r in T:      # le faltaban los ingredientes, hacían falta para la nota y no han aparecido en ninguna ficha del mismo producto
        if r['fin'][0]=='nota' and not r['fin'][1]['ing'] and (r['fin'][1]['x'] or {}).get('pend'): r['fin']=('sin nota',r['fin'][1]['x']['pend'])
    log(collections.Counter(r['fin'][0] for r in T))
    pickle.dump((T,conf),open('final.pkl','wb')); log('guardado')
def otros_ing(a,b):
    """las dos fichas traen ingredientes y no son los mismos: no es el mismo producto, aunque se llame igual"""
    x,y=[(ING.get(i) or {}).get('ing') for i in(a,b)]
    if not x or not y or leyenda(x) or leyenda(y): return False
    f=lambda z:[nz(q[0]) for q in trocea(corta(z)) if nz(q[0])][:5]; X,Y=f(x),f(y); w=lambda z:set(re.findall(r'[a-zñ]{4,}',' '.join(z)))
    return bool(X and Y) and len(w(X)&w(Y))<.5*min(len(w(X)),len(w(Y)))
def misma_marca(a,b):
    """la marca que apunta el súper: igual, o una de las dos sin apuntar (en Aldi no: allí el nombre no lleva la marca)"""
    x,y=['' if q in('vacio','sin marca') else q for q in (nz(z.get('brand') or '') for z in (a,b))]
    return x==y or a['src']!='aldi' and (not x or not y or x in nz(b['name']) and y in nz(a['name']))
def otro_tamaño(T,nu):
    """mismo súper, mismo nombre y marca, otro tamaño (mismo.py: el 3,7 % de 1.710 parejas da 8 puntos o más de diferencia)"""
    from mismo import clave as clave_n
    G=collections.defaultdict(list)
    for r in T:
        k=clave_n(r)
        if len(k.split())>=3 and r['src']!='ametller' and not re.search(r'\b(?:atun|tonyina|bonito|sardin\w*|caballa|mejillon\w*|melva|ventresca|anchoa\w*)\b|noodle|yatekomo|yakisoba',k): G[(r['src'],k)].append(r)
    for L in G.values():
        D=[r for r in L if r['fin'][0]=='nota' and r['fin'][1]['modo'] in('propia','gemelo','gemelo otro tamaño')]
        if not D or max(d['fin'][1]['n'] for d in D)-min(d['fin'][1]['n'] for d in D)>=8: continue
        for r in L:
            if r['fin'][0]!='sin datos' or r.get('ex') or str(r['id'])+'x' in MAN: continue
            noes=lee_par(r['id'])[2]
            D2=[d for d in D if d['id'] not in noes and misma_marca(r,d) and not grano(r['name'],d['name'],r['q'],d['q']) and cuadra(r,d['fin'][1]['t']) and not otros_ing(r['id'],d['id'])]
            D2=[d for d in D2 if str(d['cat']).split('.')[0]==str(r['cat']).split('.')[0] or norm_nz(d['name'])==norm_nz(r['name'])]
            if not D2: continue
            d=min(D2,key=lambda z:(z['fin'][1]['modo']!='propia',z['id'])); f=dict(d['fin'][1],modo='otro tamaño',src=r['src'],de=d['id']); r['fin']=('nota',f); nu['otro tamaño']+=1
def casi(a,b):
    """la misma tabla (con el redondeo de cada ficha)"""
    for k,ab,re_ in(('kcal',4,.03),('gra',.25,.04),('sat',.25,.06),('hc',.35,.04),('az',.25,.05),('pro',.25,.05),('sal',.06,.08),('fib',.6,.1)):
        x,y=a.get(k),b.get(k)
        if x is None or y is None:
            if k=='kcal' and x is None and y is None or k=='fib' or (x or 0)+(y or 0)<=.3 or k=='kcal': continue
            return False
        if abs(x-y)>max(ab,re_*max(x,y)): return False
    return True
def clave_tabla(t):
    k=tuple(round(t.get(x) or 0,2) for x in('gra','sat','hc','az','pro','sal'))
    return k+(round(t.get('kcal') or (t.get('kj') or 0)/4.184),) if sum(1 for x in k if x)>=3 and len({x for x in k if x})>=3 else None
def junta_kcal(G):
    """mismos gramos de todo: van juntas aunque las kcal bailen por el redondeo (una ficha da kJ y otra kcal) o falten"""
    S={}
    for k,L in G.items():
        L.sort(key=lambda z:z[0]); H=[]; sin=[r for q,r in L if not q]
        for q,r in L:
            if not q: continue
            if H and q-H[-1][-1][0]<=max(2,.012*q) and q-H[-1][0][0]<=max(3,.02*q): H[-1].append((q,r))
            else: H.append([(q,r)])
        if sin and H: max(H,key=len).extend((0,r) for r in sin)
        elif sin: H.append([(0,r) for r in sin])
        for h in H: S[k+(sorted(q for q,_ in h if q or len(h)==len(sin))[sum(1 for q,_ in h if q or len(h)==len(sin))//2],)]=[r for _,r in h]
    return S
def parecido(a,b,MK):
    """cuánto se parecen dos nombres sin contar la marca (0 a 1); 0 si alguna palabra dice que son cosas distintas"""
    x={w for w in norm(a['k']) if MK.get(w,0)<.5 and not es_neutra(w)}; y={w for w in norm(b['k']) if MK.get(w,0)<.5 and not es_neutra(w)}
    if not x or not y or choca(a['name'],b['name']) or choque(a['name'],b['name']): return 0.
    return len(x&y)/min(len(x),len(y))
def iguala(T):
    """fichas con la MISMA tabla, número a número, y nombre parecido: es la misma receta. La fibra, los ingredientes o el tipo que le falten a una salen de las otras, y si aun así dan notas distintas gana la mayoría"""
    P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O); G=collections.defaultdict(list); c=collections.Counter(); FLOJO=('general','sin identificar')
    for r in T:
        if r['fin'][0]=='nota' and r['fin'][1]['modo'] not in('agua','fresco','basico','corte'):
            k=clave_tabla(r['fin'][1]['t'])
            if k: G[k[:-1]].append((k[-1],r))
    G=junta_kcal(G)
    def rehaz(r,ing,ocr,ti=None):
        f=r['fin'][1]; t=dict(f['t'])
        if t.get('fib') is None and f.get('fibm') is not None: t['fib']=f['fibm']
        x=calcula(r['name'],r['cat'],r['size'],t,ing,f['base'] or '100g',fuerza=ti or f['tipo'])
        if x.get('n') is None: return False
        f.update(n=x['n'],tipo=x['tipo'],x=x,ing=ing,ocr=ocr,ad=x.get('ad') if ing and not ocr else None,up=x.get('up') if ing and not ocr else None); return True
    for k,L in G.items():
        if len(L)<2: continue
        ex=k[-1]-(9*k[0]+4*k[2]+4*k[4])         # kcal que no explican grasa, hidratos y proteína: las pone la fibra (2 por gramo)
        # 0) kJ que faltan (hacen falta para ver si las calorías no salen sin fibra)
        J=[r['fin'][1]['t']['kj'] for r in L if r['fin'][1]['t'].get('kj') and abs(r['fin'][1]['t']['kj']-4.184*k[-1])<=.03*r['fin'][1]['t']['kj']+4]
        for r in L:
            f=r['fin'][1]
            if J and f['t'].get('kj') is None and f['t'].get('kcal') is not None: f['t']=dict(f['t'],kj=sorted(J)[len(J)//2]); rehaz(r,f['ing'],f['ocr']) if not f.get('fibest') else None
            elif f['t'].get('kcal') is None and f['t'].get('kj') is not None:
                Q=sorted(d['fin'][1]['t']['kcal'] for d in L if d['fin'][1]['t'].get('kcal') is not None and d['fin'][1]['t'].get('kj') is not None and abs(d['fin'][1]['t']['kj']-f['t']['kj'])<=.01*f['t']['kj'])
                if Q: f['t']=dict(f['t'],kcal=Q[len(Q)//2]); rehaz(r,f['ing'],f['ocr']) if not f.get('fibest') else None
        # 1) fibra
        D=[(r,r['fin'][1]['t'].get('fib') if r['fin'][1]['t'].get('fib') is not None else r['fin'][1].get('fibm')) for r in L if r['fin'][1]['t'].get('fib') is not None or r['fin'][1].get('fibm') is not None]; EST={r['id'] for r in L if r['fin'][1]['t'].get('fib') is None and r['fin'][1].get('fibm') is not None}
        for r in L:
            f=r['fin'][1]; own=f['t'].get('fib'); Z=[v for d,v in D if d is not r and d['id'] not in EST and parecido(r,d,MK)>=.5]
            if own is None and f.get('fibm') is None and not Z:      # su gemela lleva la fibra corriente de ese alimento: la misma
                B=sorted(v for d,v in D if d['id'] in EST and (f.get('de')==d['id'] or parecido(r,d,MK)>=.75))
                if B and max(B)-min(B)<=max(1.,.2*B[len(B)//2]): f.update(fibm=B[len(B)//2],fibest=True); c['fibra de su gemela']+=1; rehaz(r,f['ing'],f['ocr'])
            if not Z: continue
            Z.sort(); m=Z[len(Z)//2]
            if own is None and f.get('fibm') is None:
                if max(Z)-min(Z)<=max(1.,.2*m) and (k[-1]<60 or abs(ex-2*m)<=max(12,.05*k[-1]) or abs(ex-2*m)<=abs(ex)+16): f['t']=dict(f['t'],fib=m); f['fibde']='tabla idéntica'; c['fibra']+=1; rehaz(r,f['ing'],f['ocr'])
            elif own is not None and len(Z)>=2 and max(Z)-min(Z)<=max(1.,.2*m) and abs(own-m)>max(2.,.35*m) and abs(ex-2*own)>abs(ex-2*m)+5: f['t']=dict(f['t'],fib=m); f['fibde']='errata'; c['fibra errata']+=1; rehaz(r,f['ing'],f['ocr'])
        # 2) tipo: «Kéfir Nestlé» y «Kéfir líquido Nestlé» con la misma tabla
        E={r['id']:tipo(r['name'],r['cat'],r['fin'][1]['ing'],r['size'],r['fin'][1]['t']) for r in L}
        for r in L:
            f=r['fin'][1]
            if f['tipo']!='general' or E[r['id']][1] not in FLOJO or r.get('tipoM') or isinstance(MAN.get(str(r['id'])),dict): continue
            Z=[E[d['id']][0] for d in L if d is not r and d['src']!=r['src'] and parecido(r,d,MK)>=.6 and {w for w in r['k'] if MK.get(w,0)>=.5}&{w for w in d['k'] if MK.get(w,0)>=.5} and E[d['id']][0]=='bebida' and d['fin'][1]['tipo']=='bebida']
            if Z and not re.search(r'cuchara|tarrina|pack|griego|cremos|postre|yogur(?! (?:liquid|bebib))',nz(r['name'])): c['tipo']+=1; rehaz(r,f['ing'],f['ocr'],'bebida')
        # 3) ingredientes que faltan o se leyeron de una foto
        D=[r for r in L if r['fin'][1]['ing'] and not r['fin'][1]['ocr']] or [r for r in L if r['fin'][1]['ing']]
        for r in L:
            f=r['fin'][1]
            if f['ing'] and (not f['ocr'] or D[0]['fin'][1]['ocr']) if D else True: continue
            Z=sorted(((-parecido(r,d,MK),d['src']!=r['src'],-len(d['fin'][1]['ing']),d['id'],d) for d in D if d is not r),key=lambda z:z[:4])
            if Z and Z[0][0]<=-.5 and Z[0][4]['fin'][1]['tipo']==f['tipo']: c['ingredientes']+=1; rehaz(r,Z[0][4]['fin'][1]['ing'],Z[0][4]['fin'][1]['ocr'])
        # 4) si siguen dando notas distintas, la que diga la mayoría de las que son el mismo producto
        N={r['id']:r['fin'][1]['n'] for r in L}
        if max(N.values())-min(N.values())<2: continue
        for r in L:
            f=r['fin'][1]; V=collections.Counter(); R={}
            for d in L:
                p=1. if d is r else parecido(r,d,MK)
                if p<.75 or d['fin'][1]['tipo']!=f['tipo']: continue
                g=(d['fin'][1]['x'] or {}).get('fvr'); w=(1. if d['fin'][1]['ing'] and not d['fin'][1]['ocr'] else .3)*(1.2 if d['fin'][1]['modo']=='propia' else 1.)*(2. if g and 5<g[1] and g[1]-g[0]<=2 else 1.); V[N[d['id']]]+=w; R.setdefault(N[d['id']],d)      # la que declara el % de fruta o verdura pesa el doble
            best=max(V,key=lambda n:(sum(v for q,v in V.items() if abs(q-n)<=2),V[n],-n))
            if abs(best-f['n'])<2 or sum(v for q,v in V.items() if abs(q-best)<=2)<=1.5*sum(v for q,v in V.items() if abs(q-N[r['id']])<=2): continue
            g=R[best]['fin'][1]; c['mayoría']+=1; f.update(n=best,unif=True)
            if f['ad'] is None: f['ad'],f['up']=g['ad'],g['up']
    log('tabla idéntica:',dict(c))
def unificar(T):
    """mismo nombre y marca + misma tabla = misma nota: si las listas de ingredientes de cada ficha llevan a notas distintas, gana la que da la mayoría"""
    P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O); G=collections.defaultdict(list); cam=0; gr=0
    for r in T:
        if r['fin'][0]!='nota' or r['fin'][1]['modo'] in('agua','fresco','basico','corte'): continue
        k=norm(r['k']); m={w for w in r['k'] if MK.get(w,0)>=.5}
        if len(k)<2: continue
        G[(frozenset(k),None if m else r['src'])].append(r)
    pre=0
    for K,L in G.items():      # sin ingredientes: los del mismo producto en otra ficha
        D=[r for r in L if r['fin'][1]['ing']]
        if not D: continue
        for r in L:
            f=r['fin'][1]
            if f['ing']: continue
            d=min(D,key=lambda z:(z['fin'][1]['ocr'],abs((z['fin'][1]['t'].get('az') or 0)-(f['t'].get('az') or 0)),z['id']))['fin'][1]; x=calcula(r['name'],r['cat'],r['size'],f['t'],d['ing'],f['base'] or '100g',fuerza=f['tipo'])
            if x.get('n') is not None: f.update(n=x['n'],x=x,ing=d['ing'],ocr=d['ocr'],ad=x.get('ad') if not d['ocr'] else None,up=x.get('up') if not d['ocr'] else None); pre+=1
    for K,L in G.items():
        C=[]
        for r in L:
            for c in C:
                if casi(c[0]['fin'][1]['t'],r['fin'][1]['t']): c.append(r); break
            else: C.append([r])
        for c in C:
            N={r['fin'][1]['n'] for r in c}
            if len(c)<2 or max(N)-min(N)<2: continue
            V=collections.Counter(); R={}
            for r in c:
                f=r['fin'][1]
                if not f['ing']: continue
                w=1 if not f['ocr'] else .4
                if f['modo']=='propia': w+=.2
                V[f['n']]+=w
                if f['n'] not in R or (R[f['n']]['fin'][1]['ocr'],R[f['n']]['fin'][1]['modo']!='propia')>(f['ocr'],f['modo']!='propia'): R[f['n']]=r
            if not V: continue
            # notas a 1-2 puntos cuentan juntas
            best=max(V,key=lambda n:(sum(v for q,v in V.items() if abs(q-n)<=2),V[n],-n)); rep=R[best]['fin'][1]; gr+=1
            for r in c:
                f=r['fin'][1]
                if abs(f['n']-best)<=1 and f['ing']: continue
                t=dict(f['t'])
                if t.get('fib') is None and f.get('fibm') is not None: t['fib']=f['fibm']
                y=calcula(r['name'],r['cat'],r['size'],t,rep['ing'],f['base'] or '100g',fuerza=rep['tipo'])
                if y.get('n') is not None and abs(y['n']-best)>3:      # con los mismos ingredientes sigue saliendo otra cosa: la diferencia está en la tabla de cada una
                    if y['n']!=f['n']: f.update(n=y['n'],tipo=y['tipo'],x=y,unif=True); cam+=1
                    continue
                f.update(n=best,tipo=rep['tipo'],ad=rep['ad'] if f['ad'] is None or not f['ing'] else f['ad'],up=rep['up'] if f['up'] is None or not f['ing'] else f['up'],unif=True); cam+=1
    log('ingredientes tomados de otra ficha',pre,'| grupos con la misma tabla y notas distintas',gr,'productos corregidos',cam)
_N={}
def notas_de(r,g1,g2,M):
    """notas con la tabla de cada grupo. Para que solo se comparen las tablas: los mejores ingredientes de todas las fuentes M, y la fibra que a una le falte y la otra declare"""
    a,b=completa(g1)[0],completa(g2)[0]; a,b=con_fibra(a,b),con_fibra(b,a); ing=None; R=[]
    for t,g in((a,g1),(b,g2)):
        k=(r['id'],tuple(t.get(z) for z in KS))
        if k not in _N:
            if ing is None: ing=ingred_de(r,M)[0]
            _N[k]=calcula(r['name'],r['cat'],r['size'],t,ing,g[0][1].get('base') or '100g',fuerza=r.get('tipoM')).get('n')
        R.append(_N[k])
    return R
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='notas': notas(*pickle.load(open('final1.pkl','rb')))
    else: main()
