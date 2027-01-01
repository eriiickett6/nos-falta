# Lee las fichas de comida de un súper y guarda SOLO lo nutricional en bruto (se puede cortar y seguir).
# Normas del proyecto: robots.txt, UA identificado, en serie, con pausa, y si responde 202/403/429/503 se para.
import sys,json,re,time,html,os,random
from red import *; from huella import leidas
AR=[a for a in sys.argv[1:] if a!='--todo']; s=AR[0]; pausa=float(AR[1]) if len(AR)>1 else .8; lim=int(AR[2]) if len(AR)>2 else 10**9
NO=('higiene','limpieza','mascotas','bricolaje','alcohol','bebe','hogar')
R=[json.loads(l) for l in open('catalogo.jsonl')]
R=[r for r in R if r['store']==s and r['cat_id'] and not r['cat_id'].startswith(NO) and r['url'] and r['url'].startswith('http')]
F=f'raw_{s}.jsonl'; ya=leidas(R)
if os.path.exists(F):
    for l in open(F):
        try: ya.add(json.loads(l)['id'])
        except Exception: pass
def pag(t,ident):
    m=re.search(r'<script id="%s"[^>]*>(.*?)</script>'%ident,t,re.S); return json.loads(m.group(1)) if m else None
def dia(t,r):
    p=pag(t,'vike_pageContext')['INITIAL_STATE'].get('product') or {}
    if str(p.get('sku_id'))!=str(r['ext_id']): return {'err':'otro producto '+str(p.get('sku_id'))}
    return {'nut':p.get('nutritional_info'),'ing':(p.get('ingredients') or {}).get('text'),'tit':(p.get('primary_info') or {}).get('title'),'info':p.get('product_info'),'uso':((p.get('instructions') or {}).get('instructions_for_preparation') or {}).get('text'),'img':p.get('images')}
def gadis(t,r):
    p=pag(t,'__NEXT_DATA__')['props']['pageProps']['pageData'].get('product') or {}
    q={}
    for a in p.get('aecoc_properties') or []: q[a['code']]=''.join(d.get('value') or '' for d in a.get('details') or [] if d.get('language') in(None,'ES'))
    return {'nut':q.get('INFNU'),'ing':q.get('INFIN'),'tit':p.get('name') if isinstance(p.get('name'),str) else json.dumps(p.get('name'),ensure_ascii=False),'x':{k:v[:300] for k,v in q.items() if k in('NLEGL','CNETA','NESCU','MODEM','MENCI')},'ean':p.get('ean') or p.get('barcode') or p.get('gtin'),'k':None}
def condis(t,r):
    u=''.join(json.loads('"'+m+'"') for m in re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)',t))
    i=u.find('"productInformation":'); 
    if i<0: return {'err':'sin productInformation'}
    p,_=json.JSONDecoder().raw_decode(u[i+len('"productInformation":'):])
    if str(p.get('ID'))!=str(r['ext_id']): return {'err':'otro producto '+str(p.get('ID'))}
    return {'nut':(p.get('nutritional_info') or {}).get('nutritional_facts') if isinstance(p.get('nutritional_info'),dict) else p.get('nutritional_info'),'ing':p.get('ingredients'),'tit':p.get('description'),'info':p.get('long_description'),'uso':p.get('instructions'),'net':p.get('net_amount'),'brand':p.get('brand')}
def ametller(t,r):
    d=json.JSONDecoder()
    for m in re.finditer(r'"product":\{"brand"',t):
        try: p,_=d.raw_decode(t[m.start()+10:])
        except Exception: continue
        if str(p.get('id'))==str(r['ext_id']): return {'nut':p.get('c_ao_nutrients'),'ing':p.get('c_ao_ingredientes'),'tit':p.get('name'),'ean':p.get('ean'),'brand':p.get('brand')}
    return {'err':'sin producto'}
def veritas(t,r):
    m=re.search(r'"@type":"Product","name":"((?:[^"\\]|\\.)*)","sku":"(\d+)"',t); 
    a=t.find('<h2>Ingredientes</h2>'); ing=None
    if a>=0: ing=re.split(r'<h2>',t[a+len('<h2>Ingredientes</h2>'):],maxsplit=1)[0][:6000]
    n=re.search(r'Valores nutricionales\s*</div>(.*?)</table>',t,re.S)
    return {'nut':re.sub(r'\s+',' ',re.sub(r'<(?!/?t[dr])[^>]+>',' ',re.sub(r' class="[^"]*"','',n.group(1)))) if n else None,'ing':ing,'tit':json.loads('"'+m.group(1)+'"') if m else None,'sku':m.group(2) if m else None}
