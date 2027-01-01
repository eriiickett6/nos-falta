# ¿Es el mismo producto? Modelo que aprende de los productos cuya tabla SÍ conocemos (Dia, Gadis, Condis…) y mide su error de verdad.
import pickle,collections,math,json,sys,re,random
import numpy as np, scipy.sparse as sp
from compara import *; from clave import *; from base import C
bien=lambda r:not r['fallos'] and any((r['t'].get(k) or 0)>0 for k in('kcal','kj','gra','hc','pro','sal'))
NO=('higiene','limpieza','mascotas','bricolaje','alcohol','bebe','hogar'); SIN=('alcampo','bonpreu','hiperdino','froiz','ahorramas','aldi','clarel','lidl')
N1=json.load(open('neutras.json'))
def dlt(w):
    v=N1.get(w); 
    if v is None: return .8
    return (v[2]+.5*v[1]+1.6)/(sum(v)+2)
def marcas(P,O):
    """probabilidad de que una palabra sea marca, aprendida de los súpers que traen la marca aparte"""
    b=collections.Counter(); n=collections.Counter()
    for p in C.values():
        if p.get('brand') and p['cat_id'] and p['store'] in('alcampo','bonpreu','hiperdino','gadis','ametller','ahorramas','aldi','condis') and p['brand'].lower()!='sin marca':
            m={raiz(w) for w in palabras(p['brand'])}; k={raiz(w) for w in palabras(p['name'],p['store']=='bonpreu')}|m
            for w in k: n[w]+=1
            for w in m: b[w]+=1
    if not O and os.path.exists('marcas_off.json'):      # lo que aprendimos de Open Food Facts la última vez que se usó
        for w,(x,y) in json.load(open('marcas_off.json')).items(): b[w]+=x; n[w]+=y
    for r in O:
        if r['brand'] and r['es']:
            m={raiz(w) for w in palabras(r['brand'])}
            for w in r['k']|m: n[w]+=.5
            for w in m: b[w]+=.5
    return {w:b[w]/n[w] for w in n if b[w]>=1.5 and b[w]/n[w]>=.35}
class Banco:
    def __init__(s,R,MK):
        s.R=R; s.V={}; df=collections.Counter()
        for r in R:
            for w in r['k']: df[w]+=1
        n=len(R); s.idf={w:math.log((n+1)/(c+.5)) for w,c in df.items()}; s.V={w:i for i,w in enumerate(df)}; s.MK=MK
        s.M=s.mat([r['k'] for r in R]).T.tocsr()
        s.src=np.array([hash(r['src'])%1000003 for r in R])
    def mat(s,K):
        I=[];J=[];D=[]
        for i,k in enumerate(K):
            tot=math.sqrt(sum(s.idf.get(w,12.)**2 for w in k)) or 1
            for w in k:
                if w in s.V: I.append(i);J.append(s.V[w]);D.append(s.idf[w]/tot)
        return sp.csr_matrix((D,(I,J)),shape=(len(K),len(s.V)),dtype=np.float32)
    def tops(s,K,n=40,lote=400):
        A=s.mat(K)
        for a in range(0,len(K),lote):
            X=(A[a:a+lote]@s.M).tocsr()
            for i in range(X.shape[0]):
                l,h=X.indptr[i],X.indptr[i+1]; d=X.data[l:h]; ix=X.indices[l:h]
                if len(d)>n: q=np.argpartition(-d,n)[:n]; d,ix=d[q],ix[q]
                yield a+i,ix,d
CATK=None
def estad(P):
    """calorías típicas de cada categoría"""
    g=collections.defaultdict(list)
    for r in P:
        k=kc(r['t'])
        if k is not None and r['cat']: g[r['cat']].append(k)
    return {c:(float(np.median(v)),float(np.percentile(v,10)),float(np.percentile(v,90))) for c,v in g.items() if len(v)>=8}
def rasgos(B,p,r,cos,EST):
    k,l=p['k'],r['k']; co=k&l; a=k-l; b=l-k; idf=B.idf; MK=B.MK
    I=lambda S:sum(idf.get(w,12.) for w in S)
    mp={w for w in k if MK.get(w,0)>=.5}; mr={w for w in l if MK.get(w,0)>=.5}; mc=mp&mr
    A=[dlt(w) for w in a if w not in mp]; D=[dlt(w) for w in b if w not in mr]
    q=misma_cant(p['q'],r['q']); kr=kc(r['t']); e=EST.get(p['cat'])
    z=0 if not e or kr is None else (0 if e[1]<=kr<=e[2] else min(abs(kr-e[1]),abs(kr-e[2]))/max(20,e[2]-e[1]))
    np_=[w for w in a if re.search(r'\d',w)]; nr=[w for w in b if re.search(r'\d',w)]
    ia,ib,ic=I(a),I(b),I(co)
    return [cos,ic/(ia+ib+ic+1e-9),len(co),ic,ia,ib,sum(A),sum(D),max(A,default=0),max(D,default=0),len(a),len(b),I(mc),len(mp-mr),len(mr-mp),len(mp),len(mr),1 if q else -1 if q is False else 0,r['src']=='off',z,len(k),len(l),(r['cat']==p['cat']) if r['src']!='off' else .5,len(np_),len(nr)]
