import sys,subprocess,wave
import numpy as np,cv2
_a=sys.argv[1:];sys.argv=sys.argv[:1]
sys.path.insert(0,'/tmp/lc/r')
import tex as X
D,R,GL,DP,lw=X.D,X.R,X.GL,X.DP,X.lw
T=X.T; BT=15;NB=42;N=BT*NB;BG,WHITE,TEAL=R.BG,R.WHITE,R.TEAL;PINK=(255,92,160);ORO=(252,190,60)
cv2.setNumThreads(1)
cl=np.clip; io=lambda t:(lambda t:t*t*(3-2*t))(cl(t,0,1)); eo=lambda t:1-(1-cl(t,0,1))**3
def back(t):
    t=cl(t,0,1)-1;return 1+2.4*t**3+1.4*t*t
B=lambda b:int(round(b*BT))
# ---------- texture con riduzioni pronte ----------
MIP={}
for k,t in T.items():
    t=t.copy();h,w=t.shape[:2];L=[]
    # colore anche sotto il bordo trasparente
    for i in range(6):
        q=t if i==0 else cv2.resize(t,(max(2,w>>i),max(2,h>>i)),interpolation=cv2.INTER_AREA)
        q=cv2.copyMakeBorder(q,1,1,1,1,cv2.BORDER_REPLICATE);z=q[...,3].copy();z[0]=z[-1]=0;z[:,0]=z[:,-1]=0;q[...,3]=z;L.append(q)
    MIP[k]=L
F=2637.;CXP,CYP=540,960
class Cam:
    def __init__(s,p,t):
        s.p=np.array(p,float);f=np.array(t,float)-s.p;f/=np.linalg.norm(f);r=np.cross(f,(0,0,1));r/=np.linalg.norm(r);s.M=np.stack([r,np.cross(f,r),f])
    def __call__(s,P):
        q=(np.asarray(P,float)-s.p)@s.M.T;return np.stack([F*q[...,0]/q[...,2]+CXP,F*q[...,1]/q[...,2]+CYP],-1)
def camera(tx,ty,tz,dist,pitch,yaw=0):
    a,b=np.radians(pitch),np.radians(yaw);return Cam((tx+dist*np.cos(a)*np.sin(b),ty-dist*np.cos(a)*np.cos(b),tz+dist*np.sin(a)),(tx,ty,tz))
def quad(im,tex,P,luce=1.,tinta=None,alfa=1.):
    """P: 4 punti schermo, alto-sx in senso orario"""
    P=np.asarray(P,np.float32);x0,y0=np.floor(P.min(0)).astype(int);x1,y1=np.ceil(P.max(0)).astype(int)+1
    x0,y0,x1,y1=max(0,x0),max(0,y0),min(1080,x1),min(1920,y1)
    if x1-x0<2 or y1-y0<2:return
    L=MIP[tex];w=L[0].shape[1];lato=max(np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[2]-P[3]),1);h=L[0].shape[0];la=max(np.linalg.norm(P[3]-P[0]),np.linalg.norm(P[2]-P[1]),1)
    i=int(cl(np.floor(np.log2(max(1,min(w/lato,h/la)))+.35),0,5));t=L[i];hh,ww=t.shape[:2]
    S=np.array([[.5,.5],[ww-1.5,.5],[ww-1.5,hh-1.5],[.5,hh-1.5]],np.float32)
    H=cv2.getPerspectiveTransform(S,P-np.array([x0,y0],np.float32))
    o=cv2.warpPerspective(t,H,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    a=o[...,3:].astype(np.uint16);c=o[...,:3]
    if alfa<1:a=(a*alfa).astype(np.uint16)
    if tinta is not None:c=np.empty_like(c);c[:]=tinta
    elif luce!=1:c=cv2.convertScaleAbs(c,alpha=luce)
    r=im[y0:y1,x0:x1];r[:]=(c*a+r*(255-a)+127)//255
def poli(im,P,col,alfa=1.):
    P=np.asarray(P);x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-1,0);x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+2,(1080,1920))
    if x1<=x0 or y1<=y0:return
    Q=np.round((P-(x0,y0))*16).astype(np.int32);r=im[y0:y1,x0:x1]
    if alfa==1: r2=r.copy();cv2.fillPoly(r2,[Q],col,cv2.LINE_AA,4);r[:]=r2
    else:
        m=np.zeros(r.shape[:2],np.uint8);cv2.fillPoly(m,[Q],int(255*alfa),cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),3)[...,None].astype(np.uint16);r[:]=(np.array(col,np.uint16)*m+r*(255-m))//255
