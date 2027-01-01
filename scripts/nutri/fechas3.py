# Igual que fechas.py, pero para las etiquetas de HiperDino que se leyeron de la TERCERA foto (…_3.jpg)
import json,re,sys,time,os
from red import S
from base import C
F='fechas_hiperdino3.jsonl'; ya=set()
if os.path.exists(F): ya={json.loads(l)['id'] for l in open(F)}
if os.path.exists('fechas_etq.json'): ya|={int(k[:-2]) for k,v in json.load(open('fechas_etq.json')).items() if k.endswith(':3') and v[1]}
L=[]
for f in('eial3_0.jsonl','eial3_1.jsonl','seg_eial3.jsonl'):
    if os.path.exists(f):
        for l in open(f):
            j=json.loads(l)
            if j['id'] in C and (j.get('d') or j.get('t')): L.append(j['id'])
L=[i for i in dict.fromkeys(L) if i not in ya]; print('pendientes',len(L),flush=True); t0=time.time()
with open(F,'a') as o:
    for n,i in enumerate(L,1):
        m=re.search(r'(https://cdn\.hiperdino\.es/catalog/product/)(?:\d+x\d+/)?(\d+)_1\.jpg',C[i]['image_url'] or '')
        if not m: continue
        try: x=S.head(f'{m.group(1)}{m.group(2)}_3.jpg',timeout=30)
        except Exception: time.sleep(5); continue
        if x.status_code in(202,403,429,503): print('SE PARA',x.status_code); break
        o.write(json.dumps({'id':i,'st':x.status_code,'f':x.headers.get('last-modified')})+'\n'); o.flush()
        if n%100==0: print(n,f'{(time.time()-t0)/n:.2f} s',flush=True)
        time.sleep(.5)
print('FIN',flush=True)
