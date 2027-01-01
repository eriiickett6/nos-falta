# Huella del nombre y qué fichas ya se leyeron con ese mismo nombre
import re,unicodedata,os,json,sys
def huella(s):
    """huella del nombre, igual que `ntFp` en index.html: si el súper cambia el producto de esa ficha, la nota deja de salir y la ficha se vuelve a leer"""
    w=' '.join(sorted(set(re.findall('[a-z0-9]+',re.sub('[\u0300-\u036f]','',unicodedata.normalize('NFD',(s or '').lower())))))); x=7
    for c in w: x=(x*31+ord(c))%1679616
    o=''
    while True:
        o='0123456789abcdefghijklmnopqrstuvwxyz'[x%36]+o; x//=36
        if not x: return o
def leidas(R):
    """ids de R (productos del catálogo) que ya están en datos/tablas.jsonl.gz con el mismo nombre: no hace falta volver a abrir su ficha. Con «--todo» se releen"""
    if '--todo' in sys.argv or not os.path.exists('tablas.jsonl'): return set()
    H={}
    for l in open('tablas.jsonl',encoding='utf8'):
        d=json.loads(l); H[d['id']]=d['h'] if d.get('sin') else huella(d['name'])
    return {r['id'] for r in R if H.get(r['id'])==huella(r['name'])}