OMB=(6,5,22)
def giro(w,h,rag,n=5):
    if rag<=0:return np.array([(-w/2,h/2),(w/2,h/2),(w/2,-h/2),(-w/2,-h/2)])
    o=[]
    for cx,cy,a in((w/2-rag,h/2-rag,0),(-w/2+rag,h/2-rag,90),(-w/2+rag,-h/2+rag,180),(w/2-rag,-h/2+rag,270)):
        for t in np.linspace(a,a+90,n): o.append((cx+rag*np.cos(np.radians(t)),cy+rag*np.sin(np.radians(t))))
    return np.array(o)
def lastra(im,C,tex,x,y,z,w,h,ang=0,sp=2.,rag=0,bordo=(214,205,190),luce=1.,gx=0,gy=0,gz=0,retro=None,om=True):
    """pezzo piatto: gx/gy = rotazioni nell'aria (gradi) attorno agli assi del pezzo"""
    a=np.radians(ang);Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    b,c=np.radians(gx),np.radians(gy)
    Rr=Rz@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])@np.array([[np.cos(c),0,np.sin(c)],[0,1,0],[-np.sin(c),0,np.cos(c)]])@np.array([[np.cos(np.radians(gz)),-np.sin(np.radians(gz)),0],[np.sin(np.radians(gz)),np.cos(np.radians(gz)),0],[0,0,1]])
    o=np.array([x,y,z]);G=giro(w,h,rag);g3=lambda q,k:np.c_[q,np.full(len(q),k)]@Rr.T+o
    if om:
        s=g3(G,0);s=np.c_[s[:,0]+s[:,2]*.35+1.2,s[:,1]-s[:,2]*.3-1.6,np.zeros(len(s))];poli(im,C(s),OMB,.55/(1+z/140))
    q=np.array([(-w/2,h/2),(w/2,h/2),(w/2,-h/2),(-w/2,-h/2)])
    nrm=Rr@np.array([0,0,1.]);su=np.dot(C.p-o,nrm)>0
    if sp>0:
        p=np.r_[C(g3(G,0)),C(g3(G,sp))].astype(np.float32);poli(im,cv2.convexHull(p)[:,0],bordo)
    if su: quad(im,tex,C(g3(q,sp)),luce)
    else: quad(im,retro or tex,C(g3(q*[-1,1],0)),luce)   # retro visto dal davanti
def standee(im,C,x,y,z,alt=66,yaw=0,incl=0,schiac=1.):
    t=T['lord'];w=alt*t.shape[1]/t.shape[0]*(2-schiac);alt=alt*schiac
    a=np.radians(yaw);u=np.array([np.cos(a),np.sin(a),0]);n=np.array([np.sin(a),-np.cos(a),0]);i=np.radians(incl)
    up=np.array([0,0,1])*np.cos(i)+u*np.sin(i);u2=u*np.cos(i)-np.array([0,0,1])*np.sin(i)
    o=np.array([x,y,z+4.5]);bz=z+0
    # ombra della sagoma sul tavolo
    d=np.array([.55,.42,0]);b0,b1=o-u2*w/2,o+u2*w/2;g=lambda p:np.array([p[0]+d[0]*p[2],p[1]+d[1]*p[2],SUOLO])
    quad(im,'lord',C([g(b0+up*alt),g(b1+up*alt),g(b1),g(b0)]),tinta=OMB,alfa=.42)
    # basetta di plastica
    bc=(x,y);W=w*.62
    lastra(im,C,'mat',x,y,bz,W,24,yaw,3.2,11.9,(16,17,44),om=True) if False else base(im,C,x,y,bz,W,yaw)
    for k in range(4): 
        q=o-n*(1.8-k*.6);quad(im,'lord',C([q-u2*w/2+up*alt,q+u2*w/2+up*alt,q+u2*w/2,q-u2*w/2]),tinta=(190,172,150))
    q=o+n*.6;quad(im,'lord',C([q-u2*w/2+up*alt,q+u2*w/2+up*alt,q+u2*w/2,q-u2*w/2]))
    # labbro della basetta davanti alla sagoma
    lab=[q+n*1.4+u*s*W*.36+np.array([0,0,1])*k for s,k in((-1,-1),(1,-1),(1,4),(-1,4))];poli(im,C(lab),(52,56,112))
