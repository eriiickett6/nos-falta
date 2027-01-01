# Trozo de Open Food Facts que nos interesa: todo lo de España + cualquier código de barras que tengan nuestros súpers
import gzip,json,glob
need=set()
for f in glob.glob('raw_*.jsonl'):
    for l in open(f):
        try: d=json.loads(l)
        except Exception: continue
        e=d.get('ean')
        for x in (e if isinstance(e,list) else [e]):
            if x: need.add(str(x).lstrip('0'))
print('códigos nuestros',len(need)); n=k=0
with open('off_sub.jsonl','w') as o:
    for l in gzip.open('off_todo.jsonl.gz','rt',encoding='utf8'):
        n+=1; c=l[10:40].split('"')[0].lstrip('0')
        if c in need or 'en:spain' in l: o.write(l); k+=1
print(n,k)
