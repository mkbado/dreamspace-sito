import sys;sys.argv=sys.argv[:1]
import giraf as G
from giraf import *
import glob
V.SUOLO=-3.
T0,T1=285,1635
def fondo(C):
    im=np.empty((1920,1080,3),np.uint8);pianeta(im,C);lastra(im,C,'terrazza',0,-10,-29,400,580,0,26,76,(92,44,84),om=False);return im
def logo(im,y,s=1.):
    L=D.logo;L=cv2.resize(L,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);a=L[...,3:].astype(np.uint16);x=(1080-L.shape[1])//2;q=im[y:y+L.shape[0],x:x+L.shape[1]].astype(np.uint16);im[y:y+L.shape[0],x:x+L.shape[1]]=(L[...,:3]*a+q*(255-a))//255
def salva(im,n):cv2.imwrite(n,im[...,::-1])
# ---------- 1: Prof Giraf con scheda, carta e standee
C=camera(3,0,80,535,10,-8);im=fondo(C)
mini(im,C,30,-52,-2.8,alt=112,yaw=-6,suolo=-3.,ss=3)
lastra(im,C,'scheda',0,48,-3+71.85*abs(np.sin(np.radians(72))),200,143.7,0,1.6,3.5,gx=72)
lastra(im,C,'spada',-54,-40,-3+44*abs(np.sin(np.radians(70))),63,88,9,.8,3.2,(225,228,235),gx=70)
G._ss=3
rn=np.random.default_rng(5)
mini(im,C,30,-52,-2.8,alt=112,yaw=-6,suolo=-3.,ss=3,ombra=False)
for _ in range(60):   # faville
    x,y=int(rn.integers(4,266))*4,int(rn.integers(170,390))*4;s=int(rn.choice([8,8,12]))
    if tuple(im[y+6,x+6])[2]>190 or 60<x<930 and y<1420:continue
    im[y:y+s,x:x+s]=FU[int(rn.integers(4))]
im=im[T0:T1].copy();sfuma(im,0,470,True,VIO,170,1.6);sfuma(im,1130,1350,False,VIO,200,2.6)
logo(im,56,1.15);ct(im,GL,'PROF GIRAF',170,17,ARA);ct(im,DP,'SPELLCASTER FROM SAVANYA',290,6,WHITE)
ct(im,DP,'MISSION TO MARSYLVANIA',1262,7,TEAL);salva(im,'Prof_Giraf_Post_1.png')
# ---------- 2: il racconto
C=camera(0,0,95,640,6,14);im=fondo(C)[T0:T1].copy()
im=cv2.addWeighted(im,.62,np.full_like(im,VIO),.38,0);logo(im,56,1.15)
ct(im,GL,'EVERY DREAMSPACER',160,9,WHITE);ct(im,GL,'HAS A STORY',232,15,ARA)
# copertina come libro in piedi
nuova('cover',np.dstack([X.op(X.P+'racconti/giraf/copertina-en.webp','RGB'),np.full((1536,1024),255,np.uint8)]))
A=np.array([(84,372),(434,350),(434,874),(84,886)],float)
poli(im,A+[26,22],(20,8,34));dx=np.array([26,-16.])
poli(im,np.array([A[0],A[0]+dx,A[1]+dx,A[1]]),(214,204,190));poli(im,np.array([A[1],A[1]+dx,A[2]+dx,A[2]]),(246,238,224))
for i in range(1,5):cv2.line(im,tuple(int(v) for v in A[1]+dx*i/5),tuple(int(v) for v in A[2]+dx*i/5),(206,192,172),2)
quad(im,'cover',A)
# lo Scavacreste
q=X.op(X.P+'racconti/giraf/scavacreste.webp','RGB');hh=int(520*q.shape[0]/q.shape[1]);q=cv2.resize(q,(520,hh),interpolation=cv2.INTER_AREA);x0,y0=500,470
X.cornice(im,x0-2,y0-10,x0+532,y0+hh+12,(255,255,255),(24,12,40),8,8);im[y0+6:y0+hh-4,x0+14:x0+516]=q[6:hh-4,14:516]
def tx(t,x,y,k,c):
    for u,v in((3,3),(3,0),(-3,0),(0,3),(0,-3)):D.scrivi(im,DP,t,x+u,y+v,k,(26,8,40))
    D.scrivi(im,DP,t,x,y,k,c)
tx('SOMETHING IS',502,y0+hh+44,6,WHITE);tx('DIGGING BELOW',502,y0+hh+104,6,WHITE)
tx('SNEAK PEEK',502,404,6,TEAL)
# pagina vera del racconto
pg=cv2.imread(glob.glob('hp*.png')[0])[...,::-1];H_,W_=pg.shape[:2];s=300/72
k_=W_/900;col=pg[int(978*k_):int(1128*k_),int(88*k_):int(540*k_)]
w=900;col=cv2.resize(col,(w,int(col.shape[0]*w/col.shape[1])),interpolation=cv2.INTER_AREA);h=col.shape[0]
car=np.array([252,246,232])/255.;col=(col*car).astype(np.uint8);y=930;x=90
X.cornice(im,x-34+8,y-22+10,x+w+34+8,y+h+22+10,(20,8,34),(20,8,34),8,8);X.cornice(im,x-34,y-22,x+w+34,y+h+22,(252,246,232),(24,12,40),8,8);im[y:y+h,x:x+w]=col
print(h);ct(im,DP,'READ THE SHORT STORY FOR FREE',1290,6,TEAL);salva(im,'Prof_Giraf_Post_2.png')
