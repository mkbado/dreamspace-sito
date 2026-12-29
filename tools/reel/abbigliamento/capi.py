# Cartamodelli (cm), stampe e simulazione della stoffa. python3 capi.py tee|hoodie fronte|retro
import numpy as np,cv2,sys
from scipy.spatial import Delaunay
I='/home/claude/dreamspace-sito/public/img/marsylvania/'
def bez(p,q,r,n=16):t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.array(p)+2*t*(1-t)*np.array(q)+t*t*np.array(r)
def lin(p,q,n=8):t=np.linspace(0,1,n)[:,None];return np.array(p)*(1-t)+np.array(q)*t
def mezzo(P):P=np.concatenate(P).astype(float);k=np.r_[True,np.abs(np.diff(P,axis=0)).sum(1)>1e-6];return P[k]
def chiudi(d):s=d[::-1].copy();s[:,0]*=-1;return np.concatenate([d,s])       # specchia la meta' destra
def tee(lato):
    col=bez((0,25.6),(7.2,25.6),(9.3,35.2)) if lato=='fronte' else bez((0,32.8),(6.5,32.8),(9.3,35.2))
    d=mezzo([col,lin((9.3,35.2),(24,31)),bez((24,31),(27,30),(29.5,27)),lin((29.5,27),(46.5,12.5)),lin((46.5,12.5),(37.5,1.5)),lin((37.5,1.5),(27,11.5)),bez((27,11.5),(26,4),(26.2,-36)),lin((26.2,-36),(0,-36.4))])
    return dict(out=chiudi(d),buco=None,col=col,giro=bez((24,31),(21.5,20),(27,11.5)),polso=((46.5,12.5),(37.5,1.5)),orlo=-36.2,spalla=((9.3,35.2),(24,31)))
def hoodie(lato):
    # corpo, maniche distese in basso, cappuccio aperto verso l'alto
    d=mezzo([bez((0,64),(13,64),(16.2,53)),bez((16.2,53),(18,43),(12.5,34)),lin((12.5,34),(25,30.5)),bez((25,30.5),(30,29),(33,23)),bez((33,23),(41,5),(48.5,-22)),lin((48.5,-22),(50,-29)),lin((50,-29),(41.8,-31)),lin((41.8,-31),(38.5,-24)),bez((38.5,-24),(35,-8),(29.6,6)),bez((29.6,6),(29.2,-10),(29.5,-30)),bez((29.5,-30),(28.5,-33),(27.5,-37)),lin((27.5,-37),(0,-37.4))])
    b=None
    if lato=='fronte':b=chiudi(mezzo([bez((0,57),(8.6,57),(10.2,49)),bez((10.2,49),(11,40),(0,27.5))]))
    return dict(out=chiudi(d),buco=b,giro=bez((25,30.5),(23,18),(29.6,6)),polso=((48.5,-22),(38.5,-24)),orlo=-31)
def dentro(P,x):
    return cv2.pointPolygonTest(P.astype(np.float32).reshape(-1,1,2),(float(x[0]),float(x[1])),True)
def rada(P,s):              # ricampiona il contorno a passo costante
    Q=np.vstack([P,P[:1]]);L=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];n=int(L[-1]/s);t=np.linspace(0,L[-1],n,endpoint=False);return np.c_[np.interp(t,L,Q[:,0]),np.interp(t,L,Q[:,1])]
