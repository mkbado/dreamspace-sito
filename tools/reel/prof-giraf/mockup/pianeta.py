# Reel: set -> tuffo nella scheda -> Savanya -> il disegno diventa standee -> la fiamma parte dalla mano, esplode -> spazio
import sys,subprocess;_c=sys.argv[1:];sys.argv=sys.argv[:1];sys.path.insert(0,'/tmp/bl')
from brucia import *
import brucia as BR_U,dentro as DN
DN.ANG=BR_U.ANG;DN.fotogramma=BR_U.ripresa;POP=117;FS=146;N=326;QT=FS+104;SX,SY=278,915;io=BR_U.io
BR_U.FS=FS                                   # braci e stelle seguono il nuovo tempo
RAW2=np.memmap('f/f2.raw',np.uint8,'r').reshape(-1,2,960,540)
@lru_cache(8)
def gio(i):a=cv2.imread(f'v2/gi/900_{i:03d}.png',-1)[...,[2,1,0,3]].astype(np.float32);a[...,:3]=255*(a[...,:3]/255)**.80*a[...,3:]/255;return a
@lru_cache(8)
def flg(q):
    g=lambda a:cv2.cvtColor(np.clip(a[...,:3]*1.4+a[...,3:]*.15,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(2);return d.calc(g(gio(q)),g(gio(q+1)),None),d.calc(g(gio(q+1)),g(gio(q)),None)
def posa(y):                               # y in gradi (0..21) -> immagine premoltiplicata
    k=min(5.999,max(0,y/3.5));q=int(k);k-=q
    if k<.004:return gio(q)
    F1,F2=flg(q);h,l=F1.shape[:2];yy,xx=np.mgrid[0:h,0:l].astype(np.float32);return cv2.addWeighted(cv2.remap(gio(q),xx-F1[...,0]*k,yy-F1[...,1]*k,1),1-k,cv2.remap(gio(q+1),xx-F2[...,0]*(1-k),yy-F2[...,1]*(1-k),1),k,0)
FI=None
def standee(im,g,al=1.):
    global FI
    if FI is None:FI=BR_U._s(63)
    ya=17*io((g-POP-10)/42)-9*io((g-FS-36)/16);sp_=io((g-FS-40)/16)
    a=posa(ya) if sp_<1 else FI
    if 0<sp_<1:a=cv2.addWeighted(a,1-sp_,FI,sp_,0)
    j=g-POP;po=1+(.05*np.sin(np.pi*min(1,max(0,j/9))) if j<9 else 0)+.02*io((g-FS)/34)*(1-io((g-FS-36)/10))
    m=io((g-FS-44)/50);s=1.045*(1-m)+1.*m+.028*io((g-FS-90)/90);s*=po;px,py=540,1100    # ancorato alla basetta
    x0=(-3)*(1-m);y0=415*(1-m)+360*m;bx,by=px*(1.045*(1-m)+m)+x0,py*(1.045*(1-m)+m)+y0;y_=7*np.sin((g-FS-90)*.055)*io((g-FS-90)/30)
    tr=np.random.default_rng(g).normal(size=2)*2.2*io((g-FS-14)/20)*(1-io((g-FS-44)/8))
    M=np.float32([[s*1.2,0,bx-px*s+tr[0]],[0,s*1.2,by-py*s+y_+tr[1]]])
    if m<.02:                              # ombra sulla sabbia
        o=np.zeros((480,270),np.uint8);cv2.ellipse(o,(int((bx+40)/4),int((by-52)/4)),(82,19),-3,0,360,255,-1,cv2.LINE_AA);o=cv2.resize(cv2.GaussianBlur(o,(0,0),4),(1080,1920)).astype(np.float32)[...,None]/255*al;im=(im*(1-o*np.float32((.46,.50,.42)))).astype(np.uint8)
    c=cv2.warpAffine(a,M,(1080,1920),flags=cv2.INTER_LINEAR);c=np.clip(c*al,0,255);return np.clip(c[...,:3]+im*(1-c[...,3:]/255),0,255).astype(np.uint8)
def sav(g):                                # Savanya, con un lentissimo avvicinamento
    s=1+.05*io((g-POP)/90);DN.vista=lambda f:(s,0.,(0,0));return DN.fondo(200)
def spz(g):
    im=BR_U.NEB.copy();z=1+.035*io((g-FS-40)/140)
    for i,(x,y,t,u) in enumerate(TA.D.stelle):
        if 560<abs(x-540)*2.2 or y<470 or y>1450:TA.R.stella(im,int(540+(x-540)*z),int(960+(y-960)*z),{'g':'S','S':'g','m':'s'}.get(t,t) if (g+i*23)%90<12 else t,u,TA.TEAL if t=='S' else TA.WHITE)
    return im
def frame(g,testi=False):
    f=sorg(g)
    if f<82 and g<POP:im=DN.tuffo(int(f) if f>=60 else f)
    else:
        k=g-FS
        if g<POP+8:
            Kf,XF,YF=DN.Kf,DN.XF,DN.YF;H_=np.float32([[Kf/DN.Z,0,XF-DN.OX*Kf],[0,Kf/DN.Z,YF-DN.OY*Kf]]);st=cv2.warpAffine(DN.giraffa_stampata(),H_,(1080,1920),flags=cv2.INTER_LINEAR);q=max(0,(g-POP)/7);im=st if g<POP else cv2.addWeighted(st,1-io(q),standee(sav(g),g),io(q),0)
        elif k<0:im=standee(sav(g),g)
        elif k>=BR_U.NF:im=standee(spz(g),g)
        else:
            T=cv2.resize(RAW2[k,0],(1080,1920),interpolation=cv2.INTER_CUBIC);m=cv2.resize(RAW2[k,1],(1080,1920),interpolation=cv2.INTER_CUBIC)
            fu=cv2.LUT(cv2.merge([T]*3),BR_U.FL[None]);qu=cv2.resize(fu,(135,240),interpolation=cv2.INTER_AREA).astype(np.float32);lu=cv2.resize(cv2.GaussianBlur(qu,(0,0),20)*.9+cv2.GaussianBlur(qu,(0,0),6)*.35,(1080,1920),interpolation=cv2.INTER_LINEAR)
            if m.min()<255:
                c=sav(g).astype(np.float32);c*=1-.30*io(k/36)
                if m.max()>0:
                    b=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480),interpolation=cv2.INTER_AREA),(0,0),9),(1080,1920)).astype(np.float32)/255;c*=(1-.9*np.clip(b*2.4,0,1))[...,None];mm=(m.astype(np.float32)/255)[...,None];c=c*(1-mm)+spz(g)*mm
            else:c=spz(g)
            c=standee(np.clip(c,0,255).astype(np.uint8),g).astype(np.float32);c=c*(1+lu/140.)+lu*.05
            al=np.clip((T.astype(np.float32)-18)/95,0,1)[...,None];im=np.clip(c*(1-al*.92)+fu+lu*.30,0,255).astype(np.uint8)
    im=braci(im,g)
    if testi and g>=QT-8:
        logo(im,176)
        if g>=QT:testo(im,GL,'PROF GIRAF',330,16,ARA,int((g-QT)*.9)+1)
        if g>=QT+14:testo(im,DP,'READY TO EXPLORE MARSYLVANIA!',1610,7,(255,255,255),int((g-QT-14)*1.2)+1)
    return im
if __name__=='__main__':
    if _c[0]=='t':
        L_=[int(x) for x in _c[1].split(',')];k=int(_c[3]);fr=[cv2.resize(frame(i,True),None,fx=float(_c[2]),fy=float(_c[2]),interpolation=cv2.INTER_AREA) for i in L_]
        while len(fr)%k:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1]);sys.exit()
    P_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_c[3]],stdin=subprocess.PIPE)
    for g in range(int(_c[1]),int(_c[2])):P_.stdin.write(frame(g,len(_c)>4).tobytes())
    P_.stdin.close();sys.exit(P_.wait())
