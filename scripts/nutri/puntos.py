# Puntos nutricionales: algoritmo público de Nutri-Score, versión 2023 (tablas 5 a 10 del documento oficial de preguntas y respuestas) y paso a la nota 1-100 de Nos Falta
def _p(v,t): return sum(v>x for x in t)
EN=[335*i for i in range(1,11)]; AZ=[3.4,6.8,10,14,17,20,24,27,31,34,37,41,44,48,51]; SAT=list(range(1,11)); SAL=[round(.2*i,1) for i in range(1,21)]
FIB=[3.0,4.1,5.2,6.3,7.4]; PRO=[2.4,4.8,7.2,9.6,12,14,17]; RAT=[10,16,22,28,34,40,46,52,58,64]; ESAT=[120*i for i in range(1,11)]
EB=[30,90,150,210,240,270,300,330,360,390]; AB=[.5,2,3.5,5,6,7,8,9,10,11]; PB=[1.2,1.5,1.8,2.1,2.4,2.7,3.0]
def fvl(f,beb=False):
    n=3 if f>80 else 2 if f>60 else 1 if f>40 else 0
    return (0,2,4,6)[n] if beb else (0,1,2,5)[n]
def puntos(t,tipo,fv=0,edul=False):
    """t: tabla por 100 g/ml con kj|kcal,gra,sat,az,sal,pro,fib · tipo: general|queso|roja|grasa|bebida"""
    e=lambda v:round(v,4)
    kj=t['kj'] if t.get('kj') is not None else t['kcal']*4.184; gra,sat,az,sal,pro,fib=[e(t.get(k) or 0) for k in('gra','sat','az','sal','pro','fib')]; f=_p(fib,FIB)
    if tipo=='bebida':
        n=_p(kj,EB)+_p(az,AB)+_p(sat,SAT)+_p(sal,SAL)+(4 if edul else 0); return n-_p(pro,PB)-f-fvl(fv,True)
    if tipo=='grasa':
        r=100*sat/gra if gra else 0; n=_p(sat*37,ESAT)+_p(az,AZ)+sum(r>=x for x in RAT)+_p(sal,SAL); return n-f-fvl(fv)-(_p(pro,PRO) if n<7 else 0)
    n=_p(kj,EN)+_p(az,AZ)+_p(sat,SAT)+_p(sal,SAL); pr=_p(pro,PRO)
    if tipo=='roja': pr=min(pr,2)
    return n-f-fvl(fv)-(pr if n<11 or tipo=='queso' else 0)
# cortes oficiales de cada nivel → tramos de 20 puntos de nota
TR={'general':[(-10,0,100,80),(1,2,79,60),(3,10,59,40),(11,18,39,20),(19,40,19,1)],'grasa':[(-14,-6,100,80),(-5,2,79,60),(3,10,59,40),(11,18,39,20),(19,40,19,1)],'bebida':[(-8,2,79,60),(3,6,59,40),(7,9,39,20),(10,20,19,1)]}
def nota(p,tipo):
    if tipo=='agua': return 100
    for lo,hi,x,y in TR.get(tipo,TR['general']):
        if p<=hi: return round(x+(y-x)*(max(p,lo)-lo)/(hi-lo))
    return 1
def nivel(p,tipo):
    if tipo=='agua': return 'a'
    T=TR.get(tipo,TR['general']); L='abcde' if len(T)==5 else 'bcde'
    for (lo,hi,_,_),l in zip(T,L):
        if p<=hi: return l
    return 'e'
# ---- versión continua: los mismos cortes oficiales, pero sin escalones (336 kJ y 334 kJ no pueden dar notas muy distintas) ----
def _c(v,T):
    """k-0,5 justo en el corte k; empieza medio escalón antes y acaba medio después"""
    n=len(T); X=[max(0.,T[0]-(T[1]-T[0])/2)]+[float(x) for x in T]+[T[-1]+(T[-1]-T[-2])/2]; Y=[0.]+[i+.5 for i in range(n)]+[float(n)]
    if v<=X[0]: return 0.
    for i in range(1,len(X)):
        if v<=X[i]: return Y[i-1]+(Y[i]-Y[i-1])*(v-X[i-1])/(X[i]-X[i-1])
    return Y[-1]
def _interp(v,P):
    if v<=P[0][0]: return P[0][1]
    for (a,x),(b,y) in zip(P,P[1:]):
        if v<=b: return x+(y-x)*(v-a)/(b-a)
    return P[-1][1]
def fvl_c(f,beb=False): return _interp(f,[(30,0.),(40,1.),(60,3.),(80,5.),(90,6.)] if beb else [(30,0.),(40,.5),(60,1.5),(80,3.5),(90,5.)])
def puntos_c(t,tipo,fv=0,edul=False):
    kj=t['kj'] if t.get('kj') is not None else t['kcal']*4.184; gra,sat,az,sal,pro,fib=[t.get(k) or 0 for k in('gra','sat','az','sal','pro','fib')]; f=_c(fib,FIB); lim=lambda n,c:min(1.,max(0.,(c+1-n)/2))
    if tipo=='bebida': return _c(kj,EB)+_c(az,AB)+_c(sat,SAT)+_c(sal,SAL)+(4 if edul else 0)-_c(pro,PB)-f-fvl_c(fv,True)
    if tipo=='grasa':
        r=100*sat/gra if gra else 0; n=_c(sat*37,ESAT)+_c(az,AZ)+_c(r,RAT)+_c(sal,SAL); return n-f-fvl_c(fv)-_c(pro,PRO)*lim(n,6.5)
    n=_c(kj,EN)+_c(az,AZ)+_c(sat,SAT)+_c(sal,SAL); pr=_c(pro,PRO)
    if tipo=='roja': pr=min(pr,2)
    return n-f-fvl_c(fv)-pr*(1 if tipo=='queso' else lim(n,10.5))
NC={'general':[(-10,100),(.5,80),(2.5,60),(10.5,40),(18.5,20),(40,1)],'grasa':[(-14,100),(-5.5,80),(2.5,60),(10.5,40),(18.5,20),(40,1)],'bebida':[(-8,79),(2.5,60),(6.5,40),(9.5,20),(20,1)]}
def nota_c(p,tipo): return 100 if tipo=='agua' else max(1,round(_interp(p,NC.get(tipo,NC['general']))))
