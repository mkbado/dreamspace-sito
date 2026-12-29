# Reel: dal set alla scheda, la fiamma si accende dal disegno, brucia il foglio e scopre lo spazio con Prof Giraf
import sys,os,subprocess,json;_b=sys.argv[1:];sys.argv=sys.argv[:1]
sys.path[:0]=['/tmp/bl','/tmp/bl/f','/tmp/tv','/tmp/pg']
from tavolo_vero import *
import tavolo as TA
from col import L as FL
from scipy.interpolate import CubicSpline
os.chdir('/tmp/bl')
NA=82;PRE=32;FS=107;NF=120;N=286;GI=FS+46;CX,CY=308,868
io=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
ANG=json.load(open('v2/angoli.json'));_sp=CubicSpline(np.arange(NA),np.array(ANG))
def sorg(g):return .135*g+.00584*g*g if g<42+PRE else g-PRE
from functools import lru_cache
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
RAW=np.memmap('f/f.raw',np.uint8,'r').reshape(-1,2,960,540)
# spazio
_y,_x=np.mgrid[0:1920,0:1080].astype(np.float32);_d=np.hypot((_x-540)/620,(_y-930)/760);_g=np.exp(-_d*_d*1.5)[...,None]
NEB=np.clip(np.float32(TA.BG)*(1-.0*_g)+_g*np.float32((34,22,74)),0,255).astype(np.uint8)
KS=(0,3,6,9,12,15,18,21,24,27,30,34,38,42,46,51,56,63)
@lru_cache(4)
def _s(i):          # premoltiplicato, RGBA
    a=cv2.imread(f'v2/sp/900_{i:03d}.png',-1)[...,[2,1,0,3]].astype(np.float32);a[...,:3]=255*(a[...,:3]/255)**.80*a[...,3:]/255;return a
