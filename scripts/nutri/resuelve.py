# Decisión final: qué productos llevan nota, con qué tabla y de dónde sale. Todo lo que no está claro va a revisión o se queda sin nota.
import sys,time,os; from revisa import *; from reglas import *; from frescos import fresco
import json; from elige import energia,coherente,KS; from rango import completa,robusta,sobran; from fibmax import techo; from elige import cal as cal_
MAN=json.load(open('manual.json')) if os.path.exists('manual.json') else {}
T0=time.time(); log=lambda *a:print(f'[{time.time()-T0:.0f}s]',*a,flush=True)
P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O); MK_=MK
SECO=re.compile(r'\bcacao\b.*(?:soluble|instant|polvo|a la taza)|colacao|cola cao|nesquik|chocolate en polvo|cacao (?:puro|desgrasado)')
def etapa(n,cat):
    """productos en polvo: con qué tabla tiene sentido compararlos ('seco' = como se vende, 'listo' = ya preparado)"""
    x=nz(n)
    if re.search(r'noodle|yakisoba|yatekomo|kung.?fu|\bramen\b|fusian|fideos orientales|yum ?yum|buldak|samyang|nissin',x) and re.search(r'yatekomo|maggi|fusian|nissin|buldak|samyang|kung|sabor|instant|pollo|ternera|curry|gamba|picante|yakisoba|ramen|\bcup\b|spicy|pad thai|soja',x) and not re.search(r'salsa|trigo sarraceno|konjac|arroz|refriger|fresc|yemas|sin caldo|golosina|caldo ramen|verduras y pollo|con pollo y verd|gyoza',x): return 'fideos'
    if re.search(r'pure de (?:patata|papa)|pure maggi|maggi pure',x) and not re.search(r'\bfresc|congelad|refriger|cocinad|al punto|listo para',x): return 'listo'
    if re.search(r'deshidratad|liofilizad',x) and re.search(r'ensaladilla|verduras? (?:para|juliana)|juliana|sopa|caldo|crema',x): return 'listo'
    if re.search(r'colacao|cola cao|nesquik|cacao|chocolate.{0,12}(?:polvo|a la taza)',x) and re.search(r'soluble|instant|polvo|cacao puro|desgrasad|colacao|cola cao|nesquik|turbo|a la taza',x) and not re.search(r'batido|cereal|barrita|yogur|galleta|helado|crema|nocilla|petit|postre|liquid|\bml\b|\bl\b|bombon|tableta|bizcocho|leche con|bebida|natilla|mousse|flan|relleno|sandwich|cookies',x): return 'seco'
    if re.search(r'\bcaldos?\b|\bsopas?\b|\bcremas? de|avecrem|starlux|cubitos|\bmiso\b|bechamel',x) and re.search(r'pastilla|cubito|sobre\b|\bx ?\d\d? ?g|instantane|deshidrat|polvo|avecrem|starlux|granulad|\b\d\d ?g\b|knorr|maggi',x) and not re.search(r'brik|brick|\bl\b|litro|\bml\b|noodle|yatekomo',x): return 'listo'
    if re.search(r'flan|natilla|gelatina|cuajada|mousse|crema pastelera|creme caramel|pudding|pudin',x) and re.search(r'polvo|sobres?\b|preparado|royal|potax|calnort|mandarin|instant',x) and not re.search(r'\bu\b|uds|unidades|x ?1\d\d',x): return 'listo'
    if re.search(r'leche.{0,20}(?:en polvo)|en polvo.{0,10}leche',x): return 'listo'
    return None
def prep_ok(r,t):
    e=etapa(r['name'],r['cat']); k=kc(t)
    if e=='fideos' and k is not None: return k<=260
    if e is None or k is None: return True
    return k>=230 if e=='seco' else k<=160
