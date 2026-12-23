import numpy as np,cv2,glob,random,subprocess,sys
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
W,H,U=68,120,16; G=80; N=420; FPS=30
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
BG=hx('111030')   # sfondo della grafica di riferimento
WHITE=(255,255,255); TEAL=hx('4bdfcf'); RED=hx('ec1249')
C={'g':'2a804a','d':'1e5437','l':'43a55e','y':'fcc323','o':'c88510','w':'ffffff','c':'fcf3e4','r':'ec1249','b':'0cdae7','m':'adf8cc','t':'a05a28','T':'743c20','s':'bdbcfa','S':'e8e6fe','v':'9593e1','D':'aba9ee'}
C={k:hx(v) for k,v in C.items()}
rng=random.Random(12)
# ---------- font 8-bit Arcade In, letto sulla sua griglia 8x8 ----------
class Rect(BasePen):
    def __init__(s,gs): super().__init__(gs); s.p=[];s.c=[]
    def _moveTo(s,p): s.c=[p]
    def _lineTo(s,p): s.c.append(p)
    def _closePath(s): s.p.append(s.c)
GL={}
for f in sorted(glob.glob('/tmp/ce/fonts/8-bit*')):
    t=TTFont(f);gs=t.getGlyphSet()
    for c,g in (t.getBestCmap() or {}).items():
        if chr(c) in GL or not 65<=c<=90: continue
        p=Rect(gs);gs[g].draw(p)
        if not p.p: continue
        m=np.zeros((5,8),np.uint8)
        for r in range(5):
            for x in range(8):
                px,py=x*64+32,384-(r*64+32); w=0
                for q in p.p:
                    for (x1,y1),(x2,y2) in zip(q,q[1:]+q[:1]):
                        if (y1>py)!=(y2>py) and px<(x2-x1)*(py-y1)/(y2-y1)+x1: w+=1 if y2>y1 else -1
                m[r,x]=w!=0
        GL[chr(c)]=(m,t['hmtx'][g][0]//64)
GL['!']=(np.array([[1,1],[1,1],[1,1],[0,0],[1,1]],np.uint8),3); GL['.']=(np.array([[0,0]]*4+[[1,1]],np.uint8),3); GL[' ']=(np.zeros((5,1),np.uint8),5)
def larg(t): return sum(GL[c][1] for c in t)-1
def scrivi(im,t,cx,y,k,col,n=None,rosso=None):
    x=cx-larg(t)*k//2
    for i,c in enumerate(t[:len(t) if n is None else max(0,n)]):
        m,a=GL[c]
        for r,q in zip(*np.nonzero(m)): im[y+r*k:y+r*k+k,x+q*k:x+q*k+k]=RED if c=='!' else col
        x+=a*k
# ---------- sprite ----------
s=np.asarray(Image.open('/home/claude/dreamspace-sito/public/img/marsylvania/sprite-pixel.webp').convert('RGBA'))[4::8,4::8]
CAT=s[...,:3].copy();CM=s[...,3]>128
CH=CAT.copy();o=(CAT[...,0]>220)&(np.arange(26)[:,None]<13);CH[o]=(84,93,154);ys,xs=np.nonzero(o);CH[ys.max(),sorted(set(xs))]=(42,49,73)
TREE='''......g......
.....glg.....
....glggg....
...ddbdddd...
....ggggg....
...glggrgg...
..glggggggg..
.ddmddcddddd.
...gggggyg...
..glggggggg..
.glggcgggggg.
drddddddddbdd
.....tT......
.....tT......
.....tT......
.....tT......
.....tT......'''.split('\n')
STAR='''..y..
.yyy.
yycyy
.yyy.
.o.o.'''.split('\n')
DIM={'b':hx('134969'),'c':hx('565069'),'r':hx('50103b'),'y':hx('564333'),'m':hx('405261')}
def put(im,x,y,c):
    if 0<=x<W and 0<=y<H: im[y,x]=c
def lampada(im,al,x,y,k,on):
    if on:
        for dx,dy in((-1,0),(2,-1),(2,1),(-1,2),(1,2)): put(im,x+dx,y+dy,DIM[k]); 
    for dx,dy in((0,0),(1,0),(0,1),(1,1)): put(im,x+dx,y+dy,C[k] if on else DIM[k])
    if on: put(im,x,y,tuple((np.array(C[k])*.45+140).clip(0,255).astype(int)))
seq='bcrym'
LAMP=[('top',i,x,6 if i%2 else 7,seq[i%5]) for i,x in enumerate(range(3,65,5))]
SX=[('l',i,0,9+i*5,seq[(i+2)%5]) for i in range(14)]; DX=[('r',i,66,9+i*5,seq[(i+4)%5]) for i in range(14)]
def ghirlanda(im,f):
    for p in range(4,68,10):
        for dx,dy,c in((0,0,'g'),(0,1,'g'),(1,1,'g'),(2,1,'l'),(3,2,'g'),(4,2,'d'),(5,2,'g'),(6,2,'g'),(7,2,'g'),(8,1,'g'),(9,1,'d'),(-1,1,'d'),(-2,1,'g')):
            if p+dx<66: put(im,p+dx,4+dy,C[c])
    for y in range(6,G-1): put(im,1+(y//2%2),y,C['g' if y%5 else 'd']); put(im,65+(y//2%2),y,C['g' if y%5 else 'd'])
    fase=int((f-160)/13.64) if f>=153 else 0
    def acceso(zona,i):
        t0=105+i*1.1 if zona=='top' else 117+i*2.3
        if f<t0: return False
        return True if f<153 else (i+fase)%2==0
    for z,i,x,y,k in LAMP+SX+DX: lampada(im,None,x,y,k,acceso(z,i))
# ---------- movimento di Pixel (tempi della prima versione) ----------
KEY=[(0,None),(57,22),(60,21),(64,22),(68,15),(83,13),(84,11),(85,8),(86,6),(87,4),(88,2),(89,0),(90,-1),(91,-2),(92,-3),(97,-2),(98,-1),(99,0),(212,-1),(218,0),(289,-1),(296,0),(371,-1),(377,0)]
BL=[(74,78),(120,124),(207,211),(264,268),(318,322),(366,370)]
CX=14
P=[]
def spruzzo(f0,n,x,sp,vx):
    for _ in range(n): P.append((f0,x+rng.uniform(-5,5),rng.uniform(-vx,vx),-rng.uniform(sp*.5,sp),rng.choice('wSs')))
spruzzo(54,22,CX+12,.75,.35);spruzzo(66,12,CX+13,.5,.4);spruzzo(85,34,CX+12,.95,.5);spruzzo(98,16,CX+12,.45,.55)
FL=[(rng.uniform(0,1080),rng.uniform(0,1),rng.uniform(4.5,8),rng.uniform(0,6.28),rng.choice([WHITE,C['s'],C['s']])) for _ in range(46)]
def stella(im,x,y,tipo,u,col):
    r={'g':2,'m':1,'p':1,'s':1,'S':2}[tipo]
    cel=[(d,0) for d in range(-r,r+1)]+[(0,d) for d in range(-r,r+1)]
    if tipo in 'sS': cel+=[(a*(r+2),0) for a in(1,-1)]+[(0,a*(r+2)) for a in(1,-1)]
    for a,b in cel: im[y+b*u:y+b*u+u,x+a*u:x+a*u+u]=col
# posizioni dalla grafica, allargate al formato verticale
ST=[(124,300,'g',6),(960,250,'m',6),(90,560,'p',3),(966,520,'S',6),(230,470,'p',3),(850,390,'p',3),(330,350,'m',6),(700,455,'p',3),(150,880,'m',6),(960,900,'p',3),(120,1130,'p',3),(905,1010,'g',6),(208,1010,'p',3),(560,520,'m',6),(760,800,'p',3),(300,800,'p',3),(985,1180,'m',6),(190,1215,'g',6)]
caps={}
for a,b in((0,5),(4,8),(24,29),(47,52),(56,63),(60,68)): 
    for x in range(a,b): caps[x]=1
for x in(4,5,6,24,25,26,49,50,51,60,61,62,63): caps[x]=2
logo=Image.open('/home/claude/dreamspace-sito/public/img/email/logo-bianco-2.png').convert('RGBA');logo=logo.crop(logo.getbbox());lw=290;logo=np.asarray(logo.resize((lw,round(logo.height*lw/logo.width)),Image.LANCZOS)).astype(np.uint16)
SOL=[f'0123456789'];
def frame(f):
    im=np.empty((1920,1080,3),np.uint8);im[:]=BG
    for i,(x,y,t,u) in enumerate(ST):
        tt=t
        if t=='g' and (f+i*37)%110<14: tt='S'
        if t=='S' and (f+i*37)%110<14: tt='g'
        if t=='m' and (f+i*29)%90<8: tt='s'
        stella(im,x,y,tt,u,TEAL if t=='S' else WHITE)
    for x,p,v,ph,c in FL:
        y=int((p*1500+f*v)%1500)//8*8-60; q=int(x+26*np.sin(f*.045+ph))//8*8
        if 0<=y<G*U-8 and 0<=q<1072 and not (370<q<700 and 196<y<290): im[y:y+8,q:q+8]=c
    S=np.zeros((H,W,3),np.uint8);MK=np.zeros((H,W),bool)
    g=np.zeros((H,W,3),np.int32)-1
    ghirlanda(g,f)
    # albero e stella
    if f>=140:
        r=len(TREE)-int(np.clip((f-139)*1.3,0,len(TREE)));tx=CX+27;ty=G+1-len(TREE)
        for j,row in enumerate(TREE):
            if j<r: continue
            for i,c in enumerate(row):
                if c=='.': continue
                if c in 'brmcy' and ((i*3+j*5+int(f/13.64))%3==0): c='d' if row.count('d')>4 else 'g'
                put(g,tx+i,ty+j,C[c])
        if f>=154:
            sy=ty-5-max(0,(164-f))*1
            for j,row in enumerate(STAR):
                for i,c in enumerate(row):
                    if c!='.': put(g,tx+4+i,sy+j,C['w' if c=='c' and f//7%2 else c])
            if f>=165 and (f-165)%27<9:
                for a,b in((-2,2),(6,2),(2,-2)): put(g,tx+4+a,sy+b,WHITE)
    # Pixel
    off=[o for k,o in KEY if k<=f][-1]
    if off is not None:
        sp=CH if any(a<=f<b for a,b in BL) else CAT
        for y,x in zip(*np.nonzero(CM)):
            Y=G-25+off+y
            if off>0 and Y>=G: continue
            put(g,CX+x,Y,tuple(int(v) for v in sp[y,x]))
    # neve a terra
    for y in range(G,H):
        for x in range(W):
            c='s'; d=y-G
            if d==0: c='S' if (x in caps) else 's'
            if f>=99 and d==0 and CX+3<=x<=CX+21 : c='v'
            if d==0 and off is not None and off<=0 and d+0<1 and G-25+off+25>=G and CX+6<=x<=CX+20: continue
            if d>=22 and ((d>=27 and (x+y)%2==0) or (22<=d<27 and d%2==0 and (x+d)%4==0)): c='D'
            if f>=140 and x in(CX+32,CX+33) and d==0: continue
            g[y,x]=C[c]
    for x,h in caps.items():
        for k in range(1,h): 
            if g[G-k,x,0]<0: g[G-k,x]=C['S']
    # mucchietto che trema
    if f<56:
        j=(1 if f//2%2 else 0) if f>24 else 0
        for r,(a,b) in enumerate(((3,22),(6,19),(9,16))):
            for x in range(a,b): put(g,CX+x+(j if r else 0),G-1-r,C['S' if r==2 or x in(a,a+1,b-1) else 's'])
    for f0,x,vx,vy,c in P:
        t=f-f0
        if t<0: continue
        y=G-1+vy*t+.045*t*t
        if y<G: put(g,int(x+vx*t),int(y),C[c])
    if f>=160:
        # fumetto
        k=min(1,(f-160)/9); a,b=34-int(28*k),34+int(28*k); y0,y1=41-int(4*k),41+int(5*k)
        for y in range(y0,y1+1):
            for x in range(a,b):
                e=y in(y0,y1) or x in(a,b-1); ang=(y in(y0,y1)) and (x in(a,b-1))
                if ang: continue
                g[y,x]=WHITE if e else BG
        if k==1:
            for dy,xx,yy in((0,26,31),(1,26,30),(2,27,29),(3,28,28)):
                for x in range(xx,yy+1): g[y1+dy,x]=BG
                if dy: put(g,xx,y1+dy,WHITE);put(g,yy,y1+dy,WHITE)
            put(g,25,y1,WHITE);put(g,28,y1+3,WHITE)
    m=g[...,0]>=0; big=np.repeat(np.repeat(np.where(m[...,None],g,0).astype(np.uint8),U,0),U,1)[:,4:1084]; mb=np.repeat(np.repeat(m,U,0),U,1)[:,4:1084]
    im[mb]=big[mb]
    if f>=172: scrivi(im,'MEOWY XMAS!',540,41*U+U//2+U-25-U//2,10,WHITE,(f-172)//3+1 if f<203 else (10 if f<211 and False else (11 if f>=209 else 10)))
    for t,y,k,f0,v in(('HAPPY HOLIDAYS',1348,8,224,1.15),('FROM OUR ASSISTANT',1428,5,240,.6),('DREAMSPACER PIXEL',1482,6,250,.8),('DREAMSPACELTD.COM',1560,4,263,.5)):
        if f>=f0: scrivi(im,t,540,y,k,BG,int((f-f0)/v)+1)
    a=logo[...,3:];y,x=216,(1080-lw)//2;r=im[y:y+logo.shape[0],x:x+lw].astype(np.uint16)
    im[y:y+logo.shape[0],x:x+lw]=((logo[...,:3]*a+r*(255-a))//255).astype(np.uint8)
    if f<14: im=(im*((f//2*2+2)/16)).astype(np.uint8)
    return im
if __name__=='__main__':
    if len(sys.argv)>1:
        L=[int(x) for x in sys.argv[1].split(',')];o=np.concatenate([cv2.resize(frame(n),(360,640),interpolation=cv2.INTER_AREA) for n in L],1);cv2.imwrite('t.png',o[...,::-1]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','/mnt/user-data/uploads/99052c27-Meowy_Xmas_Pixel_Reel_1.mp4','-map','0:v','-map','1:a','-c:a','copy','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','14','-tune','animation','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','Meowy_Xmas_Pixel_Reel_v3.mp4'],stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait()
