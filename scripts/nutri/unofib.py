# Fibra que falta en alimentos de UN solo ingrediente: la mediana de los que son ese mismo ingrediente, con parecidas calorías. Medida dejando fuera cada producto.
import pickle,re,sys,collections,statistics
from ingred import *; from calcula import calcula
SING=lambda w:re.sub(r'(?<=[a-zñ]{3})(?:es|s)$','',w)
QU={SING(w) for w in 'de del la el los las con en y a extra eco ecologico ecologica bio natural entero entera grano categoria origen españa espana primera calidad seleccion variedad cultivo agricultura ecologicos ecologicas gluten marina crudo cruda crud tostado tostada tostad molido molida ingrediente sin trazas procedente union europea mejor desgrasado reducido materia grasa contenido finos suaves gruesos copos copo hojuelas laminados semilla real marron dorado dorada organica organico refinada refinado silvestre edulis germinado germinada rallado rallada partido partida trocead troceado torrat torrada cru crua'.split()}
kc=lambda t:t.get('kcal') or (t.get('kj') or 0)/4.184 or 9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0)
# si no hay tres fichas que la declaren: valor corriente (tirando a bajo) de las tablas de composición (USDA/BEDCA), solo si las calorías son las de ese alimento
FREF=[(re.compile(p),a,b,v) for p,a,b,v in [(r'^cacao polvo|^cacao$.*',180,430,28.),(r'cacao',540,680,14.),(r'\bsesamo?\b',520,660,10.),(r'\bchia\b',380,520,30.),(r'\blino\b',430,580,25.),(r'^calabaza$|calabaza pipa',500,640,6.),(r'macadamia',650,780,7.5),(r'brasil',620,740,7.),(r'^nuez$|nuez pais',620,740,6.),(r'pecan',650,760,9.),(r'^coco$|coco virgen',590,800,14.),(r'lentej',300,380,11.),(r'lentej',70,140,5.),(r'garbanz',310,390,13.),(r'garbanz',80,170,5.),(r'azuki',290,370,12.7),(r'alubi|judi|frijol',290,370,15.),(r'alubi|judi|frijol',70,140,5.5),(r'guisant',300,380,14.),(r'^(?:haba |harina |grano |proteina )?soja',330,470,13.),(r'centeno.*integral',300,370,13.),(r'espelta.*integral',310,370,8.),(r'integral.*trigo',310,370,9.),(r'avena',330,400,9.),(r'quinoa',330,400,6.),(r'arroz.*integral',330,390,3.),(r'sarraceno',320,390,4.)]]
def referencia(k,t):
    """fibra corriente de ese alimento, o None"""
    if 'tortita' in k[1] or 'pelado' in k[1] and not re.search('lentej',k[0]): return None
    x=k[0]+(' integral' if 'integral' in k[1] and 'integral' not in k[0] else ''); x=' '.join(sorted(x.split()))
    return next((v for p,a,b,v in FREF if p.search(x) and a<=kc(t)<=b),None)
def clave1(nombre,ing,tipo):
    """el único ingrediente (sin contar la sal), o None"""
    L=[q for q in trocea(corta(ing)) if nz(q[0]).strip()]; L=[q for q in L if not re.fullmatch(r'\W*(?:sal|sal marina|sal yodada)\W*',nz(q[0]))]
    if len(L)!=1 or len(nz(L[0][0]))>60 or L[0][2]: return None
    W={SING(w) for w in re.findall(r'[a-zñ]{3,}',nz(L[0][0]))}-QU
    if not W or len(W)>4: return None
    n=nz(nombre); x=[]
    for k,p in (('integral',r'integral|grano entero|whole'),('pelado',r'pelad|sin piel|repelad|blanque'),('cocido',r'cocid|cuit|microond|vasit'),('deshidratado',r'deshidrat|desecad|\bsec[oa]s?\b'),('crema',r'crema|manteca|mantequilla|butter'),('harina',r'harina|farina'),('tortita',r'tortit|tostad[ao]s? de|panecillo|cracker|galleta|inflad|hinchad|corn flakes'),('desgrasado',r'desgrasad|magro')):
        if re.search(p,n+' '+nz(ing)): x.append(k)
    if 'crema' in x: x.remove('crema')      # la crema 100 % de un fruto seco tiene lo mismo que el fruto seco
    return (' '.join(sorted(W)),tuple(x),tipo)
