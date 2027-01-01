# Fichas propias que nadie más confirma y a las que Open Food Facts contradice: candidatas a tabla copiada de otro producto.  contra_off.py [diferencia mínima]
import pickle,sys,re,json,collections
from reglas import *; from filtro import *; from calcula import calcula; from choque import choque,grano; from nucleo import choca
from ingred import nz
U=float(sys.argv[1]) if len(sys.argv)>1 else 8
T,_=pickle.load(open('final.pkl','rb')); P,O=pickle.load(open('pool.pkl','rb')); MK=marcas(P,O); I={r['id']:r for r in P}; MAN=json.load(open('manual.json'))
OO=[o for o in O if o.get('t') and o.get('k') and len(o['k'])>=2 and sum(o['t'].get(x) is not None for x in('gra','sat','hc','az','pro','sal'))>=5 and str(o.get('im') or '')[:4]>='2021']
B=Banco(OO,MK); V=[r for r in T if r['fin'][0]=='nota' and r['fin'][1]['modo']=='propia' and len(r['k'])>=2]; print('fichas',len(V),'OFF',len(OO))
L=[]; c=collections.Counter()
for i,ix,d in B.tops([r['k'] for r in V],40):
    r=V[i]; f=r['fin'][1]; mp={w for w in r['k'] if MK.get(w,0)>=.5}; Z=[]
    if not mp: continue
    for j,x in zip(ix,d):
        o=OO[j]
        if float(x)<.5 or not mp&o['k'] or choca(r['name'],o['name']) or choque(r['name'],o['name'],r['cat'],None): continue
        a,b=difs(r['k'],o['k'],es_neutra,r['name'],o['name'])
        if a or b: continue
        Z.append(o)
    if not Z: c['sin OFF']+=1; continue
    ig=[o for o in Z if dif(f['t'],o['t'])==0]
    if ig: c['OFF dice lo mismo']+=1; continue
    N=[]
    for o in Z:
        t=dict(o['t']); t['fib']=f['t'].get('fib') if t.get('fib') is None else t['fib']
        x=calcula(r['name'],r['cat'],r['size'],t,f['ing'],f['base'] or '100g',fuerza=f['tipo'])
        if x.get('n') is not None: N.append((abs(x['n']-f['n']),x['n'],o))
    if not N: c['OFF incompleto']+=1; continue
    if min(n[0] for n in N)<U: c['OFF parecido']+=1; continue
    c['OFF lo contradice']+=1; L.append((r,f,sorted(N,key=lambda n:str(n[2].get('im') or ''),reverse=True)))
print(dict(c)); g=lambda t:' '.join('-' if t.get(k) is None else f'{t[k]:g}' for k in('kcal','gra','sat','hc','az','fib','pro','sal'))
L.sort(key=lambda z:(bool(I.get(z[0]['id'],{}).get('conf')),z[0]['src'],str(z[0]['cat'])))
from final import clase
for r,f,N in L:
    a=next((x for x in [r] if 1),None); co=','.join(sorted(r.get('conf') or [])); print(f"■ {r['id']} {r['src'][:3]} {r['name'][:70]} | {r['size']} | {f['n']} {f['tipo'][:4]} {'CONF '+co if co else ''} {MAN.get(str(r['id']),'')} | {g(f['t'])}")
    for d,n,o in N[:3]: print(f"      {str(o.get('im'))[:10]} {str(o['name'])[:52]} · {str(o.get('brand'))[:18]} · {o.get('size')} | {n} | {g(o['t'])}")
