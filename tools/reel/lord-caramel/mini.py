import numpy as np,cv2,ctypes
from scipy import ndimage as nd
g=np.load('/tmp/lc/m/g.npy');H,W=g.shape[:2];rgb=g[...,:3].copy();al=g[...,3]>128
navy=(np.abs(rgb.astype(int)-(46,54,77)).sum(-1)<40)
fuori=nd.binary_dilation(np.pad(~al,1,constant_values=True),np.ones((3,3)))[1:-1,1:-1]
vis=al&~(navy&fuori)            # via il contorno esterno: in 3D ci pensa la luce
scuro=rgb.astype(int).sum(-1)<190
NX,NZ,PX,BASE=101,86,11,5;NY=H+BASE;CZ=40   # y verso il basso, z verso chi guarda
V=np.zeros((NZ,NY,NX,4),np.uint8)
def P(*p):
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(p,np.int32)],1);return m>0
def R(x0,y0,x1,y1):m=np.zeros((H,W),bool);m[y0:y1+1,x0:x1+1]=True;return m
CR,TA,RO,RS,BR=(254,248,218),(228,194,158),(172,46,70),(116,42,44),(124,56,52)
def metti(m,zb,zf,col,dietro=None):
    # le righe scure restano solo in superficie: sotto prosegue il colore vicino
    sc_=m&(col.astype(int).sum(-1)<190);sotto=col
    if sc_.any() and (m&~sc_).any():
        ix=nd.distance_transform_edt(~(m&~sc_),return_distances=False,return_indices=True);sotto=col[ix[0],ix[1]]
    for y,x in zip(*np.nonzero(m)):
        a,b=int(round(zb[y,x])),int(round(zf[y,x]))
        if b<a:continue
        V[CZ+a:CZ+b+1,y,x+PX,:3]=sotto[y,x];V[max(CZ+a,CZ+b-1):CZ+b+1,y,x+PX,:3]=col[y,x];V[CZ+a:CZ+b+1,y,x+PX,3]=255
        if dietro is not None:
            k=max(1,(b-a+1)//2);V[CZ+a:CZ+a+k,y,x+PX,:3]=dietro[y,x] if isinstance(dietro,np.ndarray) else dietro
def gonfia(m,Rr,D):
    d=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1];t=np.minimum(1,(d-.4).clip(0)/D);return Rr*np.sqrt(1-(1-t)**2)
def col(m,base):   # colori dello sprite dove la parte si vede, altrimenti il colore della parte
    c=np.empty((H,W,3),np.uint8);c[:]=base;k=m&vis;c[k]=rgb[k];return c
def parte(m,vista,c,Rr,D,base,inc=1,dietro=None,rb=None,lim=None):
    h=gonfia(m,Rr,D);hb=gonfia(m,rb if rb else Rr,D);zf=c+h-np.where(vista&vis&scuro,inc,0);metti(m,c-hb,zf,col(vista,base),dietro)
