# Attrezzi di disegno a pixel nativi + elementi di Candyloon e dell'Impero di Ferro
import sys;sys.path[:0]=['/tmp/fu','/tmp/tv','/tmp/pg']
import numpy as np,cv2
OUT=(46,14,24);INK=(42,33,48)
CIE=(206,18,93);ROS=(254,116,173);FUC=(225,44,121);ARA_=(255,99,47);SAB=(254,225,180);CAR=(226,122,0);WAF=(255,212,112);WAS=(216,142,44);ICE=(255,255,255);ICS=(236,214,232);SOL=(255,200,40);PORTA=(255,62,146)
RUG=(210,96,63);RUH=(240,138,93);FE1=(42,33,48);FE2=(75,70,85);FE3=(122,115,128);VIS=(255,179,71);ROSSO=(224,68,46)
CRE=(255,247,224);TAN=(230,192,154);MAN=(174,46,72);MAS=(116,40,44);SCU=(58,28,36)
NAV=(24,28,74);NA2=(40,48,112);NA3=(66,78,158);TEA=(64,224,208);TE2=(24,150,160);BIA=(240,244,255);GRI=(178,188,222)
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+.03
def tela(w,h):return np.zeros((h,w,3),np.uint8)
def strato(w,h):return np.zeros((h,w,4),np.uint8)
def bay(h,w):return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
def cielo(w,h,st):                          # st: [(riga,colore)], passaggi a retino
    y=np.arange(h);r=[s[0] for s in st];t=np.interp(y,r,range(len(st)));i=np.floor(t[:,None]+bay(h,w)*.999).astype(int).clip(0,len(st)-1);return np.array([s[1] for s in st],np.uint8)[i]
def met(im,m,c):                            # colora una maschera (su RGB o RGBA)
    im[m,:3]=c
    if im.shape[2]==4:im[m,3]=255
def M(im):return np.zeros(im.shape[:2],np.uint8)
def di(m,n=1):return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)),iterations=n)>0
def forma(im,m,c,o=OUT):
    m=m>0
    if o is not None:met(im,di(m)&~m,o)
    met(im,m,c);return m
def ret(im,x0,y0,x1,y1,c,o=None):m=M(im);cv2.rectangle(m,(int(x0),int(y0)),(int(x1),int(y1)),1,-1);return forma(im,m,c,o)
def pol(im,p,c,o=OUT):m=M(im);cv2.fillPoly(m,[np.int32(np.round(p))],1);return forma(im,m,c,o)
def _d(im,x,y,rx,ry):yy,xx=np.mgrid[:im.shape[0],:im.shape[1]];return ((xx-x)/rx)**2+((yy-y)/ry)**2<=1
def dis(im,x,y,rx,c,ry=None,o=None):return forma(im,_d(im,x,y,rx,ry or rx),c,o)
def lin(im,a,b,c,w=1):m=M(im);cv2.line(m,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),1,w);met(im,m>0,c)
def posa(im,s,x,y,f=None):                 # incolla uno sprite RGBA
    x,y=int(round(x)),int(round(y));h,w=s.shape[:2];H,W=im.shape[:2];a,b,c,d=max(0,y),min(H,y+h),max(0,x),min(W,x+w)
    if a>=b or c>=d:return
    q=s[a-y:b-y,c-x:d-x];m=q[...,3]>127;t=q[...,:3]
    if f is not None:t=np.clip(t.astype(np.float32)*(1-f[1])+np.float32(f[0])*f[1],0,255).astype(np.uint8)
    im[a:b,c:d][m,:3]=t[m]
    if im.shape[2]==4:im[a:b,c:d][m,3]=255
