from s12 import *
from base import _d
def taglia(s,m):q=s.copy();q[~m]=0;return q
def arto(L,p,w,n=3,mano=True):              # braccio corazzato: segmenti crema con giunti scuri
    m=M(L)
    for a,b in zip(p,p[1:]):cv2.line(m,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),1,w)
    m=forma(L,m,CRE,SCU);s=np.roll(m,(-2,-1),(0,1));met(L,m&~s,TAN)
    for a,b in zip(p,p[1:]):
        a,b=np.float32(a),np.float32(b);d=(b-a)/np.linalg.norm(b-a);q=np.float32([-d[1],d[0]])
        for i in range(n):c=a+(b-a)*(i+.6)/n;k=M(L);cv2.line(k,tuple(int(v) for v in c-q*w),tuple(int(v) for v in c+q*w),1,1);met(L,(k>0)&m,SCU)
yy,xx=np.mgrid[:92,:79]
TESTA=(yy<42)&(xx>=22)&(xx<=53)&~((yy>=30)&(xx>=50))&~((yy>=38)&(xx<27))&~((yy>=30)&(xx<24))
SCUDO=np.zeros((92,79),np.uint8);cv2.fillPoly(SCUDO,[np.int32([(41,47),(46,43),(56,40),(68,42),(76,46),(75,60),(71,74),(62,83),(56,84),(48,76),(42,62)])],1);SCUDO=SCUDO>0
BRA=((xx<17)&(yy<56))|((xx<24)&(yy>=38)&(yy<54))
def triste(s):                              # la feritoia dell'elmo si piega all'ingiu' e gli occhi si abbassano
    q=s.copy();q[29:36,28:48,:3]=CRE;q[35,42:46,:3]=CRE;q[30:34,46:48,:3]=CRE;q[34:36,45:49,:3]=TAN
    for x in range(28,48):
        d=max(0,34-x) if x<38 else max(0,x-41);d=min(d,6);a=30+int(d*.62+.4);b=35+(d>3)*1
        if x<47:q[a:b+1,x,:3]=SCU
    q[36:41,36:38,:3]=SCU
    for x,y in((33,33),(34,33),(32,34),(33,34),(34,34),(40,33),(41,33),(40,34),(41,34),(42,34)):q[y,x,:3]=(255,224,66)
    return q
def occhi():
    e=(CAV[...,0]>225)&(CAV[...,1]>180)&(CAV[...,2]<110)&(yy>=28)&(yy<=38);return np.unique(np.argwhere(e),axis=0)
# ---- 3: ultimo rimasto (griglia da 9)
W3,H3=120,214
def _cav3():
    P=8;L=strato(79+30,92+20);s=triste(CAV);c=s.copy();c[BRA]=0;c[TESTA]=0
    posa(L,c,4,18)
    # collo e mantello dietro la testa, poi la testa abbassata
    m=M(L);cv2.fillPoly(m,[np.int32([(24,52),(34,46),(54,46),(60,54),(52,62),(32,62)])],1);forma(L,m,MAN,None);cv2.fillPoly(m,[np.int32([(30,56),(54,56),(48,64),(36,64)])],1);
    t=np.pad(taglia(s,TESTA),((10,10),(10,10),(0,0)));t=ruota(t,13,48,45)
    # braccio sinistro nello sprite: scende verso terra
    arto(L,[(23,56),(13,70),(8,86)],7,2)
    m=M(L);cv2.rectangle(m,(3,86),(11,92),1,-1);cv2.rectangle(m,(4,85),(10,93),1,-1);m=forma(L,m,CRE,SCU);met(L,m&(np.mgrid[:112,:109][0]>90),TAN);[lin(L,(a,89),(a,93),SCU) for a in(5,8)]
    posa(L,CAV[29:40,15:26],17,48)
    posa(L,t,-8,16);R=L[:,::-1].copy();return R
CAV3=_cav3();SP3=np.zeros((92+6,30,4),np.uint8);SP3[3:59,3:22]=CAV[:56,:19]
SP3[...,3]=np.where((SP3[...,3]>0)&~((np.mgrid[:98,:30][0]>42)&(np.mgrid[:98,:30][1]<5)),SP3[...,3],0)
def _spada():                               # solo la spada (senza la mano)
    L=strato(24,62);posa(L,CAV[:38,:18],3,2);ret(L,9,40,12,48,(110,56,34),SCU);ret(L,9,49,12,52,SOL,SCU);return L