@lru_cache(4)
def _fl(a,b):
    g=lambda q:cv2.cvtColor(np.clip(q[...,:3]*1.6+q[...,3:]*.15,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(2);return d.calc(g(_s(a)),g(_s(b)),None),d.calc(g(_s(b)),g(_s(a)),None)
@lru_cache(2)
def sp(i):
    if i in KS:a=_s(i)
    else:
        q=[k for k in KS if k<i][-1];w=[k for k in KS if k>i][0];r=lambda x:-(1-x/63)**2.4;k=(r(i)-r(q))/(r(w)-r(q));F1,F2=_fl(q,w);h,l=F1.shape[:2];y,x=np.mgrid[0:h,0:l].astype(np.float32)
        a=cv2.addWeighted(cv2.remap(_s(q),x-F1[...,0]*k,y-F1[...,1]*k,1),1-k,cv2.remap(_s(w),x-F2[...,0]*(1-k),y-F2[...,1]*(1-k),1),k,0)
    a=cv2.resize(a,(1080,1200),interpolation=cv2.INTER_CUBIC);return np.clip(a,0,255).astype(np.uint8)
rnb=np.random.default_rng(8);BR=[(rnb.uniform(0,1080),rnb.uniform(200,2100),rnb.uniform(1.2,3.6),rnb.uniform(1.0,3.4),rnb.uniform(0,6.28),rnb.uniform(8,30),rnb.random()) for _ in range(90)]
def braci(im,g):
    k=io((g-FS-46)/20)
    if k<=0:return im
    lay=np.zeros((960,540,3),np.float32);t=g-FS-46
    for x,y,r,v,f,a,q in BR:
        viva=1. if q<.28 else max(0,1-t/(50+110*q))
        yy=(y-v*2.6*t)%2100-60;xx=x+a*np.sin(t*.045+f);lu=k*viva*(.55+.45*np.sin(t*.23*(1+q)+f))
        if lu>.02:cv2.circle(lay,(int(xx*8),int(yy*8)),int(r*8),(255*lu,130*lu,36*lu),-1,cv2.LINE_AA,4)
    al=cv2.GaussianBlur(lay,(0,0),1.)+1.3*cv2.GaussianBlur(lay,(0,0),6);return cv2.add(im,np.clip(cv2.resize(al,(1080,1920),interpolation=cv2.INTER_LINEAR),0,255).astype(np.uint8))
def spazio(g):
    im=NEB.copy();z=1+.035*io((g-FS-40)/140)
    for i,(x,y,t,u) in enumerate(TA.D.stelle):
        if 560<abs(x-540)*2.2+0 or y<470 or y>1450:TA.R.stella(im,int(540+(x-540)*z),int(960+(y-960)*z),{'g':'S','S':'g','m':'s'}.get(t,t) if (g+i*23)%90<12 else t,u,TA.TEAL if t=='S' else TA.WHITE)
    c=sp(max(0,min(63,g-GI)));s=.94+.06*io((g-GI)/60);M=np.float32([[s,0,540-540*s],[0,s,960-600*s+7*np.sin((g-GI)*.055)]])
    c=cv2.warpAffine(c,M,(1080,1920),flags=cv2.INTER_LINEAR);al=c[...,3:].astype(np.uint16);return np.minimum(c[...,:3]+im*(255-al)//255,255).astype(np.uint8)
def frame(g,testi=False):
    k=g-FS
    if k<0:im=ripresa(sorg(g))
    elif k>=NF:im=spazio(g)
    else:
        T=cv2.resize(RAW[k,0],(1080,1920),interpolation=cv2.INTER_CUBIC);m=cv2.resize(RAW[k,1],(1080,1920),interpolation=cv2.INTER_CUBIC)
        fu=cv2.LUT(cv2.merge([T]*3),FL[None]);qu=cv2.resize(fu,(135,240),interpolation=cv2.INTER_AREA).astype(np.float32);lu=cv2.resize(cv2.GaussianBlur(qu,(0,0),20)*.9+cv2.GaussianBlur(qu,(0,0),6)*.35,(1080,1920),interpolation=cv2.INTER_LINEAR)
        ma=int(m.max());mi=int(m.min())
        if mi<255:
            c=ripresa(sorg(g));z=1+.05*io(k/70)
            if z>1:c=cv2.warpAffine(c,np.float32([[z,0,CX*(1-z)],[0,z,CY*(1-z)]]),(1080,1920),flags=cv2.INTER_LINEAR)
            c=c.astype(np.float32);c*=1-.34*io(k/36)                                    # la luce della stanza cala
            if ma>0:                                                                      # bordo carbonizzato
                b=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480),interpolation=cv2.INTER_AREA),(0,0),9),(1080,1920)).astype(np.float32)/255;c*=(1-.9*np.clip(b*2.4,0,1))[...,None]
            c=c*(1+lu/95.)
        s_=None
        if ma>0:s_=spazio(g).astype(np.float32);s_=s_*(1+lu/160.)+lu*.10
        if s_ is None:o=c
        elif mi==255:o=s_
        else:mm=(m.astype(np.float32)/255)[...,None];o=c*(1-mm)+s_*mm
        al=np.clip((T.astype(np.float32)-18)/95,0,1)[...,None];o=o*(1-al*.92)+fu*1.0+lu*.30
        im=np.clip(o,0,255).astype(np.uint8)
    im=braci(im,g)
    if testi:
        q=GI+62;(logo(im,176) if g>=q-8 else None)
        if g>=q:testo(im,GL,'PROF GIRAF',330,16,ARA,int((g-q)*.9)+1)
        if g>=q+14:testo(im,DP,'READY TO EXPLORE MARSYLVANIA!',1610,7,(255,255,255),int((g-q-14)*1.2)+1)
    return im
if __name__=='__main__':
    if _b[0]=='t':
        L_=[int(x) for x in _b[1].split(',')];k=int(_b[3]);fr=[cv2.resize(frame(i,len(_b)>4),None,fx=float(_b[2]),fy=float(_b[2]),interpolation=cv2.INTER_AREA) for i in L_]
        while len(fr)%k:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1]);sys.exit()
    c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',_b[3]]
    P_=subprocess.Popen(c,stdin=subprocess.PIPE)
    for g in range(int(_b[1]),int(_b[2])):P_.stdin.write(frame(g,len(_b)>4).tobytes())
    P_.stdin.close();sys.exit(P_.wait())
