# Fecha de la foto de cada etiqueta de HiperDino (cabecera Last-Modified): una etiqueta de 2018 puede ser de una receta que ya no se vende.
import json,re,sys,time,os,pickle
from red import S
from base import C
F='fechas_hiperdino.jsonl'; ya=set()
if os.path.exists(F): ya={json.loads(l)['id'] for l in open(F)}
if os.path.exists('fechas_etq.json'): ya|={int(k) for k,v in json.load(open('fechas_etq.json')).items() if k.isdigit() and v[1]}
T,conf=pickle.load(open('final1.pkl','rb')); L=[r['id'] for r in T if r['src']=='hiperdino' and r['est'] in('buena','sola','dudosa','rara')]
for k in(0,1):
    for l in (open(f'eial_{k}.jsonl') if os.path.exists(f'eial_{k}.jsonl') else ()):
        j=json.loads(l)
        if j['id'] in C and C[j['id']]['store']=='hiperdino' and j['id'] not in L and j.get('e')=='ok': L.append(j['id'])
L=[i for i in dict.fromkeys(L) if i not in ya]; print('pendientes',len(L),flush=True); t0=time.time(); seg=0
with open(F,'a') as o:
    for n,i in enumerate(L,1):
        m=re.search(r'(https://cdn\.hiperdino\.es/catalog/product/)(?:\d+x\d+/)?(\d+)_1\.jpg',C[i]['image_url'] or '')
        if not m: continue
        try: x=S.head(f'{m.group(1)}{m.group(2)}_2.jpg',timeout=30)
        except Exception as e: time.sleep(5); continue
        if x.status_code in(202,429,503): print('SE PARA',x.status_code); break
        o.write(json.dumps({'id':i,'st':x.status_code,'f':x.headers.get('last-modified')})+'\n')
        if n%200==0: o.flush(); print(n,f'{(time.time()-t0)/n:.2f} s',flush=True)
        time.sleep(.25)
print('FIN',flush=True)