SPA=_spada()
def _bg3():
    im=cielo(W3,H3,[(0,(60,8,50)),(40,(104,12,66)),(80,(170,24,88)),(112,(226,70,122)),(134,(255,130,96))]);dis(im,92,128,15,SOL);dis(im,92,128,11,(255,228,120));colline(im,134,(190,40,104),5,10,20);colline(im,138,(140,22,82),6,6,16)
    for a,x,y in((CAS,-40,18),(A3,74,84)):q=a.copy();q[...,:3]=np.clip(q[...,:3]*.30+np.float32((112,20,72))*.70,0,255);posa(im,q,x,y)
    terra(im,138,8,(232,176,152),(200,136,122),(250,212,184),60);return im
BG3=_bg3()
def scena3(t):
    im=BG3.copy();fumo(im,30,60,t,12,80,18,4,14,s=1);fumo(im,112,132,t,12,100,-16,3,12,s=2)
    posa(im,sasso(40,20,1,(120,50,80),(166,78,104)),-14,150);posa(im,scheggia(22,12),100,140)
    b=round(.8*np.sin(t*.075));dis(im,56,190,46,(176,110,110),6)
    s=ruota(np.pad(SPA,((20,20),(38,38),(0,0))),102,50,51);posa(im,s,8,146)
    L=CAV3.copy();posa(im,L,0,84)
    # la caramella spezzata sotto la mano
    c=caramella();a=c.copy();a[:,12:]=0;d=c.copy();d[:,:12]=0;posa(im,a,88,178);posa(im,ruota(np.pad(d,((6,6),(0,0),(0,0))),-28,17,13),92,176)
    # lacrima d'acqua dolce
    k=t%75
    if k>18:
        y=146+ (0 if k<34 else (k-34)**2*.05)
        if y<184:ret(im,73,y,74,y+1,(150,226,255));im[int(y)-1,73]=(220,246,255)
    for x,y,q in((14,204,0),(104,205,1),(40,208,1)):posa(im,(scheggia(9,6),sasso(14,7,3))[q],x,y)
    r=np.random.default_rng(3)
    for i in range(12):x,y,v=r.uniform(0,W3),r.uniform(0,H3),r.uniform(.12,.4);im[int((y+t*v)%H3),int((x+5*np.sin(t*.03+i))%W3)]=(206,170,190)          # cenere
    return im
# ---- 4: la Dream-Ship
def oblo(im,x,y,r,c=TEA):dis(im,x,y,r+2,GRI,o=NAV);dis(im,x,y,r,TE2,o=NAV);dis(im,x-1,y-1,r*.55,c)
def _nave4():
    L=strato(180,210)
    for s in(-1,1):                         # ali e motori
        X=lambda v:90+s*v
        pol(L,[(X(60),70),(X(94),104),(X(94),132),(X(64),122)],NA3,NAV);pol(L,[(X(66),84),(X(94),112),(X(94),118),(X(66),94)],TEA,None)
        m=dis(L,X(76),132,15,NA2,17,NAV);dis(L,X(76),134,10,(12,14,44),11,NAV);dis(L,X(76),135,6,TE2,7)
        pol(L,[(X(50),146),(X(60),146),(X(66),176),(X(58),176)],GRI,NAV);ret(L,min(X(54),X(74)),176,max(X(54),X(74)),180,NA3,NAV)
    m=dis(L,90,96,68,BIA,62,NAV);yy,xx=np.mgrid[:210,:180];met(L,m&~_d(L,84,88,66,60),GRI);met(L,m&(yy>112),NA2);met(L,m&(yy>112)&~_d(L,84,90,66,60),NAV);met(L,m&(yy>=109)&(yy<=111),TEA);met(L,m&(yy==112),NAV)
    pol(L,[(90,8),(82,38),(98,38)],NA3,NAV);ret(L,89,2,91,8,ROSSO,NAV)                 # pinna
    m=_d(L,90,62,40,17);m[66:]=False;forma(L,m,(18,22,66),NAV);m2=_d(L,90,62,37,14);m2[64:]=False;met(L,m2,TE2);met(L,m2&((xx+yy*1)%30<9),TEA)
    met(L,m&(np.abs(xx-77)<1),NAV);met(L,m&(np.abs(xx-103)<1),NAV)
    scrivi(L,GL,'DREAMSPACE',90,75,NAV,1)
    for x in(36,144):oblo(L,x,98,5)
    for x,y in((52,120),(44,130),(128,120),(136,130)):ret(L,x,y,x+1,y+1,NA3)
    m=_d(L,90,118,29,31);m[119:]=False;m[119:156,61:120]=True;forma(L,m,GRI,NAV)        # portello
    m=_d(L,90,119,24,26);m[120:]=False;m[120:157,66:115]=True;forma(L,m,(8,40,60),NAV);return L,m
