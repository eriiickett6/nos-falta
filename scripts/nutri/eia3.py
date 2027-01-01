# HiperDino: cuando la segunda foto solo lleva los ingredientes, la tabla suele estar en la tercera (_3.jpg). Se baja solo para esas.
import json,os,sys,re,time
from red import *
from base import C
pausa=float(sys.argv[1]); lim=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
CAT={r['id']:r for r in map(json.loads,open('catalogo.jsonl')) if r['store']=='hiperdino'}
os.makedirs('eia_hiperdino3',exist_ok=True); F='eia_hiperdino3.jsonl'
def para(m): print('SE PARA:',m,flush=True); open('para_hiperdino3.txt','a').write(time.strftime('%F %T ')+m+'\n'); sys.exit()
def pend():
    ya=set()
    if os.path.exists(F): ya={json.loads(l)['id'] for l in open(F)}
    Q=[]
    for k in range(8):
        if os.path.exists(f'eial_{k}.jsonl'):
            for l in open(f'eial_{k}.jsonl'):
                try: r=json.loads(l)
                except Exception: continue
                if r['id'] in CAT and r['id'] not in ya and r['e'] in('sin tabla','no leída','varias tablas'): Q.append((r['e']!='sin tabla',r['id']))
    return [i for _,i in sorted(set(Q))]
n=ok=vac=seg=0
with open(F,'a') as o:
    while n<lim:
        Q=pend()
        if not Q:
            vac+=1
            if vac>60: break
            time.sleep(20); continue
        vac=0
        for i in Q[:200]:
            if n>=lim: break
            m=re.search(r'(https://cdn\.hiperdino\.es/catalog/product/)(?:\d+x\d+/)?(\d+)_1\.jpg',CAT[i]['image_url'] or ''); d={'id':i}
            if m:
                try: x=S.get(f'{m.group(1)}{m.group(2)}_3.jpg',timeout=60)
                except Exception as e: print('red',repr(e)[:80],flush=True); time.sleep(8); continue
                d['st']=x.status_code
                if x.status_code==200 and x.headers.get('content-type','').startswith('image'): open(f'eia_hiperdino3/{i}.jpg','wb').write(x.content); ok+=1; seg=0
                elif x.status_code==404 or x.status_code==403 and 'AccessDenied' in x.text[:300]:
                    seg+=1
                    if seg%25==0:
                        time.sleep(pausa); y=S.get(f'{m.group(1)}{m.group(2)}_1.jpg',timeout=60)
                        if y.status_code!=200: para('la foto principal también da '+str(y.status_code))
                else: para(str(x.status_code))
            o.write(json.dumps(d)+'\n'); o.flush(); n+=1
            if n%50==0: print(n,'con tercera foto',ok,flush=True)
            time.sleep(pausa)
print('FIN',n,ok,flush=True)
