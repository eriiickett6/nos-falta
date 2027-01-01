# Lector rápido de las etiquetas EIA «limpias» (texto digital negro sobre blanco): trocea por huecos en vez de usar la red de detección.
import sys,re,json,time,glob,os
import numpy as np, cv2
from PIL import Image
import etq
from etq import *
_r=None
def motor():
    global _r
    if _r is None:
        etq.ocr(Image.new('RGB',(64,64),'white')); _r=etq._o
    return _r
def lee_trozos(crops):
    """motor 1 (PP-OCRv6), solo lectura de trozos ya recortados"""
    from rapidocr.ch_ppocr_rec.typings import TextRecInput
    m=motor(); m._load_rec_model(); o=m.text_rec(TextRecInput(img=crops,return_word_box=False)); return list(zip(o.txts,o.scores))
def segmentos(g,h=None):
    """cajas de texto: juntar letras cercanas de la misma línea"""
    b=(g<150).astype('uint8'); H,W=b.shape
    # quitar el marco y las rayas largas
    n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8)
    for i in range(1,n):
        x,y,w,hh,a=st[i]
        if w>.5*W or hh>.25*H: b[lab==i]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8)
    hs=[st[i][3] for i in range(1,n) if 4<=st[i][3]<=60 and st[i][2]<=80]
    if len(hs)<20: return [],0
    h=float(np.percentile(hs,75))
    k=cv2.getStructuringElement(cv2.MORPH_RECT,(max(3,int(1.15*h)),1)); c=cv2.morphologyEx(b,cv2.MORPH_CLOSE,k)
    # unir puntos y tildes en vertical
    c=cv2.morphologyEx(c,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(1,max(2,int(.28*h)))))
    n,lab,st,_=cv2.connectedComponentsWithStats(c,connectivity=8); B=[]
    for i in range(1,n):
        x,y,w,hh,a=st[i]
        if hh<.45*h or w<.3*h or hh>3.2*h and w<3*h: continue
        B.append([x,y,x+w,y+hh])
    # trozos que se han pegado en vertical: partir por filas vacías
    R=[]
    for x0,y0,x1,y1 in B:
        if y1-y0<=1.9*h: R.append((x0,y0,x1,y1)); continue
        p=b[y0:y1,x0:x1].sum(1)>0; s=None
        for j,v in enumerate(list(p)+[False]):
            if v and s is None: s=j
            if not v and s is not None:
                if j-s>=.45*h: R.append((x0,y0+s,x1,y0+j))
                s=None
    # signos sueltos (<, -, tildes) que van con el trozo de la derecha en la misma línea
    R.sort(key=lambda r:(r[1],r[0])); return R,h
def lee(f,off=None):
    im=Image.open(f).convert('RGB'); W,H=im.size; g0=np.array(im.convert('L')); bl=float((g0>245).mean())
    if bl<.78: return None
    e=1.0; B0,h=segmentos(g0)
    if h and h<20: e=min(4.,24/h); im=im.resize((round(W*e),round(H*e)),Image.BICUBIC); g0=np.array(im.convert('L')); B0,h=segmentos(g0)
    elif h>34: e=26/h; im=im.resize((round(W*e),round(H*e)),Image.LANCZOS); g0=np.array(im.convert('L')); B0,h=segmentos(g0)
    if not B0 or len(B0)>260: return None
    A=np.array(im)[:,:,::-1]; HH,WW=g0.shape; cr=[]; BX=[]
    for x0,y0,x1,y1 in B0:
        p=int(.22*h); a=(max(0,x0-p),max(0,y0-p),min(WW,x1+p),min(HH,y1+p)); cr.append(A[a[1]:a[3],a[0]:a[2]].copy()); BX.append((x0,y0,x1,y1))
    T=lee_trozos(cr); B=[(x0,y0,x1,y1,t,float(c)) for (x0,y0,x1,y1),(t,c) in zip(BX,T) if t.strip()]
    return im,B,h,bl
def ingredientes(B,h):
    """texto de la lista de ingredientes: desde «ingredientes» hasta la tabla o el siguiente apartado"""
    S=sorted(B,key=lambda b:(b[1]+b[3])/2); L=[]
    for b in S:
        yc=(b[1]+b[3])/2
        if L and abs(L[-1][0]-yc)<.5*h: L[-1][1].append(b)
        else: L.append([yc,[b]])
    ini=None
    for k,(yc,q) in enumerate(L):
        for b in q:
            if re.search(r'ingredient',nz(b[4])): ini=(k,b); break
        if ini: break
    if not ini: return None
    k0,b0=ini; x0=b0[0]; tx=[]; ult=None
    for yc,q in L[k0:]:
        q=[b for b in sorted(q,key=lambda b:b[0]) if b[0]>=x0-1.5*h]
        # quedarse en la columna del bloque (en las apaisadas la tabla va a la derecha)
        z=[b for b in q if b[0]<x0+4*h or (tx and any(abs(b[0]-c[2])<3*h for c in q))]
        if ult is not None and yc-ult>2.6*h: break
        l=' '.join(b[4] for b in z)
        if not l: continue
        if tx and re.match(r'\W*(?:valor(?:es)? energ|energia|informacion nutri|conservar|mantener|agitar|tamaño|racion|pais|origen|modo|una vez|consumir|100 ?(?:g|ml)|fuente de|contiene:|para alerg)',nz(l)): break
        tx.append(l); ult=yc
    return re.sub(r'\s+',' ',' '.join(tx)).strip() or None
