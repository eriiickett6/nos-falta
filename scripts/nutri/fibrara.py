# Fibra declarada que no cuadra con las calorías y que sube la nota:  fibrara.py [puntos=5] [a] [b]
import pickle,sys,collections
from calcula import calcula
F,_=pickle.load(open('final.pkl','rb')); m=int((sys.argv+[5])[1]); a,b=(list(map(int,sys.argv[2:4]))+[0,80])[:2] if len(sys.argv)>3 else (0,80); L=[]
for r in F:
    if r['fin'][0]!='nota': continue
    f=r['fin'][1]; t=f['t']
    if f['modo'] in('agua','fresco','basico','corte') or (t.get('fib') or 0)<1.5 or t.get('kcal') is None and t.get('kj') is None: continue
    k=t.get('kcal') or t['kj']/4.184; c=9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0); ex=k-c
    if not(ex-2*t['fib']<-max(6,.03*k) and abs(ex)<abs(ex-2*t['fib'])/2): continue
    u=dict(t); u['fib']=None; n=calcula(r['name'],r['cat'],r['size'],u,f['ing'],f['base'] or '100g',fuerza=f['tipo']).get('n')
    if n is not None and f['n']-n>=m: L.append((str(r['cat']),f['n']-n,r,f,k,ex))
print(len(L),collections.Counter(c.split('.')[0] for c,*_ in L)); L.sort(key=lambda z:(z[0],-z[1]))
for c,d,r,f,k,ex in L[a:b]: print(f"{c[:22]:22} {r['id']} {r['src'][:3]} {r['name'][:62]:62} {f['n']}→-{d} fib{f['t']['fib']} kcal{k:.0f} sobra{ex:.0f} pro{f['t'].get('pro')} | {(f['ing'] or '-')[:90]}")
