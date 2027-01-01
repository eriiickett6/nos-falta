# De los bloques leídos en la ficha de un súper se queda con el de 100 g/ml y comprueba que los números tengan sentido
import re
from ingred import nz
KS=('kj','kcal','gra','sat','hc','az','fib','pro','sal')
POLI=re.compile(r'sorbitol|manitol|maltitol|xilitol|lactitol|isomalt|eritritol|polialcohol|poliol|e-?42[01]|e-?96[5678]|e-?953|polidextrosa|alulosa|glicerina|glicerol|inulina|oligofruct|fibra')
def cal(b):
    """calorías que salen de los macronutrientes"""
    return 9*(b.get('gra') or 0)+4*(b.get('hc') or 0)+4*(b.get('pro') or 0)+2*(b.get('fib') or 0)
def arregla(b):
    """erratas que se pueden corregir con certeza: kJ y kcal cambiados de sitio, kJ escritos en la casilla de kcal"""
    b=dict(b); kj,kc=b.get('kj'),b.get('kcal'); c=cal(b); nota=[]
    if kj and kc and abs(kj*4.184-kc)<=.04*kc and kc>kj: b['kj'],b['kcal']=kc,kj; nota.append('kJ y kcal cambiados')
    elif kc and not kj and c>5 and abs(kc/4.184-c)<=max(6,.06*c) and abs(kc-c)>.5*c: b['kj'],b['kcal']=kc,None; nota.append('kJ en la casilla de kcal')
    elif kj and not kc and c>5 and abs(kj-c)<=max(6,.06*c): b['kj'],b['kcal']=None,kj; nota.append('kcal en la casilla de kJ')
    return b,nota
def energia(b,ing=None):
    """¿la energía declarada cuadra con los macronutrientes? → (bool, kcal usadas, motivo)"""
    kj,kc=b.get('kj'),b.get('kcal'); c0=9*(b.get('gra') or 0)+4*(b.get('hc') or 0)+4*(b.get('pro') or 0); c1=c0+2*(b.get('fib') or 0); p=bool(ing and POLI.search(nz(ing)))
    lo=min(c0,c1)-( .62*4*(b.get('hc') or 0) if p else 0); hi=c1+(0 if b.get('fib') is not None else 24)
    def ok(k):
        tol=max(9,.075*max(k,c1)); return lo-tol<=k<=hi+tol
    E=[k for k in (kc,kj/4.184 if kj is not None else None) if k is not None]
    if not E: return False,None,'sin energía'
    b_=[ok(k) for k in E]
    if all(b_):
        if len(E)==2 and abs(E[0]-E[1])>max(4,.05*max(E)): return True,min(E,key=lambda k:abs(k-c1)),'kJ y kcal no coinciden del todo'
        return True,E[0],None
    if any(b_): return True,E[b_.index(True)],'una de las dos energías está mal'
    return False,None,'la energía no cuadra con los nutrientes'
def coherente(b,ing=None,alcohol=False):
    """devuelve la lista de fallos (vacía = bien)"""
    F=[]; g=b.get
    for k in('gra','hc','pro'):
        if g(k) is None: F.append('falta '+k)
    for k in('sat','az','sal'):
        if g(k) is None: F.append('falta '+k)
    if any(g(k) is not None and (g(k)<0 or g(k)>100.5) for k in KS[2:]): F.append('valor imposible')
    if g('sat') is not None and g('gra') is not None and g('sat')>g('gra')+max(.11,.02*g('gra')): F.append('saturadas > grasas')
    if g('az') is not None and g('hc') is not None and g('az')>g('hc')+max(.11,.02*g('hc')): F.append('azúcares > hidratos')
    if sum(g(k) or 0 for k in('gra','hc','pro','fib','sal'))>103: F.append('suma más de 100')
    o,kc,m=energia(b,ing)
    if not o and not alcohol: F.append(m)
    return F,kc,m if o else None
