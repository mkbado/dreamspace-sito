# Reel: set grigio -> tuffo nella scheda -> Savanya -> incendio a pixel dalla mano -> spazio con Prof Giraf piatto
import sys,subprocess;_c=sys.argv[1:];sys.argv=sys.argv[:1];sys.path.insert(0,'/tmp/bl')
from brucia import *
import brucia as BR_U,dentro as DN,pianeta as PN
P=9;GW,GH=120,214;io=BR_U.io;POP=114;FS=146;N=338;QT=FS+98
RAW2=np.memmap('f/f3.raw',np.uint8,'r').reshape(-1,2,960,540);SPR=np.load('/tmp/pg/g.npy');SH,SW=SPR.shape[:2]
su=lambda a:np.repeat(np.repeat(a,P,0),P,1)[:1920,:1080]
# ---- fondo del set: da lilla a grigio chiaro (stesso calcolo della luce, cambia solo la tinta)
_l=lambda v:((np.asarray(v,np.float32)/255+.055)/1.055)**2.4
GAIN=_l((200,207,217))/_l((196,187,217));_lin=_l(np.arange(256))
def grigio(im,f):
    from numpy import float32 as F
    h,w=im.shape[:2];q=(BR_U._sp(min(81,f)) if f<81 else np.array(ANG[81])).astype(F)
    H_=cv2.getPerspectiveTransform(F([(91,196),(905,196),(905,672),(91,672)]),q);r=60;W0,H0=1871,1344;pt=[]
    for cx,cy,a in((W0-r-2,H0-r-2,0),(r+2,H0-r-2,90),(r+2,r+2,180),(W0-r-2,r+2,270)):
        for t in np.linspace(a,a+90,8):pt.append((cx+34*0+r*.55*np.cos(np.radians(t))+(-27 if cx<900 else 27)*1.,cy+r*.55*np.sin(np.radians(t))+(-27 if cy<700 else 27)))
    p_=cv2.perspectiveTransform(F(pt)[None],H_)[0];m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.int32(np.clip(p_,-9000,9000)*16)],255,cv2.LINE_AA,4);fu=1-m.astype(F)/255
    lum=im.astype(F).mean(-1);mx=im.max(-1).astype(F);mn=im.min(-1).astype(F);sat=(mx-mn)/np.maximum(mx,1);k=fu*np.clip((lum-52)/36,0,1)*np.clip((.42-sat)/.12,0,1)
    x=_lin[im]*(1+(GAIN-1)*k[...,None]);x=np.clip(x,0,1);return (255*(1.055*x**(1/2.4)-.055)).clip(0,255).astype(np.uint8)
def rip(f):return grigio(ripresa(f),f)
DN.ANG=BR_U.ANG;DN.fotogramma=rip
# ---- Prof Giraf piatto, sulla griglia
def _allinea():
    Kf,XF,YF=DN.Kf,DN.XF,DN.YF;H_=np.float32([[Kf/DN.Z,0,XF-DN.OX*Kf],[0,Kf/DN.Z,YF-DN.OY*Kf]]);st=cv2.warpAffine(DN.giraffa_stampata(),H_,(1080,1920),flags=cv2.INTER_LINEAR)
    b=None
    for p in np.arange(8.2,9.8,.1):
        s=cv2.resize(SPR,(int(SW*p),int(SH*p)),interpolation=cv2.INTER_NEAREST);r=cv2.matchTemplate(st,s[...,:3].copy(),cv2.TM_SQDIFF_NORMED,mask=(s[...,3]>128).astype(np.uint8)*255);v,_,l,_=cv2.minMaxLoc(r)
        if b is None or v<b[0]:b=(v,p,l)
    return st,b
