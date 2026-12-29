# Storia Instagram: sondaggio Lord Caramel / Chatblob
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['/tmp/tv','/tmp/pg']
from tavolo_vero import *
import tavolo as TA
GL['?']=(np.array([[int(c) for c in r] for r in('01111110','11000111','00011110','00000000','00011000')],np.uint8),8)
W,H=1080,1920;R='/home/claude/dreamspace-sito/public/img/marsylvania/'
im=np.empty((H,W,3),np.uint8);im[:]=TA.BG;WHI=(255,255,255)
def spr(n):
    a=cv2.imread(R+n,-1);a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA);h,w=a.shape[:2];print(n,w/8,h/8);return a[4::8,4::8]
rn=np.random.default_rng(9)
for x,y,t in((120,235,'g'),(975,625,'S'),(70,640,'s'),(960,330,'m'),(960,250,'s'),(150,690,'s'),(90,1500,'m'),(975,1480,'g'),(70,1590,'s'),(1000,1640,'s'),(165,1735,'S'),(905,1760,'m'),(540,1800,'s')):TA.R.stella(im,x,y,t,1 if t in'gS' else 0,TA.TEAL if t=='S' else WHI) if 0 else TA.R.stella(im,x,y,t,4 if t in('g','S') else 3,TA.TEAL if t=='S' else WHI)
B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
def carta(cx,y0,s,nome,ruolo,c1,k=6):
    w,h=74,88;x0=cx-w*k//2;g=np.zeros((h,w,3),np.uint8);g[:]=TA.BG
    yy=np.arange(h)[:,None];d=np.clip((yy-h*.42)/(h*.50),0,1)*np.ones((1,w));m=d>np.tile(B,(h//4+1,w//4+1))[:h,:w];g[m]=c1
    fr=np.zeros((h,w),bool);fr[:2]=fr[-2:]=True;fr[:,:2]=fr[:,-2:]=True;fu=np.zeros((h,w),bool)
    for i,j in((0,0),(0,1),(1,0),(0,2),(2,0)):
        for a,b in((i,j),(h-1-i,j),(i,w-1-j),(h-1-i,w-1-j)):fu[a,b]=True
    for i,j in((2,2),(2,3),(3,2)):
        for a,b in((i,j),(h-1-i,j),(i,w-1-j),(h-1-i,w-1-j)):fr[a,b]=True
    g[fr]=WHI;g[fu]=TA.BG;im[y0:y0+h*k,x0:x0+w*k]=np.repeat(np.repeat(g,k,0),k,1)
    a=np.repeat(np.repeat(s,k,0),k,1);sh,sw=a.shape[:2];X=cx-sw//2;Y=y0+(h-2)*k-sh+2*k;z=im[Y:Y+sh,X:X+sw];o=a[...,3]>127;z[o]=a[o][:,:3]
    return y0+h*k
def al(F_,t,cx,y,k,c):       # testo centrato su una colonna
    l=np.zeros_like(im);testo(l,F_,t,y,k,WHI);p=l[...,0]>127;im[np.roll(p,cx-540,1)]=c
logo(im,215)
for i,(t,c) in enumerate((('WHO DO YOU',WHI),('WANT TO MEET',WHI),('NEXT?',TA.TEAL))):testo(im,GL,t,365+i*105,14 if i<2 else 16,c)
yb=carta(290,745,spr('sprite-lord-caramel.webp'),'','',(150,28,112));carta(790,745,spr('sprite-chat-blob.webp'),'','',(96,140,44))
al(GL,'LORD CARAMEL',290,yb+44,4,WHI);al(DP,'FIGHTER',290,yb+88,5,WHI);al(GL,'CHATBLOB',790,yb+44,4,WHI);al(DP,'EXPLORER',790,yb+88,5,WHI)
cv2.imwrite('/tmp/st/Storia_Sondaggio_Lord_Caramel_Chatblob.png',im[...,::-1]);cv2.imwrite('/tmp/st/p.png',cv2.resize(im,(720,1280),interpolation=cv2.INTER_AREA)[...,::-1])