NAVE,PORT=_nave4()
def _cav4(f):                               # di spalle, scudo sulla schiena
    L=strato(76,96);k=np.sin(f*2*np.pi);u=round(2*max(0,k));v=round(2*max(0,-k))
    for x,d in((26,u),(41,v)):ret(L,x,80-d,x+9,89-d,CRE,SCU);ret(L,x,86-d,x+9,89-d,TAN);ret(L,x-1,90-d,x+10,92-d,SCU)
    w=2.2*np.sin(f*2*np.pi+.8)
    p=[(24,32),(52,32),(58,52),(63+w,76),(59+w*1.5,84),(52+w,81),(45+w,86),(38+w*.6,82),(30+w,86),(22+w,81),(14+w*1.6,85),(13+w,74),(19,52)];pol(L,p,MAN,SCU)
    for a,b in(((26,40),(19+w,82)),((33,66),(31+w,84)),((46,66),(46+w,84)),((51,42),(57+w,80))):lin(L,a,b,MAS,2)
    ar=CAV[29:52,16:24]
    for x,s in((19,1),(57,-1)):m=dis(L,x,36,8,CRE,7,SCU);met(L,m&~_d(L,x-1,34,8,7),TAN);ret(L,x-1,34,x+1,36,(70,170,96),SCU)
    arto(L,[(62,42),(66,56)],6,2);dis(L,66,61,3.4,CRE,o=SCU)
    ret(L,58,63,74,64,SOL,SCU);pol(L,[(63,66),(69,66),(69,90),(66,95),(63,90)],(246,140,190),SCU);lin(L,(66,66),(66,92),(240,46,130))
    b=-abs(round(k));s=taglia(CAV,SCUDO);posa(L,s,38-59,-4+b)                            # scudo al centro della schiena
    # testa di spalle: glassa e corona
    m=M(L);cv2.rectangle(m,(25,20+b),(51,36+b),1,-1);cv2.rectangle(m,(23,23+b),(53,30+b),1,-1);m=forma(L,m,CRE,SCU);glassa(L,23,53,17+b,8,5,CRE);met(L,m&(np.mgrid[:96,:76][0]>31+b),TAN)
    c=CAV[4:23,24:51].copy();g=(c[...,0]>c[...,1]+60)&(c[...,2]>60);c[g,:3]=(255,204,16);gg=(np.mgrid[:19,:27]);n=(gg[0]>=5)&(gg[0]<=12)&(gg[1]>=9)&(gg[1]<=16);c[n,:3]=(255,214,40);posa(L,c,25,-1+b);return L
def _bg4():
    im=cielo(W,H,TRA);dis(im,30,190,20,SOL);colline(im,190,(196,30,104),5,12,24);q=CAS.copy();q[...,:3]=np.clip(q[...,:3]*.35+np.float32((132,22,78))*.65,0,255);posa(im,q,-44,68);posa(im,q[:,::-1],140,82);terra(im,216,21,(240,190,158),(210,148,126),(255,220,190),90);return im
