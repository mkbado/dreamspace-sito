import sys,os,subprocess,wave,json;_b=sys.argv[1:];sys.argv=sys.argv[:1]
sys.path[:0]=['/tmp/bl','/tmp/tv','/tmp/pg']
from tavolo_vero import *
from mondo import W as _W,CIELO_,D as _D,OX,OY,WW,WH
from strati import mini,Cam
os.chdir('/tmp/bl')
NA=82;SO0,SO1=60,80              # il disegno trabocca dalla scheda
POP=82;CAR=136;LAN=160;ESC=182;FN=194;N=304
io=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)));cl_=lambda a:min(1,max(0,a))
ANG=json.load(open('angoli.json'))
from scipy.interpolate import CubicSpline
_sp=CubicSpline(np.arange(NA),np.array(ANG));CHI=np.clip(255*(np.arange(256)/255.)**.86,0,255).astype(np.uint8)
U=4.296;X0,Y0=89.1,194.;AR=np.float32([[(px-X0)/U,(py-Y0)/U] for px,py in((91,196),(905,196),(905,672),(91,672))])   # angoli in celle
Kf=8.328;XF,YF=107.5,542.9        # inquadratura finale: schermo = XF+Kf*cella
Z=6;zoom=lambda a:cv2.resize(a,None,fx=Z,fy=Z,interpolation=cv2.INTER_NEAREST)
CI=zoom(CIELO_);DA=zoom(_D);DAm=DA[...,3];DAc=DA[...,:3].copy();TUT=CI.copy();TUT[DAm>0]=DAc[DAm>0]
def fotogramma(f):   # ripresa fotorealistica
    p=lambda i:cv2.imread(f'arco/720_{i:03d}.png')[...,::-1]
    if f>=42:a=p(int(round(f)))
    else:                                             # fra due rendering: flusso ottico, a qualunque frazione
        i=int(f//2)*2;k=(f-i)/2
        if k<1e-3:a=p(i)
        else:
            Q=lambda t:(_sp(t)*np.array([720/1080,1280/1920])).astype(np.float32)   # il piano del tavolo si muove in modo noto; il flusso serve solo allo standee
            wp=lambda q,t:cv2.warpPerspective(q,cv2.getPerspectiveTransform(Q(t),Q(f)),(720,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            A_,B_=wp(p(i),i),wp(p(i+2),i+2);g=lambda q:cv2.cvtColor(q,cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(2);F1=d.calc(g(A_),g(B_),None);F2=d.calc(g(B_),g(A_),None);F1,F2=[F_*np.clip((cv2.GaussianBlur(np.linalg.norm(F_,axis=2),(0,0),5)-.35)/.4,0,1)[...,None] for F_ in(F1,F2)];h,w=F1.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32)
            a=cv2.addWeighted(cv2.remap(A_,x-F1[...,0]*k,y-F1[...,1]*k,1,borderMode=1),1-k,cv2.remap(B_,x-F2[...,0]*(1-k),y-F2[...,1]*(1-k),1,borderMode=1),k,0)
    a=cv2.LUT(a,CHI);a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC);return cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0)
# soglia di dissolvenza a pixel: distanza dal bordo del disegno + rumore
_y,_x=np.mgrid[0:WH,0:WW];_ax=np.maximum(np.maximum(AR[0,0]+OX-_x,_x-AR[1,0]-OX),0);_ay=np.maximum(np.maximum(AR[0,1]+OY-_y,_y-AR[2,1]-OY),0);DIS=np.hypot(_ax,_ay)+np.random.default_rng(3).random((WH,WW))*16
DENTRO=(_ax+_ay)<=0
def tuffo(f):
    im=fotogramma(f)
    if f>=SO0:
        t=(f-SO0)/(SO1-SO0);ra=100*t**1.5;m=((DIS<ra)&~DENTRO).astype(np.uint8)*255;m[DENTRO]=int(255*io((f-SO0-2)/14)) 
        g=GIR_=giraffa_stampata()
        H_=cv2.getPerspectiveTransform((AR+[OX,OY]).astype(np.float32)*Z,np.float32(ANG[f]))
        w=cv2.warpPerspective(g,H_,(1080,1920),flags=cv2.INTER_AREA);mm=cv2.warpPerspective(zoom(m),H_,(1080,1920),flags=cv2.INTER_LINEAR)[...,None].astype(np.uint16);im=((w*mm+im.astype(np.uint16)*(255-mm))//255).astype(np.uint8)
    return im
_g=None
def giraffa_stampata():     # mondo pulito con Prof Giraf ancora disegnato, a risoluzione della scheda
    global _g
    if _g is None:
        o=cv2.imread('/home/claude/dreamspace-sito/public/img/marsylvania/schede/prof-giraf-en.webp')[...,::-1];x0,x1,y0,y1=1,95,5,108
        s=o[int(Y0+U*y0):int(Y0+U*y1),int(X0+U*x0):int(X0+U*x1)];s=cv2.resize(s,((x1-x0)*Z,(y1-y0)*Z),interpolation=cv2.INTER_CUBIC);q=TUT.copy();yy,xx=(y0+OY)*Z,(x0+OX)*Z;q[yy:yy+s.shape[0],xx:xx+s.shape[1]]=s;_g=q
    return _g
# ---- dentro Savanya
def vista(f):               # zoom lento, piu' colpo di camera sul lancio
    s=1+.07*io((f-POP)/(LAN-POP))-.05*io((f-LAN)/26)+.02*cl_((f-FN)/(N-FN));dx=0.
    if f<LAN:dx=10*io((f-CAR)/16)
    else:dx=10-22*io((f-LAN)/12)+12*io((f-FN+14)/30)
    j=ESC-6;sh=(0,0)
    if j<=f<j+10:k=(1-(f-j)/10)*9;sh=(k*np.sin(f*2.6),k*np.cos(f*3.3))
    return s,dx,sh
PV=(540.,1300.)
def sch(f,x,y,pr=1.):       # cella -> schermo; pr = parallasse
    s,dx,sh=vista(f);s=1+(s-1)*pr;X_=XF+Kf*x;Y_=YF+Kf*y;return PV[0]+(X_-PV[0])*s+dx*pr*2+sh[0],PV[1]+(Y_-PV[1])*s+sh[1]
def fondo(f):
    def M_(pr):
        a=sch(f,0,0,pr);b=sch(f,1,0,pr);k=(b[0]-a[0])/Z;return np.float32([[k,0,a[0]-OX*Z*k],[0,k,a[1]-OY*Z*k]])
    im=cv2.warpAffine(CI,M_(.35),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    M=M_(1.);c=cv2.warpAffine(DAc,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);m=cv2.warpAffine(DAm,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)>127
    cv2.copyTo(c,m.astype(np.uint8),im);return im
ALT=74.;PIE=(47.,110.2)
def fig(f):                 # posa dello standee: yaw, inclinazione, schiacciamento, salto
    k=f-POP;sc=1.;z=0.
    if 0<=k<9:sc=[1.,1.,1.,1.03,1.05,1.,.96,.98,1.][k]
    ya=-7.*io(k/20);inc=0.
    c=io((f-CAR)/16)*(1-io((f-LAN+3)/5));ya-=30*c;inc-=9*c
    if f>=LAN-3:
        h=(f-LAN+3);e=np.exp(-max(0,h-5)/9.);ya+=30*io(h/5)*e;inc+=11*io(h/5)*e
        if 1<=h<=9:z=9*np.sin((h-1)/8*np.pi)
    ya+=(f>=FN)*(5*np.sin((f-FN)/26.)*io((f-FN)/20))
    return ya,inc,sc,z
def cam3(f):
    s,_,_=vista(f);px,py=sch(f,*PIE);d=2637*ALT/(706.*s);a=np.radians(7.);tx=-(px-540)/2637*d;
    p=np.array([tx,-d*np.cos(a),d*np.sin(a)+(py-960)/2637*d]);return Cam(p,p+np.array([0,np.cos(a),-np.sin(a)])*d)
def standee_f(im,f,om=True):
    ya,i,sc,z=fig(f);k=dict(alt=ALT,yaw=ya,incl=i,schiac=sc,suolo=0.);y=int(sch(f,0,97.)[1])+1
    a=im[y:].copy();b=im.copy();mini(b,cam3(f),0,0,.2+z,ss=1,**k);im[y:]=b[y:];mini(im,cam3(f),0,0,.2+z,ss=2,ombra=False,**k)
def vort(f):                # centro del vortice di fuoco sullo schermo
    ya,i,sc,z=fig(f);C=cam3(f);return C(np.array([[-23.5*np.cos(np.radians(ya))+np.sin(np.radians(i))*50,-23.5*np.sin(np.radians(ya)),52+z]]))[0]
def dardo(f):
    if f<CAR+4 or f>=ESC:return None
    if f<LAN:
        k=cl_((f-CAR-4)/14);v=vort(f);return v+np.array([0,-10*np.sin(f*.5)]),60+250*(1-(1-k)**3),-14+(1-k)**2*-540,k
    k=(f-LAN)/(ESC-LAN);k=k**1.35;P=[vort(LAN),np.array([600.,640.]),np.array([1420.,1090.])];q=(1-k)**2*P[0]+2*k*(1-k)*P[1]+k*k*P[2];d=2*(1-k)*(P[1]-P[0])+2*k*(P[2]-P[1]);return q,310+1150*k**2.2,np.degrees(np.arctan2(d[1],d[0])),1.
_ff={};CE=12
def fuoco():
    rn=np.random.default_rng(21);h=np.zeros((162,90));xs=np.arange(90);yy,xx=np.mgrid[0:162,0:90]
    for f in range(CAR-2,N):
        for it in(0,1):
            t=f+it*.5;a=h;g1=np.zeros_like(a);g2=np.zeros_like(a);g1[:-1]=a[1:];g2[:-2]=a[2:];b=(np.roll(g1,1,1)+g1*1.3+np.roll(g1,-1,1)+g2*.7)/4
            fr=cv2.GaussianBlur(rn.random(a.shape),(0,0),1.1);fr=np.clip((fr-.5)*4.2+.5,0,1);li=.95+.75*np.sin(xs*.62+t*.4+1.7*np.sin(yy[:,:1]*.16+t*.27))*np.sin(xs*.27-t*.19)
            h=np.clip(b-fr*(.115 if t<ESC else .15)*li,0,1)
            if CAR<=t<LAN:      # il vortice si carica: anelli che girano e si stringono
                v=vort(t)/CE;k=io((t-CAR)/14)
                for q in range(46):
                    an=q/46*6.283*3+t*.55;r_=(3+q/46*9.5)*(.55+.55*k)
                    if np.sin(an*1.5-t*.3)>-.1:
                        x,y=int(v[0]+np.cos(an)*r_),int(v[1]+np.sin(an)*r_)
                        if 0<=x<90 and 0<=y<162:h[y,x]=max(h[y,x],.95*k)
            if LAN<=t<ESC:
                c,l,an,_=dardo(t);c0=dardo(max(LAN,t-1.5))[0];u=np.array([np.cos(np.radians(an)),np.sin(np.radians(an))])
                for d in np.linspace(0,1,18):
                    p=(c+(c0-c)*d-u*l*.22)/CE;r_=(1.3+l*.0085)*(1-.35*d);h[(xx-p[0])**2+(yy-p[1])**2<r_*r_]=1
            if ESC-2<=t<ESC+7:  # vampata che riempie lo schermo
                k=(t-ESC+2)/9;R_=20+150*k;d=np.hypot(xx-96,(yy-100)*.8);n=cv2.GaussianBlur(rn.random(a.shape),(0,0),2.4);n=(n-n.mean())/n.std();h=np.maximum(h,np.where(d+n*7<R_,np.clip(.80-.25*k+n*.16+.25*np.clip((d-R_)/22+1,0,1),0,1),0))
        h[:,:1]=h[:,-1:]=0;h[159:]=h[158]
        u_=h[:160].copy();u_[:,0]=u_[:,1];u_[:,-1]=u_[:,-2];_ff[f]=np.digitize(u_,(.16,.40,.64,.86)).astype(np.uint8)
def scritte(im,f):
    n=lambda s,v=.9:int((f-s)*v)+1
    if POP+14<=f<LAN-6:testo(im,GL,'PROF GIRAF',330,16,ARA,n(POP+14))
    if f>=FN+4:testo(im,GL,'PROF GIRAF',330,16,ARA,None)
    if f>=FN+14:testo(im,DP,'READY TO EXPLORE MARSYLVANIA!',1610,7,(255,255,255),n(FN+14,1.1))
def dentro(f):
    im=fondo(f)
    if f<POP+5:                        # il disegno diventa standee
        k=(f-POP)/5;H_=np.float32([[Kf/Z,0,XF-OX*Kf],[0,Kf/Z,YF-OY*Kf]]);g=cv2.warpAffine(giraffa_stampata(),H_,(1080,1920));q=im.copy();standee_f(q,f);im=cv2.addWeighted(g,1-(k+.2),q,k+.2,0)
    else:standee_f(im,f)
    d=dardo(f)
    if CAR<=f:
        if not _ff:fuoco()
        if f<LAN:G.stampa(im,_ff[f]);piazza(im,*d[0],d[1],d[2]) if d else None
        else:
            G.stampa(im,_ff[f])
            if d:piazza(im,*d[0],d[1],d[2])
        if LAN-14<f<FN+10:             # il fuoco illumina la scena
            k=io((f-LAN+14)/14)*(1-io((f-ESC-4)/18));im=cv2.LUT(im,np.stack([np.clip(np.arange(256)*(1+a*k),0,255) for a in(.07,.02,-.05)],-1).astype(np.uint8)[None])
    return im
PRE=32                         # due battute in piu' sul tavolo
def sorg(g):return .135*g+.00584*g*g if g<42+PRE else g-PRE
def frame(f):
    im=tuffo(f) if f<NA else dentro(f)
    logo(im,176);scritte(im,f);return im
def audio():
    sr=44100;n=int((N+32)/30*sr);o=np.zeros(n+sr);rn=np.random.default_rng(4);b=16/30;NB=21;hz=lambda m:440*2**((m-69)/12);F_=lambda f:(f+32)/30
    def nota(t,d,m,v=.1,du=.25,sl=0,tri=False):
        k=int(d*sr);x=np.arange(k)/sr;ph=np.cumsum(hz(m)*2**(sl*x/d/12))/sr;y=2*np.abs(2*(ph%1)-1)-1 if tri else np.where(ph%1<du,1.,-1.);i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=(y*np.minimum(1,x*120)*np.exp(-x*2.2/d)*np.minimum(1,(d-x)*60)*v)[:len(o)-i]
    def rum(t,d,v,al=1.):
        k=int(d*sr);x=np.arange(k)/sr;q=max(1,int(4*al));y=np.repeat(rn.uniform(-1,1,k//q+1),q)[:k]*np.exp(-x*5/d)*v;i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=y[:len(o)-i]
    def cassa(t,v=.4):k=int(.16*sr);x=np.arange(k)/sr;i=int(t*sr);o[i:i+k]+=np.sin(2*np.pi*(150*np.exp(-x*22)+45)*x)*np.exp(-x*18)*v
    def soffio(t,d,v,al=2.):
        k=int(d*sr);x=np.linspace(0,1,k);y=np.convolve(rn.uniform(-1,1,k),np.ones(int(5*al))/np.sqrt(5*al),'same')*np.sin(np.pi*x**.5)**2*v;i=int(t*sr);o[i:i+k]+=y[:max(0,len(o)-i)]
    A=[(50,57,65),(46,53,62),(53,57,60),(48,55,64)];ME=[74,None,77,81,79,None,77,None,74,None,70,74,72,None,None,None]
    for q in range(NB-1):
        t=q*b;c=A[(q//4)%4];pieno=q>=7
        if q in(5,6):continue                      # si svuota prima del tuffo
        for j in range(2):nota(t+j*b/2,b*.6,c[(q*2+j)%3]+12,.05 if pieno else .035,.125)
        if pieno:
            if q%2==1:nota(t,b*1.8,c[0]-12,.2,tri=True);cassa(t,.32)
            else:rum(t,.07,.08)
            rum(t+b/2,.03,.035)
            for j in range(2):
                m=ME[((q-7)*2+j)%16]
                if m:nota(t+j*b/2,b*.8,m,.085,tri=True);nota(t+j*b/2,b*.5,m,.025,.5)
        elif q%2==0:nota(t,b*1.8,c[0]-12,.12,tri=True)
    soffio(F_(48),1.25,.20,3);nota(F_(50),1.05,50,.05,.25,24)
    for i,m in enumerate((74,78,81,86)):nota(F_(POP-1)+i*.045,.22,m,.06,.25)
    cassa(F_(POP+4),.45);rum(F_(POP+4),.07,.16,2)
    soffio(F_(CAR),.95,.10,2);nota(F_(CAR),F_(LAN-CAR),45,.05,.25,19)
    for _ in range(18):rum(F_(CAR)+rn.uniform(.1,.8),.012,rn.uniform(.04,.10),.4)
    soffio(F_(LAN-2),.75,.30,1.5);nota(F_(LAN),.6,90,.05,.5,-26);cassa(F_(ESC-2),.7);rum(F_(ESC-2),1.0,.34,3);soffio(F_(ESC),1.1,.10,3)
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
    for q in range(int(_b[1]),int(_b[2])):p.stdin.write(frame(sorg(q)).tobytes())
    p.stdin.close();sys.exit(p.wait())
