# Convierte la tabla nutricional en bruto de cada súper a un formato común.
# Devuelve una lista de bloques: {base:'100g'|'100ml'|'racion'|'?', prep:True|False|None, kj,kcal,gra,sat,hc,az,fib,pro,sal}
import re,json,html
N=r'(\d+(?:[.,]\d+)?)'
def num(s):
    if s is None or s=='': return None
    if isinstance(s,(int,float)): return float(s)
    s=str(s).strip().replace(' ','')
    m=re.search(r'\d[\d.,]*',s)
    if not m: return None
    t=m.group(0).rstrip('.,')
    if re.fullmatch(r'\d{1,3}(\.\d{3})+(,\d+)?',t) and not re.fullmatch(r'0\.\d+',t):
        # «1.546» puede ser mil (kJ) o 1,546: lo decide quien llama; aquí se deja como decimal si no es energía
        return float(t.replace(',','.')) if t.count('.')==1 and ',' not in t else float(t.replace('.','').replace(',','.'))
    if ',' in t and '.' in t: t=t.replace('.','').replace(',','.') if t.rfind(',')>t.rfind('.') else t.replace(',','')
    return float(t.replace(',','.')) if t.replace(',','.').count('.')<=1 else None
CL=[('sat',r'satur|saturad|saturats'),('mono',r'monoin|monoins|poliins|poliin|mono-|trans|omega|linol'),('az',r'az[uú]car|sucre|az[uú]c'),('polial',r'polialcoh|poliol|almid|mid[oó]|eritr'),
    ('gra',r'^(las |total )?(materias? )?gras|^l[ií]pid|^greix|^contenido en grasa|^grasas'),('hc',r'hidratos|carbohid|hidrats|carbono'),('fib',r'fibra'),('pro',r'prote[iíï]'),('sal',r'^\W*(de )?sal\b|sal \('),('sodio',r'^sodi'),('ene',r'energ|kcal|\bkj\b|calor[ií]')]
def clase(t):
    t=t.lower().strip(' -•·*:.')
    for k,p in CL:
        if re.search(p,t): return k
    return None
def vacio(): return dict(base='?',prep=None,kj=None,kcal=None,gra=None,sat=None,hc=None,az=None,fib=None,pro=None,sal=None)
def pon(b,k,v):
    if v is not None and b.get(k) is None: b[k]=v
def energia(b,t):
    t=re.sub(r'(?<![\d.,])(\d{1,2})[ .\u00a0](\d{3})(?=(?:[.,]\d+)?\s*k)',r'\1\2',t)
    for v,u in re.findall(N+r'\s*(k\s*cal|kj|kilocal\w*|kilojul\w*|cal\b)',t,re.I): pon(b,'kj' if 'j' in u.lower() else 'kcal',num(v))
    for u,v in re.findall(r'(kcal|kj)\)?\s*:?\s*'+N+r'(?!\s*k)',t,re.I): pon(b,'kj' if 'j' in u.lower() else 'kcal',num(v))
def base_de(t):
    t=t.lower().replace('00000100','100')
    if re.search(r'raci[oó]n|porci[oó]n|unidad|pieza|envase',t) and not re.search(r'\b100\s*(g|m)',t): return 'racion'
    if re.search(r'\b100\s*(gr|g|grm|gramos)?\b',t) and not re.search(r'100\s*(ml|mlt|mililit|cc)',t):
        return '100g'
    if re.search(r'100\s*(ml|mlt|mililit|cc)',t): return '100ml'
    if re.search(r'\b\d+(?:[.,]\d+)?\s*(g|gr|grm|ml|mlt|gramos)\b',t): return 'racion'
    return None
