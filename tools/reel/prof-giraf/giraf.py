import sys,os,subprocess,wave
_a=sys.argv[1:];sys.argv=sys.argv[:1]
import tavolo as V
from tavolo import *
from strati import mini
os.chdir('/tmp/pg')
FU=[(196,60,24),(247,124,28),(253,206,48),(255,246,205)];ARA=(255,138,40)
def nuova(k,t):   # stesse riduzioni di tavolo.py per scheda, carta e dardo di Prof Giraf
    h,w=t.shape[:2];L=[]
    for i in range(6):
        q=t if i==0 else cv2.resize(t,(max(2,w>>i),max(2,h>>i)),interpolation=cv2.INTER_AREA)
        q=cv2.copyMakeBorder(q,1,1,1,1,cv2.BORDER_REPLICATE);z=q[...,3].copy();z[0]=z[-1]=0;z[:,0]=z[:,-1]=0;q[...,3]=z;L.append(q)
    V.MIP[k]=L
SCH=X.op(X.P+'marsylvania/schede/prof-giraf-en.webp','RGB')
nuova('scheda',X.tondo(SCH,44));nuova('spada',X.tondo(X.op(X.P+'racconti/giraf/carta-dardo-en.webp','RGB'),36))
from scipy import ndimage as nd
def dardo_():
    a=SCH[830:1130,690:1010];bi=(a.min(-1)>232);lb,_=nd.label(bi);t=(lb!=lb[0,0]);t=nd.binary_opening(t,np.ones((5,5)));lb,n=nd.label(t);k=1+int(np.argmax(nd.sum(t,lb,range(1,n+1))));m=lb==k
    ys,xs=np.nonzero(m);o=np.dstack([a,(m*255).astype(np.uint8)])[ys.min():ys.max()+1,xs.min():xs.max()+1];d=int(np.hypot(*o.shape[:2]))+8;h,w=o.shape[:2];q=np.zeros((d,d,4),np.uint8);q[(d-h)//2:(d-h)//2+h,(d-w)//2:(d-w)//2+w]=o
    M=cv2.getRotationMatrix2D((d/2,d/2),-np.degrees(np.arctan2(h,w)),1);return cv2.warpAffine(q,M,(d,d),flags=cv2.INTER_NEAREST)
# ---------- Savanya al tramonto: fondale curvo, pianura gialla, terrazza di pietra ----------
GR=np.array([.88,.72,.88])
sc=X.op(X.P+'marsylvania/scena-prof-giraf.webp','RGB');sc=np.clip(sc*GR,0,255).astype(np.uint8)
CIELO=tuple(int(v) for v in np.median(sc[4:20,300:420].reshape(-1,3),0));PIANA=tuple(int(v) for v in np.median(sc[330:380,150:300].reshape(-1,3),0))
_str=np.concatenate([sc[:392,::-1],sc[:392],sc[:392,::-1]],1)      # specchiata ai lati: l'osservatorio diventa intero
RAG,SCA,PAS=950.,1.5,48
FET=[]
for i in range(0,_str.shape[1],PAS):
    t=cv2.resize(_str[:,i:i+PAS],None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST);nuova(f'bg{i}',np.dstack([t,np.full(t.shape[:2],255,np.uint8)]))
    a0,a1=[(q-(768+425))*SCA/RAG for q in(i,i+PAS)];FET.append((f'bg{i}',a0-.0006,a1+.0006))
def pietra():
    b=np.array([203,134,147])*GR;u=20;h,w=1740,1200;im=np.empty((h,w,3),np.uint8);im[:]=b;r=np.random.default_rng(6)
    for _ in range(46):
        x,y,l=int(r.integers(1,w//u-8))*u,int(r.integers(1,h//u-2))*u,int(r.integers(2,7))*u;im[y:y+u,x:x+l]=np.clip(b*(1.13 if r.random()<.55 else .88),0,255)
        if r.random()<.5:im[y+u:y+2*u,x+u:x+l+u]=im[y,x]
    t=X.tondo(im,230);m=t[...,3]>128
    for k,c in((3*u,np.array([226,170,170])*GR),(u,np.array([88,38,78]))):
        e=cv2.erode(np.pad(m,1).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,2*k+1)))[1:-1,1:-1]>0;q=m&~e;t[q,:3]=c
    return t
nuova('terrazza',pietra())
_r=np.random.default_rng(12);ERBA=[(a,d,l,c) for a,d,l,c in zip(_r.uniform(-3.14,3.14,220),_r.uniform(330,930,220),_r.uniform(14,46,220),_r.integers(0,3,220))]
def pianeta(im,C):
    im[:]=PIANA
    for a,d,l,c in ERBA:
        x,y=d*np.sin(a),d*np.cos(a);P=np.array([(x-l,y-5,-30),(x+l,y-5,-30),(x+l,y+5,-30),(x-l,y+5,-30)],float)
        if (((P-C.p)@C.M.T)[:,2]>60).all():
            S=C(P)
            if S[:,0].max()>0 and S[:,0].min()<1080 and S[:,1].max()>0 and S[:,1].min()<1920:poli(im,S,[tuple(int(v*k) for v in PIANA) for k in(.88,1.10,.80)][c])
    vis=[]
    for k,a0,a1 in FET:
        q=[(RAG*np.sin(a),RAG*np.cos(a)) for a in(a0,a1)];P=np.array([(*q[0],-30),(*q[1],-30)],float)
        if (((P-C.p)@C.M.T)[:,2]<200).any():continue
        S=C(P)
        if S[:,0].max()<-5 or S[:,0].min()>1085:continue
        vis.append((k,q))
    al=392*SCA
    for k,q in vis:poli(im,C([(*q[0],al-32),(*q[1],al-32),(*q[1],1500),(*q[0],1500)]),CIELO)
    for k,q in vis:quad(im,k,C([(*q[0],al-30),(*q[1],al-30),(*q[1],-30),(*q[0],-30)]))
DARDO=dardo_();nuova('dardo',DARDO)
def piazza(im,cx,cy,l,ang):   # dardo con la punta verso ang (0 = destra)
    a=np.radians(ang);u=np.array([np.cos(a),np.sin(a)])*l/2;v=np.array([-u[1],u[0]]);c=np.array([cx,cy]);quad(im,'dardo',[c-u-v,c+u-v,c+u+v,c-u+v])

BT=14;NB=51;N=BT*NB;B=lambda b:int(round(b*BT))
GIU=B(1.1);TB=B(8);ATT_=TB+22;VIA=TB+34;TA,TS,TG,TI=B(13),B(18),B(22),B(28.5)
TC=B(31);SL=[B(38),B(39),B(40)];TD=SL[2]+9;SU=TD+13;TF=B(46)
def expo(t):t=cl(t,0,1);return 1-2.**(-9*t) if t<1 else 1.
def pop(t):t=cl(t,0,1);return 1+2.7*(t-1)**3+1.7*(t-1)**2
# ---------- camera: scatti secchi, poi scivolate lente ----------
GXC=80.          # quanto e' in piedi la carta quando brucia
K=[(0,0,0,66,620,16,-60,0),(GIU,0,0,46,470,9,-24,0),(TB-4,0,0,46,390,7,16,0),(TB+18,0,-6,16,650,60,6,0),(B(11),0,-3,0,592,73,0,0),(TA,0,-3,0,578,74,0,0),
 (TA+24,40,28,0,330,71,5,0),(TS,40,28,0,318,71,3,0),(TS+22,-46,-36,0,300,70,-5,0),(TG,-46,-36,0,290,70,-3,0),(TG+24,46,-33,0,300,70,5,0),(TI,46,-33,0,290,70,3,0),(TI+20,-8,-34,0,215,70,0,0),(TC-1,-8,-34,0,190,70,-2,0),
 (TC+18,0,-34,74,430,8,-6,1),(SL[0]-2,0,-34,74,405,8,3,0),(TD,0,-34,74,398,8,3,0)]
K2=[(TD,0,0,58,680,16,-40,0),(SU+8,0,0,62,640,9,-18,1),(TF,0,-2,64,615,8,10,0),(N,0,-2,66,650,7,-10,0)]
def cam(f):
    L=K if f<TD else K2
    for (a,*p,_),(b,*q,e) in zip(L,L[1:]):
        if f<=b:
            t=(f-a)/(b-a);t=expo(t) if e else (io(t) if b-a<40 else t);return camera(*[x+(y-x)*t for x,y in zip(p,q)])
    return camera(*L[-1][1:7])
# ---------- caramelle e zuccherini ----------
rg=np.random.default_rng(8);PAL=[FU[0],FU[1],FU[1],FU[2],FU[3]]
SCOP=[]
def scoppio(f0,x,y,z,n,v,su):
    for _ in range(n):
        a=rg.uniform(0,6.28);r=v*rg.uniform(.35,1);SCOP.append((f0,x,y,z,r*np.cos(a),r*np.sin(a),su*rg.uniform(.5,1),PAL[int(rg.integers(5))],rg.uniform(1.6,3.2)))
scoppio(GIU,0,-6,3,60,190,230);scoppio(ATT_,0,-6,5,30,150,170);scoppio(TC,-8,-33,6,70,150,330)
for _q in range(TC+14,TD,5):scoppio(_q,float(rg.uniform(-40,40)),-40,40,3,40,190)
scoppio(SU+10,34,-34,3,70,200,280);scoppio(TF,0,0,150,60,200,60)
def confetti(im,C,f):
    for f0,x,y,z,a,b,c,col,d in SCOP:
        t=(f-f0)/30
        if t<0 or t>1.7:continue
        zz=z+c*t-330*t*t
        if zz<0:continue
        q=(np.array([x+a*t,y+b*t,zz])-C.p)@C.M.T
        if q[2]<40:continue
        s=max(6,int(F*d/q[2]))//2*2;u,v=int(F*q[0]/q[2]+540)//4*4,int(F*q[1]/q[2]+960)//4*4
        if 0<=u<1080-s and 0<=v<1920-s: im[v:v+s,u:u+s]=col
def raggi(im,cx,cy,f,al):
    for i in range(12):
        a=i*np.pi/6+f*.018;r=1500;poli(im,np.array([(cx,cy),(cx+r*np.cos(a-.13),cy+r*np.sin(a-.13)),(cx+r*np.cos(a+.13),cy+r*np.sin(a+.13))]),(255,150,60),.20*al)
COL_=(0,0)
def pg(f):
    sc=1.;x,y,z,yaw,inc=0,-6,-2.8,0,0
    def molla(q):
        k=int(f-q);return [.84,.8,.88,1.05,1.06,1.02,.99][k] if 0<=k<7 else 1.
    if f<GIU: t=f/GIU;z+=125*(1-t**1.9);yaw=720*(1-t)
    elif f<TB:
        z+=salto(f,GIU+1,9,9);sc=molla(GIU);t=(f-B(2.2))/(B(7.4)-B(2.2));t=max(0,min(1,t));yaw=-360*(.5*t+.5*io(t))   # giro completo su se stesso
    elif f<ATT_: t=(f-TB)/22;z+=4*110*t*(1-t)+4.5*t;yaw=360*io(t)
    elif f<VIA: z+=4.5;sc=molla(ATT_)
    else: t=min(1,(f-VIA)/16);z+=4.5*(1-t)+4*50*t*(1-t);x=(66 if f>=TC else 84)*io(t);y=-6+(120 if f>=TC else 205)*io(t);inc=10*np.sin(t*np.pi)
    if f>=TD:
        x,y,z,yaw,inc=47,-40,-2.8,-6,0;q=SU+10;t=(f-TD)/(q-TD)
        if t<1:z+=230*(1-t**1.6);yaw=-6+540*(1-t)
        sc=molla(q)
        for h in(B(43),B(44),TF+4):
            if f>=h:z+=salto(f,h,11,16);yaw+=360*io((f-h)/13) if h==TF+4 else 0;sc*=molla(h+11)
    return x,y,z,yaw,sc,inc
_ss=2
def carta(f):
    p=expo((f-TC)/20);w=f-TC;x,y,z=-8*(1-p),-33-5*p,2+70*p+3*np.sin(w*.16);gy=9*np.sin(w*.09)*min(1,w/30)
    for q in SL:
        if q-3<=f<q+6:e=np.sin((f-q+3)/9*np.pi);z+=9*e;gy+=24*e
    return x,y,z,gy,.32+.68*p,p
# ---------- fuoco a pixel (celle da 12): due strati, dietro e davanti alla carta ----------
CE=12;GW,GH=90,160;_f={}
SH=[((-140,1330),(1230,560)),((1230,900),(-150,1240)),None]
def pos(i,f):   # posizione schermo del dardo i-esimo, dimensione, angolo
    k=(f-SL[i])/9
    if i<2:
        a,b=np.array(SH[i][0],float),np.array(SH[i][1],float);e=b-a;return a+e*k,300,np.degrees(np.arctan2(e[1],e[0]))
    c=cam(f)([[0,-38,72]])[0];return c+np.array([0,-60*np.sin(min(1,k)*np.pi)]),120+1500*max(0,k)**2.6,-45+25*max(0,k)
def simula():
    rn=np.random.default_rng(21);h=[np.zeros((GH+2,GW)),np.zeros((GH+2,GW))];xs=np.arange(GW)
    yy,xx=np.mgrid[0:GH+2,0:GW]
    for f in range(TC-1,N):
        for it in(0,1):
            t=f+it*.5
            for s in(0,1):
                a=h[s];g1=np.zeros_like(a);g2=np.zeros_like(a);g1[:-1]=a[1:];g2[:-2]=a[2:]
                b=(np.roll(g1,1,1)+g1*1.3+np.roll(g1,-1,1)+g2*.7)/4
                fr=cv2.GaussianBlur(rn.random(a.shape),(0,0),1.1);fr=np.clip((fr-.5)*4.2+.5,0,1)
                li=.95+.75*np.sin(xs*.62+t*.45+1.7*np.sin(yy*.16+t*.30))*np.sin(xs*.27-t*.21);h[s]=np.clip(b-fr*(.062*li if s==0 else .10),0,1)
            if TC<=t<TD:
                C=cam(t);x,y,z,gy,k,p=carta(t);a=np.radians(gy);g=np.radians(720*(1-p));b=np.radians(GXC*p);viva=max(0,1-(t-TC)/34)
                if any(q<=t<q+12 for q in SL):viva=1
                n=260;q=rn.random((n,2))-.5;lato=rn.integers(0,2,n);q[np.arange(n),lato]=np.sign(q[np.arange(n),lato])*.5;P=np.c_[q*[63*k,88*k],np.zeros(n)]
                Rz=np.array([[np.cos(g),-np.sin(g),0],[np.sin(g),np.cos(g),0],[0,0,1]]);Ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);Rx=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])
                S=(C(P@(Rx@Ry@Rz).T+[x,y,z])//CE).astype(int);on=.5+.5*np.sin(S[:,0]*.55+t*.31)*np.sin(S[:,0]*.23-t*.17+S[:,1]*.2);m=(S[:,0]>=0)&(S[:,0]<GW)&(S[:,1]>=0)&(S[:,1]<GH)
                h[0][S[m,1],S[m,0]]=np.maximum(h[0][S[m,1],S[m,0]],(.5+.5*on[m])*(.8+.2*viva)+.25*viva)
            for i in(0,1):
                if SL[i]<=t<SL[i]+9:
                    c,l,an=pos(i,t);u=np.array([np.cos(np.radians(an)),np.sin(np.radians(an))])
                    for d in np.linspace(-150,20,14):
                        q=(c+u*d)/CE;r_=1.5+2.4*max(0,1-abs(d+40)/130);m=(xx-q[0])**2+(yy-q[1])**2<r_*r_;h[1][m]=1
            for q0,(cx,cy),du in((SU+10,(47,-40),12),(TF+15,(47,-40),12)):
                if q0<=t<q0+du:
                    a=np.linspace(0,6.283,90);S=(cam(t)(np.c_[cx+40*np.cos(a),cy+38*np.sin(a),np.full(90,-3)])//CE).astype(int);m=(S[:,0]>=0)&(S[:,0]<GW)&(S[:,1]>=0)&(S[:,1]<GH);h[0][S[m,1],S[m,0]]=1-.3*(t-q0)/du
        _f[f]=[np.digitize(v[:GH],(.16,.40,.64,.86)).astype(np.uint8) for v in h]
PF=np.array([(0,0,0)]+FU,np.uint8)
def stampa(im,q):
    q=cv2.resize(q,(1080,1920),interpolation=cv2.INTER_NEAREST);m=q>0;im[m]=PF[q[m]]
def fuoco(im,f,s):
    if not _f:simula()
    if int(f) in _f:stampa(im,_f[int(f)][s])
def volo(im,f):
    for i in range(3):
        if SL[i]<=f<SL[i]+9:c,l,a=pos(i,f);piazza(im,c[0],c[1],l,a)
def scena(f):
    im=np.empty((1920,1080,3),np.uint8);g=int(f)
    C=cam(f);pianeta(im,C)
    for q,s in((GIU,3.2),(ATT_,1.8),(TC,2.),(SU+10,3.),(SL[0]+4,1.4),(SL[1]+4,1.4)):
        if q<=f<q+9:e=s*(1-(f-q)/9);C.p=C.p+np.array([e*(-1)**g,0,e*(-1)**(g//2)])
    V.SUOLO=-3.
    lastra(im,C,'terrazza',0,-10,-29,400,580,0,26,76,(92,44,84),om=False)
    P=pg(f);st=lambda om=True:mini(im,C,P[0],P[1],P[2],alt=75 if f<TD else 86,yaw=P[3],schiac=P[4],incl=P[5],suolo=V.SUOLO,ss=_ss,ombra=om)
    fuori=TA+20<=f<TC
    if f<TD:
        if f>=VIA+7 and f<TC and not fuori:st()      # passato dietro la scheda
        if f>=TB+2:
            p=back((f-TB-2)/17);lastra(im,C,'scheda',430*(1-p),-30*(1-p),-3,200,143.7,-200*(1-p),1.6,3.5)
        if f<VIA+7:
            V.SUOLO=-1.4 if f>=TB+14 else -3.;st()
        if f>=TC:
            t=(f-TC)/20;p=expo(t);cx,cy=C([[0,-38,72]])[0];im[:]=cv2.addWeighted(im,1-.42*min(1,t*2),np.full_like(im,(46,18,64)),.42*min(1,t*2),0);raggi(im,cx,cy,f,min(1,t*1.5));st()
            w=f-TC;k=.32+.68*p;gy=9*np.sin(w*.09)*min(1,w/30);x,y,z=-8*(1-p),-33-5*p,2+70*p+3*np.sin(w*.16)
            fuoco(im,f,0)
            if f>=TC+16:confetti(im,C,f)
            x,y,z,gy=carta(f)[:4]
            lastra(im,C,'spada',x,y,z,63*k,88*k,0,.8,3.2*k,(225,228,235),gx=GXC*p,gy=gy,gz=720*(1-p),om=False);fuoco(im,f,1);volo(im,f)
    else:
        st()
        a=pop((f-TD-2)/18);b=pop((f-TD-7)/18);ga=68*a;gb=64*b
        lastra(im,C,'scheda',0,52,-3+71.85*abs(np.sin(np.radians(ga))),200,143.7,0,1.6,3.5,gx=ga)
        lastra(im,C,'spada',-46,-28,-3+44*abs(np.sin(np.radians(gb)))+(salto(f,B(44.5),10,12)),63,88,7,.8,3.2,(225,228,235),gx=gb,gz=360*(1-expo((f-B(44.5))/14)) if False else 0)
        fuoco(im,f,0);st(False)
    if not TC+16<=f<TD:confetti(im,C,f)
    return im
SC=[(3,GIU,[('MEET',WHITE,12)]),(GIU,TB+4,[('MEET',WHITE,8),('PROF GIRAF',ARA,16)]),(TB+16,TI+4,[('CHARACTER SHEET',WHITE,10)]),
 (TI+8,TC,[('STARTING ITEM',WHITE,11)]),(TC+5,TD,[('SAVANYA DART',TEAL,14)]),(SU+10,TF,[('TAKE NOTES!',ARA,14)]),(TF,N,[('PROF GIRAF',ARA,16)])]
VIO=(44,20,66)
def sfuma(im,y0,y1,su,c,fo,ri):
    h=y1-y0;a=np.linspace(1,0,h) if su else np.linspace(0,1,h);a=(np.minimum(1,a*ri)*fo).astype(np.uint16)[:,None,None];r=im[y0:y1];r[:]=(np.array(c,np.uint16)*a+r*(255-a))//255
def testi(im,f):
    sch=TB+4<=f<TC+3;sfuma(im,0,640,True,VIO,245 if sch else 150,3.2 if sch else 1.5);sfuma(im,1370 if sch else 1400,1920,False,VIO,235 if sch else 165,3.6 if sch else 3.)
    L=D.logo;a=L[...,3:];y,x=176,(1080-L.shape[1])//2;q=im[y:y+L.shape[0],x:x+L.shape[1]].astype(np.uint16);im[y:y+L.shape[0],x:x+L.shape[1]]=(L[...,:3]*a+q*(255-a))//255
    for a,b,r in SC:
        if a<=f<b:
            y=330
            for i,(t,c,k) in enumerate(r):
                n=None if (a==GIU and i==0) or a==TF else int((f-a)*1.1)+1;ct(im,GL,t,y,k,c,n);y+=5*k+34
    Y=1500;g=lambda s,e:s<=f<e;w=lambda s:int((f-s)*1.4)+1
    if g(B(2.5),TB): ct(im,DP,'TEACHER OF FIRES AND CURRENTS',Y,6,WHITE,w(B(2.5)))
    if f>=TF+8: ct(im,DP,'READY TO EXPLORE MARSYLVANIA!',Y,7,TEAL,w(TF+8))
def completo(f):
    # otturatore: tre istanti per fotogramma, cosi' i movimenti veloci scorrono
    global _ss
    vel=any(a<=f<b for a,b in((0,GIU+4),(TB,TB+25),(TC,TC+19),(TD,SU+13)))
    _ss=1 if vel else 2
    S=[scena(f+k*.075).astype(np.uint16) for k in range(7)] if vel else [scena(f).astype(np.uint16)]
    im=((sum(S)+len(S)//2)//len(S)).astype(np.uint8);testi(im,f);return im
_v=None
_n=np.random.default_rng(3);GRA=_n.random((GH,GW));_y,_x=np.mgrid[0:GH,0:GW]
_l=cv2.GaussianBlur(_n.random((GH,GW)),(0,0),5);_l=(_l-_l.mean())/_l.std();_m=cv2.GaussianBlur(_n.random((GH,GW)),(0,0),1.6);_m=(_m-_m.mean())/_m.std()
RUG=np.hypot(_x-45,(_y-82)*.92)/92+.045*_l+.022*_m
def frame(f):
    global _v
    im=completo(f)
    if TD<=f<TD+18:      # l'ultimo dardo brucia lo schermo dal centro
        if _v is None:_v=completo(TD-1)
        p=-.05+1.32*((f-TD+1)/18)**.8;d=RUG-p;Q=lambda m:cv2.resize(m.astype(np.uint8),(1080,1920),interpolation=cv2.INTER_NEAREST)>0
        m=Q(d>0);im[m]=_v[m];im[Q((d>0)&(d<.045))]=(34,14,10)
        for a_,b_,c_ in((-.035,0,FU[0]),(-.085,-.035,FU[1]),(-.135,-.085,FU[2]),(-.17,-.135,FU[3])):im[Q((d>a_)&(d<=b_))]=c_
        for a_,b_,c_ in((-.20,-.17,FU[2]),(-.235,-.20,FU[1]),(-.27,-.235,FU[0])):im[Q((d>a_)&(d<=b_)&(GRA>.35))]=c_
    return im
def audio():
    sr=44100;n=int(N/30*sr);o=np.zeros(n+sr);rn=np.random.default_rng(4);b=BT/30;hz=lambda m:440*2**((m-69)/12)
    def nota(t,d,m,v=.1,du=.25,sl=0,tri=False):
        k=int(d*sr);x=np.arange(k)/sr;ph=np.cumsum(hz(m)*2**(sl*x/d/12))/sr;y=2*np.abs(2*(ph%1)-1)-1 if tri else np.where(ph%1<du,1.,-1.);i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=(y*np.minimum(1,x*200)*np.exp(-x*2.6/d)*np.minimum(1,(d-x)*80)*v)[:len(o)-i]
    def rum(t,d,v,al=1.,sale=False):
        k=int(d*sr);x=np.arange(k)/sr;q=max(1,int(4*al));e=(x/d)**2 if sale else np.exp(-x*5/d);y=np.repeat(rn.uniform(-1,1,k//q+1),q)[:k]*e*v;i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=y[:len(o)-i]
    def cassa(t,v=.4):k=int(.16*sr);x=np.arange(k)/sr;i=int(t*sr);o[i:i+k]+=np.sin(2*np.pi*(150*np.exp(-x*22)+45)*x)*np.exp(-x*18)*v
    A=[(50,57,62),(53,57,62),(58,62,65),(57,61,64)];M=[74,None,77,None,81,79,77,79, 81,None,None,77,74,None,72,74, 74,None,77,79,82,None,81,79, 81,79,76,None,73,76,81,None]
    F=lambda f:f/30
    for q in range(NB-1):
        t=q*b;c=A[(q//2)%4];pieno=q>=1.5 and not TC-2*BT<=q*BT<TC
        for j in range(4):
            if pieno:nota(t+j*b/4,b/4*.9,c[0]-24+(12 if j%2 else 0),.17,tri=True);nota(t+j*b/4,b/4,c[j%3]+12,.03,.125);rum(t+j*b/4,.03,.05 if j%2==0 else .09,.3)
        if pieno:
            cassa(t);
            if q%2:rum(t,.13,.17)
            for j in range(4):
                m=M[(q*4+j)%32]
                if m:nota(t+j*b/4,b/4*.95,m-(0 if q*BT<TC or q*BT>=TD else 0),.062,.25 if q*BT<TD else .5)
    for q,v in((GIU,.6),(ATT_,.5),(SU+10,.6)):cassa(F(q),v);rum(F(q),.22,v*.45,2.5)
    nota(F(2),F(GIU-2),96,.05,.5,-30);nota(F(TB),F(20),60,.05,.5,19);rum(F(TB),.45,.13,3,True)
    for q in(TA+4,TS+4,TG+4,TI+4,TD):rum(F(q-2),.2,.16,2);nota(F(q),.09,88,.05,.5)
    rum(F(TI+16),F(TC-TI-16),.16,1.5,True)
    for i in range(8):nota(F(TC-16+i*1.8),.07,64+i*3,.05,.5)
    for i,m in enumerate((72,76,79,84,88,91)):nota(F(TC)+i*.045,.22,m,.07,.5)
    # fuoco: soffio, scoppiettii, dardi
    def soffio(t,d,v,al=2.):
        k=int(d*sr);x=np.linspace(0,1,k);y=np.convolve(rn.uniform(-1,1,k),np.ones(int(5*al))/np.sqrt(5*al),'same')*np.sin(np.pi*x**.5)**2*v;i=int(t*sr);o[i:i+k]+=y[:max(0,len(o)-i)]
    soffio(F(TC),1.,.13);soffio(F(TC)+.6,F(TD-TC)-.6,.022,3)
    for _ in range(60):rum(F(TC)+rn.uniform(.2,F(TD-TC)),.012,rn.uniform(.05,.16),.4)
    for i,q in enumerate(SL):soffio(F(q-1),.42,.17,1.2);nota(F(q),.26,62+i*3,.07,.5,22);cassa(F(q)+.05,.3)
    soffio(F(TD-2),.9,.26,3);cassa(F(TD),.7);rum(F(TD),.5,.22,3)
    for q in(SU+10,TF+15):soffio(F(q),.7,.12)
    for q in(B(43)+11,B(44)+11,TF+15):cassa(F(q),.25);nota(F(q-10),F(9),67,.035,.5,12)
    for i,m in enumerate((69,72,76,81,84,88)):nota((NB-1)*b+i*.045,.44-.04*i,m,.06,.25)
    o=o[:n];o[-int(.1*sr):]*=np.linspace(1,0,int(.1*sr));o=np.tanh(o*1.2);o*=.8/np.abs(o).max()
    with wave.open('a.wav','wb') as W_:W_.setnchannels(1);W_.setsampwidth(2);W_.setframerate(sr);W_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if _a[0]=='a':audio();sys.exit()
    if _a[0]=='t':
        L=[int(x) for x in _a[1].split(',')];s=float(_a[2]);n=int(_a[3]);fr=[cv2.resize(frame(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in L]
        while len(fr)%n:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+n],1) for i in range(0,len(fr),n)])[...,::-1]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_a[3]],stdin=subprocess.PIPE)
    for q in range(int(_a[1]),int(_a[2])):p.stdin.write(frame(q).tobytes())
    p.stdin.close();sys.exit(p.wait())