# ---------- texture: colore e rilievo, 30 px per cm
K=30
class Tela:
    def __init__(s,x0,x1,y0,y1,c):s.b=(x0,x1,y0,y1);s.w,s.h=int((x1-x0)*K),int((y1-y0)*K);s.c=np.empty((s.h,s.w,3),np.float32);s.c[:]=c;s.z=np.full((s.h,s.w),128,np.float32)
    def p(s,P):P=np.atleast_2d(P);return np.c_[(P[:,0]-s.b[0])*K,(s.b[3]-P[:,1])*K]
    def linea(s,P,w,dz,spec=False,tratt=None):         # solco o impuntura
        for sg in((1,-1) if spec else (1,)):
            Q=np.array(P,float)*[sg,1]
            if tratt:
                R_=np.vstack(Q);L=np.r_[0,np.cumsum(np.hypot(*np.diff(R_,axis=0).T))];t=np.arange(0,L[-1],tratt)
                for a in t:
                    q=[[np.interp(b,L,R_[:,0]),np.interp(b,L,R_[:,1])] for b in(a,a+tratt*.62)];q=s.p(q);m=np.zeros((s.h,s.w),np.uint8) if 0 else None
                    cv2.line(s.imp,tuple(int(v) for v in q[0]),tuple(int(v) for v in q[1]),255,2,cv2.LINE_AA)
            else:cv2.polylines(s.sol,[np.int32(s.p(Q)*8)],False,int(dz),int(w*K),cv2.LINE_AA,3)
    def fascia(s,A,B,w,passo=.34):       # costina a coste lungo AB, larga w verso l'interno
        for sg in(1,-1):
            a,b=np.array(A)*[sg,1],np.array(B)*[sg,1];u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]])*w
            yy,xx=np.mgrid[0:s.h,0:s.w].astype(np.float32);X=xx/K+s.b[0]-a[0];Y=s.b[3]-yy/K-a[1];t=X*u[0]+Y*u[1];d=np.abs(X*n[0]+Y*n[1])/w
            m=(d<w)&(t>-3)&(t<np.hypot(*(b-a))+3);s.z[m]+=22*np.sin(t[m]*2*np.pi/passo);s.ribm|=m
    def stampa(s,a,cx,cy,w,al=.965):      # a RGBA; centro in cm, larghezza in cm
        W_=int(w*K);H_=int(a.shape[0]*W_/a.shape[1]);a=cv2.resize(a,(W_,H_),interpolation=cv2.INTER_AREA if W_<a.shape[1] else cv2.INTER_NEAREST).astype(np.float32);x=int((cx-s.b[0])*K-W_/2);y=int((s.b[3]-cy)*K-H_/2);m=a[...,3:]/255*al;z=s.c[y:y+H_,x:x+W_];z[:]=z*(1-m)+a[...,:3]*m;s.st[y:y+H_,x:x+W_]=np.maximum(s.st[y:y+H_,x:x+W_],m[...,0])
def spr(n,alto=None):
    a=cv2.cvtColor(cv2.imread(I+n,-1),cv2.COLOR_BGRA2RGBA)[4::8,4::8];y,x=np.nonzero(a[...,3]>127);a=a[y.min():y.max()+1,x.min():x.max()+1].copy();a[...,3]=(a[...,3]>127)*255;return a
def su(a,k):return np.repeat(np.repeat(a,k,0),k,1)
def logo(n,col=None):
    import cairosvg,io;from PIL import Image
    a=np.array(Image.open(io.BytesIO(cairosvg.svg2png(url=f'/home/claude/dreamspace-sito/public/img/logo/{n}.svg',output_width=1600))).convert('RGBA'))
    if col is not None:a[...,:3]=col
    return a
def squadra():
    L=[spr(f'sprite-{n}.webp') for n in('alligactor','prof-giraf','lord-caramel','chat-blob','queen-illuminati','venusian-ronin')]
    hh=max(a.shape[0] for a in L);g=5;w=sum(a.shape[1] for a in L)+g*5;o=np.zeros((hh,w,4),np.uint8);x=0
    for a in L:o[hh-a.shape[0]:,x:x+a.shape[1]]=a;x+=a.shape[1]+g
    return su(o,8)
def stellina(t,u,c):
    r={'g':2,'m':1,'S':2,'s':1}[t];n=9;o=np.zeros((n,n,4),np.uint8);q=n//2
    C=[(d,0) for d in range(-r,r+1)]+[(0,d) for d in range(-r,r+1)]
    if t in'sS':C+=[(a*(r+2),0) for a in(1,-1)]+[(0,a*(r+2)) for a in(1,-1)]
    for a,b in C:o[q+b,q+a]=(*c,255)
    return su(o,24)
