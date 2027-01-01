# Lectura de NUESTRO catálogo con la misma dirección y clave pública que usa la app
import re,json,urllib.request,os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html'),encoding='utf8').read()
m=re.findall(r'eyJ[\w-]+\.[\w-]+\.[\w-]+',s)
B=re.search(r"CAT_URL='([^']+)'",s).group(1)
def call(path,body=None,key=None,hdr={}):
    key=key or m[-1]
    r=urllib.request.Request(B+path,data=json.dumps(body).encode() if body is not None else None,headers={'apikey':key,'Authorization':'Bearer '+key,'Content-Type':'application/json',**hdr})
    with urllib.request.urlopen(r,timeout=30) as f: return json.load(f),dict(f.headers)