def segundo(im,B,r,cel,h):
    """motor 2 (tesseract) sobre las celdas de los números, todas de una vez"""
    import pytesseract
    ks=list(cel); g=im.convert('L'); Z=[]
    for k in ks:
        x0,y0,x1,y1=cel[k]; p=int(.35*h); C=g.crop((max(0,x0-p),max(0,y0-int(.2*h)),x1+p,y1+int(.2*h))); f=40/max(1,(y1-y0)*1.4); Z.append(C.resize((max(8,int(C.size[0]*f)),max(8,int(C.size[1]*f))),Image.LANCZOS))
    if not Z: return {}
    W=max(z.size[0] for z in Z)+60; H=sum(z.size[1]+22 for z in Z)+40; M=Image.new('L',(W,H),255); y=20; Y=[]
    for z in Z: M.paste(z,(30,y)); Y.append(y+z.size[1]/2); y+=z.size[1]+22
    d=pytesseract.image_to_data(M,config='--oem 1 --psm 6 -c tessedit_char_whitelist=0123456789,.<gmlkcaJ',output_type=pytesseract.Output.DICT); out={k:'' for k in ks}
    for t,c,yy,hh in zip(d['text'],d['conf'],d['top'],d['height']):
        if not t.strip(): continue
        yc=yy+hh/2; i=min(range(len(Y)),key=lambda i:abs(Y[i]-yc))
        if abs(Y[i]-yc)<30: out[ks[i]]+=t.strip()
    return out
def todo(f,off=None):
    x=lee(f)
    if x is None: return None
    im,B,h,bl=x; tx=' '.join(b[4] for b in sorted(B,key=lambda b:(round(b[1]/max(h,1)),b[0]))); ing=ingredientes(B,h); ean=re.search(r'(?<!\d)(8\d{12})(?!\d)',tx.replace(' ',''))
    if varias(B): return dict(e='varias tablas',tx=tx,ing=ing,bl=bl)
    r=interpreta2(B)
    if not r: 
        r=corrido(B)
        if r: r['_T']={}
    if not r: return dict(e='sin tabla' if len({cl(b[4]) for b in B}&{'gra','hc','pro','az','sat','sal'})<3 else 'no leída',tx=tx,ing=ing,bl=bl)
    T=segundo(im,B,r,r.pop('_cel',{}),h); r['_T']=T; r['_m']=1; d=decide([r],off); return dict(e='ok' if d and d['_ok'] else 'dudosa',d=d,L=[r],tx=tx,ing=ing,bl=bl)
def interpreta2(B):
    """como interpreta(), pero devolviendo también dónde está cada número"""
    r=interpreta(B)
    if not r: return None
    V=toks(B); F=filas(B); cel={}
    # localizar otra vez la columna elegida: la que da los valores que ha devuelto
    hs=[a[3]-a[1] for k in F for a in F[k]]; h=float(np.median(hs))
    for k in KS:
        v=r.get(k)
        if v is None: continue
        ye=[(a[1]+a[3])/2 for a in F.get('ene' if k in('kj','kcal') else k,[])]
        C=[q for q in V if any(abs(x-v)<1e-6 for x,_ in cand(q['d'])) and (q['u']==k if k in('kj','kcal') else q['u'] not in('kj','kcal'))]
        if not C: continue
        q=min(C,key=lambda q:min([abs(q['y']-y) for y in ye] or [abs(q['y'])])+.02*q['x']); b=B[q['i']]
        if q['resto']>3: 
            m=len(b[4]); p=b[4].find(q['d'][:3]); p=p if p>=0 else max(0,m-6); w=(b[2]-b[0])/max(m,1); cel[k]=(int(b[0]+w*(p-.6)),b[1],int(min(b[2],b[0]+w*(p+len(q['d'])+len(q['u'])+1.2))),b[3])
        else: cel[k]=b[:4]
    r['_cel']=cel; return r
if __name__=='__main__':
    import random; from base import C
    random.seed(3); s=sys.argv[1]; L=random.sample(sorted(glob.glob(f'eia_{s}/*.jpg')),int(sys.argv[2])); t0=time.time(); n=ok=0
    for f in L:
        t1=time.time()
        try: r=todo(f)
        except Exception as ex: print('ERROR',f,repr(ex)[:200]); continue
        if r is None: continue
        n+=1; ok+=r['e']=='ok'; d=r.get('d')
        print(f'{time.time()-t1:.1f}s',r['e'],C[int(f.split("/")[-1][:-4])]['name'][:44],'|',{k:d.get(k) for k in('base','kj','kcal','gra','sat','hc','az','fib','pro','sal')} if d else None,(d['_falta'],d['_flojos']) if d and not d['_ok'] else '','|',(r['ing'] or '')[:130])
    print(n,'limpias, ok',ok,f'{(time.time()-t0)/max(1,n):.2f} s')
