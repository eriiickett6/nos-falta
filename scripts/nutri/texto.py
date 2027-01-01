# Lee la tabla nutricional de un TEXTO seguido (etiquetas en párrafo, «Grasas (g) 0,6», «528/125 kJ/kcal»…). Una columna, o la de 100 g primero.
import re,unicodedata
def nz(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
ETQ=[('x',r'mono\s?-?\s?in\w*|poli?\s?-?\s?in\w*|monosat\w*|trans\b|omega|\bepa\b|\bdha\b|colesterol|almidon|polialcohol\w*|polioles|eritritol|vitamina\w*|calcio|hierro|potasio|magnesio|fosforo|sodio|cafeina|taurina|lactosa'),
 ('sat',r'(?:de\s?(?:las|los|la)?\s?cual\w*[\s:,-]{0,4})?(?:son\s)?(?:(?:acid\w*|ac\.?)\s?)?(?:grasos?\s?|grasas?\s?)?-?\s?satur?r?ad?\w*'),
 ('az',r'(?:de\s?(?:los|las)?\s?cual\w*[\s:,-]{0,4})?(?:son\s)?a[zc2]u?[ck]ar\w*|sugars?\b|sucres\b'),
 ('gra',r'\bgras[aw]?s?\b(?!\s?(?:satur|mono|poli|trans|vegetal))(?:\stotal\w*)?|lipidos|\bfat\b'),
 ('hc',r'hidrat\w*(?:\s?de\s?carbon\w*)?|carbohidrat\w*|h\.?\s?de\s?carbono|\bcho\b|carbohydrate\w*'),
 ('fib',r'fibra(?:\s?aliment\w*)?(?:\s?dietet\w*)?|fibre\b'),('pro',r'prote[il]n\w*'),('sal',r'\bsal(?:t)?\b(?!\s?(?:marina|yodada|,|y\b))')]
NUM=re.compile(r'(?<![\d.,])([<≤]?)\s?(\d{1,2}\.\d{3}(?:,\d+)?|\d{1,4}(?:[.,]\s?\d{1,3})?)(?!\d)\s*\)?\s*(kj|kcal|k[cg]al|cal\b|mg|g(?:r?s?|ramos?)?\b\.?|ramos|r\b|9(?!\d)|%|ml|kg)?')
def num(s,ener=False):
    s=s.replace(' ','')
    if re.fullmatch(r'\d{1,2}\.\d{3}(?:,\d+)?',s) and ener: return float(s.replace('.','').replace(',','.'))
    if re.fullmatch(r'0\d+',s): return float('0.'+s[1:])
    return float(s.replace(',','.'))
def energia(t):
    kj=kc=None
    m=re.search(r'\(?(\d{2,4}(?:[.,]\d+)?)\s*/\s*(\d{1,4}(?:[.,]\d+)?)\s*-?\s*\(?(kj|kcal)\s*/\s*(?:kj|kcal)',t)
    if m: a,b=num(m.group(1),1),num(m.group(2),1); return (a,b) if m.group(3)=='kj' else (b,a)
    m=re.search(r'(kj|kcal)\s*/\s*(?:kj|kcal)\)?\s*[:=]?\s*(\d{1,4}(?:[.,]\d+)?)\s*(?:kj|kcal)?\s*/\s*(\d{1,4}(?:[.,]\d+)?)',t)
    if m: a,b=num(m.group(2),1),num(m.group(3),1); return (a,b) if m.group(1)=='kj' else (b,a)
    N=r'(\d{1,2}\.\d{3}|\d{1,4}(?:[.,]\d{1,2})?)'
    a=re.search(N+r'\s*k\s?j',t); b=re.search(N+r'\s*k\s?cal',t)
    if a: kj=num(a.group(1),1)
    if b: kc=num(b.group(1),1)
    if kj is None or kc is None:
        a2=re.search(r'k\s?j\)?\s*(?:/\s*100)?\s*[:=]?\s*'+N+r'(?!\s*k\s?cal)',t); b2=re.search(r'k\s?cal\)?\s*(?:/\s*100)?\s*[:=]?\s*'+N+r'(?!\s*k\s?j)',t)
        if a2 and b2 and not(a and b): kj,kc=num(a2.group(1),1),num(b2.group(1),1)
        else:
            if kj is None and a2: kj=num(a2.group(1),1)
            if kc is None and b2: kc=num(b2.group(1),1)
    return kj,kc
def lee_texto(tx,g9=False):
    """{base, kj, kcal, gra…} leído del texto, o None. No comprueba nada: eso lo hace quien llama"""
    t=re.sub(r'\s+',' ',nz(tx or '').replace('|',' ').replace('[',' ').replace(']',' ')); t=re.sub(r'(?<![a-z\d])[oq](?=[.,]\d)','0',t); t=re.sub(r'(?<=\d)[o](?=[\d.,]|\s?g\b)','0',t)
    t=re.sub(r'8[ .]?400\s*k\s?j\s*/?\s*2[ .]?000\s*k\s?cal','',t)
    P=[]
    for k,p in ETQ:
        for m in re.finditer(p,t):
            if not any(a<m.end() and m.start()<b for a,b,_ in P): P.append((m.start(),m.end(),k))
    P.sort(); 
    # el tramo con más etiquetas distintas y seguidas
    best=None; CA={}
    for i in range(len(P)):
        S=set(); j=i
        while j<len(P) and P[j][0]-P[i][0]<520:
            if P[j][2]!='x': S.add(P[j][2])
            j+=1
        if P[i][2] in('gra','pro','hc') and (best is None or len(S)>best[0]): best=(len(S),i,j)
    if not best or best[0]<5: return None
    _,i,j=best; Q=P[i:j]; r={}; dos=0
    for n,(a,b,k) in enumerate(Q):
        if k=='x' or k in r: continue
        fin=Q[n+1][0] if n+1<len(Q) else min(len(t),b+60); z=t[b:min(fin,b+60)]; V=[]
        ug=bool(re.match(r'\s*[:.]?\s*(?:\(\s*(?:g|gr|grs|gramos)\s*\)|g\b(?!\s*de))',z)); z=re.sub(r'^\s*[:.]?\s*(?:\(\s*(?:g|gr|grs|gramos)\s*\)|g\b(?!\s*de))\s*:?',lambda m:' '*len(m.group(0)),z)
        for m in NUM.finditer(z):
            u=(m.group(3) or '')
            if u in('%','kj','kcal','cal','kcal','ml','kg','kgal'): continue
            v=num(m.group(2)); 
            if u=='mg': v/=1000
            c=[v]
            if g9 and not u and m.group(2)[-1]=='9' and len(re.sub(r'\D','',m.group(2)))>=2: c.append(num(re.sub(r'[.,]$','',m.group(2)[:-1].replace(' ',''))))   # tesseract confunde la «g» final con un 9
            if min(c)>100: continue
            if not u and not ug and m.start()>3: continue     # un número suelto sin «g» lejos de su etiqueta no vale (calles, códigos…)
            V.append((v,m.start(),bool(u),c))
        if not V: continue
        if V[0][1]>32: continue
        r[k]=V[0][0]; CA[k]=V[0][3]; dos+=len([v for v in V if v[2]])>=2
    ini=max(0,Q[0][0]-260); z=t[ini:Q[-1][1]+120]; kj,kc=energia(z)
    if kj: r['kj']=kj
    if kc: r['kcal']=kc
    B=[(m.start(),'100ml' if m.group(1).startswith('m') else '100g') for m in re.finditer(r'(?<![\d.,])100\s?(ml|mililitros|g(?:r|rs|rm|ramos)?\b|r\b)',t[max(0,Q[0][0]-420):Q[-1][1]+160])]
    R=[m.start() for m in re.finditer(r'(?:racion|porcion|unidad|por|cada)\D{0,18}\(?(?!100\D)\d{1,3}(?:[.,]\d)?\s?(?:g|ml)\b',t[max(0,Q[0][0]-420):Q[0][0]+10])]
    r['base']=B[0][1] if B else '?'
    r['_alt']=CA; r['_dos']=dos; r['_orden']=not R or bool(B) and B[0][0]<R[0]
    return r