DESC='la energía no cuadra con los nutrientes'; ALCO=r'sal(?:sa)? de soja|\btamari|\bsoja (?:salsa|baja)'
def sanea(r):
    """valores que faltan: solo se dan por 0 si las calorías lo demuestran o no pueden cambiar la nota"""
    t=dict(r['t']); f=[x for x in r['fallos'] if x.startswith('falta')]; n=[]
    if t.get('kj') is not None and t.get('kcal') is not None and abs(t['kj']-4.184*t['kcal'])>max(12,.05*t['kj']):
        # las dos energías no dicen lo mismo: se queda la que sale de los nutrientes
        o,k0,m=energia(t,r['ing'])
        if o and k0 is not None:
            if abs(k0-t['kcal'])<1e-6: t['kj']=None; n.append('kJ mal')
            else: t['kcal']=round(t['kj']/4.184,1); n.append('kcal mal')
    k=kc(t)
    if k is None: return t,['sin energía'],n
    fal=[m for m in('gra','hc','pro') if t.get(m) is None]
    if fal:
        c=9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0)+2*(t.get('fib') or 0)
        if abs(k-c)<=max(2.5,.02*k):
            for m in fal: t[m]=0.; n.append(m)
        else: return t,['falta '+'/'.join(fal)],n
    q=[]
    if t.get('sat') is None and (t['gra'] or 0)>.9: q.append('falta sat')
    if t.get('az') is None and (t['hc'] or 0)>.5: q.append('falta az')
    if t.get('sal') is None:
        ti=(r.get('x') or {}).get('tipo'); i=nz(corta(r['ing'] or ''))
        if not((ti in('bebida','grasa') or re.search(r'azucar|miel\b|aceite|arroz|lentej|garbanz|alubia|harina|fruta',nz(r['name']))) and i and not re.search(r'(?:^|[ ,(])sal(?:$|[ ,.)])|sodic|sodio',i)): q.append('falta sal')
    return t,q,n
def perdona(x,t):
    """redondeos: la suma se pasa un poco de 100 o los azúcares un poco de los hidratos, y todo lo demás cuadra"""
    g=lambda k:t.get(k) or 0
    if x=='suma más de 100': return sum(g(k) for k in('gra','hc','pro','fib','sal'))<=107
    if x=='azúcares > hidratos': return g('az')-g('hc')<=max(.7,.08*g('hc'))
    return False