def grupos1(T):
    G=collections.defaultdict(list)
    for r in T:
        if r['fin'][0]!='nota': continue
        f=r['fin'][1]
        if f['modo'] in('agua','fresco','basico','corte') or not f['ing'] or f['tipo'] in('bebida','queso','roja') or not kc(f['t']): continue
        k=clave1(r['name'],f['ing'],f['tipo'])
        if k and f['ocr'] and not {SING(w) for w in re.findall(r'[a-zñ]{3,}',nz(r['name']))}&set(k[0].split()): continue      # leído de una foto: solo si el nombre dice lo mismo
        if k: G[k].append(r)
    return G
def mediana(L,t,fuera=None):
    V=[]; vis=set()
    for r in L:
        f=r['fin'][1]; v=f['t'].get('fib')
        if v is None or r is fuera or abs(kc(f['t'])-kc(t))>.12*kc(t): continue
        h=tuple(f['t'].get(k) for k in('gra','hc','pro','fib'))
        if fuera is not None and h==tuple(fuera['fin'][1]['t'].get(k) for k in('gra','hc','pro','fib')): continue
        if h in vis: continue          # la misma etiqueta en varios súpers cuenta una vez
        vis.add(h); V.append(v)
    if len(V)<3: return None
    V.sort(); m=statistics.median(V); q=V[int(.8*(len(V)-1))]-V[int(.2*(len(V)-1)+.999)]
    return m if q<=max(2.,.45*m) else None
def rellena(T):
    """la fibra que falta en los alimentos de un solo ingrediente"""
    G=grupos1(T); N=[]
    for k,L in G.items():
        for r in L:
            f=r['fin'][1]; t=dict(f['t'])
            if t.get('fib') is not None and not (f['x'] or {}).get('fibmala') or f.get('fibm') is not None: continue
            m=mediana(L,t,r) or referencia(k,t)
            if m is None: continue
            N.append((r,max(m,(f['x'] or {}).get('fm') or 0)))
    c=0
    for r,m in N:
        f=r['fin'][1]; t=dict(f['t'],fib=m); x=calcula(r['name'],r['cat'],r['size'],t,f['ing'],f['base'] or '100g',fuerza=f['tipo'])
        if x.get('n') is None: continue
        c+=x['n']!=f['n']; f.update(n=x['n'],x=x,fibm=m,fibest=True)
    return len(N),c
if __name__=='__main__':
    F,_=pickle.load(open('final.pkl','rb')); G=grupos1(F); c=collections.Counter(); D=[]; E=[]
    for k,L in G.items():
        for r in L:
            f=r['fin'][1]; t=dict(f['t'])
            if t.get('fib') is None and f.get('fibm') is None:
                m=mediana(L,t); ref=m is None
                if ref: m=referencia(k,t)
                if m is None: c['falta, sin grupo']+=1; continue
                m=max(m,(f['x'] or {}).get('fm') or 0); c['de referencia']+=ref
                t['fib']=m; n=calcula(r['name'],r['cat'],r['size'],t,f['ing'],f['base'] or '100g',fuerza=f['tipo']).get('n'); c['falta y se puede']+=1; D.append((n-f['n'],k,(m,'REF') if ref else m,(f['x'] or {}).get('fm'),r))
            elif t.get('fib') is not None:
                m=mediana(L,t,r)
                if m is None: continue
                a=calcula(r['name'],r['cat'],r['size'],t,f['ing'],f['base'] or '100g',fuerza=f['tipo']).get('n'); u=dict(t); u['fib']=None; b0=calcula(r['name'],r['cat'],r['size'],u,f['ing'],f['base'] or '100g',fuerza=f['tipo']).get('n'); u['fib']=m; b=calcula(r['name'],r['cat'],r['size'],u,f['ing'],f['base'] or '100g',fuerza=f['tipo']).get('n')
                E.append((abs(a-b),abs(a-b0),k,r,m))
    print(dict(c)); print('prueba',len(E),'error con la mediana: medio',round(sum(e[0] for e in E)/len(E),1),'≥8:',round(100*sum(e[0]>=8 for e in E)/len(E),1),'% | sin fibra: medio',round(sum(e[1] for e in E)/len(E),1),'≥8:',round(100*sum(e[1]>=8 for e in E)/len(E),1),'%')
    E.sort(key=lambda e:-e[0])
    for e in E[:14]: print('  mal',e[0],e[1],e[2],e[3]['id'],e[3]['name'][:50],e[3]['fin'][1]['t'].get('fib'),'med',e[4])
    D.sort(key=lambda d:-d[0])
    if len(sys.argv)>1: D=[d for d in D if isinstance(d[2],tuple)]
    for d,k,m,fm,r in D[:150]: print(f"{d:+} {r['fin'][1]['n']}→{r['fin'][1]['n']+d} fib≈{m} (mín {fm}) {k[0]} {k[1]} | {r['id']} {r['src'][:3]} {r['name'][:60]}")
