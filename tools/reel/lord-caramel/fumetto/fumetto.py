# Le sei vignette che scorrono in formato Reel. Uso: v da a file.mp4 [x=didascalie] | t fotogrammi scala | img
import sys,subprocess;_c=sys.argv[1:];sys.argv=sys.argv[:1]
from s36 import *
from tavolo_vero import logo,testo
from functools import lru_cache
T=94;SC=16;FIN=84;N=6*T+FIN;G_=36
GL['-']=(np.ones((2,4),np.uint8),6)
_g=GL['-'][0];GL['-']=(np.vstack([np.zeros((2,4),np.uint8),_g]),6)
TX=[('CANDYLOON','WAS SWEET'),('THEN CAME','THE IRON EMPIRE'),('HE WAS','THE LAST ONE LEFT'),('A DREAM-SHIP','WAS WAITING'),('ONE LAST','LOOK HOME'),('NOW HE HUNTS','WITH DREAMSPACE')]
def larg(s):return sum(GL[a][1] if a in GL else 4 for a in s)
def cartiglio(im,n,k):                      # finestrella come quella delle carte, le lettere si scrivono
    if k<0:return
    a,b=TX[n];w=max(larg(a),larg(b))+16;L=strato(180,34);x0,x1=90-w//2,90+w//2;e=min(1,(k+1)/4);h=int(30*e)
    ret(L,x0+1,1,x1-1,h,(255,255,255),(20,16,52));ret(L,x0,3,x1,h-2,(255,255,255));lin(L,(x0-1,3),(x0-1,h-2),(20,16,52));lin(L,(x1+1,3),(x1+1,h-2),(20,16,52))
    if e==1:
        m=int((k-3)*1.1);q=strato(180,34);scrivi(q,GL,a,90,5,(20,16,52));scrivi(q,GL,b,90,18,FUC)
        for s,y0,y1,n_ in((a,0,15,m),(b,16,34,m-len(a))):
            c=int(90-larg(s)/2+larg(s[:max(0,n_)]));z=q[y0:y1];z[:,c:]=0
        posa(L,q,0,0)
    S=cv2.resize(L,None,fx=6,fy=6,interpolation=0);v=im[276:276+S.shape[0]];mm=S[...,3]>0;v[mm]=S[mm][:,:3]
_f=None
def finale(k,tx):
    im=cielo(120,214,[(0,(16,14,48)),(60,(22,18,64)),(107,(58,22,98)),(160,(22,18,64)),(214,(16,14,48))]);o=im.copy();stelle(im,k,80,6);im[34:50]=o[34:50];im[154:182]=o[154:182];posa(im,CAV,20,58);im=np.repeat(np.repeat(im,9,0),9,1)[:1920]
    if tx:
        testo(im,GL,'LORD CARAMEL',330,13,(255,110,176),int((k-8)*.9)+1) if k>8 else 0
        if k>24:testo(im,GL,'READY TO EXPLORE',1425,11,(255,255,255),int((k-24)*1.3)+1,1000)
        if k>38:testo(im,GL,'MARSYLVANIA!',1535,14,(255,110,176),int((k-38)*1.1)+1,1000)
    return np.ascontiguousarray(im)
@lru_cache(4)
def pan(n,t,tx):
    if n==6:return finale(t,tx)
    im=np.ascontiguousarray(quadro(n+1,t))
    if tx:cartiglio(im,n,t-SC-3)
    return im
io=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(min(1,max(0,t)))
_L=np.zeros((1920,1080,3),np.uint8);logo(_L,176);LA=_L[150:260].max(-1).astype(np.float32)[...,None]/255;OM=cv2.GaussianBlur(cv2.dilate(LA[...,0],np.ones((7,7))),(0,0),4)[...,None]
def frame(f,tx=True):
    n=min(6,f//T);k=f-n*T;t=lambda m:((f-m*T+SC)//2)*2          # animazione a 15 fotogrammi, scorrimento a 30
    s=io((k-(T-SC))/SC) if n<6 else 0;im=np.empty((1920,1080,3),np.uint8);im[:]=(14,12,40);d=int(round(s*(1920+G_)))
    if d<1920:im[:1920-d]=pan(n,t(n),tx)[d:]
    a=1920+G_-d
    if n<6 and a<1920:im[max(0,a):]=pan(n+1,t(n+1),tx)[max(0,-a):1920-a]
    z=im[150:260].astype(np.float32);z*=1-.6*OM;im[150:260]=(z*(1-LA)+255*LA).astype(np.uint8);return im
Y0={1:300,2:360,3:540,4:396,5:414,6:480}
if __name__=='__main__':
    if _c[0]=='t':
        fr=[cv2.resize(frame(int(i)),None,fx=float(_c[2]),fy=float(_c[2]),interpolation=3) for i in _c[1].split(',')];k=len(fr)//2;cv2.imwrite('/tmp/fu/x.png',np.vstack([np.hstack(fr[:k]),np.hstack(fr[k:])])[...,::-1]);sys.exit()
    if _c[0]=='img':
        tt={1:70,2:58,3:40,4:60,5:50,6:60};sq=[]
        NM=('Candyloon_invasa','Impero_di_Ferro','L_ultimo_rimasto','Dream_Ship','L_ultimo_sguardo','Via_nello_spazio')
        for n in range(1,7):
            q=quadro(n,tt[n]);cv2.imwrite(f'/tmp/fu/Fumetto_Caramel_{n}_{NM[n-1]}.png',q[Y0[n]:Y0[n]+1350,:,::-1]);o=(Y0[n]+{1:80,2:60,3:200,4:150,5:20,6:0}[n])//CEL[n]*CEL[n];sq.append(q[o:o+1080])
        g=30;P=np.empty((3*1080+4*g,2*1080+3*g,3),np.uint8);P[:]=(20,16,52)
        for i,q in enumerate(sq):y,x=g+(i//2)*(1080+g),g+(i%2)*(1080+g);P[y:y+1080,x:x+1080]=q
        cv2.imwrite('/tmp/fu/Fumetto_Caramel_Pagina.png',P[...,::-1]);sys.exit()
    P_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',_c[3]],stdin=subprocess.PIPE)
    for g in range(int(_c[1]),int(_c[2])):P_.stdin.write(frame(g,len(_c)>4).tobytes())
    P_.stdin.close();sys.exit(P_.wait())
