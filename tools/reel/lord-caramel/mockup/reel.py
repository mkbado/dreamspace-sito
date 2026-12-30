# Reel Lord Caramel: set grigio -> tuffo nella scheda -> Candyloon -> la spada di zucchero si accende ed esplode -> spazio, personaggio piatto e fermo
import sys,os,subprocess,json;_c=sys.argv[1:];sys.argv=sys.argv[:1];sys.path[:0]=['/tmp/cl','/tmp/tv','/tmp/pg']
from tavolo_vero import *
import tavolo as TA
from functools import lru_cache
from scipy.interpolate import CubicSpline
import candy as CA
os.chdir('/tmp/cl')
io=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
P=9;GW,GH=120,214;NA=82;PRE=32;POP=114;FS=146;N=338;QT=FS+98;NF=120
ANG=json.load(open('v2/angoli.json'));_sp=CubicSpline(np.arange(NA),np.array(ANG))
RAW=np.memmap('f/f.raw',np.uint8,'r').reshape(-1,2,960,540);SPR=np.load('g.npy');SH,SW=SPR.shape[:2]
su=lambda a:np.repeat(np.repeat(a,P,0),P,1)[:1920,:1080]
def sorg(g):return .135*g+.00584*g*g if g<42+PRE else g-PRE
@lru_cache(6)
def p(i):return cv2.imread(f'v2/arco/720_{i:03d}.png')[...,::-1].copy()
FIN=None
def ripresa(f):
    global FIN
    if f>=NA-1:
        if FIN is None:FIN=cv2.imread('v2/arco/1080_081.png')[...,::-1].copy()
        return FIN
    if f>=42:a=p(int(round(f)))
    else:
        i=int(f//2)*2;k=(f-i)/2
        if k<1e-3:a=p(i)
        else:
            Q=lambda t:(_sp(t)*np.array([720/1080,1280/1920])).astype(np.float32);wp=lambda q,t:cv2.warpPerspective(q,cv2.getPerspectiveTransform(Q(t),Q(f)),(720,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            A_,B_=wp(p(i),i),wp(p(i+2),i+2);g=lambda q:cv2.cvtColor(q,cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(2);F1=d.calc(g(A_),g(B_),None);F2=d.calc(g(B_),g(A_),None);F1,F2=[F_*np.clip((cv2.GaussianBlur(np.linalg.norm(F_,axis=2),(0,0),5)-.35)/.4,0,1)[...,None] for F_ in(F1,F2)]
            h,w=F1.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);a=cv2.addWeighted(cv2.remap(A_,x-F1[...,0]*k,y-F1[...,1]*k,1,borderMode=1),1-k,cv2.remap(B_,x-F2[...,0]*(1-k),y-F2[...,1]*(1-k),1,borderMode=1),k,0)
    a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC);return cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0)
# ---- Candyloon: H_ porta il mondo (Z=6 px per cella) sullo schermo
Z=6;AR=np.float32([[(x-CA.X0)/CA.U+CA.OX,(y-CA.Y0)/CA.U+CA.OY] for x,y in((91,196),(905,196),(905,672),(91,672))])
KX=(ANG[81][1][0]-ANG[81][0][0])/814;KY=(ANG[81][3][1]-ANG[81][0][1])/476;K=(KX+KY)/2;Kf=K*CA.U
FX,FY=ANG[81][0][0]-AR[0,0]*Kf,ANG[81][0][1]-AR[0,1]*Kf;MF=np.float32([[Kf/Z,0,FX],[0,Kf/Z,FY]])
PG=CA.SP*K;GX,GY=ANG[81][0][0]+CA.SX_*K,ANG[81][0][1]+CA.SY_*K            # Lord Caramel stampato, sullo schermo
FONDO_=cv2.warpAffine(CA.MONDO,MF,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def _stampato():
    c=CA.MONDO.copy();h,w=c.shape[:2];q=CA.U/Z;k=CA.SP/q;x=(91+CA.SX_-CA.X0)/q+CA.OX*Z;y=(196+CA.SY_-CA.Y0)/q+CA.OY*Z
    cv2.ellipse(c,(int(x+SW*k*.5),int(y+SH*k-10)),(int(SW*k*.50),13),0,0,360,(206,170,122),-1)
    a=cv2.warpAffine(cv2.resize(SPR,None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST),np.float32([[k/8,0,x],[0,k/8,y]]),(w,h),flags=cv2.INTER_AREA);m=a[...,3:].astype(np.uint16);return ((a[...,:3]*m+c.astype(np.uint16)*(255-m))//255).astype(np.uint8)
STAMPA=_stampato();ST_=cv2.warpAffine(STAMPA,MF,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
WH_,WW_=CA.WH,CA.WW;_y,_x=np.mgrid[0:WH_,0:WW_];_ax=np.maximum(np.maximum(AR[0,0]-_x,_x-AR[1,0]),0);_ay=np.maximum(np.maximum(AR[0,1]-_y,_y-AR[2,1]),0);DIS=np.hypot(_ax,_ay)+np.random.default_rng(3).random((WH_,WW_))*16;DENTRO=(_ax+_ay)<=0
def tuffo(f):
    im=ripresa(f)
    if f>=60:
        t=(f-60)/20;m=((DIS<100*t**1.5)&~DENTRO).astype(np.uint8)*255;m[DENTRO]=int(255*io((f-62)/14));H_=cv2.getPerspectiveTransform(AR*Z,np.float32(ANG[f]))
        w=cv2.warpPerspective(STAMPA,H_,(1080,1920),flags=cv2.INTER_AREA);mm=cv2.warpPerspective(cv2.resize(m,None,fx=Z,fy=Z,interpolation=cv2.INTER_NEAREST),H_,(1080,1920),flags=cv2.INTER_LINEAR)[...,None].astype(np.uint16);im=((w*mm+im.astype(np.uint16)*(255-mm))//255).astype(np.uint8)
    return im
def sprite(im,x,y,p):
    a=cv2.warpAffine(cv2.resize(SPR,None,fx=12,fy=12,interpolation=cv2.INTER_NEAREST),np.float32([[p/12,0,x],[0,p/12,y]]),(1080,1920),flags=cv2.INTER_AREA);m=a[...,3:].astype(np.uint16);return ((a[...,:3]*m+im.astype(np.uint16)*(255-m))//255).astype(np.uint8)
# ---- standee fotorealistico, sovrapposto al disegno: scala e posizione trovate da sole
@lru_cache(8)
def gio(i):a=cv2.imread(f'v2/gi/900_{i:03d}.png',-1)[...,[2,1,0,3]].astype(np.float32);a[...,:3]=255*(a[...,:3]/255)**.80*a[...,3:]/255;return a
@lru_cache(8)
def flg(q):
    g=lambda a:cv2.cvtColor(np.clip(a[...,:3]*1.4+a[...,3:]*.15,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(2);return d.calc(g(gio(q)),g(gio(q+1)),None),d.calc(g(gio(q+1)),g(gio(q)),None)
def posa(y):
    k=min(5.999,max(0,y/3.5));q=int(k);k-=q
    if k<.004:return gio(q)
    F1,F2=flg(q);h,l=F1.shape[:2];yy,xx=np.mgrid[0:h,0:l].astype(np.float32);return cv2.addWeighted(cv2.remap(gio(q),xx-F1[...,0]*k,yy-F1[...,1]*k,1),1-k,cv2.remap(gio(q+1),xx-F2[...,0]*(1-k),yy-F2[...,1]*(1-k),1),k,0)
@lru_cache(1)
def alli():
    a=np.clip(gio(0)[...,:3],0,255).astype(np.uint8);b=None
    for q in np.arange(5.,11.,.05):
        s=cv2.resize(SPR,(int(SW*q),int(SH*q)),interpolation=cv2.INTER_NEAREST)
        if s.shape[0]>a.shape[0] or s.shape[1]>a.shape[1]:break
        s=s[::1];r=cv2.matchTemplate(a[::2,::2],s[::2,::2,:3].copy(),cv2.TM_SQDIFF_NORMED,mask=(s[::2,::2,3]>128).astype(np.uint8)*255);v,_,l,_=cv2.minMaxLoc(r)
        if b is None or v<b[0]:b=(v,q,l[0]*2,l[1]*2)
    return b
S0=1.0
def standee(im,g):
    ya=17*io((g-POP-10)/42)-9*io((g-FS-36)/16);a=posa(ya);j=g-POP;s=S0*(1+(.045*np.sin(np.pi*(j-6)/9) if 6<=j<15 else 0)+.02*io((g-FS)/34))
    _,q,lx,ly=alli();cx,cy=lx+SW*q*.5,ly+SH*q;k=PG/q*s;X,Y=GX+SW*PG*.5,GY+SH*PG             # piedi sul punto del disegno
    tr=np.random.default_rng(g).normal(size=2)*2.2*io((g-FS-14)/20);M=np.float32([[k,0,X-cx*k+tr[0]],[0,k,Y-cy*k+tr[1]]])
    o=np.zeros((480,270),np.uint8);cv2.ellipse(o,(int((X+44)/4),int((Y+18)/4)),(int(66*s),17),-3,0,360,255,-1,cv2.LINE_AA);o=cv2.resize(cv2.GaussianBlur(o,(0,0),4),(1080,1920)).astype(np.float32)[...,None]/255;im=im*(1-o*np.float32((.40,.48,.46)))
    c=np.clip(cv2.warpAffine(a,M,(1080,1920),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR),0,255);return np.clip(c[...,:3]+im*(1-c[...,3:]/255),0,255).astype(np.uint8)
def candyloon(g):
    if not os.path.exists('v2/gi/900_006.png'):return ST_
    if g>=POP+8:return standee(FONDO_,g)
    q=(g-POP+1)/8;s=(GH-np.arange(GH))[:,None]/GH;s=(154-np.arange(GH))[:,None]/80+BAY*.35;return np.where(su(s<q*1.45-.2)[...,None],standee(FONDO_,g),ST_)   # sale dai piedi, a pixel
# ---- energia di zucchero
PAL=np.uint8([(0,0,0),(84,10,84),(176,18,112),(246,52,140),(255,128,184),(255,204,214),(255,250,238)]);LIV=(34,52,78,110,152,205)
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47);BAY=np.tile(BAY,(54,30))[:GH,:GW]
gri=lambda a:cv2.resize(np.concatenate([a,a[-3:]],0),(GW,GH),interpolation=cv2.INTER_AREA)
def fuoco(k):T=gri(RAW[k,0]).astype(np.float32);return T,np.digitize(T+BAY*13,LIV),gri(RAW[k,1])>127
rn=np.random.default_rng(12);BRA=[(rn.integers(2,GW-2),rn.uniform(0,GH+10),rn.uniform(.10,.34),rn.uniform(0,6.28),rn.uniform(1,3.4),rn.random()) for _ in range(80)]
def brace(im,g):
    t=g-FS-44
    if t<0:return im
    for x,y,v,f,a,q in BRA:
        if (q>.30 and t>40+130*q) or t<14*q:continue
        yy=int((y-v*2*t)%(GH+10)-5);xx=int(x+a*np.sin(t*.05+f))
        if 0<=yy<GH and 0<=xx<GW:im[yy*P:(yy+1)*P,xx*P:(xx+1)*P]=PAL[3+int((np.sin(t*.2+f*3)+1)*1.45)]
    return im
_C={'.':None,'k':(58,20,48),'p':(246,140,190),'h':(240,46,130),'w':(255,250,240),'y':(255,204,40),'o':(236,140,30),'g':(90,214,150),'d':(40,150,104),'b':(110,200,255),'e':(50,130,214)}
def _d(r):return [[_C[c] for c in q] for q in r.split()]
CARA=[_d(r) for r in(
 '..k.kkkkk.k.. .kykpphwpkyk. kyykphppwkyyk kyokhpphpkoyk .kok.kkkkk.kok.'.replace('.kok.kkkkk.kok.','.kokkkkkkkok.'),
 '..kkkk.. .kggwgk. kggwggdk kggggddk kddddddk .kkkkkk.',
 '..kkkk.. .khhwhk. khwhhppk khhppphk .khhhhk. ..kkkk.. ...kwk.. ...kwk.. ...kwk.. ....k...',
 '..k.kkkkk.k.. .kbkeebwekbk. kbbkebeewkbbk kbekbeebekebk .kekkkkkkkek.',
 '.kkkkkk. kyyyywyk koyyyyok kooooook .kkkkkk.')]
rn=np.random.default_rng(31);LAN=[]
for i in range(30):
    an=np.radians(rn.uniform(-158,-22) if i%3 else rn.uniform(-40,30));v=rn.uniform(2.1,5.0);LAN.append((FS+37+int(rn.integers(0,19)),np.cos(an)*v+.75,np.sin(an)*v*1.05,int(rn.integers(5)),int(rn.integers(4)),int(rn.integers(3,7))))
def caramelle(im,g):
    for t0,vx,vy,q,r0,pr in LAN:
        t=g-t0
        if not 0<=t<75:continue
        x=33+vx*t*(1-.004*t);y=90+vy*t+.072*t*t;C=CARA[q];r=(r0+int(t//pr))%4;C=[list(c) for c in C]
        for _ in range(r):C=[list(c) for c in zip(*C[::-1])]
        h,w=len(C),len(C[0]);xa,ya=int(round(x-w/2)),int(round(y-h/2))
        for j in range(h):
            for i in range(w):
                yy,xx=ya+j,xa+i
                if C[j][i] is not None and 0<=yy<GH and 0<=xx<GW:im[yy*P:(yy+1)*P,xx*P:(xx+1)*P]=C[j][i]
    return im
# ---- logo sempre presente: blu notte sul set chiaro, bianco nel resto
_L=np.zeros((1920,1080,3),np.uint8);logo(_L,176);LA=_L[150:260].max(-1).astype(np.float32)[...,None]/255;_om=cv2.GaussianBlur(cv2.dilate(LA[...,0],np.ones((7,7))),(0,0),4)[...,None]
def firma(im,g):
    k=io((g-100)/7);z=im[150:260].astype(np.float32);c=np.float32((24,20,62))*(1-k)+255*k;z*=1-.62*_om*k*io((g-FS-30)/12)*(1-io((g-FS-84)/14));im[150:260]=(z*(1-LA)+c*LA).astype(np.uint8);return im
def spz(g):
    d=np.hypot((np.arange(GW)-59.5)[None]/62,(np.arange(GH)[:,None]-100)/78);b=np.digitize(np.exp(-d*d*1.5)+BAY*.10,(.22,.42,.62,.82));im=su(np.uint8([TA.BG,(28,18,64),(40,20,80),(54,22,94),(70,24,106)])[b]).copy()
    for i,(x,y,t,u) in enumerate(TA.D.stelle):
        if y<470 or y>1500 or abs(x-540)>430:TA.R.stella(im,x,y,{'g':'S','S':'g','m':'s'}.get(t,t) if (g+i*23)%90<12 else t,u,TA.TEAL if t=='S' else TA.WHITE)
    return im
ROSA=(255,110,176)
def frame(g,testi=False):
    f=sorg(g)
    if f<82 and g<POP:im=tuffo(int(f) if f>=60 else f)
    else:
        k=g-FS;fin=lambda:sprite(spz(g),540-SW*P/2.,508,P)
        if k<0:im=candyloon(g)
        elif k>=NF:im=fin()
        else:
            T,q,m=fuoco(k);t8=T;glow=cv2.GaussianBlur(t8,(0,0),15)*1.5+cv2.GaussianBlur(t8,(0,0),5)*.5;gl=np.floor(glow/14+BAY*.7).clip(0,9)/9
            if not m.all():
                c=candyloon(g).astype(np.float32);c*=1-np.float32((.52,.50,.36))*np.floor(io(k/30)*6)/6;br=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0;br2=cv2.dilate(m.astype(np.uint8),np.ones((7,7)))>0;c*=su(np.where(br,.18,np.where(br2,.50,1.)).astype(np.float32))[...,None]
            else:c=None
            if m.any():s=fin().astype(np.float32);M=su(m)[...,None];c=s if c is None else np.where(M,s,c)
            G_=su(gl.astype(np.float32))[...,None];c=c*(1+G_*np.float32((.95,.30,.70)))+G_*np.float32((44,4,30));im=np.clip(c,0,255).astype(np.uint8);Q=su(q);im=np.where(Q[...,None]>0,PAL[Q],im)
        im=caramelle(brace(np.ascontiguousarray(im),g),g)
    im=firma(np.ascontiguousarray(im),g)
    if testi and g>=QT:
        testo(im,GL,'LORD CARAMEL',330,13,ROSA,int((g-QT)*.9)+1)
        if g>=QT+13:testo(im,GL,'READY TO EXPLORE',1425,11,(255,255,255),int((g-QT-13)*1.3)+1,1000)
        if g>=QT+26:testo(im,GL,'MARSYLVANIA!',1535,14,ROSA,int((g-QT-26)*1.1)+1,1000)
    return im
if __name__=='__main__':
    if _c[0]=='t':
        print('K',KX,KY,PG,GX,GY,alli() if os.path.exists('v2/gi/900_000.png') else '');L_=[int(x) for x in _c[1].split(',')];k=int(_c[3]);fr=[cv2.resize(frame(i,True),None,fx=float(_c[2]),fy=float(_c[2]),interpolation=cv2.INTER_AREA) for i in L_]
        while len(fr)%k:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('/tmp/cl/t.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1]);sys.exit()
    P_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_c[3]],stdin=subprocess.PIPE)
    for g in range(int(_c[1]),int(_c[2])):P_.stdin.write(frame(g,len(_c)>4).tobytes())
    P_.stdin.close();sys.exit(P_.wait())