def bueno(r): return r and not r['fallos'] and bien0(r)
KAL={'gra':8,'sat':3,'hc':12,'az':6,'pro':5,'sal':.6}
def main():
    global P,O
    c=collections.Counter()
    # 1) preparar lo propio
    for r in P:
        if 't' not in r or not bien0(r): r['ok']=False; r['mot']='sin tabla'; continue
        t,q,n=sanea(r); dud=[x for x in r['fallos'] if not x.startswith('falta') and not perdona(x,t)]; r['inf']=n
        if q and not [x for x in dud if x not in('etiqueta dudosa','sin energía')]:          # le falta algún dato: ¿cambia la nota?
            z=completa(r,t)
            if z: t,r['pon']=z; q=[]; dud=[x for x in dud if x!='sin energía']
        m=MAN.get(str(r['id']))             # lo mirado a mano manda también sobre las tablas que se iban a descartar
        if isinstance(m,dict) and any(k in KS for k in m) and (q or dud):
            t=dict(t,**{k:v for k,v in m.items() if k in KS})
            if 'kj' not in m: t['kj']=None
            f=coherente(t,r['ing'])[0]; t,q,n=sanea(dict(r,t=t,fallos=f)); dud=[x for x in f if not x.startswith('falta') and not perdona(x,t)]
        elif m=='ok': dud=[x for x in dud if x not in(DESC,'etiqueta dudosa')]
        if dud==[DESC] and not q:          # la energía no sale de los nutrientes: ¿cambia la nota según cuál sea el número equivocado?
            d,k=sobran(t); z=robusta(r,t) if d is not None and abs(d)<=.35*max(k,cal_(t)) else None
            if z: dud=[]; r['pon']=list(r.get('pon') or [])+['kcal','pro']; r['rob']=z
        r['t']=t
        solo=[x for x in dud if x=='etiqueta dudosa'] ; mal=[x for x in dud if x!='etiqueta dudosa']
        r['ok']=not mal and not q; r['dudosa']=bool(solo); r['mot']='; '.join(mal+q)
        if r['ok'] and not prep_ok(r,t): r['ok']=False; r['mot']='tabla en polvo o preparada, no comparable'
        if r['ok'] and r['base']=='racion': r['ok']=False; r['mot']='por ración'
    A=[r for r in P if r['ok']]; OO=[r for r in O if bueno(r)]; log('propias',len(A),'OFF',len(OO))
    for r in P:
        x=calcula(r['name'],r['cat'],r['size'],r['t'] if r['ok'] else None,r['ing'],r['base']); r['x']=x; r['kg']=frozenset(w for w in r['k'] if MK.get(w,0)<.5) or r['k']; r['al']=alertas(r,x) if r['ok'] and 'n' in x else []
    for r in OO: r['kg']=frozenset(w for w in r['k'] if MK.get(w,0)<.5) or r['k']
    log('notas')
    # 2) misma tabla en otra fuente
    def cub(t): k=kc(t); return (round((k or 0)/8),round((t.get('gra') or 0)),round((t.get('hc') or 0)/2),round((t.get('pro') or 0)))
    IX=collections.defaultdict(list)
    for r in A+OO: IX[cub(r['t'])].append(r)
    for r in A:
        a,b,c_,d=cub(r['t']); S=set(); re2=set(); re_=set(r['ean'])
        if (kc(r['t']) or 0)>=6:
            for i in(-1,0,1):
                for j in(-1,0,1):
                    for k in(-1,0,1):
                        for l in(-1,0,1):
                            for q in IX.get((a+i,b+j,c_+k,d+l),()):
                                if q is r or q['src']==r['src'] and q['src']!='off': continue
                                me=bool(re_ and re_&set(q['ean'])); co=r['k']&q['k']
                                if not me and not(len(co)>=2 and any(MK.get(w,0)>=.5 for w in co)): continue
                                if dif(r['t'],q['t'])==0 and all(r['t'].get(z) is not None and q['t'].get(z) is not None for z in('sat','az','sal')):
                                    s_=q['src'] if q['src']!='off' else 'off'+('=' if me else '')
                                    # ¿es el mismo producto o un hermano (pollo/pavo, limón/naranja)? Si cada uno tiene una palabra propia que distingue, es un hermano
                                    if me or not({w for w in r['k']-q['k'] if not es_neutra(w) and MK.get(w,0)<.5} and {w for w in q['k']-r['k'] if not es_neutra(w) and MK.get(w,0)<.5}):
                                        S.add(s_)
                                        if q['src']=='off': r['offd']=max(r.get('offd') or '',(q.get('im') or '')[:10])
                                    else: re2.add(s_)
        r['conf']=S if O else S|set(r.get('co') or []); r['conf2']=re2-S
    log('confirmadas',sum(bool(r['conf']) for r in A),'de',len(A))
    # sin fibra declarada se admite que sobren calorías (serán de la fibra); si no cabe tanta en lo que lleva, hay otro número mal: la misma prueba
    nx=collections.Counter()
    for r in A:
        t=r['t']
        if r['conf'] or r.get('pon') or t.get('fib') is not None or MAN.get(str(r['id'])) is not None: continue
        d,k=sobran(t)
        if d is None or re.search(r'vinagre|\bvino\b|licor|\bron\b|brandy|\bmosto|limon|\blima\b|'+ALCO,nz((r.get('ing') or '')+' '+r['name'])): continue      # ácidos y alcohol también dan calorías
        if d-2*(techo(r['ing'],t.get('sal')) if r.get('ing') else 12)<=max(12,.08*k): continue
        z=robusta(r,t); nx[bool(z)]+=1
        if z: r['pon']=['kcal','pro']; r['rob']=z
        else: r['dudosa']=True; r['mot']='sobran calorías'
    log('con calorías de más sin explicación: valen',nx[True],'· fuera',nx[False])
    # 3) ¿raro para su tipo?
    V=Vecinos(A+[r for r in OO if r['es'] and len(r['kg'])>=2])
    for i,ix,d in V.top([r['kg'] for r in A],30):
        r=A[i]; r['raro']=[]; U=[]
        for j,cc in zip(ix,d):
            q=V.R[j]
            if q is r or cc<.45 or any(dif(q['t'],u['t'])==0 for u in U): continue
            U.append(q)
        if len(U)<5 or 'n' not in r['x']: continue
        for k in VEC:
            v=r['t'].get(k); L=[u['t'][k] for u in U if u['t'].get(k) is not None]
            if v is None or len(L)<5: continue
            m=float(np.median(L)); mad=float(np.median([abs(x-m) for x in L]))*1.48+KAL[k]*.12; z=abs(v-m)/mad
            if z>5 and abs(v-m)>KAL[k] and sum(abs(x-v)<=max(.25*v,KAL[k]*.4) for x in L)<=max(1,.08*len(L)):
                t2=dict(r['t']); t2[k]=m
                if k=='gra' and t2.get('sat') is not None and t2['sat']>m: t2['sat']=m*.4
                if k=='hc' and t2.get('az') is not None and t2['az']>m: t2['az']=m*.6
                t2['kcal']=cal(t2); t2['kj']=None; n2=nota_c(puntos_c(t2,r['x']['tipo'],r['x']['fv'],r['x']['ed']),r['x']['tipo'])
                if abs(n2-r['x']['n'])>=6: r['raro'].append((k,v,round(m,1),n2-r['x']['n']))
        kk=[kc(u['t']) for u in U if kc(u['t'])]; k0=kc(r['t'])
        if r['base']=='?' and len(kk)>=5 and k0 is not None and (k0<.45*np.percentile(kk,10) or k0>1.9*np.percentile(kk,90)): r['raro'].append(('kcal',round(k0),round(float(np.median(kk))),0))
    if not O:
        for r in A:
            if 'ra' in r: r['raro']=[tuple(z) for z in r['ra']]
    log('raras',sum(bool(r.get('raro')) for r in A),'sin confirmar',sum(bool(r.get('raro')) and not r['conf'] for r in A))
    # 4) el mismo producto en otra fuente (emparejado estricto)
    K=Casa([r for r in A if len(r['k'])>=2 and not r['dudosa']]+[r for r in OO if r['es'] and len(r['k'])>=2 and r['brand']],MK,estad(A))
    def pareja(L):
        for i,ix,d in K.B.tops([r['k'] for r in L],50):
            r=L[i]; n,g,m=K.decide(r,ix,d,lambda q:q['id']==r['id']); r['par']=(n,[x[1] for x in g[1]],m,sorted({x[1]['src'] for x in g[1]})) if n and g else None; r['pm']=m; r['riv']=None if n or not g else [[x[1] for x in y] for y in (g[1],g[2][1])]
    pareja(A); log('parejas de lo propio')
    N=[]; con={r['id'] for r in P if r['ok']}
    NO=('higiene','limpieza','mascotas','bricolaje','bebe','hogar')
    for p in C.values():
        if p['id'] in con or not p['cat_id'] or p['cat_id'].startswith(NO) or p['cat_id'].startswith('alcohol') and not ALC_.search(p['name']): continue
        N.append(dict(id=p['id'],src=p['store'],name=p['name'],brand=p.get('brand'),cat=p['cat_id'],size=p['size_label'],k=clave(p['name'],p.get('brand') or MARCA.get(p['store']),p['store']=='bonpreu'),q=cantidad(p['name'],p['size_label']),ean=[],ing=None))
    pareja(N); log('parejas de lo que no tiene datos',len(N),sum(bool(r['par']) for r in N))
    pickle.dump((A,[r for r in P if not r['ok']],N),open('res.pkl','wb')); log('guardado')
ALC_=re.compile(r'(?i)sin alcohol|0,0|0\.0|sense alcohol')
MARCA={'mercadona':'hacendado','bonarea':'bonarea','lasirena':'la sirena'}
if __name__=='__main__': main()
