# Guarda en datos/ todo lo que cuesta volver a leer: la tabla y los ingredientes de cada ficha, y qué fichas ya se miraron y no traen nada.
# Se ejecuta en trabajo/ después de resuelve.py. Open Food Facts no se guarda: solo si confirma o no cada tabla ('co') y cuánto suena a marca cada palabra.
import pickle,json,gzip,glob,os,collections
from compara import KS; from base import C; from huella import huella; from clave import palabras,raiz
P,O=pickle.load(open('pool.pkl','rb')); A,X,N=pickle.load(open('res.pkl','rb')); CO={r['id']:r for r in A}; out=[]; con=set()
for r in P:
    d=dict(id=r['id'],src=r['src'],name=r['name'],brand=r['brand'],cat=r['cat'],size=r['size'],ean=r.get('ean'),t=[r['t'].get(k) for k in KS],base=r['base'],prep=r.get('prep'),fallos=r.get('fallos'),aviso=r.get('aviso'),ing=r.get('ing0') or r.get('ing'))
    for k in('ingok','modo','e','falta','flojos','de'):
        if r.get(k) is not None: d[k]=r[k]
    a=CO.get(r['id'])
    if a: d['co']=sorted(x for x in a['conf'] if x.startswith('off')); d['ra']=[list(z) for z in a.get('raro') or []]
    out.append({k:v for k,v in d.items() if v not in(None,[],'')or k in('id','t','ra')}); con.add(r['id'])
# fichas abiertas que no traen tabla (o cuya etiqueta no se puede leer): para no volver a abrirlas cada vez
sin={}
if os.path.exists('tablas.jsonl'):
    for l in open('tablas.jsonl',encoding='utf8'):
        d=json.loads(l)
        if d.get('sin'): sin[d['id']]=d['h']
EXT={(p['store'],str(p['ext_id'])):i for i,p in C.items()}
for f in glob.glob('raw_*.jsonl')+['eia_hiperdino.jsonl','eia_ahorramas.jsonl']:
    if not os.path.exists(f): continue
    for l in open(f,encoding='utf8'):
        try: d=json.loads(l)
        except Exception: continue
        i=d.get('id') or EXT.get(('mercadona',str(d.get('ext'))))
        if i in C and i not in con and not str(d.get('err') or '').startswith(('http','lectura','otro')) and not (f.startswith('eia_') and d.get('img')): sin[i]=huella(C[i]['name'])
for i,h in sin.items():
    if i not in con: out.append({'id':i,'h':h,'sin':1})
D='datos' if os.path.isdir('datos') else '../datos'
with gzip.GzipFile(f'{D}/tablas.jsonl.gz','wb',9,mtime=0) as g:
    for d in out: g.write((json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode())
if O:
    b=collections.Counter(); n=collections.Counter()
    for r in O:
        if r['brand'] and r['es']:
            m={raiz(w) for w in palabras(r['brand'])}
            for w in r['k']|m: n[w]+=.5
            for w in m: b[w]+=.5
    json.dump({w:[b[w],n[w]] for w in sorted(n) if n[w]>=1.5 or b[w]},open(f'{D}/marcas_off.json','w'),ensure_ascii=False,separators=(',',':'))
print('con tabla',len(con),'miradas sin tabla',len(out)-len(con),'|',round(os.path.getsize(f'{D}/tablas.jsonl.gz')/1e6,2),'MB')
