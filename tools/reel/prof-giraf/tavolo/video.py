import sys,os,subprocess,wave;_b=sys.argv[1:];sys.argv=sys.argv[:1]
from tavolo_vero import *
os.chdir('/tmp/tv')
BT=16;NB=34;N=BT*NB;B=lambda b:int(round(b*BT));ez=lambda f,a,d:io((f-a)/d)
GIU=12;R0,R1=34,112;TR=B(8.5);DT=44;CA=B(16.5);FU0,FU1=CA+26,CA+92;FN=B(25)
ALT=72.;PX_,PY_=0.,-20.               # lo standee non si muove mai: cambia il mondo intorno
SX,SY=-47.,120.;KX,KY=-100.,-16.      # scheda e carta, rispetto allo standee
def camS(f):return camera(0,-20,38+3*f/TR,342-26*f/TR,8,-7+9*f/TR)
CS=camS(TR)
def par(f):
    t=ez(f,TR,DT+10);u=(f-TR)/(N-TR);a=(0,-20,41,316,8,2);b=(-47,52,14,606-22*u,43,-3+4*u);return camera(*[p+(q-p)*t for p,q in zip(a,b)])
def cam(f):return camS(f) if f<TR else par(f)
# l'illustrazione sulla scheda, in mm sul tavolo
U=lambda px,py:(SX+(px/1871-.5)*200,SY+(.5-py/1344)*143.7)
ART=np.array([(*U(91,196),ZT+1.9),(*U(905,196),ZT+1.9),(*U(905,672),ZT+1.9),(*U(91,672),ZT+1.9)])
def mondo(f):   # Savanya senza lo standee
    im=np.empty((1920,1080,3),np.uint8);C=camS(f);pianeta(im,C);lastra(im,C,'terrazza',0,-10,-29,400,580,0,26,76,(92,44,84),om=False);return im
_m=None
def luci(im,f):return luce_calda(im,.5,.52,ez(f,TR,DT) if f>=TR else 0) if f>=TR else im
_ff={}
def carta(f):
    p=1-(1-cl((f-CA)/30,0,1))**3;return KX-150*(1-p),KY-30*(1-p),5+26*(1-p),0.
