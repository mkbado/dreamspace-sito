import sys,os,subprocess,wave
sys.path.insert(0,'/tmp/pg');sys.path.insert(0,'/tmp/cr')
_b=sys.argv[1:];sys.argv=sys.argv[:1]
import strati as M
import giraf as G
from giraf import *
os.chdir('/tmp/cr')
BT=14;NB=42;N=BT*NB;B=lambda b:int(round(b*BT))
SC0,SC1=B(3.2),B(6.2)          # scansione: dai pixel al modello grigio
C0,PASSO=B(10.5),B(2.25)       # primo colore, intervallo
FINE=C0+8*PASSO;TD=FINE+B(2.25);AT=TD+16;FN=B(35.5)
FIL=[('MIDNIGHT BLACK',(33,33,39),[(45,54,77)]),('COAT LEATHER',(168,92,60),[(156,82,56),(185,106,64)]),('CHESTNUT BROWN',(96,56,44),[(75,38,36),(111,66,42)]),
 ('SAVANNA YELLOW',(253,208,64),[(253,225,67),(247,184,86)]),('FLAME ORANGE',(247,140,31),[(247,140,31),(225,151,57)]),('EMBER RED',(204,58,34),[(192,76,39),(192,41,61)]),
 ('PAPER IVORY',(246,233,212),[(246,233,212),(201,181,139)]),('SPELLBOOK BLUE',(24,92,138),[(11,62,95),(34,111,150),(115,199,166)])]
g=M.g;H,W=M.H,M.W;S,PAD,ox=M.S,M.PAD,M.ox;al=M.al
idx=np.zeros((H,W),int)
for i,(_,_,l) in enumerate(FIL):
    for q in l:idx[al&(np.abs(g[...,:3].astype(int)-q).sum(-1)==0)]=i
