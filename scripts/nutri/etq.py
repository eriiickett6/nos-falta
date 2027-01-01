# Lee la tabla nutricional de la foto de la etiqueta en dos pasadas: 1) buscar dónde está, 2) leer solo ese trozo a buena resolución.
# Solo da por buena una lectura si los números cuadran entre ellos (kJ/kcal, energía con macronutrientes y, si la hay, la columna por ración).
import re,io,unicodedata,itertools,requests,numpy as np
from PIL import Image
import logging; logging.disable(logging.INFO)
_o=_v=None
def _caja(r): return [(min(p[0] for p in b),min(p[1] for p in b),max(p[0] for p in b),max(p[1] for p in b),t,float(c)) for b,t,c in r]
def ocr(im):
    """motor 1: PP-OCRv6"""
    global _o
    if _o is None:
        from rapidocr import RapidOCR
        _o=RapidOCR(params={'Global.use_cls':False,'Global.text_score':0.25,'Global.log_level':'critical','Det.box_thresh':0.35,'EngineConfig.onnxruntime.intra_op_num_threads':1,'EngineConfig.onnxruntime.inter_op_num_threads':1})
    r=_o(np.array(im.convert('RGB'))[:,:,::-1])
    if r is None or r.boxes is None: return []
    return _caja((b.tolist(),t,c) for b,t,c in zip(r.boxes,r.txts,r.scores))
def ocr3(im):
    """motor 2: PP-OCRv3 (otra red, para comprobar)"""
    global _v
    if _v is None:
        from rapidocr_onnxruntime import RapidOCR as R3
        _v=R3(use_angle_cls=False,text_score=0.25,intra_op_num_threads=1,inter_op_num_threads=1)
    r,_=_v(np.array(im.convert('RGB'))[:,:,::-1],text_score=0.25,box_thresh=0.35); return _caja(r or [])
