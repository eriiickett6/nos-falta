# Lista de conflictos agrupada (mismas dos tablas) para decidir a ojo
import pickle,collections,sys
T,conf=pickle.load(open('final.pkl','rb'))
f=lambda t:'/'.join('-' if t.get(k) is None else f'{t[k]:g}' for k in('kcal','gra','sat','hc','az','fib','pro','sal'))
G=collections.defaultdict(list)
for r,a,b,n0,n1 in conf: G[frozenset([f(a[0][1]['t']),f(b[0][1]['t'])])].append((r,a,b,n0,n1))
L=sorted(G.values(),key=lambda v:(-len(v),v[0][0]['name'])); a,z=int(sys.argv[1]),int(sys.argv[2]); print('casos',len(L),'productos',sum(map(len,L)))
def q(g): 
    c=collections.OrderedDict()
    for _,s in g: c.setdefault(s['src'][:5],[]).append(s)
    return ' '.join(f"{k}{v[0]['id']}{'*' if any(x['conf'] for x in v) else ''}{'f' if any(x.get('modo') for x in v) else ''}[{v[0]['size']}]" for k,v in list(c.items())[:6])
for i,v in enumerate(L[a:z],a):
    r,g,h,n0,n1=v[0]
    print(f"{i} {'TAM ' if r.get('cz') else ''}{r['src'][:5]}{r['id']} «{r['name'][:62]}» {r['size']} +{len(v)-1}\n    {n0}: {f(g[0][1]['t'])}  {q(g)}\n    {n1}: {f(h[0][1]['t'])}  {q(h)}")