VIOLA=(52,36,104);TUR=(77,224,208)
def tela(capo,lato):
    G=(tee if capo=='tee' else hoodie)(lato);B=(-52,52,-42,42) if capo=='tee' else (-56,56,-44,68);s=Tela(*B,(214,222,235) if capo=='tee' else (36,37,72));s.sol=np.full((s.h,s.w),128,np.uint8);s.imp=np.zeros((s.h,s.w),np.uint8);s.ribm=np.zeros((s.h,s.w),bool);s.st=np.zeros((s.h,s.w),np.float32)
    f=lato=='fronte'
    s.linea(G['giro'],.16,60,True)
    if capo=='tee':
        c=G['col'];s.linea(np.vstack([c[::-1]*[-1,1],c]),.01,128)
        # collo a costine: fascia di 2 cm seguendo il bordo
        n=np.gradient(c,axis=0);n=np.c_[n[:,1],-n[:,0]]/np.hypot(*n.T)[:,None];ci=c+n*2.0;full=np.vstack([ci[::-1]*[-1,1],ci]);s.linea(full,.13,50);s.linea(c+n*2.35,.0,0,True,.32)
        yy,xx=np.mgrid[0:s.h,0:s.w].astype(np.float32);d=cv2.distanceTransform(255-cv2.polylines(np.zeros((s.h,s.w),np.uint8),[np.int32(s.p(np.vstack([c[::-1]*[-1,1],c])))],False,255,1),cv2.DIST_L2,5)/K;m=d<2.0;an=np.arctan2(s.b[3]-yy/K-44,xx/K+s.b[0]);s.z[m]+=20*np.sin(an[m]*150);s.ribm|=m
        a,b=map(np.array,G['polso']);v=np.array([-.76,.65])*2.2
        for q in(2.2,1.85):s.linea([a+[-q*.76,-q*.62],b+[-q*.70,q*.68-.0]],.0,0,True,.30)
        for q in(2.3,1.95):s.linea([(-27,G['orlo']+q),(27,G['orlo']+q)],.0,0,False,.30)
        if not f:s.linea([(-9.3,35.2),(-24,31)],.01,128)
    else:
        a,b=G['polso'];s.fascia((-29.5,-37.4),(0,-37.4),6.4);s.linea([(-29.6,-31),(29.6,-31)],.2,40)
        # polsini
        s.fascia((50,-29),(41.8,-31),7.);s.linea([(48.5,-22),(38.5,-24)],.2,40,True)
        nk=bez((0,27.2),(8,28),(12.5,34)) if f else bez((0,31.2),(8,31.4),(12.5,34));s.linea(np.vstack([nk[::-1]*[-1,1],nk]),.2,45);s.linea(nk-[0,.55],.0,0,True,.34)
        if f:
            b_=G['buco'];s.linea(b_[:len(b_)//2]*1.0,.0,0) if 0 else None
            C=rada(b_,.4);ce=C.mean(0);o=ce+(C-ce)*1.16;o=np.roll(o,-np.argmin(o[:,1]),0);o=o[(o[:,1]>31.5)];s.linea(o,.0,0,False,.34)
        else:s.linea([(0,64),(0,31.2)],.18,48)
        s.linea(G['giro']-[.6,0],.0,0,True,.34)
    if capo=='hoodie' and f:
        for q in(0,.6):s.linea([(8-q*.6,-12.4+0),(15.4-q,-21.4-q*.6)],.0,0,True,.34)
        s.linea([(-8,-12.9),(8,-12.9)],.0,0,False,.34)
        for q in(.45,):s.linea([(15.4-q,-21.4),(15.4-q,-30.6)],.0,0,True,.34)
    # stampe
    if capo=='tee' and f:s.stampa(logo('dreamspace-blu',VIOLA),12.6,17.2,9.4);s.stampa(squadra(),12.6,13.6,9.4)
    if capo=='tee' and not f:s.stampa(logo('dreamspace-blu',VIOLA),0,17.6,35);s.stampa(squadra(),0,7.0,34)
    if capo=='hoodie' and f:
        L=logo('dreamspace-bianco');w=27.;cy=13.2;s.stampa(L,0,cy,w);h=w*168/987
        P=spr('sprite-pixel.webp');pw=3.9;ph=pw*P.shape[0]/P.shape[1];s.stampa(su(P,16),-w/2+(850-0)/987*w,cy+h/2-.30+ph/2+CTOP*w/987*-1,pw)
    if capo=='hoodie' and not f:
        P=spr('sprite-pixel.webp');s.stampa(su(P,24),0,8.2,22.5)
        for x,y,t,d,c in((-15.5,17.5,'g',4.6,(255,255,255)),(14.6,21.5,'s',3.8,(255,255,255)),(17,11,'S',5.2,TUR),(-17,4.5,'S',4.6,TUR),(-13.6,-3.6,'m',4.,(255,255,255)),(15.6,-.5,'g',4.2,(255,255,255)),(-7.5,23.6,'m',3.4,(255,255,255)),(19,3.8,'m',3.2,(255,255,255)),(-19.8,11.5,'m',3.2,(255,255,255))):s.stampa(stellina(t,8,c),x,y,d)
        s.stampa(logo('dreamspace-bianco'),0,-12.0,31)
    z=s.z+(s.sol.astype(np.float32)-128)*.9+s.imp*.16-s.st*4;im=s.c*(1-.10*(s.sol[...,None]<120))*(1-.07*(s.imp[...,None]/255.))
    if capo=='hoodie':im+=s.imp[...,None]*.05
    cv2.imwrite(f'{capo}_{lato}_c.png',np.clip(im,0,255).astype(np.uint8)[...,::-1]);cv2.imwrite(f'{capo}_{lato}_h.png',np.clip(cv2.GaussianBlur(z,(0,0),1.3),0,255).astype(np.uint8));return s,G
CTOP=0.
if __name__=='__main__':
    for c in('tee','hoodie'):
        o=[]
        for l in('fronte','retro'):
            s,G=tela(c,l);a=s.c.copy();cv2.polylines(a,[np.int32(s.p(G['out']))],True,(255,60,60),6)
            if G['buco'] is not None:cv2.polylines(a,[np.int32(s.p(G['buco']))],True,(255,60,60),6)
            o.append(cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
        cv2.imwrite(f'v_{c}.png',np.hstack(o)[...,::-1])
