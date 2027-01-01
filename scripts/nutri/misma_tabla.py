# Fichas con la MISMA tabla (número a número) y nota distinta: delata tipos, ingredientes o categorías mal puestos en alguna de ellas
import pickle,sys,collections
T,conf=pickle.load(open('final.pkl','rb')); U=float(sys.argv[1]) if len(sys.argv)>1 else 3; a=int(sys.argv[2]) if len(sys.argv)>2 else 0; b=int(sys.argv[3]) if len(sys.argv)>3 else 60
G=collections.defaultdict(list)
for r in T:
    if r['fin'][0]!='nota' or r['fin'][1]['modo'] in('agua','fresco','basico','corte'): continue
    t=r['fin'][1]['t']; k=tuple(round(t.get(x) or 0,2) for x in('gra','sat','hc','az','pro','sal')); kc=round(t.get('kcal') or (t.get('kj') or 0)/4.184)
    if sum(1 for x in k if x)<3: continue
    G[k+(kc,)].append(r)
L=[]
for k,g in G.items():
    N=[r['fin'][1]['n'] for r in g]
    if max(N)-min(N)>=U: L.append((-(max(N)-min(N)),k,g))
L.sort(key=lambda x:(x[0],x[1])); print('grupos',len(L),'fichas',sum(len(g) for _,_,g in L))
for d,k,g in L[a:b]:
    print('---',-d,k)
    S=collections.OrderedDict()
    for r in sorted(g,key=lambda r:r['fin'][1]['n']):
        f=r['fin'][1]; S.setdefault((f['n'],f['tipo']),[]).append(f"{r['id']} {r['src'][:3]} {r['name'][:46]} fib={f['t'].get('fib')} fv={(f['x'] or {}).get('fv')} fm={(f['x'] or {}).get('fm')} {'OCR' if f['ocr'] else 'ing' if f['ing'] else 'SIN'} {f['modo'][:5]}")
    for (n,ti),z in S.items():
        print('   ',n,ti,len(z)); [print('        ',x) for x in z[:3]]
