# Lee la etiqueta de cada producto de comida de Mercadona (2 procesos). Se puede cortar y seguir.
import json,sys,os,time
i,n=int(sys.argv[1]),int(sys.argv[2])
from etq import *; from offlib import *; from foto import lee_foto
C={r['ext_id']:r for r in map(json.loads,open('catalogo.jsonl')) if r['store']=='mercadona'}
NO=('higiene','limpieza','mascotas','bricolaje','alcohol','bebe','hogar'); ULT=('desayuno.cafe','desayuno.infusiones','despensa.especias','fruta-verdura','carne','pescado','lacteos.huevos','bebidas.agua')
D=[x for x in map(json.loads,open('raw_mercadona.jsonl')) if not x.get('err') and x['ext'] in C and C[x['ext']]['cat_id'] and not C[x['ext']]['cat_id'].startswith(NO)]
from tipo import tipo
D=[x for x in D if tipo(C[x['ext']]['name'],C[x['ext']]['cat_id'],x.get('ing'),C[x['ext']]['size_label'],None)[0] not in(None,'agua')]
D.sort(key=lambda x:C[x['ext']]['cat_id'].startswith(ULT)); D=D[i::n]
F=f'etq_mercadona_{i}.jsonl'; ya=set()
for k in range(8):
    if os.path.exists(f'etq_mercadona_{k}.jsonl'): ya|={json.loads(l)['ext'] for l in open(f'etq_mercadona_{k}.jsonl')}
O={}; need={str(x['ean'] or '').lstrip('0') for x in D}
for l in (open('off_sub.jsonl') if os.path.exists('off_sub.jsonl') else ()):
    c=l[10:40].split('"')[0].lstrip('0')
    if c in need: O[c]=json.loads(l)
S=requests.Session(); t0=time.time(); m=ok=0
with open(F,'a') as o:
    for x in D:
        if x['ext'] in ya: continue
        off=valores(O[str(x['ean']).lstrip('0')]) if x.get('ean') and str(x['ean']).lstrip('0') in O else None
        R=[]
        for p,u in x['fotos']:
            if p!=9: continue
            try: im=Image.open(io.BytesIO(S.get(u,timeout=90).content)).convert('RGB'); d,L,tx,rot,e=lee_foto(im,off)
            except Exception as ex: R.append({'e':'error '+repr(ex)[:100]}); continue
            R.append({'e':e,'d':d,'L':L,'tx':tx,'rot':rot,'u':u})
            if e=='ok': break
        b=any(r['e']=='ok' for r in R); ok+=b; m+=1
        o.write(json.dumps({'ext':x['ext'],'R':R},ensure_ascii=False)+'\n'); o.flush()
        if m%25==0: print(m,'ok',ok,f'{(time.time()-t0)/m:.1f} s',flush=True)
print('FIN',m,ok,flush=True)