STA,(_v,PG,(GX,GY))=_allinea()
def _pulita():                              # scheda "viva": paesaggio ricostruito + personaggio sulla griglia, senza riquadro
    k=PG/DN.Kf*DN.Z;x=((GX-DN.XF)/DN.Kf+DN.OX)*DN.Z;y=((GY-DN.YF)/DN.Kf+DN.OY)*DN.Z;c=DN.TUT.copy();h,w=c.shape[:2];u=P/DN.Kf*DN.Z
    cv2.ellipse(c,(int(x+SW*k*.53),int(y+SH*k-6/DN.Kf*DN.Z)),(int(36*u),int(3*u)),0,0,360,(183,150,94),-1)
    a=cv2.warpAffine(cv2.resize(SPR,None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST),np.float32([[k/8,0,x],[0,k/8,y]]),(w,h),flags=cv2.INTER_AREA);m=a[...,3:].astype(np.uint16);DN._g=((a[...,:3]*m+c.astype(np.uint16)*(255-m))//255).astype(np.uint8)
_pulita()
def sprite(im,x,y,p,g,sh=None):
    """x,y angolo in alto a sinistra; fermo"""
    s=SPR
    a=cv2.warpAffine(cv2.resize(s,None,fx=12,fy=12,interpolation=cv2.INTER_NEAREST),np.float32([[p/12,0,x],[0,p/12,y]]),(1080,1920),flags=cv2.INTER_AREA);m=a[...,3:].astype(np.uint16)
    if sh is not None:
        o=np.zeros((GH,GW),np.uint8);cv2.ellipse(o,(int((x+SW*p*.53)/P),int((y+SH*p-6)/P)),(36,3),0,0,360,1,-1);im=np.where(su(o)[...,None]>0,(im*np.float32(sh)).astype(np.uint8),im)
    return ((a[...,:3]*m+im.astype(np.uint16)*(255-m))//255).astype(np.uint8)
# ---- incendio a pixel
PAL=np.uint8([(0,0,0),(92,18,22),(168,34,24),(214,62,26),(246,128,26),(254,196,50),(255,240,170)]);LIV=(34,52,78,110,152,205)
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47);BAY=np.tile(BAY,(54,30))[:GH,:GW]
gri=lambda a:cv2.resize(np.concatenate([a,a[-3:]],0),(GW,GH),interpolation=cv2.INTER_AREA)
rn=np.random.default_rng(12);BRA=[(rn.integers(2,GW-2),rn.uniform(0,GH+10),rn.uniform(.10,.34),rn.uniform(0,6.28),rn.uniform(1,3.4),rn.random()) for _ in range(80)]
def bracipx(im,g):
    t=g-FS-44
    if t<0:return im
    for x,y,v,f,a,q in BRA:
        if q>.30 and t>40+130*q:continue
        if t<14*q:continue
        yy=int((y-v*2*t)%(GH+10)-5);xx=int(x+a*np.sin(t*.05+f));c=PAL[3+int((np.sin(t*.2+f*3)+1)*1.45)]
        if 0<=yy<GH and 0<=xx<GW:im[yy*P:(yy+1)*P,xx*P:(xx+1)*P]=c
    return im
def fuoco(k):
    T=gri(RAW2[k,0]).astype(np.float32);q=np.digitize(T+BAY*13,LIV)
    m=gri(RAW2[k,1])>127;return T,q,m
# ---- logo sempre presente: blu notte sul set chiaro, bianco nel resto
_L=np.zeros((1920,1080,3),np.uint8);logo(_L,176);LA=_L[150:260].max(-1).astype(np.float32)[...,None]/255
_om=cv2.GaussianBlur(cv2.dilate(LA[...,0],np.ones((7,7))),(0,0),4)[...,None]
def firma(im,g):
    k=io((g-100)/7);z=im[150:260].astype(np.float32);c=np.float32((24,20,62))*(1-k)+255*k;z*=1-.62*_om*k*io((g-FS-30)/12)*(1-io((g-FS-84)/14));im[150:260]=(z*(1-LA)+c*LA).astype(np.uint8);return im
def spz(g):
    im=np.empty((1920,1080,3),np.uint8);im[:]=TA.BG
    d=np.hypot((np.arange(GW)-59.5)[None]/62,(np.arange(GH)[:,None]-100)/78);b=np.digitize(np.exp(-d*d*1.5)+BAY*.10,(.22,.42,.62,.82));im=su(np.uint8([TA.BG,(22,18,64),(28,22,80),(34,26,96),(40,30,112)])[b]).copy()
    for i,(x,y,t,u) in enumerate(TA.D.stelle):
        if y<470 or y>1500 or abs(x-540)>430:TA.R.stella(im,x,y,{'g':'S','S':'g','m':'s'}.get(t,t) if (g+i*23)%90<12 else t,u,TA.TEAL if t=='S' else TA.WHITE)
    return im
def pos(g):return 540-SW*PG/2,600.               # nello spazio e' sempre fermo
def standee(im,g):                           # in Savanya il disegno prende corpo: standee fotorealistico, ancorato alla basetta
    ya=17*io((g-POP-10)/42)-9*io((g-FS-36)/16);a=PN.posa(ya);j=g-POP;s=1.045*(1+(.05*np.sin(np.pi*j/9) if 0<=j<9 else 0)+.02*io((g-FS)/34));bx,by=540*1.045-3,1100*1.045+415
    tr=np.random.default_rng(g).normal(size=2)*2.2*io((g-FS-14)/20);M=np.float32([[s*1.2,0,bx-540*s+tr[0]],[0,s*1.2,by-1100*s+tr[1]]])
    o=np.zeros((480,270),np.uint8);cv2.ellipse(o,(int((bx+40)/4),int((by-52)/4)),(82,19),-3,0,360,255,-1,cv2.LINE_AA);o=cv2.resize(cv2.GaussianBlur(o,(0,0),4),(1080,1920)).astype(np.float32)[...,None]/255;im=im*(1-o*np.float32((.46,.50,.42)))
    c=np.clip(cv2.warpAffine(a,M,(1080,1920),flags=cv2.INTER_LINEAR),0,255);return np.clip(c[...,:3]+im*(1-c[...,3:]/255),0,255).astype(np.uint8)
def savanya(g):
    b=DN.fondo(200)
    if g>=POP+8:return standee(b,g)
    q=io((g-POP)/7);return cv2.addWeighted(sprite(b,GX,GY,PG,g,(.72,.70,.66)),1-q,standee(b,g),q,0)
def frame(g,testi=False):
    f=sorg(g)
    if f<82 and g<POP:im=DN.tuffo(int(f) if f>=60 else f)
    else:
        k=g-FS;DN.vista=lambda f:(1.,0.,(0,0));x,y=pos(g)
        if k<0 or k>=BR_U.NF:im=savanya(g) if k<0 else sprite(spz(g),x,y,PG,g)
        else:
            T,q,m=fuoco(k);t8=T.astype(np.float32);glow=cv2.GaussianBlur(t8,(0,0),15)*1.5+cv2.GaussianBlur(t8,(0,0),5)*.5;gl=np.floor(glow/14+BAY*.7).clip(0,9)/9    # luce a gradini
            if not m.all():
                c=savanya(g).astype(np.float32);c*=1-.32*np.floor(io(k/34)*6)/6
                br=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0;br2=cv2.dilate(m.astype(np.uint8),np.ones((7,7)))>0;om=np.where(br,.18,np.where(br2,.50,1.)).astype(np.float32);c*=su(om)[...,None]
            else:c=None
            if m.any():s=sprite(spz(g),x,y,PG,g).astype(np.float32);M=su(m)[...,None];c=s if c is None else np.where(M,s,c)
            G_=su(gl.astype(np.float32))[...,None];c=c*(1+G_*np.float32((1.0,.42,.05)))+G_*np.float32((46,14,0));im=np.clip(c,0,255).astype(np.uint8);Q=su(q);im=np.where(Q[...,None]>0,PAL[Q],im)
        im=bracipx(np.ascontiguousarray(im),g)
    im=firma(np.ascontiguousarray(im),g)
    if testi and g>=QT:
        testo(im,GL,'PROF GIRAF',330,16,ARA,int((g-QT)*.9)+1)
        if g>=QT+13:testo(im,GL,'READY TO EXPLORE',1385,11,(255,255,255),int((g-QT-13)*1.3)+1,1000)
        if g>=QT+26:testo(im,GL,'MARSYLVANIA!',1495,14,ARA,int((g-QT-26)*1.1)+1,1000)
    return im
if __name__=='__main__':
    if _c[0]=='t':
        print('allineamento',_v,PG,GX,GY);L_=[int(x) for x in _c[1].split(',')];k=int(_c[3]);fr=[cv2.resize(frame(i,True),None,fx=float(_c[2]),fy=float(_c[2]),interpolation=cv2.INTER_AREA) for i in L_]
        while len(fr)%k:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1]);sys.exit()
    P_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_c[3]],stdin=subprocess.PIPE)
    for g in range(int(_c[1]),int(_c[2])):P_.stdin.write(frame(g,len(_c)>4).tobytes())
    P_.stdin.close();sys.exit(P_.wait())