def nz(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
ET=[('mono',r'mono.{0,4}(in|un)?sat|pol[iy].{0,4}(in|un)?sat|monoin|poliin|polins|omega|\btrans\b|\bepa\b|\bdha\b'),('sat',r'satu?r[ao]|satur|saturad|saturats'),('pol',r'polialco|poliol|almid[oi]n|amido|eritri|polyol'),('az',r'a[zc2].{0,3}[ck]ares\b|zucares|cucares|\bsucres\b|\bsugars?\b'),
    ('gra',r'^\W*(de\s+)?(total\s+)?(grasas?|gorduras|lipid|materias? gras|greixos|gras[ao]s?\b)'),('hc',r'^\W*(hidrat|h[il1]drat|carbohid|hidrats|glucid|glicid|carbono)'),('fib',r'^\W*f[il1]bra'),('pro',r'^\W*prot'),('sal',r'^\W*(sa[l1i])\W*(/?\s*(sa[l1]t?|gatza|sel))?\W*[\d.,\s<]*(g|9|q)?\W*$|^\W*sal\s*[(:]?\s*<?\d'),('ene',r'energ|enerq|energet|^\W*valor\W*$')]
def cl(t):
    t=nz(t)
    for k,p in ET:
        if re.search(p,t): return k
TOK=re.compile(r'(?<![\d.,])([<≤]?)\s*(\d{4}(?:[.,]\d{1,2})?|\d{1,3}(?:[.,]\s?\d{1,3})?)\s*(k\s?[c¢]?[aá][l1iI]\w*|k\s?[jJ1Il]|k(?=\s?/)|mg|g|9(?!\d)|q|%)?',re.I)
def toks(B):
    V=[]
    for i,(x0,y0,x1,y1,t,c) in enumerate(B):
        w=max(x1-x0,1); L=max(len(t),1); t2=re.sub(r'(?<=\d)[oO](?=[\d.,g ]|$)','0',t); t2=re.sub(r'(?<![A-Za-z])[oO](?=[.,]\d)','0',t2); t2=re.sub(r'\b[lI](?=[.,]\d|\d)','1',t2); t2=re.sub(r'(?<![A-Za-z\d.,])[oOQD]\s?(?=[g9q]\b)','0 ',t2); t2=re.sub(r'(?<=\d)[\'’´`](?=\d)',',',t2)
        if re.search(r'8[ .]?4[ .]?0[ .]?0\s*k|2[ .]?0[ .]?0[ .]?0\s*kc',t2,re.I): continue
        t2=re.sub(r'(?<!\d)(\d)[ .](\d{3})(?=[.,]?\d*\s*k)',r'\1\2 ',t2)
        for m in TOK.finditer(t2):
            d,u=m.group(2).replace(' ',''),(m.group(3) or '').lower().replace(' ','')
            if u=='%' : continue
            u='kcal' if re.match(r'k[c¢]?[aá]',u) else 'kj' if u.startswith('k') else 'mg' if u=='mg' else 'g' if u in('g','9','q') else ''
            pre=nz(t2[:m.start()])[-14:]
            xc=x0+w*((m.start()+m.end())/2)/L
            V.append(dict(x=xc,y=(y0+y1)/2,h=y1-y0,u=u,d=d,c=c,i=i,menor=bool(m.group(1)),resto=len(t2)-(m.end()-m.start())))
    return V
def cand(d):
    """interpretaciones posibles de lo leído: la literal y, si se ha perdido la coma, con la coma puesta"""
    t=d.replace(',','.')
    if '.' in t: return [(float(t),0)]
    if re.fullmatch(r'0\d+',t): return [(float('0.'+t[1:]),0)]
    v=float(t); r=[(v,0)]
    if len(t)>=2: r.append((v/10,1))
    if len(t)>=3: r.append((v/100,2))
    return r
ORD=['gra','sat','hc','az','fib','pro','sal']
def filas(B):
    C={}
    for x0,y0,x1,y1,t,c in B:
        k=cl(t)
        if k in(None,'mono'): continue
        if k=='pol' and not re.search(r'polialco|poliol|polyol',nz(t)): continue
        if len(t)>60 or (k in('gra','hc','pro','fib') and len(re.sub(r'[^a-zA-Z]','',t))>34) or (k in('az','sat') and len(re.sub(r'[^a-zA-Z]','',t))>42): continue
        C.setdefault(k,[]).append((x0,y0,x1,y1))
    if not C: return {}
    hs=float(np.median([a[3]-a[1] for k in C for a in C[k]])); F={}
    def une(L,p):
        """la línea elegida y la siguiente si es la misma en otro idioma"""
        r=list(p)
        for q in sorted(L,key=lambda q:q[1]):
            if q is not p and 0<q[1]-r[1] and q[1]-r[3]<.9*hs and abs(q[0]-r[0])<3*hs: r[2]=max(r[2],q[2]); r[3]=max(r[3],q[3])
        return [tuple(r)]
    M=[(a[1]+a[3])/2 for k in ('gra','sat','hc','az','pro') for a in C.get(k,[])]; my=float(np.median(M)) if M else 0
    # «grasas» con «saturadas» debajo, «hidratos» con «azúcares» debajo
    for p,h in (('gra','sat'),('hc','az')):
        P=C.get(p,[]); Q=C.get(h,[]); mej=None
        for u in P:
            for v in Q:
                d=v[1]-u[1]
                if .3*hs<d<7*hs and abs(v[0]-u[0])<9*hs:
                    m=(d+.15*abs((u[1]+u[3])/2-my),u,v)
                    if mej is None or m[0]<mej[0]: mej=m
        if mej: F[p]=une(P,mej[1]); F[h]=une(Q,mej[2])
        else:
            if P: F[p]=une(P,min(P,key=lambda a:abs(a[1]-my)))
            if Q: F[h]=une(Q,min(Q,key=lambda a:abs(a[1]-my)))
    lx=F.get('gra',F.get('hc',[(0,0,0,0)]))[0][0]
    for k in('fib','pro','sal','pol'):
        P=[a for a in C.get(k,[]) if abs(a[0]-lx)<10*hs] or C.get(k,[])
        if P: F[k]=une(P,min(P,key=lambda a:abs((a[1]+a[3])/2-my)))
    if 'ene' in C: F['ene']=C['ene']
    return F
def alinea(R,V,h):
    """empareja filas y valores en orden, uno a uno, con la menor distancia vertical"""
    n,m=len(R),len(V); INF=1e9; sk=2.2*h
    D=[[INF]*(m+1) for _ in range(n+1)]; P=[[None]*(m+1) for _ in range(n+1)]; D[0][0]=0
    for i in range(n+1):
        for j in range(m+1):
            if i and D[i-1][j]+sk<D[i][j]: D[i][j]=D[i-1][j]+sk; P[i][j]=(i-1,j,0)
            if j and D[i][j-1]+sk*.9<D[i][j]: D[i][j]=D[i][j-1]+sk*.9; P[i][j]=(i,j-1,0)
            if i and j:
                a,b=R[i-1][1],R[i-1][2]; y=V[j-1]['y']; d=0 if a<=y<=b else min(abs(y-a),abs(y-b))
                d=d+.15*abs(y-(a+b)/2)
                if d<2.5*h and D[i-1][j-1]+d<D[i][j]: D[i][j]=D[i-1][j-1]+d; P[i][j]=(i-1,j-1,1)
    i,j=n,m; O={}
    while i or j:
        a,b,u=P[i][j]
        if u: O[R[i-1][0]]=V[j-1]
        i,j=a,b
    return O
def kcalF(r,con_fibra=True): return 9*r['gra']+4*r['hc']+4*r['pro']+(2*(r.get('fib') or 0) if con_fibra else 0)-1.6*min(r.get('pol') or 0,r['hc'])
def cuadra(r,tol=.07):
    if not r or any(r.get(k) is None for k in('gra','hc','pro')) or not(r.get('kcal') or r.get('kj')): return False
    if r.get('kj') and r.get('kcal') and abs(r['kj']-4.184*r['kcal'])>max(7,.04*r['kj']): return False
    kc=r.get('kcal') or r['kj']/4.184
    if min(abs(kcalF(r)-kc),abs(kcalF(r,False)-kc))>max(9,tol*kc): return False
    if (r.get('sat') or 0)>r['gra']+.15 or (r.get('az') or 0)>r['hc']+.15 or r['gra']+r['hc']+r['pro']+(r.get('fib') or 0)+(r.get('sal') or 0)>104: return False
    return True
def columna(B,F,V,hx,h,unidad,otras=()):
    """lee una columna situada alrededor de x=hx"""
    ke=[]; E={}
    if otras: V=[v for v in V if abs(v['x']-hx)<=min(abs(v['x']-c) for c in otras)]
    if 'ene' in F or True:
        ye=[(a[1]+a[3])/2 for a in F.get('ene',[])]
        for u in('kj','kcal'):
            c=[v for v in V if v['u']==u and abs(v['x']-hx)<5.5*h and (not ye or min(abs(v['y']-y) for y in ye)<3.2*h)]
            if c: v=min(c,key=lambda v:abs(v['x']-hx)); E[u]=v
    R=[(k,min(a[1] for a in F[k]),max(a[3] for a in F[k])) for k in ORD+['pol'] if k in F]
    # si una etiqueta sale muy separada (dos sitios de la foto), quedarse con la que sigue el orden
    R=[(k,a,b if b-a<4.5*h else a+1.2*h) for k,a,b in R]; R.sort(key=lambda r:(r[1]+r[2])/2)
    y0=min(r[1] for r in R)-1.2*h if R else 0; y1=max(r[2] for r in R)+1.6*h if R else 0
    W=[v for v in V if v['u'] in('g','mg','') and abs(v['x']-hx)<3.6*h and y0<v['y']<y1 and (v['u'] or v['resto']<=2)]
    W.sort(key=lambda v:v['y']); return E,alinea(R,W,h)
def resuelve(E,O,PE,PO):
    """elige la interpretación (con o sin coma perdida) que hace cuadrar todo; None si no hay una única"""
    r0={}
    for u,v in E.items(): r0[u]=float(v['d'].replace(',','.'))
    K=[k for k in ORD+['pol'] if k in O]
    C=[[(x/1000 if O[k]['u']=='mg' else x,p) for x,p in cand(O[k]['d'])] for k in K]; S=[]
    for co in itertools.product(*C):
        r=dict(r0); r.update({k:x for k,(x,_) in zip(K,co)}); pen=sum(1 for _,p in co if p)
        if any(r[k]>100 for k in K) or not cuadra(r): continue
        S.append((pen,r))
    if not S: return None
    S.sort(key=lambda s:s[0]); r=S[0][1]; dud=set()
    # ¿la columna por ración confirma?
    conf=0; mal=0; rat=None
    if PO and r.get('kcal') and PE.get('kcal'): rat=float(PE['kcal']['d'].replace(',','.'))/r['kcal'] if r['kcal'] else None
    elif PO and r.get('kj') and PE.get('kj'): rat=float(PE['kj']['d'].replace(',','.'))/r['kj'] if r['kj'] else None
    def okp(k,x):
        if rat is None or k not in PO: return None
        return any(abs(x*rat-y)<=max(.07,.06*y,.04*x*rat) for y,_ in cand(PO[k]['d']))
    if rat and .01<rat<8:
        best=None
        for pen,q in S:
            b=[okp(k,q[k]) for k in K]; sc=(sum(z is False for z in b),pen)
            if best is None or sc<best[0]: best=(sc,q,b)
        r=best[1]; conf=sum(z is True for z in best[2]); mal=sum(z is False for z in best[2]); r=dict(r); r['_rac']=[k for k,z in zip(K,best[2]) if z]; r['_racmal']=[k for k,z in zip(K,best[2]) if z is False]
    else:
        iguales=[q for p,q in S if p==S[0][0]]
        if len(iguales)>1: return None
        r=dict(r); r['_rac']=[]; r['_racmal']=[]
    r['_coma']=[k for k in K if abs(float(O[k]['d'].replace(',','.'))/(1000 if O[k]['u']=='mg' else 1)-r[k])>1e-9 and not re.fullmatch(r'0\d+',O[k]['d'])]
    r['_c']=round(min([O[k]['c'] for k in K]+[v['c'] for v in E.values()]),2); r['_menor']=[k for k in K if O[k]['menor']]
    return r
def tess(im,b):
    """segundo motor (tesseract) sobre la celda del número: devuelve el texto leído"""
    import pytesseract
    x0,y0,x1,y1=b; h=y1-y0; C=im.crop((int(max(0,x0-.35*h)),int(max(0,y0-.12*h)),int(x1+.35*h),int(y1+.12*h))).convert('L')
    if C.size[1]<8: return ''
    k=64/C.size[1]; C=C.resize((max(8,int(C.size[0]*k)),64),Image.LANCZOS); A=np.array(C).astype(float)
    lo,hi=np.percentile(A,3),np.percentile(A,97); A=np.clip((A-lo)/max(hi-lo,1),0,1)
    if np.median(A)<.5: A=1-A
    A=np.pad(A,((14,14),(14,14)),constant_values=1.0)
    return pytesseract.image_to_string(Image.fromarray((A*255).astype('uint8')),config='--oem 1 --psm 7 -c tessedit_char_whitelist=0123456789,.<gmlkcaJ').strip()
def tcifras(t): return re.sub(r'\D','',t.replace('O','0').replace('o','0'))
def coincide(v,t):
    """¿las cifras leídas por el segundo motor son las del valor? (sin mirar la coma; la «g» final a veces sale como 9)"""
    if v is None or not t: return False
    L={re.sub(r'\D','',x) for x in (f'{v:g}',f'{v:.1f}',f'{v:.2f}')}
    if v==0: L={'0','00','000'}
    T=tcifras(t)
    return any(T==x or T==x+'9' or (len(x)>=2 and T.startswith(x) and len(T)-len(x)<=2) or (len(x)>=3 and x in T and len(T)-len(x)<=3) for x in L)
def interpreta(B,im=None):
    F=filas(B); V=toks(B)
    if sum(k in F for k in('gra','hc','pro','az','sat','sal'))<4 or not V: return None
    hs=[a[3]-a[1] for k in F for a in F[k]]; h=float(np.median(hs)); lx=float(np.median([a[0] for k in F if k!='ene' for a in F[k]]))
    H=[]; OT=[]
    for x0,y0,x1,y1,t,c in B:
        L=max(len(t),1); w=x1-x0
        for m in re.finditer(r'(?<![\d.,])1[0oO]{2}\s*(gr?s?|ml|m1|mi|mL|cc|gramos)?(?![\d%])',t):
            if m.group(1) or L<=5: H.append((x0+w*m.start()/L,x0+w*m.end()/L,y0,y1,'100ml' if (m.group(1) or '').lower().startswith(('m','c')) else '100g',bool(m.group(1)),L))
    H=[q for q in H if q[5]] or H
    if not H: return None
    us={q[4] for q in H if q[5]}; 
    G=[v for v in V if v['u'] in('g','mg') and v['x']>lx]
    if len(G)<4: return None
    # columnas: agrupar por el borde derecho (los números van alineados a la derecha) o por el centro
    def grupos(key):
        X=sorted(((key(v),v) for v in G),key=lambda q:q[0]); C=[]
        for x,v in X:
            if C and x-C[-1][-1][0]<1.1*h: C[-1].append((x,v))
            else: C.append([(x,v)])
        return [[v for _,v in c] for c in C if len(c)>=3]
    for v in V: v['r']=v['x']+.5*h*max(2,len(v['d'])+len(v['u']))*.5
    C1=grupos(lambda v:v['r']); C2=grupos(lambda v:v['x']); C=C1 if sum(map(len,C1))>=sum(map(len,C2)) else C2
    if not C: return None
    cols=[(float(np.median([v['x'] for v in c])),c) for c in C]; cols.sort(key=lambda c:c[0])
    ytop=min(a[1] for k in F for a in F[k])
    # cabecera de la columna de 100: justo encima de la tabla
    HC=[q for q in H if q[3]<ytop+2.2*h and q[2]>ytop-9*h]
    mejor=None
    for i,(cx,c) in enumerate(cols):
        ds=[(max(0,q[0]-cx,cx-q[1]),q) for q in HC]; ds.sort(key=lambda d:d[0]); d,q=ds[0] if ds else (1e9,None)
        otras=[max(0,q[0]-c2,c2-q[1]) for j,(c2,_) in enumerate(cols) if j!=i] if q else []
        largo=bool(q) and q[6]>12 and len(cols)==1             # «valores medios por 100 g de producto» y una sola columna
        if not(largo or (d<=2.6*h and all(d<=o for o in otras))): continue
        ot=[c2 for j,(c2,_) in enumerate(cols) if j!=i]; E,O=columna(B,F,V,cx,h,None,ot); PE,PO=({},{})
        if ot: PE,PO=columna(B,F,V,ot[0],h,None,[cx]+ot[1:])
        r=resuelve(E,O,PE,PO)
        if r is None: continue
        if mejor is None or d<mejor[0]: mejor=(d,r,E,O,q)
    if not mejor: return None
    d,r,E,O,q=mejor; r['base']=q[4]; r['_cols']=len(cols); r['_cab']=True; r['_T']={}
    if im is not None:
        for k,v in list(E.items())+list(O.items()):
            x0,y0,x1,y1,t,c=B[v['i']]
            m=len(t); 
            if v['resto']>3:   # el número va pegado a la etiqueta: recortar solo su parte
                p=t.find(v['d'][:3]); p=p if p>=0 else max(0,m-6); w=(x1-x0)/m; bx=(x0+w*(p-.6),y0,min(x1,x0+w*(p+len(v['d'])+len(v['u'])+1.2)),y1)
            else: bx=(x0,y0,x1,y1)
            r['_T'][k]=tess(im,bx)
    return r
def corrido(B):
    """etiquetas con el texto seguido: «por 100 g: Valor energético 1066 kJ/253 kcal, Grasas 3,4 g…»"""
    S=sorted(B,key=lambda b:(b[1]+b[3])/2); L=[]
    for b in S:
        yc=(b[1]+b[3])/2
        if L and abs(L[-1][0]-yc)<(b[3]-b[1])*.5: L[-1][1].append(b)
        else: L.append([yc,[b]])
    t=nz(' '.join(' '.join(x[4] for x in sorted(l[1],key=lambda b:b[0])) for l in L)); t=re.sub(r'\s+',' ',t)
    m=re.search(r'(?<!\d)100\s*(gr?|ml)\b',t)
    if not m: return None
    t2=t[max(0,m.start()-20):]; r={'base':'100ml' if 'm' in m.group(1) else '100g'}
    N=r'(\d{1,4}(?:[.,]\d{1,3})?)'
    e=re.search(N+r'\s*kj',t2); q=re.search(N+r'\s*kcal',t2)
    if e: r['kj']=float(e.group(1).replace(',','.'))
    if q: r['kcal']=float(q.group(1).replace(',','.'))
    for k,p in (('gra',r'(?:grasas?|lipidos)[^0-9]{0,40}?'),('sat',r'satur\w*[^0-9]{0,30}?'),('hc',r'(?:hidratos? de carbono|carbohidratos|hidratos)[^0-9]{0,30}?'),('az',r'azucares[^0-9]{0,30}?'),('fib',r'fibra[^0-9]{0,30}?'),('pro',r'proteinas?[^0-9]{0,25}?'),('sal',r'\bsal[^0-9a-z]{0,8}?')):
        x=re.search(p+r'(\d{1,3}(?:[.,]\s?\d{1,3})?)\s*(?:g|9)\b',t2)
        if x: r[k]=cand(x.group(1).replace(' ',''))[0][0]
    if not cuadra(r): return None
    r.update(_rac=[],_racmal=[],_coma=[],_cols=0,_cab=True,_c=.8,_menor=[],_corrido=True,_T={}); return r
def zona(B,W,H):
    F=filas(B); P=[a for k in F for a in F[k]]
    if len([k for k in F])<4: return None
    h=float(np.median([a[3]-a[1] for a in P])); 
    # el grupo más denso de filas (evita la lista de ingredientes en otro sitio)
    P.sort(key=lambda a:a[1]); x0=min(a[0] for a in P); y0=min(a[1] for a in P); y1=max(a[3] for a in P); x1=max(a[2] for a in P)
    return (max(0,x0-2*h),max(0,y0-4*h),min(W,x1+22*h),min(H,y1+3*h)),h
def lee(img3600,base=1500):
    """img3600: foto grande (PIL). Devuelve (tabla|None, texto_ocr)"""
    W,H=img3600.size; e=base/max(W,H); im=img3600.resize((round(W*e),round(H*e)),Image.LANCZOS) if e<1 else img3600
    B=ocr(im); rot=0
    def nf(b): return len({cl(x[4]) for x in b}&{'gra','hc','pro','az','sat','sal','ene'})
    if nf(B)<4:
        for r in (90,270,180):
            B2=ocr(im.rotate(r,expand=True))
            if nf(B2)>nf(B): B,rot=B2,r
            if nf(B)>=5: break
    G=img3600.rotate(rot,expand=True) if rot else img3600; ie=G.size[0]/((im.size[0] if rot in(0,180) else im.size[1]) or 1)
    L=[]; r1=interpreta(B) or corrido(B); 
    if r1: L.append(r1)
    z=zona(B,G.size[0]/ie,G.size[1]/ie)
    if z:
        (x0,y0,x1,y1),h=z; C=G.crop((int(x0*ie),int(y0*ie),int(x1*ie),int(y1*ie)))
        for obj in (30,42):
            f=obj/(h*ie); f=min(f,1.6); D=C.resize((max(1,round(C.size[0]*f)),max(1,round(C.size[1]*f))),Image.LANCZOS)
            if max(D.size)>2600: q=2600/max(D.size); D=D.resize((round(D.size[0]*q),round(D.size[1]*q)),Image.LANCZOS)
            b2=ocr(D); r2=interpreta(b2) or corrido(b2)
            if r2: L.append(r2)
            if len(L)>=2 and all(L[-1].get(k)==L[-2].get(k) for k in ORD+['kcal','kj','base']): break
    return L,' '.join(b[4] for b in sorted(B,key=lambda b:(round(b[1]/12),b[0]))),rot
def varias(B):
    """¿hay varias tablas en la misma foto (surtidos)? Dos «grasas» que no son la línea bilingüe de al lado"""
    for k in('gra','pro'):
        P=[((x0+x1)/2,(y0+y1)/2,y1-y0) for x0,y0,x1,y1,t,c in B if cl(t)==k and len(t)<40 and re.search(r'\d|^.{0,3}(grasas|proteinas)',nz(t))]
        for i in range(len(P)):
            for j in range(i+1,len(P)):
                h=max(P[i][2],P[j][2],8)
                if abs(P[i][1]-P[j][1])>5*h or abs(P[i][0]-P[j][0])>14*h: return True
    return False
KS=['kj','kcal']+ORD
def igual(k,a,b): return a is not None and b is not None and abs(a-b)<=(1.01 if k in('kj','kcal') else .0051)
def decide(L,off=None):
    """Un valor solo se acepta con DOS pruebas independientes: A=motor 1 y además alguna de B=motor 2, T=tesseract en la celda, R=la columna por ración cuadra, O=Open Food Facts con el mismo código, E=kJ y kcal se confirman.
    Si las lecturas no coinciden entre ellas, hace falta una prueba más."""
    if not L or len({r['base'] for r in L})>1: return None
    A=[q for q in L if q.get('_m')==1]; Bm=[q for q in L if q.get('_m')==2]
    r={'base':L[0]['base']}; por={}; otros={}
    for k in KS:
        V=[q.get(k) for q in L if q.get(k) is not None]; mej=None
        for v in dict.fromkeys(V):
            a=any(q.get(k)==v for q in A); bb=any(q.get(k)==v for q in Bm); T=any(q.get(k)==v and coincide(v,q.get('_T',{}).get(k)) for q in A) and not v==6; R=any(q.get(k)==v and k in q['_rac'] for q in L); o=bool(off) and igual(k,v,off.get(k)); E=False
            if k in('kj','kcal'):
                u='kcal' if k=='kj' else 'kj'; E=any(q.get(k)==v and q.get(u) and abs((q['kj']-4.184*q['kcal']))<=max(5,.025*q['kj']) for q in L)
            CC=False
            if k in('gra','hc','pro'):
                for q in L:
                    if q.get(k)==v and all(q.get(u) is not None for u in('gra','hc','pro')) and (q.get('kcal') or q.get('kj')):
                        kk=q.get('kcal') or q['kj']/4.184
                        if min(abs(kcalF(q)-kk),abs(kcalF(q,False)-kk) if not q.get('fib') else 1e9)<=max(3.5,.011*kk): CC=True
            m=(a+bb+T+R+o+E+CC+.5*(sum(q.get(k)==v for q in A)>=2),sum(v==w for w in V),v,('A' if a else '')+('B' if bb else '')+('T' if T else '')+('R' if R else '')+('O' if o else '')+('E' if E else '')+('C' if CC else '')+('D' if sum(q.get(k)==v for q in A)>=2 else ''))
            if mej is None or m[:2]>mej[:2]: mej=m
        if mej: r[k]=mej[2]; por[k]=mej[3]; otros[k]=len(set(V))>1
    falta=[k for k in('gra','sat','hc','az','pro','sal') if k not in r]+([] if 'kj' in r or 'kcal' in r else ['ene'])
    def flojo(k):
        if k in('sat','az','sal','fib','gra','hc','pro') and 'O' not in por[k]:
            Q=[q for q in L if q.get(k)==r[k] and q.get('_cols',0)>=2]
            if Q and any(k in q.get('_racmal',[]) for q in Q) and not any(k in q.get('_rac',[]) for q in Q): return True
        if k in('kj','kcal') and any(len(por.get(u,''))>=2 for u in('kj','kcal')) and cuadra(r,.05): return False
        fuertes=len(por[k].replace('A','').replace('D',''))+('A' not in por[k])*-1
        contra=bool(off) and off.get(k) is not None and 'O' not in por[k]
        if otros[k]: return fuertes<2
        if fuertes>=1: return False
        return not('D' in por[k] and not contra)
    flojos=[k for k in r if k!='base' and flojo(k)]
    r['_por']=por; r['_falta']=falta; r['_flojos']=flojos; r['_ok']=not falta and not flojos and cuadra(r,.06); return r
def lee_todo(im,off=None,maxi=3):
    W,H=im.size; base=1500; e=base/max(W,H); p=im.resize((round(W*e),round(H*e)),Image.LANCZOS) if e<1 else im
    B=ocr(p); rot=0; tx=[]
    def nf(b): return len({cl(x[4]) for x in b}&{'gra','hc','pro','az','sat','sal','ene'})
    if nf(B)<4:
        for r in (90,270,180):
            B2=ocr(p.rotate(r,expand=True))
            if nf(B2)>nf(B): B,rot=B2,r
            if nf(B)>=5: break
    tx=' '.join(b[4] for b in sorted(B,key=lambda b:(round(b[1]/12),b[0])))
    if nf(B)<3: return None,[],tx,rot,'sin tabla'
    if varias(B): return None,[],tx,rot,'varias tablas'
    G=im.rotate(rot,expand=True) if rot else im; ie=max(G.size)/max(p.size); L=[]
    r1=interpreta(B,p.rotate(rot,expand=True) if rot else p) or corrido(B)
    if r1: r1['_m']=1; L.append(r1)
    d=decide(L,off)
    if d and d['_ok']: return d,L,tx,rot,'ok'
    z=zona(B,G.size[0]/ie,G.size[1]/ie)
    if z:
        (x0,y0,x1,y1),h=z; C=G.crop((int(x0*ie),int(y0*ie),int(x1*ie),int(y1*ie)))
        for obj,mot in ((34,1),(34,2),(46,1))[:maxi]:
            f=min(obj/(h*ie),1.8); D=C.resize((max(1,round(C.size[0]*f)),max(1,round(C.size[1]*f))),Image.LANCZOS)
            if max(D.size)>2600: q=2600/max(D.size); D=D.resize((round(D.size[0]*q),round(D.size[1]*q)),Image.LANCZOS)
            b2=ocr(D) if mot==1 else ocr3(D); r2=interpreta(b2,D if mot==1 else None) or corrido(b2)
            if r2: r2['_m']=mot; L.append(r2); d=decide(L,off)
            if d and d['_ok']: return d,L,tx,rot,'ok'
    return d,L,tx,rot,'dudosa' if d else 'no leída'
