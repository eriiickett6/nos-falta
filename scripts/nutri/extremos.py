# Notas que se salen de lo normal para lo que es el producto (por su palabra principal):  extremos.py [puntos=40] [a] [b]
import pickle,collections,statistics,sys
from salida import principal; from final import marcas
F,_=pickle.load(open('final.pkl','rb')); P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O); del P,O
m=int((sys.argv+[40])[1]); a,b=(list(map(int,sys.argv[2:4])) if len(sys.argv)>3 else (0,150)); G=collections.defaultdict(list)
for r in F:
    if r['fin'][0]!='nota' or r['fin'][1]['modo'] in('agua','fresco','basico','corte'): continue
    p=principal(r,MK)
    if p: G[(p,str(r['cat']).split('.')[0])].append(r)
L=[]
for k,R in G.items():
    if len(R)<8: continue
    x=statistics.median(r['fin'][1]['n'] for r in R); s=statistics.pstdev([r['fin'][1]['n'] for r in R])
    for r in R:
        d=r['fin'][1]['n']-x
        if abs(d)>=m and abs(d)>2.2*s: L.append((k,x,len(R),d,r))
print(len(L)); L.sort(key=lambda z:(z[0],z[3]))
for k,x,n,d,r in L[a:b]:
    f=r['fin'][1]; t=f['t']; print(f"{k[0][:10]:10} {k[1][:9]:9} med{x:.0f}({n}) {f['n']:3} {f['tipo'][:4]} {r['id']} {r['src'][:3]} {r['name'][:58]:58}",*[f"{q}{t.get(q)}" for q in('kcal','gra','sat','hc','az','fib','pro','sal')],'fv',(f['x'] or {}).get('fv'))
