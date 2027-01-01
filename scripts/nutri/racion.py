# ¿Alguna tabla «por 100 g» es en realidad por ración? Calorías o peso seco muy lejos de los de su clase:  racion.py
import pickle,collections,statistics,sys
from salida import principal; from final import marcas
F,_=pickle.load(open('final.pkl','rb')); P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O); del P,O
kc=lambda t:t.get('kcal') or (t.get('kj') or 0)/4.184 or 9*(t.get('gra') or 0)+4*(t.get('hc') or 0)+4*(t.get('pro') or 0)
G=collections.defaultdict(list); H=collections.defaultdict(list)
for r in F:
    if r['fin'][0]!='nota' or r['fin'][1]['modo']!='propia': continue
    p=principal(r,MK); G[(p,r['cat'])].append(r); H[r['cat']].append(r)
SEC=('desayuno.cereales','desayuno.galletas','desayuno.barritas','snacks','despensa.harina','despensa.azucar','panaderia','quesos','charcuteria.curados','desayuno.cacao','desayuno.untables')
L=[]
for r in F:
    if r['fin'][0]!='nota' or r['fin'][1]['modo']!='propia': continue
    p=principal(r,MK); c=str(r['cat']); g=G[(p,r['cat'])]; g=g if len(g)>=8 else H[r['cat']]
    if len(g)<8: continue
    V=sorted(kc(x['fin'][1]['t']) for x in g); m=statistics.median(V); p10,p90=V[int(.1*len(V))],V[int(.9*(len(V)-1))]; k=kc(r['fin'][1]['t'])
    if c.startswith(SEC) and (k<.62*p10 or k>1.6*p90) or k<.4*p10 or k>2.6*p90: L.append((c,k/m if m else 0,r,m,len(g),p))
print(len(L)); L.sort(key=lambda z:(z[0],z[1]))
a,b=(list(map(int,sys.argv[1:3])) if len(sys.argv)>2 else (0,200))
for c,q,r,m,n,p in L[a:b]:
    f=r['fin'][1]; t=f['t']; print(f"{c[:20]:20} {r['id']} {r['src'][:3]} {r['name'][:60]:60} {f['n']:3} kcal{kc(t):.0f} vs {m:.0f}({n})",*[f"{z}{t.get(z)}" for z in('gra','hc','az','pro','sal')],'|',(f['ing'] or '-')[:50])
