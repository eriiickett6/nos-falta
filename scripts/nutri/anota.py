# Apunta la revisión a mano de la última tanda impresa por lista.py: lo que no se nombra queda «ok»
import json,sys,os
F='manual.json'; M=json.load(open(F)) if os.path.exists(F) else {}
L=json.load(open('/tmp/last_lista.json')); no=set(); fix={}
for a in sys.argv[1:]:
    if '=' in a:
        i,v=a.split('=',1); d={}
        for q in v.split(','): k,x=q.split(':'); d[k]=x if k in('tipo','mot') else float(x)
        fix[i]=d
    else: no|=set(a.split(','))
no.discard('')
mal=[x for x in no|set(fix) if x not in L]
if mal: print('NO ESTÁN EN LA TANDA:',mal); sys.exit(1)
for i in L: M[i]=fix[i] if i in fix else 'no' if i in no else 'ok'
json.dump(M,open(F,'w'),indent=0); print('apuntadas',len(L),'no',len(no),'corregidas',len(fix),'total',len(M))
