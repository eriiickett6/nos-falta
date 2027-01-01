# Segunda oportunidad para las etiquetas que el lector rápido no entendió o dejó dudosas: otro motor (tesseract) lee la foto entera y otro método (texto seguido) saca los números.
# Solo vale si los dos motores dan EXACTAMENTE lo mismo en todos los números y las calorías cuadran.
import sys,os,json,time,re,glob
import pytesseract; from PIL import Image
from texto import lee_texto; import etq
KK=('gra','sat','hc','az','fib','pro','sal','kj','kcal'); NEC=('gra','sat','hc','az','pro','sal')
def tess(f):
    im=Image.open(f).convert('L'); W,H=im.size; e=1800/max(W,H)
    if e>1: im=im.resize((round(W*e),round(H*e)),Image.LANCZOS)
    for psm in(6,4,11):
        t=pytesseract.image_to_string(im,lang='spa',config=f'--oem 1 --psm {psm}'); yield psm,re.sub(r'\s+',' ',t)
def completa(x): return bool(x) and all(x.get(k) is not None for k in NEC) and bool(x.get('kj') or x.get('kcal')) and x['sal']<=45
def iguales(a,b):
    for k in KK:
        u,v=a.get(k),b.get(k)
        if k in('kj','kcal'):
            if u and v and abs(u-v)>1.01: return False
        elif k=='fib':
            if (u is None)!=(v is None) or u is not None and not any(abs(u-w)<=.0051 for w in (b.get('_alt') or {}).get(k,[v])): return False
        elif u is None or v is None or not any(abs(u-w)<=.0051 for w in (b.get('_alt') or {}).get(k,[v])): return False
    return bool((a.get('kj') and b.get('kj')) or (a.get('kcal') and b.get('kcal')))
def relajada(B):
    """la misma lectura de tabla, pero tal cual está impresa: sin exigir que cuadre y sin poner comas"""
    a,b=etq.cuadra,etq.cand
    try:
        etq.cuadra=lambda r,tol=.07:all(r.get(k) is not None for k in('gra','hc','pro')) and bool(r.get('kj') or r.get('kcal'))
        etq.cand=lambda d:b(d)[:1]
        r=etq.interpreta(B)
    finally: etq.cuadra,etq.cand=a,b
    return r
def mira(f,d,tx,foto=False):
    """devuelve (tabla, cómo) o (None, motivo)"""
    C=[]
    x=lee_texto(tx)
    if completa(x) and x['_orden'] and not x['_dos']: C.append(('texto',x))
    if d and completa(d): C.append(('tabla',d))
    if not C and not foto:
        import eialee
        l=eialee.lee(f)
        if l:
            r=relajada(l[1])
            if r and completa(r) and not r.get('_racmal'): C.append(('relajada',r))
    if not C: return None,'incompleta'
    def sale(c,y,m):
        r={k:c.get(k) for k in KK}
        for k in('kj','kcal'):
            if r[k] is None: r[k]=y.get(k)
        r['base']=c.get('base') if c.get('base') not in(None,'?') else y['base']
        return r,m+('' if etq.cuadra(r,.06) else ' no cuadra')
    mot='no coinciden'; vis=0
    for psm,t in tess(f):
        y=lee_texto(t,True)
        if not completa(y): continue
        vis+=1
        for n,c in C:
            if iguales(c,y): return sale(c,y,f'{n}+tess{psm}')
    B=etq.ocr3(Image.open(f).convert('RGB')); Y=[relajada(B),lee_texto(' '.join(b[4] for b in sorted(B,key=lambda b:(round(b[1]/12),b[0]))))]
    for y in Y:
        if not completa(y): continue
        vis+=1
        for n,c in C:
            if iguales(c,y): return sale(c,y,f'{n}+v3')
    return None,'no coinciden' if vis else 'segundo motor incompleto'
if __name__=='__main__':
    pat,dirs,sal=sys.argv[1],sys.argv[2].split(','),sys.argv[3]; ya=set()
    if os.path.exists(sal): ya={json.loads(l)['id'] for l in open(sal)}
    R={}
    for k in range(8):
        if os.path.exists(pat.format(k)):
            for l in open(pat.format(k)):
                try: r=json.loads(l); R[r['id']]=r
                except Exception: pass
    L=[r for r in R.values() if r['e'] in('no leída','dudosa') and r['id'] not in ya]; print('pendientes',len(L),flush=True); n=ok=0; t0=time.time()
    with open(sal,'a') as o:
        for r in L:
            f=next((f'{d}/{r["id"]}.jpg' for d in dirs if os.path.exists(f'{d}/{r["id"]}.jpg')),None)
            if not f: continue
            try: t,m=mira(f,r.get('d'),r.get('tx'))
            except Exception as e: t,m=None,'error '+repr(e)[:80]
            n+=1; ok+=bool(t); o.write(json.dumps({'id':r['id'],'antes':r['e'],'t':t,'m':m},ensure_ascii=False)+'\n'); o.flush()
            if n%50==0: print(n,'ok',ok,f'{(time.time()-t0)/n:.1f} s',flush=True)
    print('FIN',n,ok,flush=True)
