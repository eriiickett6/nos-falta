# Productos de UN solo ingrediente: ¿alguno se sale de lo que dan los demás con ese mismo ingrediente?  uno.py [puntos=9]
import pickle,re,sys,collections,statistics
from ingred import *
F,_=pickle.load(open('final.pkl','rb')); m=int((sys.argv+[9])[1]); G=collections.defaultdict(list)
SING=lambda w:re.sub(r'(?<=[a-zñ]{3})(?:es|s)$','',w)
QU=set('de del la el con en y a extra eco ecologico ecologica bio natural entero entera entero grano categoria origen españa espana primera calidad seleccion variedad cultivo agricultura ecologicos ecologicas gluten marina crudo cruda crud tostado tostada tostad pelado pelada pelad molid molido molida integral ingrediente'.split())
for r in F:
    if r['fin'][0]!='nota': continue
    f=r['fin'][1]
    if f['modo'] in('agua','fresco','basico','corte') or not f['ing'] or f['ocr']: continue
    L=[(a,p,s) for a,p,s in trocea(corta(f['ing'])) if nz(a).strip()]; L=[q for q in L if not re.fullmatch(r'\W*(?:sal|sal marina)\W*',nz(q[0]))]
    if len(L)!=1 or len(nz(L[0][0]))>60: continue
    k=' '.join(sorted({SING(w) for w in re.findall(r'[a-zñ]{3,}',nz(L[0][0]))}-{SING(w) for w in QU}))
    if k: G[(k,f['tipo'])].append(r)
print(len(G),'ingredientes',sum(map(len,G.values())),'fichas'); O=[]
for k,L in G.items():
    if len(L)<4: continue
    x=statistics.median(r['fin'][1]['n'] for r in L)
    for r in L:
        d=r['fin'][1]['n']-x
        if abs(d)>=m: O.append((k[0],x,len(L),d,r))
O.sort(key=lambda z:(z[0],z[3]))
for k,x,n,d,r in O:
    t=r['fin'][1]['t']; print(f"{k[:24]:24} med{x:.0f}({n}) {r['fin'][1]['n']:3} {r['id']} {r['src'][:3]} {r['name'][:58]:58}",*[f"{q}{t.get(q)}" for q in('kcal','gra','sat','hc','az','fib','pro','sal')])
