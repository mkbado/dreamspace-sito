# Storia Instagram: Happy New Year con i sei Dreamspacer e Pixel. Uscita in /tmp/ny
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['/tmp/tv','/tmp/pg']
from tavolo_vero import *
import tavolo as TA
W,H=1080,1920;R='/home/claude/dreamspace-sito/public/img/marsylvania/';K=5;WHI=(255,255,255);ORO=(245,197,66);FUC=(236,84,150)
w,h=W//K,H//K;g=np.zeros((h,w,3),np.uint8);g[:]=TA.BG
B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16;T=np.tile(B,(h//4+1,w//4+1))[:h,:w]
yy,xx=np.mgrid[:h,:w]
d=np.hypot(xx-w/2,(yy-215)*.95);g[np.clip(.50-d/250,0,1)>T]=(44,34,92)                     # alone dietro al gruppo
RG=420;cy=252+RG;r=np.hypot(xx-w/2,yy-cy);su=r<RG                                             # il pianeta
g[su]=(58,40,116);g[su&(np.clip((RG-r)/75,0,1)>T)]=(30,24,74);g[su&(r>RG-2)]=(126,92,206)
def fuoco(cx,cy,n,rr,c,c2):                                                                  # fuochi d'artificio a pixel
    for i in range(n):
        a=2*np.pi*i/n
        for q,col in((.35,c2),(.55,c),(.75,c),(1,WHI if i%2 else c)):
            x,y=int(round(cx+np.cos(a)*rr*q)),int(round(cy+np.sin(a)*rr*q))
            if 0<=x<w and 0<=y<h:g[y,x]=col
    g[cy,cx]=WHI
fuoco(25,147,12,15,ORO,(247,136,28));fuoco(191,143,12,16,TA.TEAL,(62,163,187));fuoco(108,135,12,12,FUC,(176,112,236));fuoco(18,52,8,9,FUC,FUC);fuoco(199,54,8,9,ORO,ORO)
LU=[('prof-giraf',47,256),('venusian-ronin',112,257),('queen-illuminati',176,256),('alligactor',34,318),('lord-caramel',104,320),('chat-blob',172,318),('pixel',58,334)]
SP={n:cv2.cvtColor(cv2.imread(R+f'sprite-{n}.webp',-1),cv2.COLOR_BGRA2RGBA) for n,_,_ in LU}
for n,cx,base in LU:                                                                          # ombre (e un po' di luce sotto Pixel, che e' scuro)
    if n=='pixel':q=np.hypot(xx-cx,(yy-base+9)*1.1);g[su&(np.clip(1.15-q/30,0,1)>T)]=(122,98,204)
    g[(cv2.ellipse(np.zeros((h,w),np.uint8),(cx,base-1),(int(SP[n].shape[1]/8*.42),3),0,0,360,1,-1)>0)&su]=(20,16,52)
im=np.repeat(np.repeat(g,K,0),K,1)
for n,cx,base in LU:                                                                          # a misura finale: la Queen ha anche mezzi pixel
    a=SP[n];sh,sw=a.shape[0]//8,a.shape[1]//8;a=cv2.resize(a,(sw*K,sh*K),interpolation=cv2.INTER_NEAREST_EXACT);x=(cx-sw//2)*K;y=(base-sh)*K;z=im[y:y+sh*K,x:x+sw*K];o=a[...,3]>127;z[o]=a[o][:,:3]
for x,y,t in((120,150,'g'),(975,640,'s'),(70,560,'s'),(960,165,'m'),(330,640,'m'),(770,615,'s'),(75,905,'s'),(1010,930,'m'),(300,110,'s'),(790,100,'s')):TA.R.stella(im,x,y,t,4 if t=='g' else 3,WHI)
logo(im,215)
testo(im,GL,'HAPPY',360,18,WHI);testo(im,GL,'NEW YEAR',490,18,TA.TEAL)
cv2.imwrite('/tmp/ny/Storia_Happy_New_Year.png',im[...,::-1])