def gadis(n):
    x=html.unescape(re.sub(r'<BR>|</?P>|</?HTML>|</?LI>|</?UL>|</?DIV>','\n',n,flags=re.I)); x=re.sub(r'<[^>]+>','',x)
    x=re.sub(r'(?<=[)\w])(?=(Grasas|Ácidos grasos|Hidratos|Az[uú]cares|Fibra alim|Prote[ií]nas|Sal)\s*:)','\n',x)
    B=[]; b=None; base='?'; prep=None
    for ln in x.split('\n'):
        ln=ln.strip()
        if not ln: continue
        if re.search(r'aplica\s*cuando el producto',ln,re.I):
            prep=not re.search(r'no\s*est',ln,re.I); base='?'; b=None; continue
        k=clase(re.split(r'[:(]',ln)[0])
        if k is None:
            if re.search(r'ingesta de ref|adulto medio|cantidad diaria|vrn|8\s?400',ln,re.I) and not re.search(r'por 100|100\s?g\b',ln,re.I): continue
            nb=base_de(ln)
            if nb: base=nb; b=None
            continue
        if k in('mono','polial'): continue
        if k=='ene' and (b is None or b['kcal'] is not None or b['kj'] is not None) and not (b is not None and ((b['kj'] is None)!=(b['kcal'] is None)) and b['gra'] is None): b=vacio(); b.update(base=base,prep=prep); B.append(b)
        if b is None: b=vacio(); b.update(base=base,prep=prep); B.append(b)
        val=ln.split(':',1)[1] if ':' in ln else ln
        g=re.findall(r'\(\s*(?:&lt;|<|≤|menos de)?\s*'+N+r'\s*([a-zµ%]*)',val,re.I) or re.findall(N+r'\s*(g|gr|mg|kcal|kj)\b',val,re.I)
        if k=='ene': energia(b,val)
        elif g:
            v,u=g[-1]; v=num(v); 
            if u.lower()=='mg': v=v/1000 if v is not None else None
            if k=='sodio': pon(b,'sal',round(v*2.5,3)) if v is not None else None
            else: pon(b,k,v)
    return B
def lineas(txt,base,sep):
    b=vacio(); b['base']=base
    for ln in re.split(sep,txt):
        ln=ln.strip(' -\n\t')
        if not ln: continue
        k=clase(ln)
        if k is None or k in('mono','polial'): continue
        if k=='ene' or re.search(r'kcal|\bkj\b',ln,re.I) and re.match(r'(valor|energ)',ln,re.I): energia(b,ln); continue
        m=re.search(r'(?:<|&lt;|≤)?\s*'+N+r'\s*(mg|gr|g)\b',re.sub(r'^\D+','',ln),re.I)
        if not m: continue
        v=num(m.group(1)); v=v/1000 if m.group(2).lower()=='mg' else v
        if k=='sodio': pon(b,'sal',round(v*2.5,3))
        else: pon(b,k,v)
    return b
def ametller(n):
    t=re.sub(r'\s+',' ',n); return [lineas(t,'100g',r',\s*(?=[A-ZÁÉÍÓÚa-z])')]
def veritas(n):
    m=re.search(r'raci[oó]n de\s*'+N+r'\s*(gr|g|ml)',n,re.I); base='?'
    if m: base=('100ml' if 'ml' in m.group(2).lower() else '100g') if num(m.group(1))==100 else 'racion'
    t=re.sub(r'</td>\s*<td>',' ',n); t=re.sub(r'<[^>]+>','\n',t); t=re.sub(r'\(kJ\)|\(kcal\)','',t,flags=re.I)
    return [lineas(t,base,r'\n')]
def bonarea(n):
    t=html.unescape(n); m=re.search(r'por\s+'+N+r'\s*(g|gr|ml)\b[^<]{0,40}:',t,re.I); base='?'
    if m: base=('100ml' if 'ml' in m.group(2).lower() else '100g') if num(m.group(1))==100 else 'racion'
    t=re.sub(r'<br\s*/?>|</?p>','\n',t); t=re.sub(r'<[^>]+>','',t)
    t=re.sub(r',\s*(?=de l[ao]s cuales)','\n',t)
    return [lineas(re.sub(r'^\W*Valor medio[^\n]*\n','',t.strip()),base,r'\n')]
def dia(n):
    v=(n or {}).get('nutritional_values') or {}; b=vacio()
    sz=(n.get('nutri_size') or {}).get('value'); un=(n.get('nutri_measurement_unit') or {}).get('value')
    b['base']='?' if sz is None else (('100ml' if str(un).lower().startswith('ml') else '100g') if num(sz)==100 else 'racion')
    b['kcal']=num(v.get('energy_value')); b['kj']=num(v.get('energy_value_kj'))
    def rec(L):
        for x in L or []:
            k=clase(x.get('title') or ''); y=x.get('value'); u=(x.get('measure_unit') or 'g').lower()
            if k and k not in('mono','polial','ene') and y is not None:
                y=float(y)/(1000 if u=='mg' else 1)
                if k=='sodio': pon(b,'sal',round(y*2.5,3))
                else: pon(b,k,y)
            rec(x.get('items'))
    rec(v.get('values')); b['_100']=bool(sz is not None); return [b]