def fiamme():
    rn=np.random.default_rng(21);h=np.zeros((162,90));xs=np.arange(90);yy=np.arange(162)[:,None]
    for f in range(FU0-1,N):
        for it in(0,1):
            t=f+it*.5;a=h;g1=np.zeros_like(a);g2=np.zeros_like(a);g1[:-1]=a[1:];g2[:-2]=a[2:];b=(np.roll(g1,1,1)+g1*1.3+np.roll(g1,-1,1)+g2*.7)/4
            fr=cv2.GaussianBlur(rn.random(a.shape),(0,0),1.1);fr=np.clip((fr-.5)*4.2+.5,0,1);li=.95+.75*np.sin(xs*.62+t*.4+1.7*np.sin(yy*.16+t*.27))*np.sin(xs*.27-t*.19);h=np.clip(b-fr*.098*li,0,1)
            fo=min(1,max(0,(t-FU0)/16))*(1-min(1,max(0,(t-FU1)/24)))
            if fo>0:
                x,y,an,_=carta(t);n=260;q=rn.random((n,2))-.5;l=rn.integers(0,2,n);q[np.arange(n),l]=np.sign(q[np.arange(n),l])*.5;q=q*[65,90];w=np.radians(an);P=np.c_[x+q[:,0]*np.cos(w)-q[:,1]*np.sin(w),y+q[:,0]*np.sin(w)+q[:,1]*np.cos(w),np.full(n,ZT)]
                S_=(cam(t)(P)//12).astype(int);on=.5+.5*np.sin(S_[:,0]*.55+t*.27)*np.sin(S_[:,0]*.23-t*.15+S_[:,1]*.2);m=(S_[:,0]>=0)&(S_[:,0]<90)&(S_[:,1]>=0)&(S_[:,1]<160);h[S_[m,1],S_[m,0]]=np.maximum(h[S_[m,1],S_[m,0]],fo*(.5+.42*on[m]))
        _ff[f]=np.digitize(h[:160],(.16,.40,.64,.86)).astype(np.uint8)
def fig(f):
    z,sc=0.,1.
    if f<GIU:z=42*(1-(f/GIU)**2)
    k=int(f-GIU)
    if 0<=k<7:sc=[.93,.9,.95,1.02,1.02,1.01,1.][k]
    return z,sc,-5+360*io((f-R0)/(R1-R0))
def frame(f):
    global _m
    C=cam(f);z,sc,yaw=fig(f)
    if f<TR:
        im=mondo(f);mini(im,C,PX_,PY_,ZT+.2+z,alt=ALT,yaw=yaw,schiac=sc,suolo=ZT,ss=2)
    else:
        im=tavolo(C,300.)
        pezzo(im,C,'scheda',SX,SY,200,143.7,0,1.8,3.5)
        t=(f-TR)/DT
        if t<1:            # Savanya si rimpicciolisce fino all'illustrazione della scheda
            if _m is None:_m=mondo(TR)
            e=io(t);e2=e**1.0;Q0=np.array([(0,0),(1080,0),(1080,1920),(0,1920)],float);Q1=par(TR+DT)(ART);Q1=Q1+(C(ART)-Q1)*e;Q=(Q0+(Q1-Q0)*e2).astype(np.float32)
            # il ritaglio passa da tutto schermo a panoramico
            c=e;hh=1920+(1080*476/814-1920)*c;yc=960+(640-960)*c;S_=np.float32([(0,yc-hh/2),(1080,yc-hh/2),(1080,yc+hh/2),(0,yc+hh/2)])
            H_=cv2.getPerspectiveTransform(S_,Q);w=cv2.warpPerspective(_m,H_,(1080,1920),flags=cv2.INTER_AREA);m=np.zeros((1920,1080),np.uint8);cv2.fillPoly(m,[np.round(Q*16).astype(np.int32)],255,cv2.LINE_AA,4)
            bo=int(14*np.sin(min(1,max(0,t))*np.pi))      # bordo bianco da illustrazione
            if bo>1:cv2.polylines(im,[np.round(Q).astype(np.int32)],True,(250,246,238),bo*2,cv2.LINE_AA)
            fo=1-io((t-.80)/.20);a=(m*fo).astype(np.uint16)[...,None];im=((w*a+im.astype(np.uint16)*(255-a))//255).astype(np.uint8)
        if f>=CA:
            if not _ff:fiamme()
            x,y,an,_=carta(f)
            if f in _ff:G.stampa(im,_ff[f])
            pezzo(im,C,'spada',x,y,63,88,an,.5,3.2)
        o=ez(f,TR,DT*.7)
        if o<1:
            a=im.copy();mini(a,C,PX_,PY_,ZT+.2,alt=ALT,yaw=yaw,suolo=ZT,ss=1);b=im;standee_(b,C,PX_,PY_,ALT,yaw,0.,2,4);im=cv2.addWeighted(a,1-o,b,o,0)
            mini(im,C,PX_,PY_,ZT+.2*(1-o),alt=ALT,yaw=yaw,suolo=ZT,ss=2,ombra=False)
        else:standee_(im,C,PX_,PY_,ALT,yaw,0.,2,4)
        im=luci(im,f)
    logo(im,176)
    n=lambda s,v=.9:int((f-s)*v)+1
    if GIU-4<=f<TR-2:testo(im,GL,'PROF GIRAF',330,16,ARA,n(GIU-4))
    if GIU+14<=f<TR-2:testo(im,DP,'SPELLCASTER FROM SAVANYA',1500,7,WHITE,n(GIU+14,1.1))
    if TR+DT-6<=f<CA:testo(im,GL,'CHARACTER SHEET',330,11,WHITE,n(TR+DT-6))
    if CA+16<=f<FN-4:testo(im,GL,'SAVANYA DART',330,14,TEAL,n(CA+16))
    if f>=FN:testo(im,GL,'PROF GIRAF',330,16,ARA,n(FN))
    if f>=FN+16:testo(im,DP,'READY TO EXPLORE MARSYLVANIA!',1500,7,WHITE,n(FN+16,1.1))
    return im
def audio():
    sr=44100;n=int(N/30*sr);o=np.zeros(n+sr);rn=np.random.default_rng(4);b=BT/30;hz=lambda m:440*2**((m-69)/12);F_=lambda f:f/30
    def nota(t,d,m,v=.1,du=.25,sl=0,tri=False):
        k=int(d*sr);x=np.arange(k)/sr;ph=np.cumsum(hz(m)*2**(sl*x/d/12))/sr;y=2*np.abs(2*(ph%1)-1)-1 if tri else np.where(ph%1<du,1.,-1.);i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=(y*np.minimum(1,x*120)*np.exp(-x*2.2/d)*np.minimum(1,(d-x)*60)*v)[:len(o)-i]
    def rum(t,d,v,al=1.):
        k=int(d*sr);x=np.arange(k)/sr;q=max(1,int(4*al));y=np.repeat(rn.uniform(-1,1,k//q+1),q)[:k]*np.exp(-x*5/d)*v;i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=y[:len(o)-i]
    def cassa(t,v=.4):k=int(.16*sr);x=np.arange(k)/sr;i=int(t*sr);o[i:i+k]+=np.sin(2*np.pi*(150*np.exp(-x*22)+45)*x)*np.exp(-x*18)*v
    def soffio(t,d,v,al=2.):
        k=int(d*sr);x=np.linspace(0,1,k);y=np.convolve(rn.uniform(-1,1,k),np.ones(int(5*al))/np.sqrt(5*al),'same')*np.sin(np.pi*x**.5)**2*v;i=int(t*sr);o[i:i+k]+=y[:max(0,len(o)-i)]
    A=[(50,57,65),(46,53,62),(53,57,60),(48,55,64)];ME=[74,None,77,81,79,None,77,None,74,None,70,74,72,None,None,None,69,None,72,77,76,None,72,None,72,None,76,79,81,None,None,None]
    for q in range(NB-1):   # tema calmo: arpeggio, basso, melodia morbida
        t=q*b;c=A[(q//4)%4]
        for j in range(2):nota(t+j*b/2,b*.6,c[(q*2+j)%3]+12,.045,.125)
        if q%2==0:nota(t,b*1.8,c[0]-12,.2,tri=True);cassa(t,.2)
        elif q>=2:rum(t,.07,.05)
        if q>=2:
            for j in range(2):
                m=ME[(q*2+j)%32]
                if m:nota(t+j*b/2,b*.8,m,.075,tri=True);nota(t+j*b/2,b*.5,m,.022,.5)
    cassa(F_(GIU),.45);rum(F_(GIU),.08,.18,2)
    soffio(F_(TR-2),1.5,.13,3);nota(F_(TR),1.1,86,.035,.5,-24);cassa(F_(TR+DT-4),.4);rum(F_(TR+DT-4),.06,.16,1.5)
    rum(F_(CA),.5,.05,2);cassa(F_(CA+20),.25);soffio(F_(FU0),1.,.11);soffio(F_(FU0+18),F_(FU1-FU0),.022,3)
    for _ in range(34):rum(F_(FU0)+rn.uniform(.3,F_(FU1-FU0)+.4),.012,rn.uniform(.04,.11),.4)
    for i,m in enumerate((62,65,69,74,77,81)):nota((NB-1)*b+i*.05,.5-.04*i,m,.05,.25)
    o=o[:n];o[-int(.12*sr):]*=np.linspace(1,0,int(.12*sr));o=np.tanh(o*1.15);o*=.75/np.abs(o).max()
    with wave.open('a.wav','wb') as W_:W_.setnchannels(1);W_.setsampwidth(2);W_.setframerate(sr);W_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if _b[0]=='a':audio();sys.exit()
    if _b[0]=='t':
        L=[int(x) for x in _b[1].split(',')];s=float(_b[2]);k=int(_b[3]);fr=[cv2.resize(frame(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in L]
        while len(fr)%k:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_b[3]],stdin=subprocess.PIPE)
    for q in range(int(_b[1]),int(_b[2])):p.stdin.write(frame(q).tobytes())
    p.stdin.close();sys.exit(p.wait())
