# Comprobación en vivo e independiente: vuelve a abrir la ficha de una muestra de productos y mira que los números que vamos a enseñar estén en esa página.
import pickle,random,re,json,html,sys,time,collections
from red import baja,Para
from base import C
from salida import fila
SEM=int(sys.argv[1]) if len(sys.argv)>1 else 1; K=int(sys.argv[2]) if len(sys.argv)>2 else 40; SOLO=sys.argv[3].split(',') if len(sys.argv)>3 else None
T,conf=pickle.load(open('final.pkl','rb')); random.seed(SEM); G=collections.defaultdict(list)
for r in T:
    if r['fin'][0]=='nota' and r['fin'][1]['modo']=='propia' and r['src'] in('dia','gadis','condis','ametller','veritas','spargc','lasirena','bonarea'): G[r['src']].append(r)
def nums(s): return {round(float(x.replace(',','.')),2) for x in re.findall(r'(?<![\d.,])\d+(?:[.,]\d+)?',s)}
def limpia(t):
    t=re.sub(r'\\+u([0-9a-fA-F]{4})',lambda m:chr(int(m.group(1),16)),t); t=t.replace('\\"','"').replace('\\n',' ').replace('\\/','/'); t=html.unescape(html.unescape(t)); t=re.sub(r'<(?:style|svg)[^>]*>.*?</(?:style|svg)>',' ',t,flags=re.S); return re.sub(r'\s+',' ',re.sub(r'<[^>]{0,400}>',' ',t))
tot=mal=0; L=[(s,r) for s,v in G.items() if not SOLO or s in SOLO for r in random.sample(v,min(K,len(v)))]; L.sort(key=lambda z:z[1]['id']%97); para=set(); R=[]
for s,r in L:
    if s in para: continue
    u=C[r['id']]['url']
    try: st,_,t=baja(u)
    except Para as e: para.add(s); print(s,'para',e); continue
    except Exception as e: print(s,r['id'],'red',repr(e)[:80]); continue
    if st!=200: R.append((s,r['id'],r['name'],'http '+str(st))); continue
    x=limpia(t); f=fila(r); v=dict(zip(('kcal','az','sat','sal','fib','pro'),f[2:8])); A,Z=(3000,9000) if s=='spargc' else (900,1500); W=[x[max(0,m.start()-A):m.end()+Z] for m in re.finditer(r'(?i)kcal|valor energ|energ[ií]a|prote[ií]na|grasas',x)]
    best=None
    for w in W[:60]:
        N=nums(w); F=[k for k,q in v.items() if q is not None and not(k=='kcal' and any(abs(z-q*4.184)<=.012*q*4.184+2.2 for z in N)) and not any(abs(q-z)<=(.5 if k=='kcal' else .051 if k!='sal' else .0051) for z in N)]
        if best is None or len(F)<len(best[0]): best=(F,w)
        if not F: break
    tot+=1
    if best is None or best[0]: mal+=1; R.append((s,r['id'],r['name'],'faltan '+str(best and best[0]),v,(best[1][600:1900] if best else '')))
    time.sleep(.5)
print('comprobados',tot,'con algún número que no está',mal,'| no abiertos',sum('http' in q[3] for q in R)); json.dump(R,open(f'vivo_{SEM}.json','w'),ensure_ascii=False)
for q in R: print(q[0],q[1],q[2][:60],'|',q[3],q[4] if len(q)>4 else '')
