import sys,os,subprocess,wave
sys.path.insert(0,'/tmp/pg');_b=sys.argv[1:];sys.argv=sys.argv[:1]
import giraf as G
from giraf import *
os.chdir('/tmp/lg')
BT=16;NB=36;N=BT*NB;B=lambda b:int(round(b*BT));V.SUOLO=-3.
GIU=12;LATO=B(8.5);SU_=B(9);GIUS=B(18);CA=B(18.5);DA=B(23);PO=B(27);FN=B(28)
ROT0,ROT1=38,118      # l'unica rotazione della miniatura
ez=lambda f,a,d:io((f-a)/d)
def cam(f):   # un solo movimento, lento, senza stacchi
    t=f/N;a=ez(f,LATO-8,46);b=ez(f,GIUS,46);c=ez(f,PO-6,50)
    return camera(0,-10,58+14*a-3*c,415-20*io(f/LATO)+222*a-14*b-8*c,8+1.5*a,-9+11*t)
def fig(f):
    x,y,z,sc=0.,-20.,-2.8,1.
    if f<GIU:z+=46*(1-(f/GIU)**2)
    k=int(f-GIU)
    if 0<=k<7:sc=[.93,.9,.95,1.02,1.02,1.01,1.][k]
    t=ez(f,LATO,18);x=50*t;y=-20-20*t;z+=salto(f,LATO,18,16);k=int(f-LATO-18)
    if 0<=k<6:sc=[.93,.92,.96,1.02,1.01,1.][k]
    return x,y,z,sc
def carta(f):
    t=(f-CA)/26;p=1-(1-cl(t,0,1))**3;q=ez(f,PO,30);z=-60+132*p+1.8*np.sin((f-CA)*.09)*(1-q);k=1.22-.14*q
    return -50.,-34.+2*q,z+( -3+44*k*np.sin(np.radians(70))-z)*q,5*np.sin((f-CA)*.05)*(1-q),k,84-14*q,4*q
def angoli(P,f):
    x,y,z,gy,k,gx,an=carta(f);a,b,c=map(np.radians,(gy,gx,an));P=np.c_[P*[63*k,88*k],np.zeros(len(P))]
    R3=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])@np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
    return cam(f)(P@R3.T+[x,y,z])
def dardo(f):
    a=angoli(np.zeros((1,2)),DA)[0]+[0,-70];b=np.array([1290.,250.]);t=(f-DA)/15;p=a+(b-a)*max(0,t)**1.5;return p,240+90*t,np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0]))