SUOLO=2.
def base(im,C,x,y,z,W,yaw):
    a=np.radians(yaw);Rz=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);G=giro(W,22,10.9,7)@Rz.T+(x,y)
    s=np.c_[G[:,0]+(z-SUOLO)*.55+1.5,G[:,1]-(z-SUOLO)*.1-1.5,np.full(len(G),SUOLO)];poli(im,C(s),OMB,.5)
    p=lambda k,e=1:C(np.c_[(G-(x,y))*e+(x,y),np.full(len(G),z+k)])
    poli(im,cv2.convexHull(np.r_[p(0),p(3)].astype(np.float32))[:,0],(24,26,64));poli(im,p(3),(46,50,104));poli(im,p(3,.86),(36,39,88))
def rot(v,a):
    n=np.linalg.norm(v);v=np.array(v)/n;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);a=np.radians(a);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
FAC=[((0,0,1),(1,0,0)),((0,-1,0),(1,0,0)),((1,0,0),(0,1,0)),((-1,0,0),(0,-1,0)),((0,1,0),(-1,0,0)),((0,0,-1),(1,0,0))]
def dado(im,C,x,y,h,Rm,facce,s=19.):
    V=np.array([(a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)])*s/2@Rm.T;cz=h-V[:,2].min();o=np.array([x,y,cz])
    sh=V+o;sh=np.c_[sh[:,0]+sh[:,2]*.3,sh[:,1]-sh[:,2]*.25,np.zeros(8)];poli(im,cv2.convexHull(C(sh).astype(np.float32))[:,0],OMB,.5/(1+h/90))
    for (n,u),f in zip(FAC,facce):
        n,u=Rm@np.array(n,float),Rm@np.array(u,float);v=np.cross(n,u);c=o+n*s/2
        if np.dot(C.p-c,n)<=0:continue
        l=.72+.28*max(0,n@np.array([-.35,-.35,.87]))
        quad(im,'f_'+f,C([c-u*s/2+v*s/2,c+u*s/2+v*s/2,c+u*s/2-v*s/2,c-u*s/2-v*s/2]),l)
# ---------- posizioni ----------
PORT,GROT=(-97,112),(0,112);SPADA=(-54,-213,3);NEM=(54,-213,-3);MAZZO=(-97,212)
TA,TB,TC,TD,TE,TF=0,B(5),B(13),B(17),B(23),B(35)   # inizio scene
KEY=[ # frame, tx,ty,tz, dist, pitch, yaw
 (0,-97,112,24,470,26,-16),(TB-6,-97,112,30,405,24,-6),(TB+14,0,-52,0,585,72,0),(B(8),0,-52,0,575,72,0),(B(8)+14,-38,-92,0,330,62,0),(TC-8,-34,-96,0,322,62,0),
 (TC+10,-54,-206,0,372,60,-5),(TD-8,-54,-206,0,352,58,4),(TD+14,-48,108,18,520,34,-4),(B(20),-30,112,18,500,33,4),(B(20)+16,24,-150,0,640,60,0),(TE-6,30,-200,0,372,60,0),
 (TE+12,3,-232,0,545,57,0),(B(33),3,-232,0,528,56,0),(B(34),3,-228,6,526,54,0),(TF+22,6,-176,26,640,33,-9),(N,10,-180,28,585,31,9)]
