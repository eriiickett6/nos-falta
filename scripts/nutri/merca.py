# Detalle de cada producto de Mercadona desde el conjunto de datos abierto (datania, MIT) que ya usa el proyecto. Ritmo por debajo del límite que publica Hugging Face.
import json,time,os,re,requests; from huella import leidas
S=requests.Session(); S.headers['User-Agent']='NosFaltaBot/0.1 (proyecto escolar)'
R=[r for r in map(json.loads,open('catalogo.jsonl')) if r['store']=='mercadona']; V=leidas(R); ids=[r['ext_id'] for r in R if r['id'] not in V]
F='raw_mercadona.jsonl'; ya=set(json.loads(l)['ext'] for l in open(F)) if os.path.exists(F) else set()
B='https://huggingface.co/datasets/datania/mercadona-catalog/resolve/main/products/%s.json'; n=0; t0=time.time()
with open(F,'a') as o:
    for i in ids:
        if i in ya: continue
        for k in range(40):
            try: x=S.get(B%i,timeout=30)
            except Exception as e: print(str(e)[:80],flush=True); time.sleep(5); continue
            m=[re.search(r'r=(\d+);t=(\d+)',y.headers.get('RateLimit') or y.headers.get('ratelimit') or '') for y in [x,*x.history]]; m=[z for z in m if z]
            if x.status_code==429 or (m and int(m[0][1])<6):
                t=int(m[0][2]) if m else 60; print('cerca del límite que publica HF: espero',t+2,'s',flush=True); time.sleep(t+2)
            if x.status_code==200: d=x.json(); break
            if x.status_code==404: d=None; break
        else: print('paro'); break
        if d is None: o.write(json.dumps({'ext':i,'err':404})+'\n'); continue
        o.write(json.dumps({'ext':i,'ean':d.get('ean'),'brand':d.get('brand'),'name':d.get('display_name'),'slug':d.get('slug') or d.get('share_url'),'legal':(d.get('details') or {}).get('legal_name'),'desc':(d.get('details') or {}).get('description'),'men':(d.get('details') or {}).get('mandatory_mentions'),'alc':(d.get('details') or {}).get('alcohol_by_volume'),'ing':(d.get('nutrition_information') or {}).get('ingredients'),'nutkeys':sorted((d.get('nutrition_information') or {}).keys()),'fotos':[[p.get('perspective'),p.get('zoom')] for p in d.get('photos') or []],'pack':d.get('packaging')},ensure_ascii=False)+'\n'); n+=1
        if n%200==0: o.flush(); print(n,f'{(time.time()-t0)/n:.2f}',flush=True)
        time.sleep(.05)
print('FIN',n,flush=True)
