# Lector de fotos de etiqueta, versión rápida: busca las líneas en la foto reducida y las lee en la foto grande.
# Cada número se lee con tres motores distintos (PP-OCRv6, PP-OCRv3 y tesseract).
import etq
from etq import *
from eialee import lee_trozos,interpreta2,segundo
def detecta(im,base):
    W,H=im.size; k=base/max(W,H); p=im.resize((max(32,round(W*k)),max(32,round(H*k))),Image.LANCZOS if k<1 else Image.BICUBIC)
    if etq._o is None: etq.ocr(Image.new('RGB',(64,64),'white'))
    r=etq._o(np.array(p)[:,:,::-1],use_det=True,use_cls=False,use_rec=False,box_thresh=.35)
    etq._o.update_params(use_det=True,use_cls=False,use_rec=True)
    return [] if r.boxes is None else [(b[:,0].min()/k,b[:,1].min()/k,b[:,0].max()/k,b[:,1].max()/k) for b in np.array(r.boxes)]
def lee_cajas(im,R,m=1):
    A=np.array(im)[:,:,::-1]; H,W=A.shape[:2]; C=[];Q=[]
    for x0,y0,x1,y1 in R:
        h=y1-y0; a=(int(max(0,x0-.05*h)),int(max(0,y0-.02*h)),int(min(W,x1+.05*h)),int(min(H,y1+.02*h)))
        if a[2]-a[0]<4 or a[3]-a[1]<4: continue
        c=A[a[1]:a[3],a[0]:a[2]].copy()
        if c.shape[0]>72:
            f=60/c.shape[0]; import cv2; c=cv2.resize(c,(max(4,int(c.shape[1]*f)),60),interpolation=cv2.INTER_AREA)
        C.append(c); Q.append((x0,y0,x1,y1))
    if not C: return []
    if m==1: T=lee_trozos(C)
    else:
        if etq._v is None: etq.ocr3(Image.new('RGB',(64,64),'white'))
        T=[(t[0],float(t[1])) for t in etq._v.text_recognizer(C)[0]]
    return [(*q,t,float(c)) for q,(t,c) in zip(Q,T) if t.strip()]
def nf(b): return len({cl(x[4]) for x in b}&{'gra','hc','pro','az','sat','sal','ene'})
def pasada(im,base,off,L,m2=False):
    """una pasada completa sobre una imagen; añade lecturas a L y devuelve (cajas, decisión, celdas)"""
    R=detecta(im,base); cor=[q for q in R if q[2]-q[0]<=13*(q[3]-q[1])]; lar=[q for q in R if q[2]-q[0]>13*(q[3]-q[1])]
    B=lee_cajas(im,cor)                       # las tablas son líneas cortas: las largas (ingredientes, instrucciones) solo si hacen falta
    if nf(B)<4 and lar: B=B+lee_cajas(im,lar)
    if nf(B)<4: return B,None,None
    r=interpreta2(B)
    if not r and lar and len(B)<=len(cor): B=B+lee_cajas(im,lar); r=interpreta2(B) or corrido(B)
    elif not r: r=corrido(B)
    if not r: return B,None,None
    cel=r.pop('_cel',{}) if '_cel' in r else {}; r['_m']=1; r['_T']=segundo(im,B,r,cel,float(np.median([b[3]-b[1] for b in B]))) if cel else {}
    L.append(r); d=decide(L,off)
    return B,d,(im,r,cel)
def motor2(X,off,L):
    """segundo motor, solo en las celdas de la tabla que siguen flojas"""
    im,r,cel=X
    if not cel: return decide(L,off)
    ks=list(cel); B3=lee_cajas(im,[cel[k] for k in ks],2); q=dict(base=r['base'],_rac=[],_racmal=[],_T={},_m=2); M={tuple(b[:4]):b[4] for b in B3}
    for k in ks:
        t=M.get(tuple(cel[k])); v=None
        for z in toks([(0,0,100,20,t,1.)]) if t else []:
            if k in('kj','kcal') and z['u'] not in(k,''): continue
            c=[x/(1000 if z['u']=='mg' else 1) for x,_ in cand(z['d'])]; v=r[k] if any(abs(x-r[k])<1e-6 for x in c) else None; break
        if v is not None: q[k]=v       # solo suma si confirma; si lee otra cosa, no cuenta ni a favor ni en contra
    L.append(q); return decide(L,off)