def cam(f):
    for (a,*p),(b,*q) in zip(KEY,KEY[1:]):
        if f<=b:
            t=io((f-a)/(b-a)) if b-a<40 else (f-a)/(b-a);return camera(*[x+(y-x)*t for x,y in zip(p,q)])
    return camera(*KEY[-1][1:])
def salto(f,a,d,h):  # 0 se fuori
    t=(f-a)/d;return 4*h*t*(1-t) if 0<t<1 else 0
rg=np.random.default_rng(11)
LAN=B(26);DIF=B(29.5);KO=B(31)       # lancio attacco, lancio difesa, sconfitta
class Lancio:
    def __init__(s,f0,x,y,da,facce,yaw):
        s.f0,s.x,s.y,s.da,s.facce=f0,x,y,da,facce;s.fin=rot((0,0,1),yaw);s.ax=np.array([rg.uniform(-.5,.5)-1,rg.uniform(-.8,.8),rg.uniform(-.4,.4)]);s.g=rg.uniform(620,820)
    def draw(s,im,C,f):
        t=(f-s.f0)/30
        if t<0:return
        p=eo(t/.95);h=0
        for a,b,k in((0,.34,46),(.34,.62,17),(.62,.8,5)):
            if a<=t<b:h=4*k*((t-a)/(b-a))*(1-(t-a)/(b-a))
        if t<.17:h=max(h,46-20*t)
        dado(im,C,s.da[0]+(s.x-s.da[0])*p,s.da[1]+(s.y-s.da[1])*p,h,rot(s.ax,s.g*(1-eo(t/.9)))@s.fin,s.facce)
F_=lambda su,*al:(su,)+al
ATT=[Lancio(LAN+i*2,x,y,(-150+i*8,-420),F_(*fc),yw) for i,(x,y,fc,yw) in enumerate(((-78,-300,'s d m k s sh'.split(),9),(-36,-309,'sh s k m d s'.split(),-12),(6,-298,'s m d sh k s'.split(),5),(48,-310,'m s sh d s k'.split(),-7)))]
DEF=Lancio(DIF,81,-296,(200,-400),'k s d m sh s'.split(),10)
PV=[(-88,-147),(-70,-147),(-52,-147)];MA=[(-30,-147),(-12,-147)];PN=[(37,-147),(55,-147),(73,-147)]
def token(im,C,k,x,y,z=0,g=0):lastra(im,C,k,x,y,z,15,15,0,2,7.4,(196,188,178),gy=g)
def cala(f,f0,d=9,h=70):
    if f<f0:return None
    return h*(1-min(1,(f-f0)/d))**2 if f<f0+d else salto(f,f0+d,5,4)
