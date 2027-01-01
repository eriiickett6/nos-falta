# Lee las etiquetas EIA ya bajadas (y espera a las que van llegando). Uso: eia_lee.py <parte> <de cuántas>
import sys,os,glob,json,time
from eialee import *
from foto import lee_foto
def S(o):
    if isinstance(o,dict): return {k:S(v) for k,v in o.items() if k not in('_T',)}
    if isinstance(o,(list,tuple)): return [S(v) for v in o]
    if isinstance(o,np.integer): return int(o)
    if isinstance(o,np.floating): return float(o)
    return o
i,n=int(sys.argv[1]),int(sys.argv[2]); F=f'eial_{i}.jsonl'; ya=set()
for k in range(8):
    if os.path.exists(f'eial_{k}.jsonl'):
        for l in open(f'eial_{k}.jsonl'):
            try: ya.add(json.loads(l)['id'])
            except Exception: pass
from tipo import tipo; from base import C
def sirve(id_):
    p=C.get(id_); 
    if not p: return False
    a,b=tipo(p['name'],p['cat_id'],None,p['size_label'],None); return a not in(None,'agua')
def blanca(f):
    try: g=np.array(Image.open(f).convert('L').resize((300,300))); return (g>240).mean()>=.76
    except Exception: return False
SV={}; BL={}
t0=time.time(); m=ok=0; vac=0
with open(F,'a') as o:
    while True:
        L=[(int(f.split('/')[-1][:-4]),f) for s in('hiperdino','ahorramas') for f in glob.glob(f'eia_{s}/*.jpg')]; L=[q for q in L if q[0]%n==i and q[0] not in ya and SV.setdefault(q[0],sirve(q[0]))]
        for q in L:
            if q[0] not in BL: BL[q[0]]=blanca(q[1])
        L.sort(key=lambda q:(not BL[q[0]],q[0]))
        if not L:
            vac+=1
            if vac>40: break
            time.sleep(15); continue
        vac=0
        for id_,f in L[:120]:
            ya.add(id_)
            try:
                r=todo(f); modo='limpia'
                if r is None:
                    modo='foto'; im=Image.open(f).convert('RGB'); d,LL,tx,rot,e=lee_foto(im,None); r=dict(e=e,d=d,L=LL,tx=tx,ing=None,bl=None)
            except Exception as ex: r=dict(e='error '+repr(ex)[:120]); modo='?'
            r['id']=id_; r['modo']=modo; m+=1; ok+=r['e']=='ok'
            o.write(json.dumps(S(r),ensure_ascii=False)+'\n'); o.flush()
            if m%50==0: print(m,'ok',ok,f'{(time.time()-t0)/m:.1f} s',flush=True)
print('FIN',m,ok,flush=True)
