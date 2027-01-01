# Recorta la tabla nutricional de las fotos de etiqueta que el lector no supo leer del todo, para verlas a ojo.  recortes.py <i> <n> <mercadona|hiperdino|ahorramas>
import json,sys,os,time,io,pickle
from foto import *
from base import C
i,n,st=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; DE='recortes'; os.makedirs(DE,exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (compatible; NosFaltaBot/0.1; proyecto escolar)'}
T=pickle.load(open('final.pkl','rb'))[0]; M={}
if st=='mercadona':
    for k in range(4):
        if os.path.exists(f'etq_mercadona_{k}.jsonl'):
            for l in open(f'etq_mercadona_{k}.jsonl'): d=json.loads(l); M[d['ext']]=d
def region(im):
    """→ (recorte, giro) de la tabla"""
    g=min(1.,3000/max(im.size)); im=im.resize((round(im.size[0]*g),round(im.size[1]*g)),Image.LANCZOS) if g<1 else im
    if max(im.size)<1300: k=1500/max(im.size); im=im.resize((round(im.size[0]*k),round(im.size[1]*k)),Image.BICUBIC)
    mej=(0,None,im)
    for r in (0,90,270,180):
        j=im if not r else im.rotate(r,expand=True); B=pasada(j,1100,None,[])[0]; q=nf(B)
        if q>mej[0]: mej=(q,B,j)
        if q>=5: break
    q,B,j=mej
    if q<3: return None
    F=[b for b in B if cl(b[4]) in('gra','hc','pro','az','sat','sal','ene','fib')]; h=float(np.median([b[3]-b[1] for b in F]))
    x0=min(b[0] for b in F); y0=min(b[1] for b in F); y1=max(b[3] for b in F); x1=max(b[2] for b in F)
    D=[b for b in B if b[1]>=y0-3*h and b[3]<=y1+2*h and b[0]>=x0-2*h and b[0]<=x1+22*h and re.search(r'\d',b[4])]
    if D: x1=max(x1,max(b[2] for b in D))
    W,H=j.size; return j.crop((int(max(0,x0-1.2*h)),int(max(0,y0-3.2*h)),int(min(W,x1+1.2*h)),int(min(H,y1+1.5*h))))
S=requests.Session(); L=[]; SOLO=set(json.load(open(os.environ['LISTA']))) if os.environ.get('LISTA') else None
for r in T:
    if r['src']!=st or r['fin'][0]=='exento' or r['fin'][0]=='nota' and not(len(sys.argv)>4 and r.get('est')=='dudosa'): continue
    if st=='mercadona':
        d=M.get(C[r['id']]['ext_id'])
        if not d or r.get('est') in('buena','sola'): continue
        Z=[z for z in d['R'] if z.get('u') and not z['e'].startswith('error')]
        if not Z or all(z['e']=='sin tabla' for z in Z): continue
        z=min(Z,key=lambda z:{'ok':0,'dudosa':1}.get(z['e'],2)); L.append((r['id'],z['u']))
    elif r.get('est')=='dudosa' and (not SOLO or r['id'] in SOLO): L.append((r['id'],None))
DE3={r['id']:r.get('de') for r in T}
L=L[i::n]; print('fotos',len(L),flush=True); t0=time.time()
for m,(q,u) in enumerate(L):
    f=f'{DE}/{q}.jpg'
    if os.path.exists(f) or os.path.exists(f+'.no'): continue
    try:
        if u: im=Image.open(io.BytesIO(S.get(u,timeout=90,headers=UA).content)).convert('RGB'); time.sleep(.4)
        else: im=Image.open(next(f for f in (f'eia_{st}3/{q}.jpg',f'eia_{st}/{q}.jpg') if os.path.exists(f) and (not f.startswith(f'eia_{st}3') or str(DE3.get(q) or '').startswith('3')))).convert('RGB')
        c=region(im)
    except Exception as e: print(q,'error',repr(e)[:120],flush=True); continue
    if c is None: open(f+'.no','w').close(); continue
    c.save(f,quality=90)
    if m%20==0: print(m,f'{(time.time()-t0)/(m+1):.1f} s',flush=True)
print('FIN',flush=True)
