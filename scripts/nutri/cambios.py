# Qué fichas cambian de nota entre dos ejecuciones: python3 cambios.py final_ant.pkl final.pkl [mínimo] [desde] [hasta]
import pickle,sys,collections
A={r['id']:r for r in pickle.load(open(sys.argv[1],'rb'))[0]}; B={r['id']:r for r in pickle.load(open(sys.argv[2],'rb'))[0]}; U=float(sys.argv[3]) if len(sys.argv)>3 else 5; a,b=(int(x) for x in sys.argv[4:6]) if len(sys.argv)>5 else (0,80)
n=lambda r:r['fin'][1]['n'] if r['fin'][0]=='nota' else None
c=collections.Counter(); L=[]
for i,r in B.items():
    x,y=n(A[i]) if i in A else None,n(r); c[(A[i]['fin'][0] if i in A else '-',r['fin'][0])]+=1
    if x is not None and y is not None and abs(x-y)>=U: L.append((-abs(x-y),i,x,y))
print(dict(c)); print('cambian',len(L)); L.sort(); vis=set(); k=0
for d,i,x,y in L:
    f,g=A[i]['fin'][1],B[i]['fin'][1]; key=(x,y,(g['ing'] or '')[:40],f['tipo'],g['tipo'])
    if key in vis: continue
    vis.add(key); k+=1
    if a<k<=b: print(f"{x}→{y} {f['tipo'][:4]}→{g['tipo'][:4]} fv {(f['x'] or {}).get('fv')}→{(g['x'] or {}).get('fv')} {'T≠' if f['t']!=g['t'] else ''} {i} {B[i]['src'][:3]} {B[i]['name'][:52]} | {(g['ing'] or 'SIN')[:90]}")
print('distintos',len(vis))
