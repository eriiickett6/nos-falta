# Junta lo leído de cada súper en una sola lista con formato común
import json,re,html,collections
from tabla import *
C={}
for l in open('catalogo.jsonl'):
    r=json.loads(l); C[r['id']]=r
def limpia(t):
    if t is None: return None
    if isinstance(t,list): t=' '.join(str(x) for x in t if x)
    t=html.unescape(html.unescape(str(t))); t=re.sub(r'</?(strong|b|u|i|em|span)[^>]*>','',t,flags=re.I); t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'\s+',' ',t).strip(' .')
    return t or None
def carga():
    out={}; C27={}
    try:
        for l in open('condis_ing.jsonl'): q=json.loads(l); C27[q['id']]=q['ing']
    except FileNotFoundError: pass
    for s in F:
        try: fh=open(f'raw_{s}.jsonl')
        except FileNotFoundError: continue
        for l in fh:
            try: d=json.loads(l)
            except Exception: continue
            p=C.get(d['id'])
            if not p or d.get('err'): continue
            ing=d.get('ing')
            if isinstance(ing,str) and re.fullmatch(r'\$[0-9a-f]+',ing.strip()): ing=C27.get(d['id'])
            if s=='lasirena':
                j=None
                for x in (ing,)+tuple(d.get('x2') or []):
                    try: q=json.loads(x[0]) if x else None
                    except Exception: q=None
                    if isinstance(q,dict):
                        for k in('ingredientes','ingredients','Ingredientes','desIngredientes','ingredientesEs'):
                            if q.get(k): j=q[k]
                    elif x and isinstance(x,list) and x and not str(x[0]).startswith('{'): j=j or x[0]
                ing=j
            if s=='ametller' and isinstance(ing,str) and len(re.findall(r'(?<=[a-záéíóúñ)%])(?=[A-ZÁÉÍÓÚÑ][a-zA-ZÁÉÍÓÚÑ])',ing))>=1: ing=re.sub(r'(?<=[a-záéíóúñ)%])(?<![Mm]etabi)(?<!\bbi)(?=[A-ZÁÉÍÓÚÑ][a-zA-ZÁÉÍÓÚÑ])',', ',ing)
            out[d['id']]=dict(id=d['id'],store=s,name=p['name'],brand=p.get('brand') or d.get('brand'),cat=p['cat_id'],size=p['size_label'],tit=limpia(d.get('tit')),ean=[str(e) for e in ((d.get('ean') if isinstance(d.get('ean'),list) else [d.get('ean')]) or []) if e],B=tablas(s,d.get('nut')) if d.get('nut') else [],ing=limpia(ing),legal=limpia(d.get('legal') or (d.get('x') or {}).get('NLEGL') if isinstance(d.get('x'),dict) or d.get('legal') else None),info=limpia(d.get('info')) if not isinstance(d.get('info'),dict) else limpia((d['info'] or {}).get('product')),x=d.get('x') if isinstance(d.get('x'),dict) else None)
    return out
if __name__=='__main__':
    B=carga(); c=collections.Counter(); t=collections.Counter(); g=collections.Counter(); e=collections.Counter()
    for r in B.values(): c[r['store']]+=1; t[r['store']]+=bool(r['B']); g[r['store']]+=bool(r['ing']); e[r['store']]+=bool(r['ean'])
    for s in c: print(s,c[s],'tabla',t[s],'ingredientes',g[s],'código',e[s])
    cc=collections.defaultdict(lambda:[0,0])
    for r in B.values(): cc[r['cat']][0]+=1; cc[r['cat']][1]+=bool(r['B'])
    print({k:f'{v[1]}/{v[0]}' for k,v in sorted(cc.items(),key=lambda q:-q[1][0])})
