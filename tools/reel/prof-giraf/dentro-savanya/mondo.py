# Il paesaggio stampato sulla scheda, ricostruito senza Prof Giraf ed esteso in alto e in basso
import numpy as np,cv2
A=np.load('/tmp/bl/A.npy')[...,::-1].copy()          # RGB, 1 cella = 1 pixel nativo
OX,OY=24,74;WW,WH=214,250
sat=lambda c,k=1.0:c
SK=(147,113,176);BA=(160,102,169);ME=(110,55,148);MS=(96,44,136);ML=(154,92,160)
GI=(255,190,42);GC=(255,206,66);SAB=(254,214,143);SAS=(238,190,118);VE=(112,112,44);TR=(168,84,28);NE=(58,20,38);MU=(197,98,40);MB=(251,203,64)
W=np.zeros((WH,WW,3),np.uint8);R=lambda y0,y1,x0,x1,c:W.__setitem__((slice(y0+OY,y1+OY),slice(x0+OX,x1+OX)),c)
W[:]=SK
def copia(sx,sy,w,h,dx,dy,D=None,solo=None):          # copia un pezzo dell'originale
    p=A[sy:sy+h,sx:sx+w];m=np.ones((h,w),bool) if solo is None else solo(p);q=(D if D is not None else W)[dy+OY:dy+OY+h,dx+OX:dx+OX+w];m=m[:q.shape[0],:q.shape[1]];q[m]=p[:q.shape[0],:q.shape[1]][m]
nonc=lambda p:np.abs(p.astype(int)-SK).sum(-1)>70
nong=lambda p:np.abs(p.astype(int)-GI).sum(-1)>90
def nuvola(p):p=p.astype(int);return (p[...,2]>225)&(p[...,0]>150)
copia(19,5,34,17,19,5,solo=nuvola)
for y in range(11,22):                                 # nuvola grande: coda destra coperta dalle corna
    x1={11:55,12:55,13:55,14:56,15:56,16:59,17:60,18:60,19:61,20:61,21:61}[y];x0=max(20,53);W[y+OY,x0+OX:x1+OX]=(186,220,243) if y>=20 else (255,255,255)
W[19+OY:20+OY,20+OX:53+OX]=(255,255,255);W[20+OY:22+OY,20+OX:61+OX]=(186,220,243)
R(18,20,-6,11,(186,220,243));R(17,18,-6,11,(255,255,255));R(13,17,-4,8,(255,255,255));R(10,13,-3,2,(255,255,255));R(14,17,-6,8,(255,255,255))
copia(80,22,28,15,80,22,solo=nuvola);copia(80,22,28,15,72,-8,solo=nuvola);copia(80,22,28,15,-16,-7,solo=nuvola);copia(80,22,28,15,84,-64,solo=nuvola)
def pian(p):p=p.astype(int);return (p[...,0]>228)
yy,xx=np.mgrid[-8:40,100:152]
_d=(xx-125.8)**2+(yy-14.7)**2<=19.4**2;_p=lambda s,q,h:np.floor((yy+xx*s+h)/q).astype(int)%2==0
def _s():
    b=None;v=A[1:34,107:140].astype(int);co=v[...,1]<185;ok=_d[9:42,7:40]
    for s in np.arange(.2,.5,.02):
        for q in np.arange(3.,7,.1):
            for h in np.arange(0,2*q,.4):
                g=((np.floor((yy[9:42,7:40]+xx[9:42,7:40]*s+h)/q).astype(int)%2==0)==co)[ok].mean()
                if b is None or g>b[0]:b=(g,s,q,h)
    return b
_b=(0,*PH) if (PH:=globals().get('FASE')) else _s()
q=W[-8+OY:40+OY,100+OX:152+OX];q[_d]=np.where(_p(*_b[1:])[_d][:,None],(247,139,124),(255,236,176))
CIELO_=W.copy()
# strato davanti al cielo
D=np.zeros((WH,WW,4),np.uint8)
def r(y0,y1,x0,x1,c):D[y0+OY:y1+OY,x0+OX:x1+OX]=(*c,255)
def mesa(x0,x1,xb0,xb1,y0):                            # x0..x1 cima, xb base
    for y in range(y0,61):
        k=(y-y0)/(60-y0);a=int(round(x0+(xb0-x0)*k));b=int(round(x1+(xb1-x1)*k));r(y,y+1,a,b,ME);c=int((b-a)*.16);r(y,y+1,a,a+c,ML)
    r(y0,y0+1,x0,x1,ML)
    for q in(.35,.6,.8):x=int(x0+(x1-x0)*q);r(y0+3,60,x,x+1,MS)
mesa(-16,-2,-22,5,50);mesa(38,61,26,75,45);mesa(84,93,76,99,53);mesa(112,129,107,134,54);mesa(150,172,140,180,48)
r(61,68,-OX,WW-OX,BA);r(68,97,-OX,WW-OX,GI);r(69,70,86,96,GC);r(68,69,-10,20,GC);r(71,72,40,58,GC);r(72,73,96,108,GC);r(76,77,20,44,(250,178,36));r(83,84,50,70,(250,178,36))
def albero(x,y):
    for dy,a,b in((0,5,8),(1,3,10),(2,2,11),(3,0,13)):r(y+dy,y+dy+1,x+a,x+b,VE)
    for dy,q in((4,(3,5,6,7,9)),(5,(4,6,8)),(6,(5,6,7)),(7,(6,)),(8,(6,)),(9,(6,))):
        for k in q:r(y+dy,y+dy+1,x+k,x+k+1,TR)
albero(-3,68);albero(24,68);albero(60,71);albero(110,67)
def cesp(x,y,w,h):
    for j in range(h):
        c=int(round((1-np.sqrt(1-((h-1-j)/h)**2))*w*.45));r(y+j,y+j+1,x+c,x+w-c,VE)
cesp(-10,81,14,6);cesp(10,79,8,5);cesp(40,81,11,6);cesp(78,76,12,7)
r(89,90,-OX,WW-OX,NE);r(90,92,-OX,WW-OX,MB);r(92,96,-OX,WW-OX,MU);r(96,97,-OX,WW-OX,NE)
for x in range(-21,190,9):r(92,93,x,x+1,(120,52,30));r(94,96,x+5,x+6,(120,52,30))
# colonne
def col(dx):
    p=A[82:97,96:109];D[82+OY:97+OY,dx+OX:dx+OX+13,:3]=p;m=np.ones(p.shape[:2],bool);m[:1,:1]=m[:1,-1:]=False;m[3:12,:1]=m[3:12,-1:]=False;q=D[82+OY:97+OY,dx+OX:dx+OX+13];q[...,3]=255
for dx in(37,96):col(dx)
r(97,WH-OY,-OX,WW-OX,SAB)
rn=np.random.default_rng(5)
for _ in range(30):
    y=int(rn.integers(101,WH-OY-2));x=int(rn.integers(-OX,WW-OX-20));l=int(rn.integers(5,16));r(y,y+1,x,x+l,SAS if rn.random()<.7 else (255,228,172))
