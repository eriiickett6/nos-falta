# Fichas del MISMO súper con la misma tabla, número a número, e ingredientes que no tienen nada que ver: una de las dos lleva la tabla de otra.  copiada.py
import pickle,re,collections,json
from ingred import trocea,corta,nz,leyenda
T,_=pickle.load(open('final.pkl','rb')); G=collections.defaultdict(list); MAN=json.load(open('manual.json'))
KC=lambda t:round(t.get('kcal') if t.get('kcal') is not None else (t.get('kj') or 0)/4.184)
def lista(ing): return [nz(a) for a,_,_ in trocea(corta(ing)) if nz(a).strip()]
def pal(L): return {w[:5] for a in L for w in re.findall(r'[a-zñ]{4,}',a)}-{'puede','conte','traza','origen','espan','ingre','agric','ecolo','culti','de','con','sal'}
for r in T:
    if r['fin'][0]!='nota' or r['fin'][1]['modo']!='propia': continue
    f=r['fin'][1]; t=f['t']; k=tuple(round(t.get(x) or 0,2) for x in('gra','sat','hc','az','pro','sal'))
    if sum(1 for x in k if x)<4 or not f['ing'] or leyenda(f['ing']): continue
    G[(r['src'],k,KC(t))].append(r)
n=0
for (s,k,kc),L in sorted(G.items(),key=lambda z:(z[0][0],-len(z[1]))):
    if len(L)<2: continue
    mal=[]
    for i,a in enumerate(L):
        for b in L[i+1:]:
            x,y=lista(a['fin'][1]['ing']),lista(b['fin'][1]['ing'])
            if not x or not y: continue
            A,B=pal(x[:4]),pal(y[:4]); C,D=pal(x),pal(y)
            if not A or not B or not C or not D: continue
            p=len(A&B)/min(len(A),len(B)); q=len(C&D)/min(len(C),len(D))
            if p<.34 and q<.5: mal.append((round(p,2),round(q,2),a,b))
    if mal:
        n+=1; print('---',s,kc,k)
        vis=set()
        for p,q,a,b in mal[:4]:
            for r in(a,b):
                if r['id'] in vis: continue
                vis.add(r['id']); print('   ',r['id'],r['name'][:60],'|',r['fin'][1]['n'],MAN.get(str(r['id']),''),'|',' ; '.join(lista(r['fin'][1]['ing']))[:150])
print('grupos',n)