_ff={}
def fiamme():
    rn=np.random.default_rng(21);h=[np.zeros((162,90)),np.zeros((162,90))];xs=np.arange(90);yy,xx=np.mgrid[0:162,0:90]
    for f in range(CA,N):
        for it in(0,1):
            t=f+it*.5
            for s in(0,1):
                a=h[s];g1=np.zeros_like(a);g2=np.zeros_like(a);g1[:-1]=a[1:];g2[:-2]=a[2:];b=(np.roll(g1,1,1)+g1*1.3+np.roll(g1,-1,1)+g2*.7)/4
                fr=cv2.GaussianBlur(rn.random(a.shape),(0,0),1.1);fr=np.clip((fr-.5)*4.2+.5,0,1);li=.95+.75*np.sin(xs*.62+t*.4+1.7*np.sin(yy*.16+t*.27))*np.sin(xs*.27-t*.19);h[s]=np.clip(b-fr*(.074*li if s==0 else .11),0,1)
            forza=min(1,max(0,(t-CA-14)/20))*(1-min(1,max(0,(t-PO+4)/24)))
            if forza>0:
                n=260;q=rn.random((n,2))-.5;l=rn.integers(0,2,n);q[np.arange(n),l]=np.sign(q[np.arange(n),l])*.5;S_=(angoli(q,t)//12).astype(int);on=.5+.5*np.sin(S_[:,0]*.55+t*.27)*np.sin(S_[:,0]*.23-t*.15+S_[:,1]*.2)
                m=(S_[:,0]>=0)&(S_[:,0]<90)&(S_[:,1]>=0)&(S_[:,1]<160);h[0][S_[m,1],S_[m,0]]=np.maximum(h[0][S_[m,1],S_[m,0]],forza*(.52+.42*on[m]))
            if DA<=t<DA+15:
                c,l,an=dardo(t);u=np.array([np.cos(np.radians(an)),np.sin(np.radians(an))])
                for d in np.linspace(-130,10,12):q=(c+u*d)/12;r_=1.3+1.9*max(0,1-abs(d+40)/120);h[1][(xx-q[0])**2+(yy-q[1])**2<r_*r_]=1
        _ff[f]=[np.digitize(v[:160],(.16,.40,.64,.86)).astype(np.uint8) for v in h]
rg=np.random.default_rng(8);FAV=[(CA+16+int(i*2.6),rg.uniform(-80,-10),rg.uniform(20,100),rg.uniform(-6,10),rg.uniform(14,30),FU[int(rg.integers(4))],rg.uniform(1.2,2.2)) for i in range(int((PO-CA)/2.6))]
def scena(f):
    im=np.empty((1920,1080,3),np.uint8);C=cam(f);pianeta(im,C);lastra(im,C,'terrazza',0,-10,-29,400,580,0,26,76,(92,44,84),om=False)
    x,y,z,sc=fig(f);st=lambda o:mini(im,C,x,y,z,alt=98,yaw=-4+360*io((f-ROT0)/(ROT1-ROT0)),schiac=sc,suolo=-3.,ss=2,ombra=o)
    st(True);s=io((f-SU_)/24)
    if s>.01:
        a=74*s;lastra(im,C,'scheda',2,56,-3+86.2*np.sin(np.radians(a)),240,172.4,0,1.6,4.2,gx=a);st(False)
    if f>=CA:
        if not _ff:fiamme()
        q=_ff[int(f)];G.stampa(im,q[0])
        for f0,a,b,vx,vz,co,d in FAV:
            w=(f-f0)/30
            if 0<=w<1.5:
                P=(np.array([a+vx*w,-30,b+vz*w])-C.p)@C.M.T;s_=max(4,int(2637*d*(1-w/1.7)/P[2]))//2*2;u,v=int(2637*P[0]/P[2]+540)//4*4,int(2637*P[1]/P[2]+960)//4*4
                if 0<=u<1080-s_ and 0<=v<1920-s_:im[v:v+s_,u:u+s_]=co
        X_,Y_,Z_,gy,k,gx,an=carta(f);st(False)
        lastra(im,C,'spada',X_,Y_,Z_,63*k,88*k,an,.8,3.2*k,(225,228,235),gx=gx,gy=gy,om=f>PO+20)
        G.stampa(im,q[1])
        if DA<=f<DA+15:c,l,a=dardo(f);G.piazza(im,c[0],c[1],l,a)
    return im
SC=[(GIU-4,LATO-2,'PROF GIRAF',16,ARA),(SU_+10,GIUS,'CHARACTER SHEET',11,WHITE),(CA+14,PO,'SAVANYA DART',14,TEAL),(FN,N,'PROF GIRAF',16,ARA)]
def frame(f):
    im=scena(f);sfuma(im,0,640,True,VIO,165,1.5);sfuma(im,1400,1920,False,VIO,165,3.)
    L=D.logo;a=L[...,3:].astype(np.uint16);x=(1080-L.shape[1])//2;q=im[176:176+L.shape[0],x:x+L.shape[1]].astype(np.uint16);im[176:176+L.shape[0],x:x+L.shape[1]]=(L[...,:3]*a+q*(255-a))//255
    for a,b,t,k,c in SC:
        if a<=f<b:ct(im,GL,t,330,k,c,int((f-a)*.9)+1)
    if GIU+14<=f<LATO-2:ct(im,DP,'SPELLCASTER FROM SAVANYA',1500,7,WHITE,int((f-GIU-14)*1.1)+1)
    if f>=FN+16:ct(im,DP,'READY TO EXPLORE MARSYLVANIA!',1500,7,TEAL,int((f-FN-16)*1.1)+1)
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
    for q,v in((GIU,.45),(LATO+18,.3)):cassa(F_(q),v);rum(F_(q),.08,v*.4,2)
    soffio(F_(SU_),.5,.05,3);soffio(F_(GIUS),.45,.04,3);soffio(F_(CA+6),1.3,.10,2);soffio(F_(CA+30),F_(PO-CA-30),.02,3)
    for _ in range(36):rum(F_(CA)+rn.uniform(.6,F_(PO-CA)),.012,rn.uniform(.04,.11),.4)
    soffio(F_(DA-2),.7,.17,1.2);nota(F_(DA),.3,64,.05,.5,20);cassa(F_(PO+30),.25)
    for i,m in enumerate((62,65,69,74,77,81)):nota((NB-1)*b+i*.05,.5-.04*i,m,.05,.25)
    o=o[:n];o[-int(.12*sr):]*=np.linspace(1,0,int(.12*sr));o=np.tanh(o*1.15);o*=.75/np.abs(o).max()
    with wave.open('a.wav','wb') as W_:W_.setnchannels(1);W_.setsampwidth(2);W_.setframerate(sr);W_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if _b[0]=='a':audio();sys.exit()
    if _b[0]=='t':
        L=[int(x) for x in _b[1].split(',')];s=float(_b[2]);n=int(_b[3]);fr=[cv2.resize(frame(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in L]
        while len(fr)%n:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+n],1) for i in range(0,len(fr),n)])[...,::-1]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_b[3]],stdin=subprocess.PIPE)
    for q in range(int(_b[1]),int(_b[2])):p.stdin.write(frame(q).tobytes())
    p.stdin.close();sys.exit(p.wait())