def condis(n):
    b=vacio(); b['base']='100g'; M={'101':'kcal','102':'kj','200':'gra','204':'sat','300':'hc','301':'az','400':'fib','500':'pro','600':'sal'}
    for x in n or []:
        k=M.get(str(x.get('ID'))); v=(x.get('amount_per_100g') or '').strip()
        if k and v!='': pon(b,k,float(v.replace('.','').replace(',','.')) if ',' in v else num(v))
    return [b]
def spargc(n):
    B=[]; M={'FAT':'gra','FASAT':'sat','CHOAVL':'hc','CHO-':'hc','SUGAR-':'az','SUGAR':'az','FIBTG':'fib','FIBTSW':'fib','FIB-':'fib','PRO-':'pro','PROCNT':'pro','SALTEQ':'sal','NACL':'sal'}
    for h in n or []:
        b=vacio(); q=(h.get('basis') or {}).get('nutrientBasisQuantity') or {}; v=q.get('value'); u=(q.get('measurementUnitCode') or '')
        b['base']='?' if v is None else (('100ml' if u.startswith('ML') else '100g') if float(v)==100 else 'racion')
        b['prep']={'PREPARED':True,'UNPREPARED':False}.get((h.get('basis') or {}).get('preparationStateCode'))
        nul=[]
        for c,L in h.get('d') or []:
            for val,un in L:
                un=(un or '').upper()
                if c.startswith('ENER'): k='kj' if un.startswith('KJ') else 'kcal' if un in('E14','KCAL','K51','D70','KCA') else None
                else: k=M.get(c)
                if not k: continue
                if val is None: nul.append(k); continue
                pon(b,k,float(val)/(1000 if un in('MGM','MC','MG') else 1))
        b['_nul']=nul; B.append(b)
    return B
def lasirena(n):
    b=vacio(); b['base']='100g'
    try: d=json.loads(n[0]) if n else {}
    except Exception: d={}
    M={'EnergeticValueKcal':'kcal','EnergeticValueJoules':'kj','Fats':'gra','SaturatedFat':'sat','Carbohydrates':'hc','Sugars':'az','Fiber':'fib','Protein':'pro','Salt':'sal'}
    for a,k in M.items():
        v=d.get('por100g_'+a)
        if v not in(None,''): b[k]=num(v)
    return [b] if d else []
def ocado(n):
    """Alcampo y Bonpreu: una columna por base (100 g, ración…); el nombre de la fila nunca se mezcla con el valor"""
    R=[[html.unescape(re.sub(r'<[^>]+>',' ',c)).replace('\xa0',' ').strip() for c in re.findall(r'<t[dh]>(.*?)</t[dh]>',f,re.S)] for f in re.findall(r'<tr>(.*?)</tr>',n,re.S)]
    R=[f for f in R if len(f)>1]
    if not R: return []
    cab=R[0] if clase(R[0][0]) is None or not re.search(r'\d',re.sub(r'100\s*(?:g|ml)\w*','',R[0][1])) else None
    B=[]
    for j in range(1,max(map(len,R))):
        b=vacio(); b['base']=(base_de(cab[j]) if cab and len(cab)>j else None) or '?'
        for f in R[1:] if cab else R:
            if len(f)<=j: continue
            k=clase(f[0]); v=f[j]
            if k is None or k in('mono','polial') or not re.search(r'\d',v): continue
            if k=='ene':
                if not re.search(r'k\s*(?:cal|j)',v,re.I): v+=' kcal' if re.search('kcal',f[0],re.I) else ' kj' if re.search('kj',f[0],re.I) else ''
                energia(b,v)
            else:
                x=num(v)
                if x is not None and re.search(r'\d\s*mg\b',v,re.I): x=round(x/1000,4)
                pon(b,'sal' if k=='sodio' else k,round(x*2.5,3) if k=='sodio' and x is not None else x)
        B.append(b)
    return B
F=dict(alcampo=ocado,bonpreu=ocado,gadis=gadis,ametller=ametller,veritas=veritas,bonarea=bonarea,dia=dia,condis=condis,spargc=spargc,lasirena=lasirena)
def tablas(s,n):
    if not n: return []
    return [b for b in F[s](n) if sum(b[k] is not None for k in('kj','kcal','gra','hc','pro'))>=2]
