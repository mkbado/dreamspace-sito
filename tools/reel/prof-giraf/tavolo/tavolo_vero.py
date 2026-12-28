# tavolo di legno realistico: legno procedurale, stanza sfocata, ombre morbide
import sys;sys.path.insert(0,'/tmp/pg')
import strati as M
import giraf as G
from giraf import *
V.SUOLO=-3.;ZT=-3.
def legno():
    r=np.random.default_rng(4);PM=3.5;W_,H_=int(900*PM),int(1000*PM)   # px per mm
    n=lambda sx,sy,s:cv2.resize(cv2.GaussianBlur(r.standard_normal((max(4,int(H_/sy)),max(4,int(W_/sx)))).astype(np.float32),(0,0),1),(W_,H_),interpolation=cv2.INTER_CUBIC)*s
    asse=105*PM;yy=np.arange(H_)[:,None].astype(np.float32);k=(yy//asse).astype(int);out=np.zeros((H_,W_,3),np.float32)
    on=n(420,26,30)+n(160,14,8);u=yy+on;v=u*.105+k*7.7
    ven=.5+.5*np.sin(v+2.2*np.sin(v*.31)+n(300,40,1.6));ven=ven**2.2
    fib=n(60,1.6,1.)+.7*n(150,2.6,1.);tono=r.uniform(-.09,.09,40)[k%40]+n(500,220,.05)
    L=.80+tono-.17*ven+.045*fib
    base=np.array([186,124,76],np.float32);scu=np.array([104,58,32],np.float32);t=np.clip(L,0,1.15)[...,None]
    out=scu+(base-scu)*t*1.05
    d=np.minimum(yy%asse,asse-yy%asse);out*=(1-.62*np.exp(-(d/3.2)**2)-.10*np.exp(-(d/14)**2))[...,None]
    return np.clip(out,0,255).astype(np.uint8),PM
TL,PM=legno();TX0,TY1=-450.,520.                     # angolo alto-sinistro del tavolo in mm (bordo lontano a y=520)
def stanza():
    r=np.random.default_rng(9);im=np.zeros((500,1400,3),np.float32);im[:]=(46,30,34);im[330:]=(38,24,24)
    for x in range(0,1400,1):pass
    for riga in(60,190):       # scaffale di scatole colorate
        im[riga+104:riga+114]=(70,44,34);x=0
        while x<1400:
            w=int(r.integers(26,70));h=int(r.integers(60,100));c=np.array([(150,60,50),(60,96,130),(190,140,70),(80,110,80),(120,80,130),(170,160,140)][int(r.integers(6))],np.float32)*r.uniform(.55,.95);im[riga+104-h:riga+104,x:x+w-3]=c;x+=w
    im=cv2.GaussianBlur(im,(0,0),17)
    for _ in range(16):        # luci sfocate
        x,y,q=int(r.integers(0,1400)),int(r.integers(10,300)),int(r.integers(12,26));o=im.copy();cv2.circle(o,(x,y),q,(255,205,140),-1,cv2.LINE_AA);im=im*.82+o*.18
    return np.clip(cv2.GaussianBlur(im,(0,0),2.5),0,255).astype(np.uint8)
ST=stanza();nuova('stanza',np.dstack([ST,np.full(ST.shape[:2],255,np.uint8)]))
YY,XX=np.mgrid[0:1920,0:1080].astype(np.float32)
def tavolo(C,fuoco=None):
    im=np.empty((1920,1080,3),np.uint8);im[:]=(38,24,24)
    P=np.array([(-1300,1100,-420),(1300,1100,-420)],float)
    if (((P-C.p)@C.M.T)[:,2]>80).all():quad(im,'stanza',C([(-1300,1100,560),(1300,1100,560),(1300,1100,-370),(-1300,1100,-370)]))
    K=np.array([[2637,0,540],[0,2637,960],[0,0,1.]])@C.M      # piano z=ZT -> schermo
    Hm=np.stack([K[:,0],K[:,1],K@np.array([0,0,ZT])-K@C.p],1);A=np.array([[1/PM,0,TX0],[0,-1/PM,TY1],[0,0,1.]]);HT=Hm@A
    t=cv2.warpPerspective(TL,HT,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    # bordo lontano del tavolo
    I=np.linalg.inv(Hm);w=I[2,0]*XX+I[2,1]*YY+I[2,2];Yw=(I[1,0]*XX+I[1,1]*YY+I[1,2])/w;prof=C.M[2]@np.array([0,0,1.])
    dep=1/np.maximum(np.abs(w),1e-9)*np.sign(w*np.linalg.det(Hm)*1.0);ok=(Yw<TY1)&(Yw>C.p[1]+5)
    m=ok.astype(np.uint8)*255;m=cv2.GaussianBlur(m,(0,0),5)[...,None].astype(np.uint16)
    im=((t*m+im.astype(np.uint16)*(255-m))//255).astype(np.uint8)
    # messa a fuoco: il fondo sfuma
    f0=fuoco if fuoco else 150.;b1=cv2.GaussianBlur(im,(0,0),4);b2=cv2.GaussianBlur(im,(0,0),11)
    Yw=np.where(ok,Yw,TY1);a=np.clip((Yw-f0)/110,0,1)[...,None];b=np.clip((Yw-f0-110)/170,0,1)[...,None]
    im=(im*(1-a)+b1*a)*(1-b)+b2*b;return im.astype(np.uint8)
def macchia(im,P,sf,alfa):
    P=np.asarray(P);mg=int(sf*3)+2;x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-mg,0);x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+mg,(1080,1920))
    if x1<=x0 or y1<=y0:return
    m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[np.round((P-(x0,y0))*16).astype(np.int32)],255,cv2.LINE_AA,4);m=(cv2.GaussianBlur(m,(0,0),sf)*alfa).astype(np.uint16)[...,None];r=im[y0:y1,x0:x1];r[:]=(np.array([24,10,8],np.uint16)*m+r*(255-m))//255
