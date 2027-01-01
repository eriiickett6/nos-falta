# Peticiones a las webs de los súpers: User-Agent identificado, en serie y parando a la primera negativa (AGENTS.md §2)
import requests,time,re,json
from urllib.parse import quote
UA='Mozilla/5.0 (compatible; NosFaltaBot/0.1; proyecto escolar)'
class Para(Exception): pass
S=requests.Session(); S.headers.update({'User-Agent':UA,'Accept-Language':'es-ES,es;q=0.9'})
def baja(u,t=40):
    r=S.get(quote(u,safe=":/?&=%#,+@~!$'()*;"),timeout=t)
    if r.status_code in(202,403,429,503): raise Para(str(r.status_code))
    if r.status_code!=200: return r.status_code,r.url,''
    r.encoding='utf8'; return 200,r.url,r.text
