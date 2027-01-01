# Mismo nombre y marca (cualquier tamaño, cualquier súper) con notas distintas: lista para revisar
import pickle,collections,re,sys,json
from filtro import *; from reglas import *; from final import marcas; from clave import MADRE
T,conf=pickle.load(open('final.pkl','rb')); P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O)
KK=('kcal','gra','sat','hc','az','fib','pro','sal')
G=collections.defaultdict(list)
for r in T:
    if r['fin'][0]!='nota' or r['fin'][1]['modo'] in('agua','fresco','basico','corte'): continue
    k=norm(r['k']); m={w for w in r['k'] if MK.get(w,0)>=.5}
    if not m or len(k)<2: continue
    G[frozenset(k)].append(r)
mal=[]
for k,L in G.items():
    N=[r['fin'][1]['n'] for r in L]
    if len(L)>1 and max(N)-min(N)>=8: mal.append((max(N)-min(N),L))
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); print('grupos',len(G),'con más de uno',sum(len(v)>1 for v in G.values()),'incoherentes',len(mal),'productos',sum(len(L) for _,L in mal))
    mal.sort(key=lambda z:(-len(z[1]),-z[0]))
    for d,L in mal[a:b]:
        L.sort(key=lambda r:r['fin'][1]['n']); print('-----',d)
        vis={}
        for r in L:
            f=r['fin'][1]; t=f['t']; s='/'.join('-' if t.get(q) is None else f'{t[q]:g}' for q in KK); vis.setdefault((f['n'],s),[]).append(r)
        for (n,s),R in vis.items(): print(f"  {n:3} {s:42} {R[0]['fin'][1]['tipo'][:4]} ing={'S' if R[0]['fin'][1]['ing'] else 'N'} "+' · '.join(f"{r['src'][:4]}{r['id']}{'' if r['fin'][1]['modo']=='propia' else '~'} «{r['name'][:34]}» {r['size'] or ''}" for r in R[:3])+(f' +{len(R)-3}' if len(R)>3 else ''))
