# Fecha de cada etiqueta de HiperDino/Ahorramas: la que lleva dentro la propia foto (EXIF/XMP) o, si no, la del fichero en su web.
import json,re,glob,os,time
from email.utils import parsedate_to_datetime
def dentro(f):
    b=open(f,'rb').read(); D=[x.decode().replace(':','-')[:10] for x in re.findall(rb'(20[12]\d[:-][01]\d[:-][0-3]\d)[ T]\d\d:\d\d',b[:200000])]; D=[d for d in D if '2010'<d[:4]<='2026']
    return max(D) if D else None
def todas():
    O={}
    for s in('hiperdino','ahorramas'):
        for f in glob.glob(f'eia_{s}/*.jpg'): O[int(os.path.basename(f)[:-4])]=[dentro(f),None]
    if os.path.exists('fechas_hiperdino.jsonl'):
        for l in open('fechas_hiperdino.jsonl'):
            j=json.loads(l)
            if j.get('f') and j['id'] in O: O[j['id']][1]=parsedate_to_datetime(j['f']).strftime('%F')
    # etiquetas leídas de la tercera foto: clave «<id>:3»
    for f in glob.glob('eia_hiperdino3/*.jpg'): O[os.path.basename(f)[:-4]+':3']=[dentro(f),None]
    if os.path.exists('fechas_hiperdino3.jsonl'):
        for l in open('fechas_hiperdino3.jsonl'):
            j=json.loads(l); k=f"{j['id']}:3"
            if j.get('f') and k in O: O[k][1]=parsedate_to_datetime(j['f']).strftime('%F')
    return O
if __name__=='__main__':
    O=todas(); V=json.load(open('fechas_etq.json')) if os.path.exists('fechas_etq.json') else {}; V.update({str(k):v for k,v in O.items()}); json.dump(V,open('fechas_etq.json','w')); import collections
    from base import C
    for s in('hiperdino','ahorramas'):
        c=collections.Counter((a or 'sin')[:4] for i,(a,b) in O.items() if i in C and C[i]['store']==s); print(s,sorted(c.items())); c=collections.Counter((b or 'sin')[:4] for i,(a,b) in O.items() if i in C and C[i]['store']==s); print('   fichero',sorted(c.items()))