def lee_foto(im,off=None):
    W,H=im.size; L=[]; g=min(1.,3000/max(W,H)); im=im.resize((round(W*g),round(H*g)),Image.LANCZOS) if g<1 else im
    if max(im.size)<1300: k=1500/max(im.size); im=im.resize((round(im.size[0]*k),round(im.size[1]*k)),Image.BICUBIC)
    base=1100; B,d,X=pasada(im,base,off,L); rot=0
    if d and d['_ok']: return d,L,texto(B),0,'ok'
    if nf(B)<4:
        R=[(b[3]-b[1])/max(1,b[2]-b[0]) for b in B]; vert=len(R)>=4 and float(np.median(R))>1.3
        for r in ((90,270) if vert else (180,) if len(B)>=8 and nf(B)<2 else ()):
            L2=[]; j=im.rotate(r,expand=True); B2,d2,X2=pasada(j,base,off,L2)
            if nf(B2)>nf(B): B,d,L,rot,im,X=B2,d2,L2,r,j,X2
            if nf(B)>=5: break
        if d and d['_ok']: return d,L,texto(B),rot,'ok'
    tx=texto(B)
    if nf(B)<3: return None,[],tx,rot,'sin tabla'
    if varias(B): return None,[],tx,rot,'varias tablas'
    z=zona(B,*im.size)
    if z:
        (x0,y0,x1,y1),h=z; C=im.crop((int(x0),int(y0),int(x1),int(y1)))
        if min(C.size)>40:
            b2=int(min(1400,max(640,26*max(C.size)/max(h,1)))); B2,d2,X2=pasada(C,b2,off,L)
            if d2: d,X=d2,X2
            if d and d['_ok']: return d,L,tx,rot,'ok'
    if d and X:
        d=motor2(X,off,L)
        if d and d['_ok']: return d,L,tx,rot,'ok'
    return d,L,tx,rot,'dudosa' if d else 'no leída'
def texto(B): return ' '.join(b[4] for b in sorted(B,key=lambda b:(round(b[1]/max(8,float(np.median([q[3]-q[1] for q in B])))),b[0]))) if B else ''
if __name__=='__main__':
    import json,random,time,io,requests,sys
    # comparar con lo ya leído: mismas fotos de Mercadona
    P={}
    for k in(0,1):
        for l in open(f'etq_mercadona_{k}.jsonl'):
            d=json.loads(l)
            for r in d['R']:
                if r.get('u'): P[d['ext']]=(r['u'],r['e'],r.get('d'))
    random.seed(5); K=random.sample(sorted(P),int(sys.argv[1])); S=requests.Session(); n=ok=igual=mal=0; T=0
    for k in K:
        u,e,d0=P[k]; im=Image.open(io.BytesIO(S.get(u,timeout=60).content)).convert('RGB'); t0=time.time(); d,L,tx,rot,e2=lee_foto(im); T+=time.time()-t0; n+=1; ok+=e2=='ok'
        ds=[(q,d0.get(q),d.get(q)) for q in ORD+['kcal'] if e=='ok' and e2=='ok' and d0.get(q)!=d.get(q)] if d and d0 else []
        igual+=e=='ok' and e2=='ok' and not ds; mal+=bool(ds)
        if ds or e!=e2: print(k,e,'→',e2,ds,(d or {}).get('_falta'),(d or {}).get('_flojos'))
    print(n,'ok ahora',ok,'ok antes',sum(P[k][1]=='ok' for k in K),'iguales',igual,'distintas',mal,f'{T/n:.1f} s')
