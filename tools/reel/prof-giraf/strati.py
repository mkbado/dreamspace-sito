# standee "a strati": sagoma nera spessa, colori in rilievo sui due lati, basetta tonda
import numpy as np,cv2,ctypes
from scipy import ndimage as nd
g=np.load('/tmp/pg/g.npy');H,W=g.shape[:2];S=3
rgb=g[...,:3];al=g[...,3]>128;navy=(np.abs(rgb.astype(int)-(45,54,77)).sum(-1)<20)&al
PAD=4;RB=33                     # raggio basetta in pixel
up=lambda m:np.repeat(np.repeat(np.pad(m,((PAD,0),(PAD,PAD))+((0,0),)*(m.ndim-2)),S,0),S,1)
A_=up(al);col=up(rgb);liv=up((al&~navy).astype(np.uint8))>0
# contorno nero: allargo la figura e chiudo i vuoti tra le lingue di fuoco
k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
sag=cv2.dilate(A_.astype(np.uint8),k(4));ch=cv2.morphologyEx(sag,cv2.MORPH_CLOSE,k(7));zona=np.zeros_like(sag);zona[:,:(PAD+42)*S]=1;sag=np.where(zona>0,ch,sag)
lb,n=nd.label(sag);sz=nd.sum(sag>0,lb,range(1,n+1));sag=lb==1+int(np.argmax(sz));print('pezzi staccati tolti:',n-1)
bu=nd.binary_fill_holes(sag)&~sag;lb,n=nd.label(bu)
for i in range(1,n+1):
    if (lb==i).sum()<260:sag|=lb==i
liv&=sag;HH,WW=sag.shape
# ogni zona di colore ha il bordo smussato
ck=(col.astype(np.int32)*[1,256,65536]).sum(-1);bordo=np.zeros_like(liv)
for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
    q=np.roll(liv,(dy,dx),(0,1));bordo|=liv&~q
def plast(c):   # tinte da filamento: un po' piu' piene
    c=c.astype(float);m=c.mean(-1,keepdims=True);return np.clip(m+(c-m)*1.12,0,255).astype(np.uint8)
