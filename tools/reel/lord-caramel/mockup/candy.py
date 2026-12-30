# Candyloon come sulla scheda, senza Lord Caramel ed esteso sopra e sotto. Unita': 1 cella = 4.2 px della scheda
import numpy as np,cv2
U,X0,Y0=4.2,91.9,196.6;OX,OY=16,78;WW,WH=226,262;Z=6
SCH=cv2.imread('/home/claude/dreamspace-sito/public/img/marsylvania/schede/lord-caramel-en.webp')[...,::-1]
px=lambda x,y:tuple(int(v) for v in np.median(SCH[y-2:y+3,x-2:x+3].reshape(-1,3),0))
SK=px(420,215);HI=px(130,360);HD=px(110,425);AR=px(130,470);LN=(84,20,16);CR=px(130,600);SU=(255,200,40);print(SK,HI,HD,AR,CR)
W=np.empty((WH,WW,3),np.uint8);W[:]=SK
cel=lambda x,y:((x/2.6+85-X0)/U+OX,(y/2.6+190-Y0)/U+OY)          # dalle coordinate del ritaglio
yy,xx=np.mgrid[0:WH,0:WW]
def disco(x,y,r,c,ky=1.):a,b=cel(x,y);W[((xx-a)**2+((yy-b)*ky)**2)<(r/10.92)**2]=c
disco(692,610,212,SU)
def colli(P,c,fino):
    for x,y,r in P:disco(x,y,r,c)
    a,b=cel(0,P[0][3] if len(P[0])>3 else 520)
colli([(-60,560,130),(130,520,142),(300,560,95),(430,600,80),(560,625,70),(700,640,85),(860,625,75),(1075,625,106),(960,640,60),(1240,640,90),(1400,560,110),(1560,600,130)],HI,0)
b0=int(cel(0,600)[1]);W[b0:int(cel(0,700)[1])]=HI
colli([(110,700,100),(-40,720,90),(330,745,90)],HD,0)
ya,yb=int(cel(0,690)[1]),int(cel(0,772)[1]);W[ya:yb]=AR
for i in range(WW):
    h=int(2.2+2*np.sin(i*.13+1)+1.2*np.sin(i*.31)) if i>70 else 0
    if h>0:W[ya-h:ya,i]=AR
W[yb:yb+1]=LN;W[yb+1:]=CR
rn=np.random.default_rng(3);C2=tuple(int(v*.95) for v in CR);C3=(255,236,200)
for _ in range(46):
    y=int(rn.integers(yb+4,WH-2));x=int(rn.integers(0,WW-18));l=int(rn.integers(4,15));W[y:y+1,x:x+l]=C2 if rn.random()<.7 else C3
for _ in range(16):                           # zuccherini e caramelle a terra
    y=int(rn.integers(yb+34,WH-6));x=int(rn.integers(4,WW-8));c=[(238,46,123),(242,148,190),(255,204,16),(255,255,255)][int(rn.integers(4))];W[y:y+2,x:x+3]=c;W[y+2:y+3,x:x+4]=(214,176,128)
def pezzo(x0,y0,x1,y1,dx,dy):               # copia un elemento dell'illustrazione (palloncini, nuvole) altrove nel cielo
    q=SCH[y0:y1,x0:x1];m=(np.abs(q.astype(int)-SK).sum(-1)>60).astype(np.uint8)*255;h,w=int((y1-y0)/U*Z),int((x1-x0)/U*Z);return cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC),cv2.resize(m,(w,h),interpolation=cv2.INTER_LINEAR)>127,dx,dy
big=np.repeat(np.repeat(W,Z,0),Z,1)
for q in(pezzo(156,214,211,300,8,-50),pezzo(304,197,380,232,88,-60),pezzo(552,262,600,322,112,-30),pezzo(304,197,380,232,16,-22),pezzo(156,214,211,300,96.7,-12.5),pezzo(552,262,600,322,60,-66)):
    a,m,dx,dy=q;y,x=int((dy+OY)*Z),int((dx+OX)*Z);z=big[y:y+a.shape[0],x:x+a.shape[1]];z[m[:z.shape[0]]]=a[:z.shape[0]][m[:z.shape[0]]]
# dentro il riquadro: l'originale, tranne dove c'e' il personaggio
s=np.load('/tmp/cl/g.npy');SG=(4.2,);G_SX,G_SY=None,None
crop=SCH[196:672,91:1040]
b=None
for p in np.arange(4.0,4.4,.02):
    t=cv2.resize(s,None,fx=p,fy=p,interpolation=cv2.INTER_NEAREST);r=cv2.matchTemplate(crop[:,:560].copy(),t[...,:3].copy(),cv2.TM_SQDIFF_NORMED,mask=(t[...,3]>128).astype(np.uint8)*255);v,_,l,_=cv2.minMaxLoc(r)
    if b is None or v<b[0]:b=(v,p,l)
SP,(SX_,SY_)=b[1],b[2];print('sprite',b)
t=cv2.resize(s[...,3],None,fx=SP,fy=SP,interpolation=cv2.INTER_NEAREST);m=np.zeros(crop.shape[:2],np.uint8);m[SY_:SY_+t.shape[0],SX_:SX_+t.shape[1]]=t[:m.shape[0]-SY_];m[448:472,135:460]=255;m[95:200,205:235]=255;m[:36,405:465]=255
m=cv2.dilate(m,np.ones((13,13),np.uint8));m[:,900:]=255;m[:3]=m[-3:]=255;m[:,:3]=255
ch,cw=int(crop.shape[0]/U*Z),int(crop.shape[1]/U*Z);oy=int((196-Y0)/U*Z+OY*Z);ox=int((91-X0)/U*Z+OX*Z);C_=cv2.resize(crop,(cw,ch),interpolation=cv2.INTER_CUBIC);M_=cv2.resize(m,(cw,ch),interpolation=cv2.INTER_NEAREST)<128;z=big[oy:oy+ch,ox:ox+cw];M_=M_[:,:z.shape[1]];z[M_]=C_[:,:z.shape[1]][M_]
MONDO=big
if __name__=='__main__':cv2.imwrite('/tmp/cl/w.png',cv2.resize(big,None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA)[...,::-1])
