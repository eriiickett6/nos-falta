# Imprime una tanda de parejas dudosas para decidir a ojo (se apuntan con anota.py)
import pickle,sys,re,json,os
from calcula import *; from compara import *
A,X,N=pickle.load(open('res.pkl','rb')); MAN=json.load(open('manual.json')) if os.path.exists('manual.json') else {}
def m(t): 
    f=lambda k,c:f'{c}{t[k]:g}' if t.get(k) is not None else f'{c}-'
    k=kc(t); return f"{k:.0f}k " .replace('nank','-') +' '.join(f(k,c) for k,c in(('gra','G'),('sat','S'),('hc','H'),('az','A'),('fib','F'),('pro','P'),('sal','Sal'))) if k is not None else '-k '+' '.join(f(k,c) for k,c in(('gra','G'),('sat','S'),('hc','H'),('az','A'),('fib','F'),('pro','P'),('sal','Sal')))
F=[r for r in A if not r['conf'] and not r['dudosa'] and (r['al'] or r.get('raro')) and 'n' in r['x'] and str(r['id']) not in MAN]
F.sort(key=lambda r:(r['cat'] or '',r['name'])); a,b=int(sys.argv[1]),int(sys.argv[2]); print(len(F))
json.dump([str(r['id']) for r in F[a:b]],open('/tmp/last_lista.json','w'))
for r in F[a:b]:
    fl=[f"{k}{v:g}~{md}({d:+d})" for k,v,md,d in r.get('raro') or []]+[x[:26] for x in r['al']]
    print(r['id'],r['src'][:3],re.sub(r'\s+',' ',r['name'])[:62],'|',r['x']['n'],r['x']['tipo'][:3],'|',m(r['t']),'|',' '.join(fl),'|',re.sub(r'(?i)^ingredientes?:? ?','',r['ing'] or '-')[:70],'|H' if r.get('conf2') else '')
