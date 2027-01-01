# Primer paso: crea trabajo/ (no se sube al repo) con lo que ya sabemos. Todo lo demás se ejecuta DENTRO de trabajo/:  cd trabajo && python3 ../final.py
import os,gzip,shutil
A=os.path.dirname(os.path.abspath(__file__)); T=os.path.join(A,'trabajo'); D=os.path.join(A,'datos'); os.makedirs(T,exist_ok=True)
for f in ('manual.json','pares.json','neutras.json','fechas_etq.json','marcas_off.json','leidas.json','ref'):      # enlaces: lo que se corrige a mano se guarda en datos/ directamente
    p=os.path.join(T,f)
    if os.path.islink(p): os.remove(p)
    if not os.path.exists(p): os.symlink(os.path.join('..','datos',f),p)
with gzip.open(os.path.join(D,'tablas.jsonl.gz'),'rb') as a, open(os.path.join(T,'tablas.jsonl'),'wb') as b: shutil.copyfileobj(a,b)
print('listo:',T)