col=plast(col);gr=np.load('/tmp/pg/gb.npy')[:,::-1];ar=gr[...,3]>128;colr=plast(up(gr[...,:3]));livr=(up((ar&~((np.abs(gr[...,:3].astype(int)-(45,54,77)).sum(-1)<20))).astype(np.uint8))>0)&sag;NERO=(33,33,39)
SP=12;RI=3;BZ=11                # spessore sagoma, rilievo, altezza basetta (in sotto-voxel)
NX,NZ=max(WW,2*RB*S+8),2*RB*S+8;NY=HH+BZ;ox=(NX-WW)//2;CZ=NZ//2
CXF=(PAD+45.5)*S                # centro dei piedi
NX=int(max(WW,CXF+RB*S+4)-min(0,CXF-RB*S-4));ox=int(-min(0,CXF-RB*S-4))
V=np.zeros((NZ,NY,NX,4),np.uint8);sl=np.s_[:HH,ox:ox+WW]
for z in range(CZ-SP//2,CZ+SP//2):
    a=V[z][sl];a[sag]=(*NERO,255)
for i in range(RI):
    m=liv if i<RI-1 else liv&~bordo
    a=V[CZ+SP//2+i][sl];a[m]=np.c_[col[m],np.full(m.sum(),255)]
a=V[CZ-SP//2][sl];a[livr]=np.c_[colr[livr],np.full(livr.sum(),255)]      # retro a filo, come nell'STL
zz,xx=np.mgrid[0:NZ,0:NX];r=np.hypot(xx-(CXF+ox),zz-CZ)
for i in range(BZ):             # basetta con le righe di stampa e lo spigolo smussato
    y=NY-1-i;m=r<=RB*S-(1 if i%3==2 else 0)-(1 if i==BZ-1 else 0);V[:,y,:][m]=(*[c+(5 if i%3 else 0) for c in NERO],255)
m=(abs(zz-CZ)<=SP//2+4)&(abs(xx-(CXF+ox))<=29*S)&(r<=RB*S-6)
for i in range(4):              # zoccolo che tiene la sagoma
    b=V[:,HH-1-i,:];q=m&(abs(zz-CZ)<=SP//2+4-i)&(b[...,3]==0);b[q]=(*NERO,255)
V=np.ascontiguousarray(V);oc=V[...,3]>0
df=np.minimum(nd.distance_transform_cdt(~oc,'chessboard'),250).astype(np.uint8);df=np.ascontiguousarray(df)
L=ctypes.CDLL('/tmp/pg/vox.so');fp=ctypes.POINTER(ctypes.c_float);u8=ctypes.POINTER(ctypes.c_ubyte)
L.init(V.ctypes.data_as(u8),df.ctypes.data_as(u8),NX,NY,NZ)
L.render.argtypes=[fp]*5+[ctypes.c_float]+[ctypes.c_int]*5+[fp,ctypes.c_float,u8]
LUCE=np.array([-.5,-.72,.85]);LUCE/=np.linalg.norm(LUCE)
def mini(im,C,x,y,z,alt=72,yaw=0,incl=0,schiac=1.,suolo=0.,ss=2,F=2637.,ombra=True):
    s=alt/(80.*S);l=s*(1/np.sqrt(schiac));a=np.radians(yaw);u=np.array([np.cos(a),np.sin(a),0]);d=np.array([np.sin(a),-np.cos(a),0]);i=np.radians(incl)
    up_=np.array([0,0,1])*np.cos(i)+u*np.sin(i);u2=u*np.cos(i)-np.array([0,0,1])*np.sin(i)
    A=np.stack([u2*l,-up_*s*schiac,d*l],1);O=np.array([x,y,z])-A@np.array([CXF+ox,NY,CZ]);Bm=np.linalg.inv(A)
    c=np.array([[p,q,r] for p in(0,NX) for q in(0,NY) for r in(0,NZ)],float)@A.T+O
    g=c-LUCE*((c[:,2:]-suolo)/LUCE[2]);Q=C(np.r_[c,g]);x0,y0=np.maximum(np.floor(Q.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(Q.max(0)).astype(int)+1,(1080,1920))
    if x1<=x0 or y1<=y0:return
    f=lambda v:np.ascontiguousarray(v,np.float32);o=np.empty((y1-y0,x1-x0,4),np.uint8);k=[f(A),f(Bm),f(O),f(C.p),f(C.M),f(LUCE)];q=[v.ctypes.data_as(fp) for v in k]
    L.render(q[0],q[1],q[2],q[3],q[4],F,int(x0),int(y0),int(x1-x0),int(y1-y0),ss,q[5],suolo if ombra else 1e6,o.ctypes.data_as(u8))
    a_=o[...,3:].astype(np.uint16);r=im[y0:y1,x0:x1];r[:]=(o[...,:3]*a_+r*(255-a_)+127)//255
class Cam:
    def __init__(s,p,t):
        s.p=np.array(p,float);f=np.array(t,float)-s.p;f/=np.linalg.norm(f);r=np.cross(f,(0,0,1));r/=np.linalg.norm(r);s.M=np.stack([r,np.cross(f,r),f])
    def __call__(s,P):q=(np.asarray(P,float)-s.p)@s.M.T;return np.stack([2637*q[...,0]/q[...,2]+540,2637*q[...,1]/q[...,2]+960],-1)
def viste(out,angoli,sfondo=(17,16,48),ss=3):
    fr=[]
    for w in angoli:
        im=np.empty((1920,1080,3),np.uint8);im[:]=sfondo;mini(im,Cam((0,-215,75),(0,0,33)),0,0,0,yaw=w,ss=ss);fr.append(im[380:1460,40:1040])
    cv2.imwrite(out,np.concatenate([np.concatenate(fr[:2],1),np.concatenate(fr[2:],1)])[...,::-1])
if __name__=='__main__':
    import time;t=time.time();viste('/tmp/pg/Prof_Giraf_standee_4_viste.png',(0,-38,60,180));print(time.time()-t,V.shape)