# ----- mantello: dietro a tutto, con le pieghe
man=P((23,40),(53,40),(62,58),(74,69),(78,79),(75,85),(66,84),(56,86),(46,86),(36,83),(28,81),(18,79),(9,76),(9,71),(16,60))
yy,xx=np.mgrid[0:H,0:W];piega=1.7*np.sin(xx*.62+yy*.05)*np.clip((yy-46)/26,0,1)
zc=-9-5*np.clip((yy-40)/40,0,1)+piega;cm=np.empty((H,W,3),np.uint8);cm[:]=RO;cm[piega<-.55]=(140,36,56);cm[piega<-1.2]=RS
cd=cm.copy();metti(man,zc-1.6,zc+1,cd)
capL=vis&P((22,50),(24,60),(14,72),(14,76),(22,78),(8,79),(8,68));capR=vis&P((70,66),(78,68),(78,86),(60,86),(62,82),(70,74))
capB=vis&P((28,77),(40,76),(46,84),(40,86),(28,82))
for m,z in((capL,-6),(capR,-6),(capB,-7)):metti(m,np.full((H,W),z-3.),np.full((H,W),z+1.),col(m,RO))
# ----- gambe
ls=R(13,59,29,85)&P((15,64),(24,59),(29,62),(29,86),(12,86),(12,82),(17,78),(14,72));parte(ls&(al|R(18,64,28,84)),ls,1,8,6,TA)
pie=vis&R(12,79,29,85);metti(pie,np.full((H,W),-6.),7+3*np.sqrt(((yy-78)/7).clip(0,1))-np.where(scuro,1,0),col(pie,CR))
ld=P((33,62),(46,62),(56,78),(61,84),(61,91),(46,91),(46,84),(40,79),(36,74));parte(ld,ld&~R(56,40,79,83),5,8,6,TA)
pd=vis&R(46,83,61,91);metti(pd,np.full((H,W),-1.),12+4*np.sqrt(((yy-83)/7).clip(0,1))-np.where(scuro,1,0),col(pd,CR))
# ----- busto, sciarpa, cintura, fascia
bu=P((22,40),(56,40),(54,62),(24,63));parte(bu,bu&R(20,39,42,64),0,10,8,TA,dietro=(196,160,130))
sc=vis&P((24,36),(28,40),(38,43),(44,38),(44,44),(38,48),(35,51),(29,51),(25,46));metti(sc,np.full((H,W),6.),11.5-((xx-33)/9.)**2*3-np.where(scuro,1.5,0),col(sc,RO))
ge=vis&R(29,45,33,50);metti(ge,np.full((H,W),8.),12.5-((xx-31)/4.)**2*1.5,col(ge,RO))
ci=vis&P((24,56),(43,56),(43,63),(24,63));metti(ci,np.full((H,W),5.),11-((xx-32)/10.)**2*3-np.where(scuro,1,0),col(ci,RO))
fi=vis&R(28,55,36,63);metti(fi,np.full((H,W),8.),np.full((H,W),12.5)-np.where(scuro,1,0),col(fi,RO))
fa=vis&P((27,63),(35,63),(35,75),(31,78),(29,78),(27,74));metti(fa,np.full((H,W),9.),np.full((H,W),11.)-np.where(scuro,1,0),col(fa,RO))
# ----- spallacci e braccio
s1=P((17,31),(24,29),(25,42),(17,42));parte(s1,s1,0,9,7,CR)
s2=P((45,34),(53,30),(60,30),(66,35),(68,42),(62,44),(46,44));parte(s2,s2,2,13,11,CR)
br=P((12,41),(20,40),(25,44),(24,52),(14,53),(11,48));parte(br,br,5,6,5,TA)
ma=vis&P((3,42),(12,40),(12,51),(4,51));parte(ma,ma,9,6,5,CR)
# ----- elmo e corona: rotondi davvero
el=P((25,21),(50,21),(53,24),(53,26),(51,28),(51,33),(47,38),(42,43),(33,43),(27,38),(23,34),(23,22));cx=37.5
hw=np.array([ (np.nonzero(el[y])[0].ptp()+1)/2 if el[y].any() else 1 for y in range(H)]) if hasattr(np.ndarray,'ptp') else np.array([(np.ptp(np.nonzero(el[y])[0])+1)/2 if el[y].any() else 1 for y in range(H)])
mx=np.array([np.nonzero(el[y])[0].mean() if el[y].any() else cx for y in range(H)])
u=((xx-mx[:,None])/(hw[:,None]+.6)).clip(-1,1);t=np.sqrt(1-u*u);prof=13.5*t
visiera=el&vis&scuro;occhi=vis&R(31,31,42,35)&(rgb[...,2]<110)&(rgb[...,0]>200)
zf=1+prof-np.where(visiera,2.5,0)-np.where(occhi,1.2,0);ret=np.empty((H,W,3),np.uint8);ret[:]=TA;ret[yy<27]=CR
gocce=26+((xx//4)%3)*1.6;ret[(yy>=27)&(yy<gocce)]=CR;ret[(yy>=34)&(yy<36)]=(196,160,130)
metti(el,1-prof,zf,col(el&vis,CR),ret)
for y,x in zip(*np.nonzero(occhi)):  # occhi che brillano
    z=CZ+int(round(zf[y,x]));V[z,y,x+PX,3]=254
co=al&R(24,5,49,21);ccx=36.5;Rx=12.6
colc=rgb.copy();colc[navy]=(206,120,42);colc[navy&fuori]=(255,206,20)
for y in range(5,22):
    for x in range(24,50):
        for z in range(-14,15):
            q=np.hypot((x-ccx)/Rx,z/13.2)
            if not .84<q<=1.03:continue
            # la sagoma delle punte segue l'angolo, cosi' la corona gira tutta intorno
            a=np.arctan2(z/13.2,(x-ccx)/Rx);xs=int(round(ccx+Rx*np.cos(a)));xs=min(48,max(25,xs))
            if not (vis[y,xs] or y>=17):continue
            c=colc[y,xs] if z>=0 else (colc[y,xs] if abs(xs-37)>3 or y>15 else (255,206,20))
            V[CZ+1+z,y,x+PX]=(*c,255)
gem=vis&R(34,10,39,15);metti(gem,np.full((H,W),12.),np.full((H,W),15.5)-np.where(navy,1,0),colc)
# ----- spada
la=vis&R(4,0,12,34);metti(la,7.5+0*xx,10.5-np.abs(xx-8)*.45,rgb);metti(la,7.5-(1.5-np.abs(xx-8)*.35).clip(0),8+0.*xx,rgb)
gu=vis&R(0,34,16,37);metti(gu,np.full((H,W),6.),np.full((H,W),12.),rgb);im=vis&R(6,37,10,41);metti(im,np.full((H,W),7.),np.full((H,W),11.),rgb);po=vis&R(6,51,10,55);metti(po,np.full((H,W),6.),np.full((H,W),12.),rgb)
# ----- scudo bombato
sd=al&P((42,45),(50,43),(56,41),(64,42),(74,45),(75,57),(73,63),(70,71),(62,80),(56,83),(50,78),(45,70),(43,62));sd&=~(navy&fuori)
cz=20-((xx-58.5)/16.)**2*5-((yy-60)/22.)**2*2;bordo=(rgb.astype(int).sum(-1)>560)&~R(52,53,63,64);cara=R(45,53,70,64)&(np.abs(rgb.astype(int)-(126,57,52)).sum(-1)>40)&~bordo&~navy
c=rgb.copy();metti(sd,cz-3,cz+np.where(bordo&sd,1.6,0)+np.where(cara&sd,1.6,0)+np.where(R(53,54,62,63)&cara,1.2,0)-np.where(scuro,1,0),c,np.array(BR,np.uint8)*np.ones((H,W,1),np.uint8))
V[CZ+4:CZ+17,56:60,56+PX:60+PX]=(*TA,255)   # avambraccio dietro lo scudo
# ----- basetta: caramello colato, sasso sotto il piede arretrato, zuccherini
zz,xg=np.mgrid[0:NZ,0:NX];cxb,czb=PX+39,CZ+2;rr=np.hypot(xg-cxb,zz-czb);rg=np.random.default_rng(3)
an=np.arctan2(zz-czb,xg-cxb);on=33.5+1.6*np.sin(an*5)+1.1*np.sin(an*9+1)
def piano(m,y,c):V[:,y,:][m]=(*c,255)
for k in range(BASE):piano(rr<=36-(k==BASE-1)*.8,NY-1-k,(38,42,96) if k<BASE-1 else (52,58,122))
piano(rr<=on,NY-BASE,(214,128,44))
Q=NY-BASE-1
piano((rr<=on-1.5)&(V[:,Q,:,3]==0),Q,(236,156,62))
for r0,h,cc in((17,0,(196,108,40)),(15.5,1,(196,108,40)),(14.5,2,(214,128,44)),(13.5,3,(214,128,44)),(12.5,4,(236,156,62)),(11.4,5,(246,176,84))):
    m=np.hypot((xg-(PX+21))/1.25,(zz-(CZ-1)))<=r0*.86;yk=Q-h;piano(m&(V[:,yk,:,3]==0),yk,cc)
for _ in range(46):
    a,b=rg.uniform(0,6.28),rg.uniform(12,31);x,z=int(cxb+b*np.cos(a)),int(czb+b*np.sin(a));c=[(238,46,124),(75,223,207),(255,255,255),(255,210,60)][int(rg.integers(4))]
    dx,dz=[(1,0),(0,1)][int(rg.integers(2))]
    for q in(0,1):
        col_=V[z+dz*q,:,x+dx*q,3];t=np.nonzero(col_[Q-7:Q+1])[0]
        if len(t) and t[0]>0 and V[z+dz*q,Q-7+t[0]-1,x+dx*q,3]==0 and V[z+dz*q,Q-7+t[0],x+dx*q,2]<100:V[z+dz*q,Q-7+t[0]-1,x+dx*q]=(*c,255)
V=np.ascontiguousarray(V)
L=ctypes.CDLL('/tmp/lc/m/vox.so');fp=ctypes.POINTER(ctypes.c_float);up=ctypes.POINTER(ctypes.c_ubyte)
L.init(V.ctypes.data_as(up),NX,NY,NZ)
L.render.argtypes=[fp]*5+[ctypes.c_float]+[ctypes.c_int]*5+[fp,ctypes.c_float,up]
LUCE=np.array([-.55,-.62,.95]);LUCE/=np.linalg.norm(LUCE)
def mini(im,C,x,y,z,alt=66,yaw=0,incl=0,schiac=1.,suolo=0.,ss=2,F=2637.,ombra=True):
    s=alt/92.;l=s*(1/np.sqrt(schiac));a=np.radians(yaw);u=np.array([np.cos(a),np.sin(a),0]);d=np.array([np.sin(a),-np.cos(a),0]);i=np.radians(incl)
    up_=np.array([0,0,1])*np.cos(i)+u*np.sin(i);u2=u*np.cos(i)-np.array([0,0,1])*np.sin(i)
    A=np.stack([u2*l,-up_*s*schiac,d*l],1);O=np.array([x,y,z])-A@np.array([cxb+.5,NY,czb+.5]);Bm=np.linalg.inv(A)
    c=np.array([[p,q,r] for p in(0,NX) for q in(0,NY) for r in(0,NZ)],float)@A.T+O
    g=c-LUCE*((c[:,2:]-suolo)/LUCE[2]);S=C(np.r_[c,g]);x0,y0=np.maximum(np.floor(S.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(S.max(0)).astype(int)+1,(1080,1920))
    if x1<=x0 or y1<=y0:return
    f=lambda v:np.ascontiguousarray(v,np.float32);o=np.empty((y1-y0,x1-x0,4),np.uint8);k=[f(A),f(Bm),f(O),f(C.p),f(C.M),f(LUCE)];q=[v.ctypes.data_as(fp) for v in k]
    L.render(q[0],q[1],q[2],q[3],q[4],F,int(x0),int(y0),int(x1-x0),int(y1-y0),ss,q[5],suolo if ombra else 1e6,o.ctypes.data_as(up))
    a_=o[...,3:].astype(np.uint16);r=im[y0:y1,x0:x1];r[:]=(o[...,:3]*a_+r*(255-a_)+127)//255
if __name__=='__main__':
    import time
    class Cam:
        def __init__(s,p,t):
            s.p=np.array(p,float);f=np.array(t,float)-s.p;f/=np.linalg.norm(f);r=np.cross(f,(0,0,1));r/=np.linalg.norm(r);s.M=np.stack([r,np.cross(f,r),f])
        def __call__(s,P):q=(np.asarray(P,float)-s.p)@s.M.T;return np.stack([2637*q[...,0]/q[...,2]+540,2637*q[...,1]/q[...,2]+960],-1)
    fr=[]
    for w in(0,-25,25,60,-60,120,180,240):
        im=np.empty((1920,1080,3),np.uint8);im[:]=(27,28,78);C=Cam((0,-205,105),(0,0,33));t=time.time();mini(im,C,0,0,0,yaw=w);e=time.time()-t;fr.append(im[420:1480,40:1040])
    print(e);cv2.imwrite('/tmp/lc/m/t.png',np.concatenate([np.concatenate(fr[:4],1),np.concatenate(fr[4:],1)])[::2,::2,::-1])
