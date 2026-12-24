import os,sys
os.chdir('/tmp/reel/due'); sys.path.insert(0,'/tmp/reel/due'); import due as D; os.chdir('/tmp/lc/r')
R=D.R; import numpy as np,cv2,glob
from PIL import Image
from fontTools.ttLib import TTFont
P='/home/claude/dreamspace-sito/public/img/'; U='/mnt/user-data/uploads/'
op=lambda p,m='RGBA':np.asarray(Image.open(p).convert(m)).copy()
# cifre e segni dell'8-bit Arcade In
for f in sorted(glob.glob('/tmp/ce/8-bit*.ttf')+glob.glob('/tmp/ce/fonts/8-bit*')):
    t=TTFont(f);gs=t.getGlyphSet()
    for c,g in (t.getBestCmap() or {}).items():
        if chr(c) in R.GL or chr(c) not in '0123456789+-:,': continue
        p=R.Rect(gs)
        try: gs[g].draw(p)
        except Exception: continue
        if not p.p: continue
        m=np.zeros((5,8),np.uint8)
        for r in range(5):
            for x in range(8):
                px,py=x*64+32,384-(r*64+32);w=0
                for q in p.p:
                    for (x1,y1),(x2,y2) in zip(q,q[1:]+q[:1]):
                        if (y1>py)!=(y2>py) and px<(x2-x1)*(py-y1)/(y2-y1)+x1:w+=1 if y2>y1 else -1
                m[r,x]=w!=0
        R.GL[chr(c)]=(m,t['hmtx'][g][0]//64)
D.DP[':']=(np.array([[0],[0],[1],[0],[0],[0],[1]],np.uint8),3)
D.DP['!']=(np.array([[1],[1],[1],[1],[1],[0],[1]],np.uint8),3)
print('GL:',''.join(sorted(R.GL)),' DP:',''.join(sorted(D.DP)))
GL,DP,lw,scrivi=R.GL,D.DP,D.lw,D.scrivi
def cen(im,F,t,cx,y,k,col): scrivi(im,F,t,int(cx-lw(F,t,k)//2),y,k,col)
def tondo(rgb,r):   # angoli arrotondati veri, come i mockup
    h,w=rgb.shape[:2];a=np.zeros((h*2,w*2),np.uint8);r*=2
    cv2.rectangle(a,(r,0),(2*w-r-1,2*h),255,-1);cv2.rectangle(a,(0,r),(2*w,2*h-r-1),255,-1)
    for x in(r,2*w-r-1):
        for y in(r,2*h-r-1): cv2.circle(a,(x,y),r,255,-1)
    return np.dstack([rgb[...,:3],cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)])
def cornice(im,x0,y0,x1,y1,fill,col,u=6,sp=6):
    # pannello a gradini, bordo spesso sp
    def forma(x0,y0,x1,y1,c):
        for i,k in enumerate((2,1)):
            cv2.rectangle(im,(x0+k*u,y0+i*u),(x1-k*u-1,y1-i*u-1),c,-1)
        cv2.rectangle(im,(x0,y0+2*u),(x1-1,y1-2*u-1),c,-1)
    forma(x0,y0,x1,y1,col); 
    if fill is not None: forma(x0+sp,y0+sp,x1-sp,y1-sp,fill)
def icona(im,p,x,y,s):
    ic=op(p) if isinstance(p,str) else p; ic=cv2.resize(ic,(s,s),interpolation=cv2.INTER_AREA);a=ic[...,3:]/255.
    r=im[y:y+s,x:x+s];r[:]=(ic[...,:3]*a+r*(1-a)).astype(np.uint8)
sword=op(P+'racconti/caramel/carta-spada-en.webp','RGB')
W,H=706,1012
def nemico():
    im=np.zeros((H,W,3),np.uint8);im[:]=(14,8,12)
    ros=(176,18,30)
    # retino rosso che cresce verso il basso
    for j,y in enumerate(range(560,H,12)):
        q=min(11,2+(y-560)//42)
        for x in range((j%2)*6,W,12): im[y:y+q,x:x+q]=ros
    hd=sword[:80].astype(int);T=np.stack([hd[...,2],hd[...,0],hd[...,0]*.8+hd[...,1]*.2],-1).clip(0,255).astype(np.uint8)
    im[:74]=T[:74]; cu=(np.abs(T[:74].astype(int)-T[30,60]).sum(-1)<60);im[:74][cu]=(200,22,38); im[74:80]=255
    x0,y0,x1,y1=34,112,672,620
    cornice(im,x0,y0,x1,y1,None,(255,255,255))
    bg=op(U+'44ac3604-Deserto_di_Nuwa_in_pixel_art-2.png','RGB');h=bg.shape[0];bg=bg[:,int(h*.05):int(h*.05)+int(h*626/496)]
    pan=cv2.resize(bg,(626,496),interpolation=cv2.INTER_AREA); pan=(pan*np.array([.62,.36,.36])).astype(np.uint8)
    m=np.zeros((H,W,3),np.uint8);cornice(m,x0+6,y0+6,x1-6,y1-6,(1,1,1),(1,1,1));m=m[...,0]>0
    t=im.copy();t[y0+6:y1-6,x0+6:x1-6]=pan;im[m]=t[m]
    v=op('/tmp/lc/verm.png');b=Image.fromarray(v).getbbox();v=v[b[1]:b[3],b[0]:b[2]];s=372/v.shape[0];v=cv2.resize(v,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    xx=(W-v.shape[1])//2;yy=y1-22-v.shape[0];a=v[...,3:]/255.;al=np.zeros((H,W),np.uint8);al[yy:yy+v.shape[0],xx:xx+v.shape[1]]=v[...,3]
    o=(cv2.dilate(al,np.ones((13,13),np.uint8))>100)&m;im[o]=(20,10,16)
    r=im[yy:yy+v.shape[0],xx:xx+v.shape[1]];r[:]=(v[...,:3]*a+r*(1-a)).astype(np.uint8)
    cen(im,GL,'WORMALIEN',W/2,146,8,(255,255,255))
    for i,(ic,n) in enumerate((('life','3'),('attack','2'),('defense','1'))):
        a=60+i*202;cornice(im,a,572,a+182,664,(255,255,255),(14,8,12));icona(im,P+f'marsylvania/icons/{ic}.png',a+26,590,56);scrivi(im,GL,n,a+108,600,7,(14,8,12))
    cornice(im,34,690,672,950,(255,255,255),(14,8,12))
    cen(im,DP,'EFFECT: POISON',W/2,722,6,(14,8,12))
    cen(im,DP,'IT TAKES JUST ONE BITE',W/2,806,4,(14,8,12));cen(im,DP,'TO RUIN YOUR DAY',W/2,848,4,(14,8,12))
    cornice(im,W//2-42,908,W//2+42,988,(255,255,255),(14,8,12))
    z=op(P+'marsylvania/enemies/enemy-animal.png');z[...,:3]=(14,8,12);icona(im,z,W//2-26,922,52)
    return tondo(im,36)
def dorso():
    im=np.zeros((H,W,3),np.uint8);im[:]=(10,6,10)
    B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
    m=np.zeros((118,118),np.uint8);r=lambda x,y,w,h:cv2.rectangle(m,(x,y),(x+w-1,y+h-1),1,-1)
    def torre(x,y,w,t):
        r(x,y,w,118-y);r(x-1,y,w+2,3)
        for i in range(t): d=int((w/2+1)*(1-i/t)); r(x+w//2-d,y-1-i,2*d+w%2,1)
    for x,y,w,t in((52,34,13,22),(38,50,9,15),(71,46,9,17),(27,64,7,11),(84,62,7,12),(44,58,30,0)): torre(x,y,w,t)
    for x in range(118):
        h=int(84+6*np.sin(x*.13)+4*np.sin(x*.41+1)-26*np.exp(-((x-59)/30)**2));m[h:,x]=1
    for x,y in((57,42),(41,56),(74,53),(58,60),(86,68),(29,70),(50,66),(66,68)): m[y:y+4,x:x+2]=2
    cv2.circle(sky:=np.zeros((118,118),np.uint8),(88,24),12,1,-1)
    for y in range(118):
        for x in range(118):
            f=np.interp(y,[0,20,75,100],[0,.35,.95,.9]);c=None
            if m[y,x]==2:c=(255,196,60)
            elif m[y,x]==0:
                if sky[y,x]:c=(226,48,56)
                elif f>B[y%4,x%4]:c=(168,20,32)
            if c:im[250+y*6:256+y*6,max(0,x*6-1):x*6+5]=c
    cen(im,GL,'ENCOUNTER',W/2,96,8,(255,255,255));cen(im,DP,'LEVEL',W/2,160,5,(255,255,255));im[206:270,W//2-9:W//2+9]=255
    L=op(P+'email/logo-bianco-2.png');b=Image.fromarray(L).getbbox();L=L[b[1]:b[3],b[0]:b[2]];s=360/L.shape[1];L=cv2.resize(L,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    y,x=850,(W-360)//2;im[y-24:y+L.shape[0]+24,x-24:x+384]=(10,6,10);a=L[...,3:]/255.;r=im[y:y+L.shape[0],x:x+360];r[:]=(L[...,:3]*a+r*(1-a)).astype(np.uint8)
    return tondo(im,36)
def sagoma():
    s=op(P+'marsylvania/sprite-lord-caramel.webp');p=26;s=cv2.copyMakeBorder(s,p,p,p,p,cv2.BORDER_CONSTANT,value=(0,0,0,0));h,w=s.shape[:2]
    a=(s[...,3]>128).astype(np.uint8)*255;k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(39,39));o=cv2.dilate(a,k)
    ys,xs=np.nonzero(o[int(h*.9):]);o[h-120:h,130:520]=255
    cnt,_=cv2.findContours(o,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o[:]=0;cv2.drawContours(o,cnt,-1,255,-1);o=cv2.GaussianBlur(o,(5,5),0)
    im=np.zeros((h,w,4),np.uint8);im[...,:3]=(250,246,238);im[...,3]=o;m=s[...,3:]/255.;im[...,:3]=(s[...,:3]*m+im[...,:3]*(1-m)).astype(np.uint8)
    return im
def faccia(k):
    im=np.zeros((192,192,3),np.uint8);im[:]=(250,250,252);im[180:]=(205,208,226);im[:,180:]=(205,208,226);im[:6]=im[:,:6]=(255,255,255)
    I=P+'marsylvania/icons/'
    if k=='sh': icona(im,I+'attack.png',14,12,104);icona(im,I+'defense.png',84,82,92)
    else: icona(im,I+{'s':'attack','d':'defense','m':'mana','k':'skull'}[k]+'.png',30,28,128)
    return np.dstack([im,np.full((192,192),255,np.uint8)])
def segnalino(ic,col):
    im=np.zeros((192,192,3),np.uint8);im[:]=(255,255,255);cv2.circle(im,(96,96),84,col,-1,cv2.LINE_AA);icona(im,P+f'marsylvania/icons/{ic}.png',44,46,104)
    a=np.zeros((192,192),np.uint8);cv2.circle(a,(96,96),94,255,-1,cv2.LINE_AA);return np.dstack([im,a])
def tessera(rgb):
    im=cv2.resize(rgb,(640,640),interpolation=cv2.INTER_AREA);im=cv2.copyMakeBorder(im,20,20,20,20,cv2.BORDER_CONSTANT,value=(252,246,232));return tondo(im,26)
def tappeto():
    im=np.zeros((1800,1240,3),np.uint8);im[:]=(27,28,78)
    rg=np.random.default_rng(5)
    for _ in range(80):
        x,y=int(rg.integers(8,146))*8,int(rg.integers(8,215))*8;c=[(60,62,130),(75,223,207),(150,150,215)][int(rg.choice(3,p=[.6,.1,.3]))]
        for d in(-1,0,1): im[y:y+8,x+d*8:x+d*8+8]=c;im[y+d*8:y+d*8+8,x:x+8]=c
    cornice(im,0,0,1240,1800,None,(75,223,207),16,12) if False else None
    b=np.zeros_like(im);cornice(b,24,24,1216,1776,(0,0,0),(1,1,1),16,8);im[b[...,0]>0]=(75,223,207)
    return tondo(im,40)
des=op(U+'44ac3604-Deserto_di_Nuwa_in_pixel_art-2.png','RGB');h=des.shape[0]
sch=op(P+'marsylvania/schede/lord-caramel-en.webp','RGB')
T=dict(spada=tondo(sword,36),nemico=nemico(),dorso=dorso(),lord=sagoma(),scheda=tondo(sch,44),mat=tappeto(),
 portale=tessera(op(U+'366f0a55-Dream_Portal_800x800.png','RGB')),grotta=tessera(des[:,:h]),bosco=tessera(op(U+'d3c6d5f1-Passage_to_the_Woods_Yahto_Illustrato_800x800.png','RGB')),torre=tessera(op(U+'323ec458-Fortezza_del_Lord_Vampiro_800x800.png','RGB')),
 cuore=segnalino('life',(60,20,48)),mana=segnalino('mana',(18,54,104)),**{'f_'+k:faccia(k) for k in('s','d','sh','m','k')})
np.savez('/tmp/lc/r/tex.npz',**T)
if __name__=='__main__':
    c=[]
    for n in('nemico','dorso','spada','lord','f_sh','cuore','grotta','mat'):
        t=T[n];s=700/t.shape[0];t=cv2.resize(t,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);a=t[...,3:]/255.;c.append((t[...,:3]*a+np.array([90,90,110])*(1-a)).astype(np.uint8))
    Image.fromarray(np.concatenate(c,1)).resize((2000,int(2000*700/sum(x.shape[1] for x in c)))).save('t.png')