def pezzo(im,C,tex,x,y,w,h,ang,sp,rag,z=0.,gx=0.,luce=1.,bordo=(236,234,232)):
    a=np.radians(ang);R2=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);G_=giro(w,h,rag)@R2.T+(x,y);k=2637/np.linalg.norm(C.p-[x,y,0])
    alto=z+h/2*abs(np.sin(np.radians(gx)));macchia(im,C(np.c_[G_+(2.2+.4*alto,1.5+.2*alto),np.full(len(G_),ZT)]),k*(2.2+.22*alto),.50/(1+alto/60));macchia(im,C(np.c_[G_+(.6,-.4),np.full(len(G_),ZT)]),k*.55,.55/(1+alto/8))
    lastra(im,C,tex,x,y,ZT+z+alto-z,w,h,ang,sp,rag,bordo,luce=luce,gx=gx,om=False)
_L0=M.LUCE.copy();LUCI=[]
for i in range(9):
    v=np.array([-.5,-.72,1.0])+.26*np.array([np.cos(i*2.4),np.sin(i*2.4),0])*np.sqrt((i+.5)/9);LUCI.append(v/np.linalg.norm(v))
def standee_(im,C,x,y,alt,yaw,z=0.,ss=3,nl=9,schiac=1.):
    acc=np.zeros(im.shape,np.uint16);LL=LUCI[::max(1,9//nl)]
    for l in LL:
        t=im.copy();M.LUCE=l;mini(t,C,x,y,ZT+z,alt=alt,yaw=yaw,schiac=schiac,suolo=ZT,ss=1);acc+=t
    im[:]=(acc//len(LL)).astype(np.uint8);M.LUCE=_L0
    k=2637/np.linalg.norm(C.p-[x,y,0]);R_=M.RB*alt/80;w=np.linspace(0,6.283,40);macchia(im,C(np.c_[x+.8+R_*np.cos(w),y-.6+R_*np.sin(w),np.full(40,ZT)]),k*.8,.6/(1+z/6))
    mini(im,C,x,y,ZT+z,alt=alt,yaw=yaw,schiac=schiac,suolo=ZT,ss=ss,ombra=False)
def luce_calda(im,cx=.5,cy=.5,f=1.):
    H_,W_=im.shape[:2];yy,xx=np.mgrid[0:H_:8,0:W_:8].astype(np.float32);d=((xx/W_-cx)/.75)**2+((yy/H_-cy)/.62)**2;m=1.06-.50*np.clip(d,0,1.4)**.9;m=1+(m-1)*f
    c=np.stack([m*1.02,m,m*(.95+.05*(1-f))],-1);return np.clip(im*cv2.resize(c,(W_,H_)),0,255).astype(np.uint8)
def testo(im,F_,t,y,k,c,n=None,mx=960):
    while lw(F_,t,k)>mx:k-=1
    x=540-lw(F_,t,k)//2;s=np.zeros(im.shape[:2],np.uint8);q=np.zeros_like(im);D.scrivi(q,F_,t,x,y+max(2,k//3),k,(255,255,255),n);m=(cv2.GaussianBlur(q[...,0],(0,0),k*.9)*.75).astype(np.uint16)[...,None];im[:]=((np.array([20,8,14],np.uint16)*m+im*(255-m))//255).astype(np.uint8)
    for u,v in((k//2+1,k//2+1),(2,0),(-2,0),(0,-2),(0,2)):D.scrivi(im,F_,t,x+u,y+v,k,(30,12,22),n)
    D.scrivi(im,F_,t,x,y,k,c,n)
def logo(im,y,s=1.):
    L=D.logo;L=cv2.resize(L,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);a=L[...,3:].astype(np.uint16);x=(1080-L.shape[1])//2;q=im[y:y+L.shape[0],x:x+L.shape[1]];q[:]=(L[...,:3]*a+q.astype(np.uint16)*(255-a))//255