BG4=_bg4()
def scena4(t):
    im=BG4.copy();fumo(im,22,96,t,14,110,18,4,16,s=1);fumo(im,166,120,t,14,120,-8,4,16,s=5)
    dis(im,90,246,84,(182,120,116),7)
    y0=66;posa(im,NAVE,0,y0);yy,xx=np.mgrid[:H,:W]
    m=np.zeros((H,W),bool);m[y0:y0+210]=PORT;d=np.hypot((xx-90)/1.1,(yy-(y0+126)));z=(np.clip(1.25-d/30+.05*np.sin(t*.1),0,.999)*4+bay(H,W)-.5).astype(int).clip(0,3);met(im,m,(8,40,60));
    for i,c in enumerate(((14,84,104),TE2,TEA)):met(im,m&(z>i),c)
    for x in(74,106):lin(im,(x,y0+100),(x,y0+156),(10,60,80))
    # rampa illuminata
    p=[(66,y0+157),(114,y0+157),(138,y0+226),(42,y0+226)];pol(im,[(a,b+4) for a,b in p],NA3,NAV);m=pol(im,p,GRI,NAV);d=bay(H,W)<np.clip(1.15-(yy-y0-157)/62,0,1);met(im,m&d,(176,238,236))
    for k in range(1,8):
        y=int(y0+157+k*7.2+k*k*.75);l=24+(y-y0-157)/69*24
        if y<y0+224:im[y,int(91-l):int(90+l)]=(110,120,170)
    for i in range(5):                      # lucine ai lati
        y=y0+166+i*13;l=27+(y-y0-157)/69*24;c=TEA if (t//8-i)%5==0 else NA2
        for s in(-1,1):ret(im,90+s*(l-5)-1,y,90+s*(l-5),y,c)
    f=t/30;posa(im,_cav4(f),52,y0+126-min(16,t*.17));o=0
    for i in range(3):                      # portale d'aria sotto i motori
        k=(t*.03+i/3)%1
        for x in(14,166):dis(im,x+(-8 if x<90 else 8)*k,y0+150+24*k,2+5*k,(246,214,200) if k<.6 else (240,196,172),2+2*k)
    for s,x,y in((scheggia(24,13),8,276),(sasso(38,18,4),148,290),(caramella(),16,300),(sasso(24,12,7),-10,298),(scheggia(14,8),150,276)):posa(im,s,x,y)
    return im
# ---- pianeta
def _pian(R,cols,seed):
    n=int(R*6.2832);h=2*R;r=np.random.default_rng(seed);z=np.zeros((h,n),np.float32)
    for s,a in((R*.55,1.),(R*.22,.5),(R*.09,.25)):q=cv2.GaussianBlur(np.tile(r.normal(size=(h,n)).astype(np.float32),(1,3)),(0,0),s,sigmaY=s*.55)[:,n:2*n];z+=a*q/q.std()
    return z
def pianeta(im,cx,cy,R,t,Z,lx=-.55,ly=-.55,ferro=0):
    H_,W_=im.shape[:2];yy,xx=np.mgrid[:H_,:W_];u,v=(xx-cx)/R,(yy-cy)/R;d=u*u+v*v;m=d<=1;w=np.sqrt(np.clip(1-d,0,1));lat=np.arcsin(np.clip(v,-1,1));lon=np.arctan2(u,w);h,n=Z.shape
    a=Z[((lat/np.pi+.5)*(h-1)).astype(int),((lon*R+t).astype(int))%n]+(bay(H_,W_)-.5)*.10
    c=np.select([a<-1.05,a<-.75,a<.35,a<.62,a<1.2],[0,1,2,3,4],5);P=np.uint8([(178,70,16),(226,122,0),(236,64,136),(254,116,173),(254,190,206),(255,246,240)]);o=P[c]
    l=u*lx+v*ly+w*.62+(bay(H_,W_)-.5)*.16;o=np.where((l<.42)[...,None],(o*np.float32((.66,.52,.72))).astype(np.uint8),o);o=np.where((l<.12)[...,None],(o*np.float32((.55,.50,.72))).astype(np.uint8),o);o=np.where((l<-.18)[...,None],(o*np.float32((.45,.5,.8))).astype(np.uint8),o)
    dd=np.sqrt(d);al=(dd>1)&(dd<1.09)&(bay(H_,W_)<1.0-(dd-1)/.09)&(u*lx+v*ly>-.1);im[al]=(150,40,110);al=(dd>1)&(dd<1.03)&(u*lx+v*ly>.15);im[al]=(255,140,190);im[m]=o[m]
    if ferro:                               # macchie di fumo e fuochi dell'Impero
        r=np.random.default_rng(23)
        for i in range(ferro):
            la,lo=r.uniform(-.8,.8),(r.uniform(0,6.28)-t/R)%6.2832-np.pi
            if abs(lo)<1.35:
                x,y=cx+R*np.cos(la)*np.sin(lo),cy+R*np.sin(la);k=_d(im,x,y,3.4*np.cos(lo)+.6,2.2)&m;met(im,k,(84,18,62));ret(im,x,y,x+1,y,(VIS,ROSSO)[int(t*3+i)%2]) if 0<=y<H_ and 0<=x<W_ else None
def stelle(im,t,n,s,col=((200,206,255),(255,255,255),TEA),dx=0,dy=0):
    h,w=im.shape[:2];r=np.random.default_rng(s)
    for i in range(n):
        x,y,k=r.integers(0,w),r.integers(0,h),r.random();p=.4+k;x=int((x+dx*p)%w);y=int((y+dy*p)%h);c=col[2 if k>.86 else int(k*5)%2]
        im[y,x]=c
        if k>.88 and 1<x<w-2 and 1<y<h-2:
            for a in range(1,3 if (t+i*17)%80<60 else 2):im[y,x-a]=im[y,x+a]=im[y-a,x]=im[y+a,x]=c
# ---- 5: l'oblo' (griglia da 9)
W5,H5=120,214
Z5=_pian(58,None,11);OBX,OBY,OBR=76,84,47
def _cav5():
    L=strato(110,130);s=triste(CAV);c=s.copy();c[BRA]=0;c[SCUDO]=0;c[(xx>=64)&(yy>50)]=0;c[TESTA]=0
    m=M(L);cv2.fillPoly(m,[np.int32([(16,44),(26,40),(58,40),(70,50),(74,62),(70,84),(74,130),(-2,130),(0,96),(4,62),(9,50)])],1);m=forma(L,m,MAN,SCU)
    for p in(((12,60),(8,84),(9,128)),((22,66),(17,92),(20,128)),((66,66),(62,92),(65,128)),((55,72),(52,96),(54,128))):
        for a,b in zip(p,p[1:]):lin(L,a,b,MAS,3)
    m2=M(L);cv2.fillPoly(m2,[np.int32([(24,60),(52,60),(48,130),(28,130)])],1);met(L,(m2>0)&m,MAS)
    for y in range(66,130,9):ret(L,30,y,46,y+6,CRE,SCU);ret(L,30,y+5,46,y+6,TAN)
    c[(yy>66)]=0;c[(xx<20)&(yy>40)]=0;c[(xx>44)&(yy>50)]=0;posa(L,c,4,8);
    arto(L,[(66,54),(82,66),(90,44)],8,2)
    posa(L,CAV[29:43,43:69],45,36);posa(L,CAV[30:43,50:69][:,::-1],-2,39);posa(L,taglia(CAV,SCUDO),-26,42);posa(L,taglia(s,TESTA),5,10)
    # mano aperta sul vetro
    m=M(L);cv2.rectangle(m,(86,32),(94,41),1,-1)
    for x,a in((86,25),(89,22),(92,23),(95,27)):cv2.rectangle(m,(x,a),(x+1,33),1,-1)
    cv2.rectangle(m,(82,33),(86,35),1,-1);m=forma(L,m,CRE,SCU)
    for x in(88,91,94):lin(L,(x,25),(x,33),SCU)
    met(L,m&(np.mgrid[:130,:110][0]>38),TAN);return L
CAV5=_cav5()
def _bg5():
    im=np.empty((H5,W5,3),np.uint8);im[:]=(20,24,66);yy,xx=np.mgrid[:H5,:W5]
    for y in range(0,H5,31):im[y:y+1]=(10,12,40);im[y+1:y+2]=(38,46,106)
    for x in(-6,34,118):im[:,max(0,x):x+1]=(10,12,40)
    for y in(9,40,71,102,133,164):
        for x in(4,30,114):im[y:y+2,x:x+2]=(58,70,146)
    d=np.hypot(xx-OBX,yy-OBY)
    for r,c in((OBR+13,(10,12,40)),(OBR+12,NA3),(OBR+9,(94,108,190)),(OBR+7,NA2),(OBR+3,(10,12,40)),(OBR+2,TE2)):im[d<=r]=c
    for k in range(12):a=k*np.pi/6+.2;x,y=OBX+(OBR+9.5)*np.cos(a),OBY+(OBR+9.5)*np.sin(a);dis(im,x,y,1.6,GRI,o=NAV)
    im[(d<=OBR+13)&(d>OBR+9)&(xx+yy<OBX+OBY-40)]=(126,142,220)
    return im,d<=OBR
BG5,VET=_bg5()
def scena5(t):
    im=BG5.copy();g=tela(W5,H5);g[:]=(16,12,50);stelle(g,t,70,5);pianeta(g,OBX+14,OBY+34+t*.10,58,t*.13,Z5,ferro=9)
    yy,xx=np.mgrid[:H5,:W5];k=(xx+yy)%200;b=VET&(((xx+yy>108)&(xx+yy<118))|((xx+yy>122)&(xx+yy<126)))&(bay(H5,W5)<.42);g[b]=(150,236,240);im[VET]=g[VET]
    for i,(x,y,w) in enumerate(((6,20,14),(6,26,8),(6,52,18),(8,176,0))):
        if w:ret(im,x,y,x+w,y+1,TEA if (t//14+i)%4 else TE2)
    b=round(.7*np.sin(t*.07));posa(im,CAV5,-4,68+max(0,b))
    k=t%80                                   # lacrima
    if k>14:
        y=114+(0 if k<30 else (k-30)**2*.06)
        if y<150:ret(im,38,y,39,y+1,(150,226,255));im[int(y)-1,38]=(220,246,255)
    # consolle
    pol(im,[(-2,184),(122,176),(122,216),(-2,216)],NA2,(10,12,40));pol(im,[(-2,184),(122,176),(122,180),(-2,188)],(94,108,190),None)
    ret(im,10,194,44,208,(8,40,60),NAV)
    for i in range(16):h=int(3+3*np.sin(i*.9+t*.12)+2*np.sin(i*.4-t*.07));ret(im,11+i*2,206-h,11+i*2,206,TEA)
    for i in range(10):x,y=54+(i%5)*12,192+(i//5)*9;ret(im,x,y,x+5,y+3,((255,110,176),SOL,TEA)[(i*7+t//20)%3] if (i+t//16)%3 else NA3,NAV)
    return im
# ---- 6: via da Candyloon
W6,H6=180,320
Z6=_pian(92,None,11)
def _nave6():                                # la stessa nave della vignetta 4, di profilo
    L=strato(104,70);yy,xx=np.mgrid[:70,:104]
    pol(L,[(50,1),(44,18),(57,18)],NA3,NAV);ret(L,49,0,51,4,ROSSO,NAV)
    pol(L,[(26,24),(8,12),(4,16),(14,34)],NA3,NAV);pol(L,[(8,15),(6,17),(17,30),(20,26)],TEA,None)
    for y in(26,37):ret(L,8,y,16,y+8,GRI,NAV);ret(L,8,y,10,y+8,NA3)
    m=_d(L,54,34,43,20)&(xx>14);forma(L,m,BIA,NAV);met(L,m&(yy<19),(255,255,255));met(L,m&~_d(L,51,31,43,19)&(yy<38),GRI);met(L,m&(yy>39),NA2);met(L,m&(yy>39)&~_d(L,52,31,42,19),NAV);met(L,m&(yy>=37)&(yy<=39),TEA);met(L,m&(yy==40),NAV)
    w=_d(L,80,26,14,8)&(yy<30)&_d(L,54,34,41,18);forma(L,w,TE2,NAV);met(L,w&((xx+yy)%14<5),TEA)
    for x in(34,47):oblo(L,x,28,3.4)
    pol(L,[(40,44),(62,44),(50,62),(32,62)],NA3,NAV);pol(L,[(36,58),(52,58),(50,61),(33,61)],TEA,None);dis(L,40,60,7,NA2,4,NAV);dis(L,36,60,2.4,TE2,2.4)
    for x,y in((66,46),(72,44),(26,45)):ret(L,x,y,x+1,y+1,NA3)
    return L
NAVE6=_nave6()
def scena6(t):
    im=cielo(W,H,[(0,(12,14,46)),(150,(24,16,64)),(320,(58,18,86))]);stelle(im,t,150,8,dx=-t*.25,dy=t*.08)
    pianeta(im,122,254,92,t*.16,Z6,ferro=16)
    x,y=34+t*.42,112-t*.24+2*np.sin(t*.09)
    for i in range(26):                     # scia azzurra
        k=(i/26+t*.05)%1;s=(-1,1)[i%2];dis(im,x+6-54*k,y+(30 if s<0 else 41)+14*k,(4.2*(1-k))+.6,(BIA,TEA,TE2,(40,70,150))[min(3,int(k*4.4))],2.8*(1-k)+.5)
    posa(im,NAVE6,x,y);return im
CEL={1:6,2:6,3:9,4:6,5:9,6:6}
def quadro(n,t):
    a=(scena1,scena2,scena3,scena4,scena5,scena6)[n-1](t);c=CEL[n];return np.repeat(np.repeat(a,c,0),c,1)[:1920,:1080]
if __name__=='__main__':
    print(occhi().min(0),occhi().max(0));f=[quadro(3,10),quadro(2,60),quadro(4,40),quadro(5,30),quadro(6,40),quadro(1,20)][:5];cv2.imwrite('/tmp/fu/x.png',cv2.resize(np.hstack(f),None,fx=.4,fy=.4,interpolation=3)[...,::-1])