def spargc(t,r):
    p=pag(t,'__NEXT_DATA__'); g=re.search(r'\{"__typename":"Product","id":"',t)
    d=json.JSONDecoder()
    for m in re.finditer(r'\{"__typename":"Product","id":"',t):
        try: q,_=d.raw_decode(t[m.start():])
        except Exception: continue
        if q.get('masterProductId')==r['ext_id'] or q.get('id')==r['ext_id']:
            n=[]
            for h in q.get('nutrientHeaders') or []:
                n.append({'serv':h.get('servingSizes'),'basis':{k:v for k,v in h.items() if k not in('nutrientDetails','__typename','servingSizes')},'d':[[x.get('nutrientTypeCode'),[[y.get('value'),y.get('measurementUnitCode')] for y in x.get('quantityContained') or []]] for x in h.get('nutrientDetails') or []]})
            return {'nut':n or None,'ing':((q.get('ingredientStatement') or {}).get('es')),'tit':(q.get('name') or {}).get('es'),'ean':q.get('gtin'),'legal':(q.get('regulatedProductName') or {}).get('es') if isinstance(q.get('regulatedProductName'),dict) else None}
    return {'err':'sin producto'}
def lasirena(t,r):
    m=re.search(r'"ean":"(\d*)"',t); o={'ean':m.group(1) if m else None}
    m=re.search(r'"productName":"((?:[^"\\]|\\.)*)"',t); o['tit']=json.loads('"'+m.group(1)+'"') if m else None
    def esp(n):
        m=re.search(r'"name":"%s","originalName":"[^"]*","values":\{"type":"json","json":(\[(?:[^\[\]"\\]|"(?:[^"\\]|\\.)*"|\\.)*\])'%n,t)
        return json.loads(m.group(1)) if m else None
    o['nut']=esp('Valores nutricionales'); o['ing']=esp('Ingredientes'); o['x']=sorted(set(re.findall(r'specifications\.\d+":\{"name":"([^"]+)"',t)))
    if not o['ing']: o['x2']=[esp(n) for n in o['x'] if re.search('ngred|nformaci',n)]
    return o
def bonarea(t,r):
    a=t.find('general-product-info'); b=t.find('modal-trace',a); x=t[a:b if b>0 else a+9000]; x=html.unescape(x)
    g=lambda k:(lambda m:m.group(1) if m else None)(re.search(r'<strong>\s*'+k+r'[^<]*</strong>(.*?)(?=<strong>[A-ZÁÉÍÓÚÑ][^<]{4,}</strong>|\*La informaci|$)',x,re.S))
    m=re.search(r'<h1 class="?title"?>(.*?)</h1>',t,re.S)
    return {'nut':g('INFORMACIÓN NUTRICIONAL'),'ing':g('INGREDIENTES'),'legal':g('DENOMINACIÓN'),'tit':html.unescape(m.group(1)).strip() if m else None,'desc':g('DESCRIPCIÓN')}
def lidl(t,r):
    m=re.search(r'"gtin13":\["?(\d+)',t); e=re.findall(r'"gtin13":\[([^\]]*)\]',t); n=re.search(r'"@type":"Product".{0,400}?"name":"((?:[^"\\]|\\.)*)"',t,re.S)
    im=[]
    for x in re.finditer(r'"([^"]*(?:nutricional|ingredientes|etiqueta|trasera|reverso)[^"]*)"',t): im.append(x.group(1)[:200])
    i=t.find('"@type":"Product"'); img=re.search(r'"image":\[([^\]]*)\]',t[i:i+6000]) if i>=0 else None
    return {'nut':None,'ing':None,'ean':(re.findall(r'\d{8,14}',e[0]) if e else None),'tit':n.group(1) if n else None,'alt':sorted(set(im))[:6],'img':re.findall(r'https:[^"]+',img.group(1)) if img else None}
ULT=('desayuno.cafe','desayuno.infusiones','despensa.especias','fruta-verdura','carne','pescado.fresco','pescado.marisco','lacteos.huevos','panaderia.pan','bebidas.agua')
fn=globals()[s]; Q=[r for r in R if r['id'] not in ya]; Q.sort(key=lambda r:r['cat_id'].startswith(ULT)); Q=Q[:lim]; print(s,'pendientes',len(Q),'ya',len(ya),flush=True)
n=ok=er=0; t0=time.time(); seguidos=0
with open(F,'a') as o:
    for r in Q:
        try: st,u,t=baja(r['url'])
        except Para as e: print(s,'SE PARA: el súper responde',e,flush=True); open(f'para_{s}.txt','a').write(time.strftime('%F %T ')+str(e)+'\n'); break
        except Exception as e:
            er+=1; seguidos+=1; print(s,'red',str(e)[:90],flush=True); time.sleep(5*min(seguidos,12))
            if seguidos>12: print(s,'demasiados fallos seguidos, paro',flush=True); break
            continue
        seguidos=0; d={'id':r['id'],'st':st}
        if st==200:
            try: d.update(fn(t,r))
            except Exception as e: d['err']='lectura: '+repr(e)[:160]
        else: d['err']='http '+str(st)
        if d.get('nut'): ok+=1
        o.write(json.dumps(d,ensure_ascii=False)+'\n'); n+=1
        if n%50==0: o.flush()
        if n%300==0: print(s,n,'de',len(Q),'con tabla',ok,f'{(time.time()-t0)/n:.2f} s/ficha',flush=True)
        time.sleep(pausa)
print(s,'FIN',n,'con tabla',ok,'errores',er,f'{(time.time()-t0)/60:.0f} min',flush=True)
