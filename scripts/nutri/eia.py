# Ahorramas e HiperDino publican como segunda foto la «etiqueta de información alimentaria» (EIA): ingredientes y tabla en una imagen limpia.
# Baja esas imágenes en serie y con pausa. Si el súper responde 202/403/429/503 como bloqueo, para y no insiste.
import sys,json,re,time,os,io
from red import *; from huella import leidas
s=sys.argv[1]; pausa=float(sys.argv[2])
NO=('higiene','limpieza','mascotas','bricolaje','alcohol','bebe','hogar'); ULT=('desayuno.cafe','desayuno.infusiones','despensa.especias','fruta-verdura','carne','pescado.fresco','pescado.marisco','lacteos.huevos','panaderia.pan','bebidas.agua')
R=[json.loads(l) for l in open('catalogo.jsonl')]; R=[r for r in R if r['store']==s and r['cat_id'] and (not r['cat_id'].startswith(NO) or r['cat_id']=='alcohol.cerveza' and re.search(r'(?i)sin alcohol|0,0|0\.0',r['name']))]
os.makedirs('eia_'+s,exist_ok=True); F=f'eia_{s}.jsonl'; ya=leidas(R)
if os.path.exists(F):
    for l in open(F):
        try: ya.add(json.loads(l)['id'])
        except Exception: pass
Q=[r for r in R if r['id'] not in ya]; Q.sort(key=lambda r:r['cat_id'].startswith(ULT)); print(s,'pendientes',len(Q),flush=True)
def para(m): print(s,'SE PARA:',m,flush=True); open(f'para_{s}.txt','a').write(time.strftime('%F %T ')+m+'\n'); sys.exit()
def img(u): 
    r=S.get(u,timeout=60); return r
n=ok=0; t0=time.time(); seg=0
with open(F,'a') as o:
    for r in Q:
        d={'id':r['id'],'img':[]}
        try:
            if s=='hiperdino':
                m=re.search(r'(https://cdn\.hiperdino\.es/catalog/product/)(?:\d+x\d+/)?(\d+)_1\.jpg',r['image_url'] or '')
                if not m: d['err']='sin foto'
                else:
                    x=img(f'{m.group(1)}{m.group(2)}_2.jpg'); d['st']=x.status_code
                    if x.status_code==200 and x.headers.get('content-type','').startswith('image'): p=f'eia_{s}/{r["id"]}.jpg'; open(p,'wb').write(x.content); d['img'].append(p); ok+=1; seg=0
                    elif x.status_code in(403,404) and (x.status_code==404 or 'AccessDenied' in x.text[:300]):
                        # así responde el almacén de fotos cuando la foto no existe; se comprueba con la foto principal, que sí existe
                        seg+=1
                        if seg%25==0:
                            time.sleep(pausa); y=img(f'{m.group(1)}{m.group(2)}_1.jpg')
                            if y.status_code!=200: para('la foto principal también da '+str(y.status_code))
                    elif x.status_code in(202,403,429,503): para(str(x.status_code))
            else:
                st,u,t=baja(r['url']); d['st']=st
                if st==200:
                    L=[]
                    for u in re.findall(r'https://www\.ahorramas\.com/(?:dw/image/v2/BFNH_PRD/)?on/demandware\.static/[^"\'\s?&<>]+?\.jpg',t):
                        q=re.search(r'/Assets/(\d+)_([A-Za-z0-9]+)/',u)
                        if q and q.group(2)[:3]=='EIA' and u.split('/')[-1] not in [z.split('/')[-1] for z in L]: L.append(u)
                    d['tipos']=sorted(set(re.findall(r'/Assets/\d+_([A-Za-z0-9]+)/',t)))
                    m=re.search(r'"(?:gtin13|gtin|ean)"\s*:\s*"?(\d{8,14})',t); d['ean']=m.group(1) if m else None
                    L.sort(key=lambda u:'EIAv' not in u)
                    for k,u in enumerate(L[:1]):
                        time.sleep(pausa); x=img(u)
                        if x.status_code in(202,403,429,503): para('foto '+str(x.status_code))
                        if x.status_code==200: p=f'eia_{s}/{r["id"]}.jpg'; open(p,'wb').write(x.content); d['img'].append(p); ok+=1
        except Para as e: para(str(e))
        except SystemExit: raise
        except Exception as e: print(s,'red',repr(e)[:90],flush=True); time.sleep(8); continue
        o.write(json.dumps(d)+'\n'); n+=1
        if n%50==0: o.flush()
        if n%300==0: print(s,n,'de',len(Q),'con etiqueta',ok,f'{(time.time()-t0)/n:.2f} s',flush=True)
        time.sleep(pausa)
print(s,'FIN',n,'con etiqueta',ok,flush=True)
