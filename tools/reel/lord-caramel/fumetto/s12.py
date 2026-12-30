from base import *
from base import _d
W,H=180,320
CAS=castello()
A1=arco(20,7,44,rotto=0);A2=arco(24,8,52,rotto=10);A3=arco(24,8,52,rotto=-8)
TRA=[(0,(74,10,58)),(70,(120,12,72)),(120,(176,16,86)),(160,(225,44,121)),(188,(255,99,47))]
def cupcake():
    L=strato(48,90);cialda(L,8,34,39,88);finestra(L,24,60,3,8,(70,18,24));glassa(L,2,45,24,9,21);glassa(L,10,37,15,8,22,(255,214,232));dis(L,24,9,6,(224,30,70),o=OUT);ret(L,21,6,22,7,ICE);lin(L,(25,3),(29,0),OUT);return L
CUP=cupcake();B1=mongolf(8)
def _bg1():
    im=cielo(W,H,TRA);dis(im,46,184,24,SOL);dis(im,46,184,18,(255,228,120))
    colline(im,186,(236,84,150),4,13,24);colline(im,190,(196,30,104),7,8,20);im[188:200]=ARA_;colline(im,200,(200,60,60),9,4,16);return im
BG1=_bg1();LE=lecca(ROS,14,10);LE2=lecca((240,90,150),12,8);NU=nuvola(34,(150,30,96),(74,10,58));NU2=nuvola(26,(176,44,110),(74,10,58))
def _fg1():
    L=strato(W,H);im=tela(W,H);terra(im,200,2,(246,200,164),(216,156,130),(255,224,194),110);im[200:201]=OUT
    # fiume di caramello
    m=M(im);cv2.fillPoly(m,[np.int32([(118,204),(140,204),(126,226),(96,246),(74,280),(66,320),(4,320),(20,276),(52,240),(92,220)])],1);m=m>0;met(im,di(m)&~m,OUT);met(im,m,(206,98,16));r=np.random.default_rng(5)
    for _ in range(26):
        y=int(r.integers(208,316));x=np.where(m[y])[0]
        if len(x)>8:a=int(r.integers(x[0]+1,x[-1]-5));im[y,a:a+int(r.integers(3,8))]=(255,190,60)
    for s,x,y in((scheggia(26,14),4,226),(scheggia(16,9),20,238),(sasso(40,20,1),-10,262),(sasso(34,16,2),142,284),(scheggia(20,11),150,262),(sasso(24,12,3),120,296),(scheggia(12,7),108,300)):posa(im,s,x,y)
    c=caramella();posa(im,ruota(np.pad(c,((6,6),(2,2),(0,0))),24,14,13),128,252);posa(im,caramella((110,200,255),(50,130,214),(255,140,190)),44,294)
    L[200:,:,:3]=im[200:];L[200:,:,3]=255
    return L
FG1=_fg1()
def scena1(t):
    im=BG1.copy();posa(im,NU,118-t*.05,54);posa(im,NU2,20-t*.04,96)
    fumo(im,146,120,t,18,130,-34,6,20,s=1);fumo(im,96,112,t,12,90,-22,3,11,s=2,v=.008)
    posa(im,CAS,62,54)
    # faro sulla torre
    an=np.radians(200+38*np.sin(t*.035));cx,cy=121,79;m=M(im);l=190;cv2.fillPoly(m,[np.int32([(cx,cy),(cx+l*np.cos(an-.10),cy-l*np.sin(an-.10)*-1),(cx+l*np.cos(an+.10),cy-l*np.sin(an+.10)*-1)])],1);yy,xx=np.mgrid[:H,:W];m=(m>0)&(bay(H,W)<.60-.0030*np.hypot(xx-cx,yy-cy));m[200:]=False
    luce(im,m,(255,214,120),.55);dis(im,cx,cy,3,(255,240,180),o=FE1)
    fumo(im,176,196,t,12,96,-20,4,13,s=3,v=.007)
    posa(im,CUP,-12,114);vessillo(im,14,142,7,30);posa(im,A1,20,132);posa(im,LE,150,170);posa(im,FG1,0,0)
    for i,(x,y,d) in enumerate(((84,190,0),(46,199,.3))):posa(im,picc(t/22+d),x+((t*.16)),y-6,((120,20,70),.16))
    posa(im,B1,30,40+3*np.sin(t*.05))if 0 else None
    r=np.random.default_rng(9)
    for i in range(16):x,y,v=r.uniform(60,180),r.uniform(0,150),r.uniform(.2,.6);a=int(190-(y+t*v)%150);b=int(x-(t*v*.4)%40+4*np.sin(t*.07+i));im[max(0,a),b%W]=(VIS,SOL,RUH)[i%3]
    return im