# voxel per filamento, con la distanza dal punto toccato
occ=M.V[...,3]>0;Zv,Yv,Xv=np.nonzero(occ);_c=M.V[Zv,Yv,Xv,:3].astype(int);nero=(_c.max(-1)<48)&(_c.max(-1)-_c.min(-1)<=8)
cx=np.clip((Xv-ox)//S-PAD,0,W-1);cy=np.clip(Yv//S-PAD,0,H-1);gr=np.where(nero,0,idx[cy,cx]);piatto=np.ravel_multi_index((Zv,Yv,Xv),M.V.shape[:3])
TOC=[]
for i in range(8):
    if i==0:TOC.append((34,51));continue
    m=(idx==i)&al;d=cv2.distanceTransform(np.pad(m,1).astype(np.uint8),cv2.DIST_L2,3)[1:-1,1:-1];y,x=np.unravel_index(np.argmax(d+.001*np.arange(W)),d.shape);TOC.append((int(x),int(y)))
IND=[piatto[gr==i] for i in range(8)];DIS=[np.hypot((Xv[gr==i]-ox)/S-PAD-TOC[i][0]-.5,Yv[gr==i]/S-PAD-TOC[i][1]-.5).astype(np.float32) for i in range(8)]
VV=M.V.reshape(-1,4);GRI=np.array([172,176,190],np.uint8);VV[piatto,:3]=GRI;_st=[0.]*8
def colora(f):
    for i in range(8):
        k=(f-(C0+i*PASSO+9))/15;r=0. if k<=0 else (999. if k>=1 else 105*k**1.4)
        if r==_st[i]:continue
        d=DIS[i];c=np.empty((len(d),3),np.uint8);c[:]=GRI;c[d<r]=FIL[i][1]
        if r<900:c[(d<r)&(d>r-3)]=(255,255,255)
        VV[IND[i],:3]=c;_st[i]=r
ALT=86.
def modello(x,y,z,yaw,schiac=1.):
    s=ALT/(80.*S);l=s/np.sqrt(schiac);a=np.radians(yaw);u=np.array([np.cos(a),np.sin(a),0]);d=np.array([np.sin(a),-np.cos(a),0]);A=np.stack([u*l,np.array([0,0,-1.])*s*schiac,d*l],1)
    return A,np.array([x,y,z])-A@np.array([M.CXF+ox,M.NY,M.CZ])
def cella(A,O,x,y,fr=1):return np.stack([(np.asarray(x)+PAD)*S+ox,(np.asarray(y)+PAD)*S,np.full(np.shape(x),M.CZ+fr*(M.SP//2+M.RI))],-1)@A.T+O
# ---------- finestra del programma, nello stile delle schede
FX0,FY0,FX1,FY1=40,452,1040,1392;AR=(240,120,32);NOT=(20,20,58)
ST=[(x,y,t,u) for x,y,t,u in D.stelle]
def base_ui():
    im=np.empty((1920,1080,3),np.uint8);im[:]=BG
    for x,y,t,u in ST:R.stella(im,x,y,t,u,TEAL if t=='S' else WHITE)
    X.cornice(im,FX0+10,FY0+14,FX1+10,FY1+14,(8,7,26),(8,7,26),8,8);X.cornice(im,FX0,FY0,FX1,FY1,(214,234,246),(14,12,40),8,8)
    cv2.rectangle(im,(FX0+24,FY0+20),(FX1-25,FY0+75),AR,-1);D.scrivi(im,DP,'PROF GIRAF.STL',FX0+42,FY0+32,4,WHITE)
    for i in range(3):
        x=FX1-190+i*54;cv2.rectangle(im,(x,FY0+27),(x+42,FY0+68),(14,12,40),-1);cv2.rectangle(im,(x+5,FY0+32),(x+37,FY0+63),(190,214,240),-1)
        c=(14,12,40)
        if i==0:cv2.rectangle(im,(x+12,FY0+52),(x+30,FY0+56),c,-1)
        if i==1:cv2.rectangle(im,(x+12,FY0+38),(x+30,FY0+56),c,4)
        if i==2:
            for q in range(5):
                for v in(q,4-q):cv2.rectangle(im,(x+11+q*4,FY0+37+v*4),(x+14+q*4,FY0+40+v*4),c,-1)
    cv2.rectangle(im,(FX0+24,FY0+84),(FX1-25,FY1-25),(14,12,40),-1);return im
UI=base_ui();VX0,VY0,VX1,VY1=FX0+32,FY0+92,FX1-32,FY1-32
def piano(C):
    v=np.empty((1920,1080,3),np.uint8);k=np.linspace(0,1,1920)[:,None,None];v[:]=(np.array([58,56,128])*(1-k)+np.array([30,29,80])*k).astype(np.uint8)
    for i in range(-14,15):
        for a,b in(((i*15,-150,0),(i*15,210,0)),((-210,i*15+30,0),(210,i*15+30,0))):
            P=C([a,b]);cv2.line(v,tuple(int(q) for q in np.clip(P[0],-9000,9000)),tuple(int(q) for q in np.clip(P[1],-9000,9000)),(74,92,160) if i%4 else (70,160,176),2,cv2.LINE_AA)
    return v
MANO=['....11......','...1221.....','...1221.....','...1221.....','...1221111..','...12212211.','.11122122221','122122222221','122222222221','.12222222221','.12222222221','..1222222221','..122222221.','...12222221.','...11111111.']
def mano(im,x,y,k,giu):
    x,y=int(x)-4*k,int(y)-(0 if giu else 10)
    for r_,q in enumerate(MANO):
        for c,v in enumerate(q):
            if v!='.':
                a,b=x+c*k,y+r_*k
                if 0<=a<1080-k and 0<=b<1920-k:im[b:b+k,a:a+k]=(20,14,44) if v=='1' else (255,255,255)
PX=[64+i*122 for i in range(8)];PY,PL=1440,98
def tavolozza(im,f):
    e=eo((f-(C0-B(1.6)))/12);u=io((f-FINE)/12);
    if e<=0 or u>=1:return
    for i,(n,c,_) in enumerate(FIL):
        y=int(PY+(1-eo((f-(C0-B(1.6))-i*1.5)/10))*500+u*500);t=C0+i*PASSO;at=t<=f<t+PASSO;p=1 if t<=f<t+5 else 0
        x=PX[i]-(8 if at else 0);l=PL+(16 if at else 0);y-=(8 if at else 0)-6*p
        if y>1900-l:continue
        X.cornice(im,x+5,y+7,x+l+5,y+l+7,(8,7,26),(8,7,26),6,6);X.cornice(im,x,y,x+l,y+l,c,WHITE if at else (150,150,200),6,8 if at else 6)
        if f>=t+24:   # usato: spunta
            for a,b in((0,2),(1,3),(2,4),(3,3),(4,2),(5,1),(6,0)):im[y+l-46+b*5:y+l-36+b*5,x+l-48+a*5:x+l-43+a*5]=WHITE if sum(c)<560 else (30,20,40)
def cursore(f):
    # posizione della mano: campione -> modello -> campione dopo
    if not C0-10<=f<FINE:return None
    i=min(7,max(0,int((f-C0+9)//PASSO)));t=C0+i*PASSO;A,O=modello(0,0,0,yawf(f));C=camf(f)
    mod=C(cella(A,O,TOC[i][0]+.5,TOC[i][1]+.5)[None])[0] if i else np.array([C(cella(A,O,34.5,51.5)[None])[0]])[0]
    cam_=np.array([PX[i]+PL/2,PY+PL/2+6]);k=f-t
    if i==0:prec=np.array([900.,1700.])
    else:prec=C(cella(A,O,TOC[i-1][0]+.5,TOC[i-1][1]+.5)[None])[0]
    if k<0:p=prec+(cam_-prec)*io((k+10)/9)
    elif k<3:p=cam_
    else:p=cam_+(mod-cam_)*io((k-2)/7)
    return p,(0<=k<4) or (8<=k<13),mod,k
def yawf(f):
    if f<SC1:return 0.
    if f<C0-6:return 360*io((f-SC1)/(C0-6-SC1))-360
    if f<FINE:return 20*np.sin((f-C0+6)/62)
    y0=20*np.sin((FINE-C0+6)/62);return y0+(360-y0)*io((f-FINE)/(TD-FINE+4))
def camf(f):
    t=io((f-SC0)/(SC1-SC0));p=1.5+9*t
    if f<FINE:return camera(0,0,40.5,392-24*io((f-C0)/90),p,0)
    return camera(0,0,40.5,368-40*io((f-FINE)/(TD-FINE)),p-3,0)
rg=np.random.default_rng(7);CY,CX=np.nonzero(al);DA=np.c_[rg.uniform(-700,700,len(CX)),rg.uniform(-900,900,len(CX))];RIT=rg.uniform(0,9,len(CX))+(H-CY)*.10
def sprite(im,f,C,A,O,ta):
    m=CY<ta;x,y=CX[m],CY[m]
    if not len(x):return
    a=C(cella(A,O,x,y));b=C(cella(A,O,x+1,y+1));t=np.clip((f-1-RIT[m])/15,0,1);e=(1-(1-t)**3)[:,None];a2=a+DA[m]*(1-e)*(1-.012*min(f,12))+np.c_[np.sin(CY[m]+f*.2),np.cos(CX[m]+f*.2)]*14*(1-e);d=b-a
    c=g[y,x,:3];P=np.round(a2).astype(int);Q=np.round(a2+d).astype(int)
    for (x0,y0),(x1,y1),v,k in zip(P,Q,c,t):
        if x1>0 and y1>0 and x0<1080 and y0<1920:im[max(0,y0):y1,max(0,x0):x1]=v
def officina(f):
    im=UI.copy();C=camf(f);v=piano(C);A,O=modello(0,0,0,yawf(f));colora(f)
    # riga di scansione che sale
    ta=H+M.BZ/S+1 if f<SC0 else (H+9)*(1-io((f-SC0)/(SC1-SC0)))-5
    if f>=SC0:
        M.L.taglio(int((ta+PAD)*S) if f<SC1 else -1);sch=1.
        for i in range(8):
            k=f-(C0+i*PASSO+9)
            if 0<=k<6:sch=[.965,.95,.97,1.015,1.01,1.][int(k)]
        M.mini(v,C,0,0,0,alt=ALT,yaw=yawf(f),schiac=sch,suolo=0.,ss=_q)
        M.L.taglio(-1)
    im[VY0:VY1,VX0:VX1]=v[VY0:VY1,VX0:VX1]
    if f<SC1:
        w=im if f<22 else v
        if w is v:sprite(v,f,C,A,O,ta);im[VY0:VY1,VX0:VX1]=v[VY0:VY1,VX0:VX1]
        else:sprite(im,f,C,A,O,ta)
    if SC0<=f<SC1:
        y=int(C(cella(A,O,40,max(ta,-4))[None])[0][1]);
        if VY0<y<VY1-6:im[y-10:y+12,VX0:VX1]=cv2.addWeighted(im[y-10:y+12,VX0:VX1],.6,np.full_like(im[y-10:y+12,VX0:VX1],TEAL),.4,0);im[y-3:y+4,VX0:VX1]=(210,255,248)
    tavolozza(im,f)
    if C0<=f<FINE:
        i=int((f-C0)//PASSO);n=FIL[i][0];k=5;w=lw(DP,n,k);X.cornice(im,540-w//2-26,VY1-78,540+w//2+26,VY1-14,(14,12,40),FIL[i][1] if i else (120,120,150),6,6);D.scrivi(im,DP,n,540-w//2,VY1-63,k,WHITE)
    c=cursore(f)
    if c:
        p,giu,mod,k=c
        if 9<=k<19:
            r=int(16+(k-9)*13);cv2.circle(im,tuple(int(q) for q in mod),r,WHITE,max(2,10-int(k-9)),cv2.LINE_AA)
        mano(im,p[0],p[1],7,giu)
    L=D.logo;a=L[...,3:].astype(np.uint16);x=(1080-L.shape[1])//2;q=im[176:176+L.shape[0],x:x+L.shape[1]].astype(np.uint16);im[176:176+L.shape[0],x:x+L.shape[1]]=(L[...,:3]*a+q*(255-a))//255
    for a_,b_,t,k_,c_ in((3,SC0,'FROM PIXELS',14,WHITE),(SC0,C0-B(1.6),'TO THREE D',14,TEAL),(C0-B(1.6),FINE,'PICK A COLOR',13,ARA),(FINE,TD,'READY!',18,ARA)):
        if a_<=f<b_:ct(im,GL,t.replace('THREE D','3D'),322,k_,c_,int((f-a_)*1.1)+1)
    return im
# ---------- finale su Savanya
_ff={}
def fiamme():
    rn=np.random.default_rng(21);h=np.zeros((162,90));xs=np.arange(90);yy=np.arange(162)[:,None]
    for f in range(TD-2,N):
        for it in(0,1):
            t=f+it*.5;a=h;g1=np.zeros_like(a);g2=np.zeros_like(a);g1[:-1]=a[1:];g2[:-2]=a[2:];b=(np.roll(g1,1,1)+g1*1.3+np.roll(g1,-1,1)+g2*.7)/4
            fr=cv2.GaussianBlur(rn.random(a.shape),(0,0),1.1);fr=np.clip((fr-.5)*4.2+.5,0,1);li=.95+.75*np.sin(xs*.62+t*.45+1.7*np.sin(yy*.16+t*.30))*np.sin(xs*.27-t*.21);h=np.clip(b-fr*.075*li,0,1)
            for q0 in(AT,FN+4):
                if q0<=t<q0+13:
                    w=np.linspace(0,6.283,120);Q=(cams(t)(np.c_[44*np.cos(w),-8+40*np.sin(w),np.full(120,-3)])//12).astype(int);m=(Q[:,0]>=0)&(Q[:,0]<90)&(Q[:,1]>=0)&(Q[:,1]<160);h[Q[m,1],Q[m,0]]=1-.25*(t-q0)/13
        _ff[f]=np.digitize(h[:160],(.16,.40,.64,.86)).astype(np.uint8)
def cams(f):
    t=(f-TD)/(N-TD);return camera(0,0,50,470-70*io(t*1.3),8,-26+40*t)
SCO=[]
def scop(f0,n):
    for _ in range(n):
        a=rg.uniform(0,6.28);r=200*rg.uniform(.35,1);SCO.append((f0,r*np.cos(a),r*np.sin(a),280*rg.uniform(.5,1),FU[int(rg.integers(4))],rg.uniform(1.6,3.2)))
scop(AT,80);scop(FN+4,50)
def savanya(f):
    im=np.empty((1920,1080,3),np.uint8);C=cams(f);g_=int(f)
    if AT<=f<AT+9:e=3*(1-(f-AT)/9);C.p=C.p+np.array([e*(-1)**g_,0,e*(-1)**(g_//2)])
    colora(99999);pianeta(im,C);lastra(im,C,'terrazza',0,-10,-29,400,580,0,26,76,(92,44,84),om=False)
    t=(f-TD)/(AT-TD);z=-2.8+(200*(1-t**1.7) if t<1 else 0);yaw=720*(1-t) if t<1 else 0;sc=1.;k=int(f-AT)
    if 0<=k<7:sc=[.84,.8,.88,1.05,1.06,1.02,.99][k]
    if not _ff:fiamme()
    if g_ in _ff:G.stampa(im,_ff[g_])
    if f>=FN-8:q=(f-FN+8)/12;z+=salto(f,FN-8,12,18);yaw+=360*io(q)
    M.mini(im,C,0,-8,z,alt=100,yaw=yaw,schiac=sc,suolo=-3.,ss=_q)
    for f0,a,b,c,co,d in SCO:
        w=(f-f0)/30
        if 0<=w<1.7:
            zz=c*w-330*w*w;P=(np.array([a*w,-8+b*w,zz])-C.p)@C.M.T
            if zz>0 and P[2]>40:
                s=max(6,int(2637*d/P[2]))//2*2;u,v=int(2637*P[0]/P[2]+540)//4*4,int(2637*P[1]/P[2]+960)//4*4
                if 0<=u<1080-s and 0<=v<1920-s:im[v:v+s,u:u+s]=co
    return im
_q=2
def completo(f):
    global _q
    if f<TD:_q=2;return officina(f)
    vel=f<AT+4 or FN-8<=f<FN+5;_q=1 if vel else 2;Z=[savanya(f+k*.1).astype(np.uint16) for k in range(5)] if vel else [savanya(f).astype(np.uint16)]
    im=((sum(Z)+len(Z)//2)//len(Z)).astype(np.uint8)
    sfuma(im,0,640,True,VIO,150,1.5);sfuma(im,1400,1920,False,VIO,165,3.)
    L=D.logo;a=L[...,3:].astype(np.uint16);x=(1080-L.shape[1])//2;q=im[176:176+L.shape[0],x:x+L.shape[1]].astype(np.uint16);im[176:176+L.shape[0],x:x+L.shape[1]]=(L[...,:3]*a+q*(255-a))//255
    if f>=AT:ct(im,GL,'PROF GIRAF',330,16,ARA,int((f-AT)*1.1)+1)
    if f>=FN+2:ct(im,DP,'READY TO EXPLORE MARSYLVANIA!',1500,7,TEAL,int((f-FN-2)*1.4)+1)
    return im
_v=None
def frame(f):
    global _v
    if TD<=f<TD+18 and _v is None:_v=completo(TD-1)
    im=completo(f)
    if TD<=f<TD+18:
        p=-.05+1.32*((f-TD+1)/18)**.8;d=G.RUG-p;Q=lambda m:cv2.resize(m.astype(np.uint8),(1080,1920),interpolation=cv2.INTER_NEAREST)>0
        m=Q(d>0);im[m]=_v[m];im[Q((d>0)&(d<.045))]=(34,14,10)
        for a_,b_,c_ in((-.035,0,FU[0]),(-.085,-.035,FU[1]),(-.135,-.085,FU[2]),(-.17,-.135,FU[3])):im[Q((d>a_)&(d<=b_))]=c_
        for a_,b_,c_ in((-.20,-.17,FU[2]),(-.235,-.20,FU[1]),(-.27,-.235,FU[0])):im[Q((d>a_)&(d<=b_)&(G.GRA>.35))]=c_
    return im
def audio():
    sr=44100;n=int(N/30*sr);o=np.zeros(n+sr);rn=np.random.default_rng(4);b=BT/30;hz=lambda m:440*2**((m-69)/12);F_=lambda f:f/30
    def nota(t,d,m,v=.1,du=.25,sl=0,tri=False):
        k=int(d*sr);x=np.arange(k)/sr;ph=np.cumsum(hz(m)*2**(sl*x/d/12))/sr;y=2*np.abs(2*(ph%1)-1)-1 if tri else np.where(ph%1<du,1.,-1.);i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=(y*np.minimum(1,x*200)*np.exp(-x*2.6/d)*np.minimum(1,(d-x)*80)*v)[:len(o)-i]
    def rum(t,d,v,al=1.):
        k=int(d*sr);x=np.arange(k)/sr;q=max(1,int(4*al));y=np.repeat(rn.uniform(-1,1,k//q+1),q)[:k]*np.exp(-x*5/d)*v;i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=y[:len(o)-i]
    def cassa(t,v=.4):k=int(.16*sr);x=np.arange(k)/sr;i=int(t*sr);o[i:i+k]+=np.sin(2*np.pi*(150*np.exp(-x*22)+45)*x)*np.exp(-x*18)*v
    def soffio(t,d,v,al=2.):
        k=int(d*sr);x=np.linspace(0,1,k);y=np.convolve(rn.uniform(-1,1,k),np.ones(int(5*al))/np.sqrt(5*al),'same')*np.sin(np.pi*x**.5)**2*v;i=int(t*sr);o[i:i+k]+=y[:max(0,len(o)-i)]
    A=[(48,55,64),(45,52,60),(41,48,57),(43,50,59)];ME=[76,None,79,None,84,83,79,None, 76,None,72,74,76,None,None,None, 77,None,81,None,84,86,84,81, 79,None,74,77,79,None,83,None]
    for q in range(NB-1):   # la musica si riempie insieme ai colori
        t=q*b;f=q*BT;liv=0 if f<SC0 else 1 if f<C0 else min(5,2+(f-C0)//(2*PASSO)) if f<TD else 6;c=A[(q//4)%4]
        if TD-BT<f<AT:continue
        for j in range(4):
            nota(t+j*b/4,b/4,c[j%3]+24,.028,.125)
            if liv>=1 and j%2==0:nota(t+j*b/4,b/2*.9,c[0]-12+(12 if j else 0),.18,tri=True)
            if liv>=3:rum(t+j*b/4,.03,.05 if j%2==0 else .09,.3)
        if liv>=2:cassa(t,.36)
        if liv>=3 and q%2:rum(t,.13,.17)
        if liv>=4:
            for j in range(4):
                m=ME[(q*4+j)%32]
                if m:nota(t+j*b/4,b/4*.95,m,.055 if liv<6 else .068,.25 if liv<6 else .5)
    for i in range(26):nota(rn.uniform(.03,.8),.04,int(rn.choice([84,88,91,96])),.03,.5)
    nota(F_(SC0),F_(SC1-SC0),60,.045,.5,24);nota(F_(SC1),.3,84,.07,.5)
    for i in range(8):
        t=F_(C0+i*PASSO);rum(t,.02,.25,.5);nota(t,.05,72,.05,.5);m=[60,62,64,67,69,72,74,76][i]+12
        cassa(t+.3,.25);nota(t+.3,.10,m-12,.09,.5,12);nota(t+.38,.22,m,.075,.25);nota(t+.45,.22,m+7,.05,.25)
    for i,m in enumerate((72,76,79,84,88)):nota(F_(FINE)+i*.06,.25,m,.06,.5)
    soffio(F_(TD-2),.9,.26,3);cassa(F_(TD),.6);rum(F_(TD),.5,.2,3)
    for q in(AT,FN+4):cassa(F_(q),.6);rum(F_(q),.25,.24,2.5);soffio(F_(q),.7,.13)
    for i,m in enumerate((60,64,67,72,76,79)):nota((NB-1)*b+i*.045,.44-.04*i,m+12,.06,.25)
    o=o[:n];o[-int(.1*sr):]*=np.linspace(1,0,int(.1*sr));o=np.tanh(o*1.2);o*=.8/np.abs(o).max()
    with wave.open('a.wav','wb') as W_:W_.setnchannels(1);W_.setsampwidth(2);W_.setframerate(sr);W_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if _b[0]=='a':audio();sys.exit()
    if _b[0]=='i':print(dict(SC0=SC0,SC1=SC1,C0=C0,PASSO=PASSO,FINE=FINE,TD=TD,AT=AT,FN=FN,N=N));sys.exit()
    if _b[0]=='t':
        L=[int(x) for x in _b[1].split(',')];s=float(_b[2]);n=int(_b[3]);fr=[cv2.resize(frame(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in L]
        while len(fr)%n:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+n],1) for i in range(0,len(fr),n)])[...,::-1]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_b[3]],stdin=subprocess.PIPE)
    for q in range(int(_b[1]),int(_b[2])):p.stdin.write(frame(q).tobytes())
    p.stdin.close();sys.exit(p.wait())
