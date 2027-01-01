# ¿Dos tablas dicen lo mismo? Diferencias número a número con el margen del redondeo
KS=('kj','kcal','gra','sat','hc','az','fib','pro','sal')
def kc(t): return t['kcal'] if t.get('kcal') is not None else (t['kj']/4.184 if t.get('kj') is not None else None)
def dif(a,b):
    """0 = mismos números (redondeo), 1 = casi (receta retocada), 2 = distintos"""
    g=0
    ka,kb=kc(a),kc(b)
    if ka is not None and kb is not None:
        d=abs(ka-kb); m=max(ka,kb); g=max(g,0 if d<=max(2.5,.015*m) else 1 if d<=max(8,.06*m) else 2)
    for k,x,y in(('gra',.06,.5),('sat',.06,.4),('hc',.06,1),('az',.06,.8),('pro',.06,.5),('sal',.021,.12)):
        p,q=a.get(k),b.get(k)
        if p is None or q is None: continue
        d=abs(p-q); m=max(p,q); r=max(.51 if m>=10 else .11 if k!='sal' else .03,.02*m)
        g=max(g,0 if d<=r else 1 if d<=max(y,.12*m) else 2)
    return g