def _bg2():
    w=300;im=cielo(w,H,[(0,(74,10,58)),(60,(120,12,72)),(110,(190,20,92)),(160,(240,80,130)),(200,(255,130,90))]);dis(im,120,190,34,SOL);dis(im,120,190,27,(255,228,120));colline(im,196,(222,60,130),14,16,26);colline(im,204,(170,24,92),17,8,20,H);return im
BG2=_bg2()
def _mid2():
    L=strato(330,H)
    for x in(6,140,262):posa(L,CAS if x==140 else CUP,x-20 if x==140 else x,72 if x==140 else 132)
    L[...,:3]=np.clip(L[...,:3]*.55+np.float32((150,24,84))*.45,0,255);return L
MID2=_mid2();AR2=[arco(36,11,92,0),arco(36,11,92,14)]
def _suolo2():
    im=tela(420,H);terra(im,222,12,(244,196,160),(214,152,128),(255,222,190),150);r=np.random.default_rng(8)
    for x in range(10,420,46):
        q=(0,1,2,1,3,0,1,2,3)[(x//46)%9];s=(scheggia(int(r.integers(10,22)),int(r.integers(7,12))),sasso(int(r.integers(18,34)),12,x),caramella(),sasso(16,8,x))[q];posa(im,s,x+int(r.integers(12)),int(r.integers(262,300)))
    return im
SU2=_suolo2()
def scena2(t):
    v=t*.55;x=int(v*.12);im=BG2[:,x:x+W].copy();fumo(im,150-v*.2,206,t,16,170,-40,7,24,s=6);fumo(im,30-v*.2,206,t,14,130,-20,5,16,s=7)
    posa(im,MID2,-20-v*.3,0);
    for i,a in enumerate((AR2[0],AR2[1])):posa(im,a,-18+i*118-v*.55,96+0*i,((120,14,70),.12))
    s=SU2[222:,int(v):int(v)+W];im[222:]=s
    f=t/26.
    for x,y,d,k in((-34,108,.30,.30),(92,104,.62,.30)):yy=y+14;dis(im,x+50,yy+97,44,(176,104,104),5);posa(im,soldato(f+d),x,yy,((130,20,80),k))
    dis(im,30+56,248,52,(176,104,104),7);posa(im,soldato(f),26,143)
    r=np.random.default_rng(4)                                       # polvere di zucchero
    for i in range(22):
        k=(i/22+t*.02)%1;a=r.uniform(0,W);b=250-r.uniform(0,10)-14*k;q=(2+5*k)*(1-k)*1.7
        if q>.8:dis(im,a-26*k,b,q,((255,232,210),(246,206,186))[i%2],q*.7)
    for z,a,b in((sasso(46,24,3,(96,40,70),(140,64,96)),-12,292),(scheggia(34,18),30,284),(sasso(60,30,5,(96,40,70),(140,64,96)),126,288),(scheggia(24,13),112,296)):posa(im,z,(a-v*1.25+60)%260-60,b)
    return im
if __name__=='__main__':
    c=[scena1(20),scena1(70),scena2(6),scena2(19)];cv2.imwrite('/tmp/fu/x.png',cv2.resize(np.hstack(c),None,fx=3,fy=3,interpolation=0)[...,::-1])