BAG=(110,-330)
def scena(f):
    im=np.empty((1920,1080,3),np.uint8);im[:]=BG
    for i,(x,y,t,u) in enumerate(D.stelle):
        R.stella(im,x,y,{'g':'S','S':'g','m':'s'}.get(t,t) if (f+i*23)%90<12 else t,u,TEAL if t=='S' else WHITE)
    C=cam(f)
    if KO<=f<KO+9: s=(KO+9-f)*.35;C.p=C.p+np.array([s*(-1)**f,0,s*.4*(-1)**(f//2)])
    if B(2)<=f<B(2)+6: C.p=C.p+np.array([0,0,(B(2)+6-f)*.5*(-1)**f])
    lastra(im,C,'mat',-8,-46,-3,330,650,0,3,8,(18,20,58),om=False)
    for k,x,y,a in(('bosco',97,212,0),('torre',0,212,0),('portale',*PORT,-1),('grotta',*GROT,1)): lastra(im,C,k,x,y,0,88,88,a,2,3.4)
    # mazzo incontri
    for i in range(8): lastra(im,C,'dorso',*MAZZO,i*1.3,63,88,-2+[0,.8,-.6,.4,-.9,.5,-.3,0][i],1.3,3.2,(205,200,196) if i%2 else (232,228,222),om=i==0)
    # standee: atterra sul portale, poi salta sulla grotta
    j=B(18);t=io((f-j)/16);sx=PORT[0]+(GROT[0]-PORT[0])*t;sy=PORT[1]-6;L=B(2)
    lz=2+(150*(1-(f/L))**1.6 if f<L else salto(f,L,7,7))+salto(f,j,16,38);sc=1.
    for q in(L,j+16): 
        if q<=f<q+6:sc=[.84,.8,.88,1.05,1.06,1.02][f-q]
    J2=B(33.6);fin=f>=J2
    if fin:
        k=(f-J2)/14;sx,sy=52,-212;lz=170*(1-min(1,k))**1.7+salto(f,J2+14,7,8)
        sc=[.84,.8,.88,1.05,1.06,1.02][f-J2-14] if J2+14<=f<J2+20 else 1.
        if f>=B(38): lz+=salto((f-B(38))%30,0,12,9)
    # scheda
    if f>=TB-4:
        p=eo((f-TB+4)/18);lastra(im,C,'scheda',0,-52-420*(1-p),10*(1-p),200,143.7,-9*(1-p),1.6,3.5)
    if not fin: standee(im,C,sx,sy,lz,yaw=(1-min(1,f/L))*50 if f<L else 0,incl=np.sin(t*np.pi)*10,schiac=sc)
    # segnalini vita e mana
    for i,(x,y) in enumerate(PV):
        z=cala(f,B(9)+i*5)
        if z is None:continue
        if i==2 and f>=B(24.5):   # Glucose Plus: spende 1 vita, la spada la restituisce
            a=io((f-B(24.5))/12);b=io((f-B(32.5))/14);q=a-b;x+=-190*q;y+=-60*q;z=salto(f,B(24.5),12,30)+salto(f,B(32.5),14,45)
        token(im,C,'cuore',x,y,z)
    for i,(x,y) in enumerate(MA):
        z=cala(f,B(10)+3+i*5)
        if z is not None:token(im,C,'mana',x,y,z)
    # spada
    if f>=TC-2:
        p=eo((f-TC+2)/17);lastra(im,C,'spada',SPADA[0]-160*(1-p),SPADA[1]-150*(1-p),75*(1-p)**1.5,63,88,SPADA[2]+70*(1-p),.7,3.2,(225,228,235))
    # carta nemico: dal mazzo, si gira
    f0=B(20)
    if f>=f0:
        t=(f-f0)/26;p=io(t);x=MAZZO[0]+(NEM[0]-MAZZO[0])*p;y=MAZZO[1]+(NEM[1]-MAZZO[1])*p;z=11*(1-p)+4*85*max(0,min(1,t))*(1-max(0,min(1,t)));g=180*(1-io((t-.25)/.6))
        an=NEM[2];gx=0
        if f>=KO:
            q=(f-KO)/30
            if q<.3: x+=3*(-1)**f
            else:
                e=(q-.3);x+=330*e;y+=60*e;z+=160*e-60*e*e;an-=200*e;gx=140*e
        if z<400 and f<KO+50: lastra(im,C,'nemico',x,y,z,63,88,an,.7,3.2,(60,20,26),gy=g,gx=gx,retro='dorso')
        for i,(x,y) in enumerate(PN):
            z=cala(f,B(22)+i*4)
            if z is None:continue
            e=f-(KO+i*5)
            if e>=0:
                e/=30;x+=(120+60*i)*e;y+=(-60+90*i)*e;z=190*e-330*e*e
                if z<-5:continue
            token(im,C,'cuore',x,y,max(0,z),360*max(0,e) if f>=KO+i*5 else 0)
    if fin:
        global SUOLO
        SUOLO=0.;standee(im,C,sx,sy,lz,yaw=-4,alt=78);SUOLO=2.
    for d in ATT+[DEF]:
        d.draw(im,C,f)
    # colpi
    for i in range(3):
        a=KO+i*5
        if a<=f<a+9:
            p0=np.array([570+i*75,650+i*35]);k=(f-a)/9;L_=520;u=np.array([.72,.69]);s=p0+u*L_*max(0,k*1.6-.6);e=p0+u*L_*min(1,k*1.8);n=np.array([-.69,.72])*(26*(1-k))
            poli(im,np.array([s,(s+e)/2+n,e,(s+e)/2-n]),(255,150,200));poli(im,np.array([s,(s+e)/2+n*.5,e,(s+e)/2-n*.5]),(255,255,255))
    if B(32.5)+14<=f<TF:
        k=(f-B(32.5)-14)
        if k<20:
            c=C([[PV[2][0],PV[2][1],6]])[0]
            for a in range(8):
                r=30+k*7;x,y=int(c[0]+r*np.cos(a*np.pi/4))//6*6,int(c[1]+r*np.sin(a*np.pi/4))//6*6;R.stella(im,min(1050,max(24,x)),y,'m',6,ORO)
    # polvere all'atterraggio
    for q,(px,py) in((L,PORT),(j+16,GROT),(J2+14,(52,-204))):
        if q<=f<q+12:
            for a in range(10):
                r=20+(f-q)*3.2;P=C([[px+r*np.cos(a*.628),py-8+r*.7*np.sin(a*.628),3+2*np.sin(a*9)]])[0].astype(int)//8*8;s=max(4,18-(f-q)*1.2);cv2.rectangle(im,tuple(int(v) for v in P),tuple(int(v+s) for v in P),(255,226,180),-1)
    return im,C
# ---------- testi ----------
def velo(im,y0,y1,su):
    # sfuma il tavolo nel colore di fondo dietro i testi
    h=y1-y0;a=np.linspace(1,0,h) if su else np.linspace(0,1,h);a=(np.minimum(1,a*(3.2 if su else 3.6))*(250 if su else 240)).astype(np.uint16)[:,None,None];r=im[y0:y1];r[:]=(np.array(BG,np.uint16)*a+r*(255-a))//255
def ct(im,Fo,t,y,k,col,n=None):
    while lw(Fo,t,k)>960:k-=1
    x=540-lw(Fo,t,k)//2;[D.scrivi(im,Fo,t,x+u,y+v,k,(26,8,40),n) for u,v in((k//2+2,k//2+2),(3,0),(-3,0),(0,-3),(0,3))];D.scrivi(im,Fo,t,x,y,k,col,n)
def rigacuori(im,parti,y,k,col,f,t0,s=52):
    # testo DePixel con icone in mezzo
    if f<t0:return
    w=0
    for p in parti: w+=s+10 if p[0]=='#' else lw(DP,p,k)+k
    x=540-w//2
    for p in parti:
        if p[0]=='#': X.icona(im,X.P+f'marsylvania/icons/{p[1:]}.png',int(x)+4,y-(s-7*k)//2,s);x+=s+10
        else: D.scrivi(im,DP,p,int(x),y,k,col);x+=lw(DP,p,k)+k
SC=[ # inizio, fine, titolo, colore, dimensione
 (B(.5),B(2),[('MEET',WHITE,10)]),(B(2),TB,[('MEET',WHITE,8),('LORD CARAMEL',PINK,14)]),
 (TB+6,B(8),[('CHARACTER SHEET',WHITE,10)]),(B(8)+6,TC,[('A TRUE FIGHTER',WHITE,10)]),
 (TC+4,TD,[('SUGAR SWORD',TEAL,13)]),(TD+4,B(20),[('EXPLORE THE PLANET',WHITE,8)]),(B(20)+4,B(21.6),[('ENCOUNTER!',R.RED,13)]),(B(21.6),TE,[('WORMALIEN',(255,70,70),14)]),
 (TE+4,LAN,[('GLUCOSE PLUS',PINK,12)]),(LAN,DIF,[('ATTACK!',WHITE,14)]),(DIF,KO,[('ENEMY DEFENSE',WHITE,11)]),(KO+4,TF+6,[('SWEET VICTORY!',PINK,11)]),
 (TF+14,N,[('LORD CARAMEL',PINK,14),('READY TO PLAY',WHITE,8)])]
def frame(f):
    im,C=scena(f)
    velo(im,0,640,True);velo(im,1370,1920,False)
    logo=D.logo;a=logo[...,3:];y,x=176,(1080-logo.shape[1])//2;q=im[y:y+logo.shape[0],x:x+logo.shape[1]].astype(np.uint16);q[:]=(np.array(BG))*1 if False else q;im[y:y+logo.shape[0],x:x+logo.shape[1]]=(logo[...,:3]*a+q*(255-a))//255
    for a,b,r in SC:
        if a<=f<b:
            y=330
            for i,(t,c,k) in enumerate(r):
                if a==B(2) and i==0: n=None
                else: n=int((f-a)/1.0)+1
                ct(im,GL,t,y,k,c,n);y+=5*k+34
    Y=1500;g=lambda s,e:s<=f<e
    if g(B(2)+10,TB): ct(im,DP,'WARRIOR OF THE CANDY TRIBE',Y,6,WHITE,int((f-B(2)-10)/.6)+1)
    if g(TB+14,B(8)): ct(im,DP,'EVERY DREAMSPACER HAS ONE',Y,6,WHITE,int((f-TB-14)/.6)+1)
    if g(B(8)+12,TC): rigacuori(im,['#life','3   ','#mana','2   ','#attack','3   ','#defense','2'],Y,8,WHITE,f,B(8)+12,64)
    if g(TC+12,TD): rigacuori(im,['HIT AN ENEMY: ','#life','+1'],Y,7,WHITE,f,TC+12,60)
    if g(TD+12,B(20)): ct(im,DP,'MOVE FROM TILE TO TILE',Y,6,WHITE,int((f-TD-12)/.6)+1)
    if g(B(21.6)+6,TE): ct(im,DP,'ONE BITE RUINS YOUR DAY',Y,6,WHITE,int((f-B(21.6)-6)/.6)+1)
    if g(TE+10,LAN): rigacuori(im,['SPEND 1','#life',' GET +1','#attack'],Y,7,WHITE,f,TE+10,60)
    if g(LAN+4,DIF):
        if f<LAN+40: rigacuori(im,['3 + 1 DICE'],Y,7,WHITE,f,LAN+4)
        else: 
            n=min(3,(f-LAN-40)//6+1);p=[]
            for i in range(n):p+=['#attack']
            rigacuori(im,p+[' %d HIT%s!'%(n,'S' if n>1 else '')],Y,9,ORO if n==3 else WHITE,f,0,76)
    if g(DIF+4,KO): rigacuori(im,['THE ENEMY ROLLS...'],Y,6,WHITE,f,0) if f<DIF+30 else rigacuori(im,['#skull',' NO BLOCK!'],Y,8,ORO,f,0,72)
    if g(B(32.5)+8,TF+6): rigacuori(im,['SUGAR SWORD: ','#life','+1'],Y,7,WHITE,f,0,60)
    if f>=TF+30:
        ct(im,DP,'MISSION TO MARSYLVANIA',1500,7,TEAL,int((f-TF-30)/.7)+1)
    if f>=TF+52 : ct(im,DP,'WOULD HE JOIN YOUR CREW?',1580,6,WHITE,int((f-TF-52)/.7)+1)
    return im
def audio():
    sr=44100;n=int(N/30*sr);o=np.zeros(n+sr);rn=np.random.default_rng(4);b=BT/30;hz=lambda m:440*2**((m-69)/12)
    def nota(t,d,m,v=.1,du=.25,sl=0,tri=False):
        k=int(d*sr);x=np.arange(k)/sr;ph=np.cumsum(hz(m)*2**(sl*x/d/12))/sr
        y=2*np.abs(2*(ph%1)-1)-1 if tri else np.where(ph%1<du,1.,-1.)
        i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=(y*np.minimum(1,x*200)*np.exp(-x*2.6/d)*np.minimum(1,(d-x)*80)*v)[:len(o)-i]
    def rum(t,d,v,al=1.):
        k=int(d*sr);x=np.arange(k)/sr;q=max(1,int(4*al));y=np.repeat(rn.uniform(-1,1,k//q+1),q)[:k]*np.exp(-x*5/d)*v;i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=y[:len(o)-i]
    def cassa(t,v=.4):
        k=int(.16*sr);x=np.arange(k)/sr;i=int(t*sr);o[i:i+k]+=np.sin(2*np.pi*(150*np.exp(-x*22)+45)*x)*np.exp(-x*18)*v
    # marcetta da cavaliere, in fa; minore quando arriva il nemico
    A=[(53,57,60),(58,62,65),(55,58,62),(60,64,67)];M=[(50,53,57),(58,62,65),(55,58,62),(57,61,64)]
    m1=[77,72,77,81, 84,None,81,77, 82,81,79,77, 79,None,74,None, 82,79,74,79, 82,None,86,82, 84,82,79,76, 77,79,81,None]
    m2=[74,None,74,77, 76,74,73,None, 74,77,82,81, 79,77,74,None, 79,None,79,82, 81,79,77,74, 73,76,81,79, 77,76,73,None]
    for q in range(NB-1):
        t=q*b;mi=B(20)<=q*BT<KO;c=(M if mi else A)[(q//4)%4]
        nota(t,b*.9,c[0]-12,.2,tri=True);nota(t+b/2,b*.45,c[2]-12,.13,tri=True)
        for j in range(4):nota(t+j*b/4,b/4,c[j%3]+12,.03,.125)
        if q>=2:
            cassa(t) if q%2==0 else rum(t,.13,.15)
            rum(t+b/2,.04,.05,.3)
            for j in range(2):
                m=(m2 if mi else m1)[(q*2+j)%32]
                if m:nota(t+j*b/2,b/2*.95,m,.07,.5 if mi else .25)
    F=lambda f:f/30
    def tonfo(f,v=.3):cassa(F(f),v);rum(F(f),.09,v*.6,2)
    for i in range(6):nota(F(i*4+4),.09,96-i*5,.03,.5)
    tonfo(B(2),.55);tonfo(B(18)+16,.45);tonfo(B(33.6)+14,.55);nota(F(B(18)),.22,67,.05,.5,14)
    for f in(TB,TC,B(20)):rum(F(f),.3,.14,3)
    for f in[B(9)+9+i*5 for i in range(3)]+[B(10)+12+i*5 for i in range(2)]+[B(22)+9+i*4 for i in range(3)]:rum(F(f),.03,.2,.6);nota(F(f),.05,91,.045,.5)
    for i,m in enumerate((50,49,48,44)):nota(F(B(21.6)+i*3),.12,m,.1,.5)
    for i,m in enumerate((72,76,79,84)):nota(F(B(24.5)+i*2),.09,m,.06,.5)
    for d in ATT+[DEF]:
        for h in(.34,.62,.8):rum(F(d.f0)+h,.035,.3*(1-h*.6),1.6);rum(F(d.f0)+h+.03,.02,.12,.8)
    for i in range(3):nota(F(LAN+40+i*6),.12,79+i*4,.08,.5);rum(F(KO+i*5),.12,.32,1);nota(F(KO+i*5),.14,88,.07,.5,-24)
    for i,m in enumerate((84,89,93,96)):nota(F(B(32.5)+14)+i*.06,.16,m,.065,.5)
    for i,m in enumerate((65,69,72,77,81,84)):nota((NB-1)*b+i*.05,.5-.04*i,m,.06,.25)
    o=o[:n];o[-int(.12*sr):]*=np.linspace(1,0,int(.12*sr));o=np.tanh(o*1.25);o*=.8/np.abs(o).max()
    with wave.open('a.wav','wb') as W_:W_.setnchannels(1);W_.setsampwidth(2);W_.setframerate(sr);W_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if _a[0]=='a':audio();sys.exit()
    if _a[0]=='t':
        L=[int(x) for x in _a[1].split(',')];s=float(_a[2]) if len(_a)>2 else .3;n=int(_a[3]) if len(_a)>3 else 6
        fr=[cv2.resize(frame(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in L]
        while len(fr)%n:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+n],1) for i in range(0,len(fr),n)])[...,::-1]);sys.exit()
    a,b,o=int(_a[1]),int(_a[2]),_a[3]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for n in range(a,b):p.stdin.write(frame(n).tobytes())
    p.stdin.close();sys.exit(p.wait())
