#!/usr/bin/env python3
"""Hace los iconos y la pantalla de carga de la app a partir de img/brand/logo-512.png.
Uso (solo si cambia el logo):  pip install pillow opencv-python numpy && python3 movil/iconos.py"""
import os, cv2, numpy as np
A=os.path.dirname(os.path.abspath(__file__)); RES=os.path.join(A,'android/app/src/main/res'); IOS=os.path.join(A,'ios/App/App/Assets.xcassets')
a=cv2.imread(os.path.join(A,'../img/brand/logo-512.png'),cv2.IMREAD_UNCHANGED).astype(np.float32)
S=a.shape[0]; rgb=a[...,:3]; yy,xx=np.mgrid[:S,:S].astype(np.float32)/S-.5
dentro=cv2.erode((a[...,3]>250).astype(np.uint8),np.ones((9,9),np.uint8))>0
# 1) fondo verde: se ajusta una superficie suave a los píxeles que son fondo
verde=(rgb[...,1]>rgb[...,2]+22)&(rgb[...,1]>62)&(rgb[...,1]<105)&(rgb[...,2]<45)&dentro
P=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,y*y,x*y],-1)
coef=np.linalg.lstsq(P(xx[verde],yy[verde]),rgb[verde],rcond=None)[0]; fondo=P(xx,yy)@coef
# 2) dibujo = lo que no es fondo
d=np.abs(rgb-fondo).max(-1); al=np.clip((d-13)/14,0,1); dentro[:9]=dentro[-9:]=False; dentro[:,:9]=dentro[:,-9:]=False; al[~dentro]=0
n,lab,st,_=cv2.connectedComponentsWithStats((al>.4).astype(np.uint8)); g=np.isin(lab,[i for i in range(1,n) if st[i,4]>250]).astype(np.uint8)
al*=cv2.GaussianBlur(cv2.dilate(g,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1)
C1,C2=np.array([64,88,24],np.float32),np.array([44,60,14],np.float32)   # BGR: verde del centro y de los bordes
def grad(w,h,k=.75):
    y,x=np.mgrid[:h,:w].astype(np.float32); r=np.clip(np.hypot((x-w/2)/max(w,h),(y-h/2)/max(w,h))/k,0,1)[...,None]; r=r*r*(3-2*r); return C1*(1-r)+C2*r
def dibujo(n):
    c=cv2.resize(rgb,(n,n),interpolation=cv2.INTER_LANCZOS4 if n>S else cv2.INTER_AREA); m=cv2.resize(al,(n,n),interpolation=cv2.INTER_CUBIC if n>S else cv2.INTER_AREA)
    if n>S*1.2: b=cv2.GaussianBlur(c,(0,0),n/640); c=c*1.4-b*.4; m=np.clip((m-.5)*1.7+.5,0,1)
    return np.clip(c,0,255),np.clip(m,0,1)[...,None]
def pon(base,n,dx=0,dy=0):
    h,w=base.shape[:2]; c,m=dibujo(n); x,y=(w-n)//2+dx,(h-n)//2+dy; base[y:y+n,x:x+n]=c*m+base[y:y+n,x:x+n]*(1-m); return base
def w(p,im): os.makedirs(os.path.dirname(p),exist_ok=True); cv2.imwrite(p,np.clip(im,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,9])
def forma(im,redondo):
    n=im.shape[0]; k=4; m=np.zeros((n*k,n*k),np.uint8)
    if redondo: cv2.circle(m,(n*k//2,n*k//2),n*k//2-k,255,-1)
    else:
        r=int(n*k*.2); cv2.rectangle(m,(r,0),(n*k-r,n*k),255,-1); cv2.rectangle(m,(0,r),(n*k,n*k-r),255,-1)
        for x in(r,n*k-r):
            for y in(r,n*k-r): cv2.circle(m,(x,y),r,255,-1)
    return np.dstack([im,cv2.resize(m,(n,n),interpolation=cv2.INTER_AREA)])
if __name__=='__main__':
    ic=lambda n:pon(grad(n,n),n)
    w(f'{IOS}/AppIcon.appiconset/AppIcon-512@2x.png',ic(1024))
    w(f'{A}/tiendas/icono-512-google-play.png',ic(512))
    for q,n in dict(mdpi=48,hdpi=72,xhdpi=96,xxhdpi=144,xxxhdpi=192).items():
        big=ic(1024); s=cv2.resize(big,(n,n),interpolation=cv2.INTER_AREA)
        w(f'{RES}/mipmap-{q}/ic_launcher.png',forma(s,False))
        w(f'{RES}/mipmap-{q}/ic_launcher_round.png',forma(cv2.resize(pon(grad(1024,1024),860),(n,n),interpolation=cv2.INTER_AREA),True))
        k=n*108//48; art=int(1080*.575); c,m=dibujo(art); f=np.zeros((1080,1080,4),np.float32); p=(1080-art)//2; f[p:p+art,p:p+art]=np.dstack([c,m[...,0]*255])
        f[...,:3]*=f[...,3:]/255; f=cv2.resize(f,(k,k),interpolation=cv2.INTER_AREA); f[...,:3]/=np.maximum(f[...,3:]/255,1e-3)
        w(f'{RES}/mipmap-{q}/ic_launcher_foreground.png',f); w(f'{RES}/mipmap-{q}/ic_launcher_background.png',cv2.resize(grad(1080,1080,.5),(k,k),interpolation=cv2.INTER_AREA))
    # pantalla de carga (iPhone; en Android la hace el sistema con el icono)
    plano=np.zeros((2732,2732,3),np.float32)+np.array([46,61,15],np.float32)
    for f in('splash-2732x2732.png','splash-2732x2732-1.png','splash-2732x2732-2.png'): w(f'{IOS}/Splash.imageset/{f}',pon(plano.copy(),620))
    w(f'{RES}/drawable/splash.png',pon(np.zeros((1280,720,3),np.float32)+np.array([46,61,15],np.float32),300))
    print('Iconos hechos')