def ruota(s,g,cx,cy,k=8):                  # rotazione che tiene i pixel netti
    h,w=s.shape[:2];S=cv2.resize(s,None,fx=k,fy=k,interpolation=0);R=cv2.getRotationMatrix2D((cx*k,cy*k),g,1);r=cv2.warpAffine(S,R,(w*k,h*k),flags=0);return r[k//2::k,k//2::k].copy()
# ---- Candyloon
def cialda(im,x0,y0,x1,y1,p=7):
    ret(im,x0,y0,x1,y1,WAF,OUT)
    for y in range(y0+2,y1,p):
        for x in range(x0+2,x1,p):ret(im,x,y,min(x+p-3,x1),min(y+p-3,y1),WAS)
    ret(im,x1-1,y0,x1,y1,WAS)
def glassa(im,x0,x1,y,h=6,s=0,c=ICE):       # copertura che cola
    m=M(im);cv2.rectangle(m,(x0+1,y),(x1-1,y+h),1,-1);cv2.rectangle(m,(x0,y+2),(x1,y+h-1),1,-1);r=np.random.default_rng(s);x=x0+1
    while x<x1-2:w=int(r.integers(3,6));q=int(r.integers(2,6));cv2.rectangle(m,(x,y+h),(min(x+w-1,x1-1),y+h+q),1,-1);m[min(m.shape[0]-1,y+h+q),x]=0;m[min(m.shape[0]-1,y+h+q),min(x+w-1,x1-1)]=0;x+=w+int(r.integers(2,5))
    M_=forma(im,m,c);sh=M_&~np.roll(M_,-1,0);sh[:y+h-1]=False;met(im,sh,ICS)
def cono(im,x,w,y,h,flag=True):
    pol(im,[(x-w,y),(x,y-h),(x+w,y)],WAF);pol(im,[(x,y-h+1),(x+w-1,y),(x+1,y)],WAS,None)
    if flag:lin(im,(x,y-h-10),(x,y-h),OUT);pol(im,[(x+1,y-h-10),(x+9,y-h-8),(x+1,y-h-5)],ROS)
def finestra(im,x,y,w=2,h=6,c=(110,36,24)):ret(im,x-w,y-h,x+w,y,c,OUT);ret(im,x-w+1,y-h-1,x+w-1,y-h-1,c)
def vessillo(im,x,y,w,h,on=0):              # drappo dell'Impero di Ferro: visiera accesa e faro
    pol(im,[(x-w,y),(x+w,y),(x+w,y+h),(x,y+h-w),(x-w,y+h)],RUG,FE1);ret(im,x-w,y,x-w+1,y+h-2,RUH);ret(im,x-w-2,y-2,x+w+2,y-1,FE2,FE1)
    cy=y+int(h*.40);k=max(2,int(w*.62));ret(im,x-k,cy-k//2-1,x+k,cy+k//2+1,FE1);ret(im,x-k+1,cy-k//4,x+k-1,cy+k//4,VIS if not on else SOL);ret(im,x-1,cy+k//2+4,x+1,cy+k//2+5,VIS)
def castello(rotto=True):
    L=strato(118,150);b=149
    cialda(L,40,42,78,b);finestra(L,59,64,4,10,(70,18,24));glassa(L,33,85,32,8,3);cono(L,59,15,31,22,not rotto)      # torre alta
    for x,s in((19,5),(99,6)):cialda(L,x-10,70,x+10,b);finestra(L,x,88,2,6);glassa(L,x-14,x+14,61,6,s);cono(L,x,9,60,15,not rotto)
    cialda(L,30,96,88,b);glassa(L,31,87,88,7,8)
    cialda(L,3,116,40,b);cialda(L,78,116,115,b);glassa(L,0,43,107,8,11);glassa(L,75,117,107,8,12)
    m=_d(L,59,126,20,20);m[127:]=False;m[127:b+1,39:80]=True;forma(L,m,ICE);m=_d(L,59,127,15,15);m[128:]=False;m[128:b+1,44:75]=True;forma(L,m,PORTA);lin(L,(59,112),(59,b),OUT)
    for x in(55,62):ret(L,x,132,x+1,134,ICE)
    if rotto:
        for p in([(86,40),(97,52),(101,46),(107,58),(118,50),(118,30),(86,30)],[(40,0),(59,4),(66,14),(72,10),(80,30),(80,0)],[(0,40),(10,58),(14,52),(20,48),(30,40)]):
            m=M(L);cv2.fillPoly(m,[np.int32(p)],1);v=(m>0)&(L[...,3]>0);L[m>0]=0;e=di(m>0)&(L[...,3]>0);met(L,e,(70,16,20))
        for a,c in((((44,98),(50,112)),0),(((8,120),(16,134)),0),(((92,72),(96,86)),0),(((72,46),(66,58)),0)):lin(L,a[0],a[1],(110,48,20));lin(L,a[1],(a[1][0]-4,a[1][1]+6),(110,48,20))
        vessillo(L,59,48,11,46)
        # la porta e' sfondata
        ret(L,46,128,58,b,(40,10,22));pol(L,[(50,b),(58,b-4),(58,b)],PORTA)
    return L
def arco(r=22,w=7,h=34,rotto=0,f=0):        # bastoncino di zucchero
    n=2*(r+w)+4;L=strato(n,r+w+h+4);cx=n//2;cy=r+w+2;yy,xx=np.mgrid[:L.shape[0],:n];d=np.hypot(xx-cx,yy-cy);m=(d<=r+w)&(d>=r)&(yy<=cy);m|=(yy>cy)&(np.abs(np.abs(xx-cx)-(r+w/2))<=w/2);forma(L,m,ICE)
    an=np.arctan2(cy-yy,xx-cx)*r;s=np.where(yy<=cy,an,np.where(xx>cx,-(yy-cy),np.pi*r+(yy-cy)))+(d-r)*.7;met(L,m&((s//7).astype(int)%2==0),(214,34,84));met(L,m&(d<=r+1.2)&(yy<=cy)&(d>=r),(150,20,66))
    if rotto:
        p=[(0,0),(cx+rotto-8,0),(cx+rotto-3,8),(cx+rotto-9,13),(cx+rotto-2,20),(cx+rotto-8,cy+2),(0,cy+10)] if rotto>0 else [(n,0),(cx+rotto+8,0),(cx+rotto+3,8),(cx+rotto+9,13),(cx+rotto+4,20),(cx+rotto+12,cy+2),(n,cy+10)]
        k=M(L);cv2.fillPoly(k,[np.int32(p)],1);L[k>0]=0;met(L,di(k>0)&(L[...,3]>0),OUT)
    return L
def lecca(col=ROS,h=16,r=10,cop=True):      # albero zuccherino
    L=strato(2*r+6,2*r+h+4);c=r+3;ret(L,c-2,2*r,c+1,2*r+h,WAS,OUT);dis(L,c,r+2,r,col,o=OUT);
    if cop:m=_d(L,c,r+2,r,r);m[r+3:]=False;forma(L,m,ICE,None);glassa_=[(c-r+1,3),(c-3,5),(c+3,2),(c+r-5,4)];[ret(L,a,r+3,a+2,r+3+q,ICE) for a,q in glassa_]
    return L
def mongolf(r=8):
    L=strato(2*r+4,2*r+14);c=r+2;m=dis(L,c,r+2,r,ICE,o=OUT);yy,xx=np.mgrid[:L.shape[0],:L.shape[1]];met(L,m&(((xx*.55+yy)//4).astype(int)%2==0),(255,94,160));ret(L,c-2,2*r+7,c+2,2*r+10,WAF,OUT);lin(L,(c-3,2*r+2),(c-2,2*r+6),OUT);lin(L,(c+3,2*r+2),(c+2,2*r+6),OUT);return L
def nuvola(w=30,c=ICE,o=OUT):
    L=strato(w+4,w//2+4);m=np.zeros(L.shape[:2],bool)
    for a,b,r in((.22,.72,.16),(.45,.45,.22),(.68,.62,.18),(.84,.78,.12)):m|=_d(L,2+a*w,2+b*w/2,r*w,r*w)
    m[2+int(w/2*.92):]=False;forma(L,m,c,o);return L
def fumo(im,x,y,t,n=16,alt=120,dr=26,r0=5,r1=17,C=((58,16,52),(92,30,72),(130,48,92)),s=0,v=.006):   # colonna di fumo che sale
    r=np.random.default_rng(s);A=[(r.uniform(-1,1),r.uniform(.8,1.2)) for _ in range(n)];Q=[]
    for i,(a,b) in enumerate(A):k=(i/n+t*v)%1;Q.append((k,x+dr*k**1.3+a*(3+10*k),y-alt*k,(r0+(r1-r0)*k)*b*min(1,k*9+.25)*(1 if k<.82 else (1-k)/.18)))
    for z,(ox,oy,f) in enumerate(((0,0,1.),(-2,-2,.72),(-3,-4,.38))):
        for k,a,b,q in Q:
            if q*f>=1:dis(im,a+ox*q/10,b+oy*q/10,q*f,C[z])
def colline(im,y,c,s,a=10,p=30,base=None):
    w=im.shape[1];r=np.random.default_rng(s);m=np.zeros(im.shape[:2],bool);x=-10
    while x<w+20:q=r.uniform(.6,1.2)*a;m|=_d(im,x,y,q*1.5,q);x+=r.uniform(.5,1.)*p
    m[y:base or y+1]=True;met(im,m,c)
def terra(im,y,s,c=SAB,sc=(238,204,156),sl=(255,240,212),n=70):
    h,w=im.shape[:2];im[y:]=c;im[y:y+1]=OUT;r=np.random.default_rng(s)
    for _ in range(n):b=int(r.integers(y+4,h));a=int(r.integers(-5,w));l=int(r.integers(4,16));im[b:b+1,max(0,a):a+l]=sc if r.random()<.7 else sl
def caramella(col=(246,140,190),col2=(240,46,130),ali=SOL):
    L=strato(24,14);pol(L,[(1,2),(7,6),(7,8),(1,12)],ali);pol(L,[(22,2),(16,6),(16,8),(22,12)],ali);m=dis(L,11.5,7,5.6,col,o=OUT);yy,xx=np.mgrid[:14,:24];met(L,m&((xx-yy)%4==0),col2);ret(L,9,3,10,4,ICE);return L
def scheggia(h=16,w=9,c=(255,196,60),hi=(255,236,150),lo=(222,136,24)):   # cristallo di caramello
    L=strato(w+4,h+4);x=2;pol(L,[(x,h),(x+1,h*.35),(x+w*.45,2),(x+w,h*.45),(x+w-1,h)],c);pol(L,[(x+w*.55,4),(x+w-1,h*.45),(x+w-2,h),(x+w*.55,h)],lo,None);lin(L,(x+2,h*.42),(x+2,h-3),hi);return L
def sasso(w=22,h=11,s=0,c=(150,66,86),hi=(196,96,112)):
    L=strato(w+4,h+4);r=np.random.default_rng(s);p=[(2,h+1),(3,h*r.uniform(.4,.7)),(w*.3,2+r.uniform(0,3)),(w*.7,2+r.uniform(0,3)),(w,h*r.uniform(.3,.6)),(w+1,h+1)];pol(L,p,c);pol(L,[(4,h*.6),(w*.3,3.5),(w*.62,3.5),(w*.4,h*.55)],hi,None);return L
def luce(im,m,c,a):                        # luce a retino/percentuale
    im[m]=np.clip(im[m].astype(np.float32)*(1-a)+np.float32(c)*a,0,255).astype(np.uint8)
def grade(im,c,a):return np.clip(im.astype(np.float32)*(1-a)+np.float32(c)*im.astype(np.float32)/255*a*1.0,0,255).astype(np.uint8)
SOLD=np.load('/tmp/fu/sol.npy');CAV=np.load('/tmp/cl/g.npy').copy();CAV[...,3]=(CAV[...,3]>127)*255
def soldato(f,passo=1.):                   # marcia: due gambe che si alzano a turno, il busto molleggia
    L=strato(118,112);S=SOLD;yy,xx=np.mgrid[:100,:112];gp=(yy>=60)&(xx<44)&~((yy<66)&(xx>38));ga=(yy>=60)&(xx>=44)&(xx<90)&(yy>=62);a=np.sin(f*2*np.pi)
    def pez(m,dx,dy):q=S.copy();q[~m]=0;posa(L,q,3+dx,10+dy)
    u,v=max(0,a),max(0,-a);pez(gp,round(5*u*passo),-round(6*u*passo));pez(ga,round(3*v*passo),-round(6*v*passo));b=-round(1.6*abs(a));c=~(gp|ga);c|=(yy>=56)&(yy<64)&(xx>21)&(xx<70);pez(c&(yy<64),1,b);return L
def _picc():                               # soldatino per i campi lunghi
    g=SOLD.astype(np.float32);k=3;h,w=99,111;a=g[:h,:w,3].reshape(h//k,k,w//k,k).mean((1,3))/255;PAL=np.float32([FE1,FE2,FE3,RUG,RUH,VIS,ROSSO,(200,196,212)]);o=strato(w//k,h//k)
    for y in range(h//k):
        for x in range(w//k):
            if a[y,x]>.45:q=g[y*k:y*k+k,x*k:x*k+k].reshape(-1,4);q=q[q[:,3]>0][:,:3];c=np.array([(np.abs(PAL-z).sum(1)).argmin() for z in q]);b=np.bincount(c,minlength=8).astype(float);b[5]*=3;b[3]*=1.25;o[y,x]=(*PAL[b.argmax()].astype(int),255)
    return o
PICC=_picc()
def picc(f):
    L=strato(41,37);S=PICC;yy,xx=np.mgrid[:33,:37];gp=(yy>=20)&(xx<15);ga=(yy>=20)&(xx>=15);a=np.sin(f*2*np.pi)
    for m,d in((gp,-2*(a>.2)),(ga,-2*(a<-.2)),(yy<21,-1*(abs(a)>.7))):q=S.copy();q[~m]=0;posa(L,q,2,3+d)
    return L
# testo nativo (Arcade In)
from giraf import GL,DP
def scrivi(im,F,t,x,y,c,k=1,o=None,cen=True):
    m=M(im);w=sum(F[a][1] if a in F else 4 for a in t)*k;x=int(x-w/2) if cen else int(x)
    for a in t:
        if a in F:
            g=np.kron(F[a][0],np.ones((k,k),np.uint8));q=m[y:y+g.shape[0],x:x+g.shape[1]];q|=g[:q.shape[0],:q.shape[1]];x+=F[a][1]*k
        else:x+=4*k
    forma(im,m,c,o);return w
