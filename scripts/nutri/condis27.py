# Condis: cuando el texto de ingredientes es largo, la web lo guarda aparte («$27»). Se releen solo esas fichas.
import re,json,time
from red import *
CAT={r['id']:r for r in map(json.loads,open('catalogo.jsonl')) if r['store']=='condis'}
L=[d for d in map(json.loads,open('raw_condis.jsonl')) if isinstance(d.get('ing'),str) and re.fullmatch(r'\$[0-9a-f]+',d['ing'].strip())]
print(len(L)); ok=0
with open('condis_ing.jsonl','w') as o:
    for d in L:
        st,u,t=baja(CAT[d['id']]['url']); f=''.join(json.loads('"'+m+'"') for m in re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)',t))
        i=f.find('"productInformation":'); p,_=json.JSONDecoder().raw_decode(f[i+len('"productInformation":'):]); ing=p.get('ingredients') or ''
        m=re.fullmatch(r'\$([0-9a-f]+)',ing.strip()); x=ing if not m else None
        if m:
            q=re.search(r'(?:^|\n|[^0-9a-zA-Z])'+m.group(1)+r':T([0-9a-f]+),',f)
            if q: x=f[q.end():].encode()[:int(q.group(1),16)].decode('utf8','ignore')
        ok+=bool(x); o.write(json.dumps({'id':d['id'],'ing':x},ensure_ascii=False)+'\n'); time.sleep(.6)
print('resueltas',ok)
