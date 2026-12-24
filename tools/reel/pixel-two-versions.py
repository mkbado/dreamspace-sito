import sys,subprocess,random,glob,wave
sys.argv,_a=[sys.argv[0]],sys.argv
sys.path.insert(0,'/tmp/reel/v3')
import numpy as np,cv2
from PIL import Image
import reel as R
from fontTools.ttLib import TTFont
BT=15; NB=37; N=BT*NB; BG,WHITE,TEAL,RED=R.BG,R.WHITE,R.TEAL,R.RED
# ---------- DePixel sulla sua griglia ----------
DP={}; q=113.5
for f in sorted(glob.glob('/tmp/ce/fonts/DePixel*')):
    try:t=TTFont(f);cm=t.getBestCmap() or {}
    except Exception:continue
    gs=t.getGlyphSet()
    for c,g in cm.items():
        c=chr(c)
        if c in DP: continue
        p=R.Rect(gs)
        try:gs[g].draw(p)
        except Exception:continue
        if not p.p: continue
        m=np.zeros((9,13),np.uint8)
        for r in range(9):
            for x in range(13):
                px,py=(x+.5)*q,(7-r-.5)*q;w=0
                for P in p.p:
                    for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]):
                        if (y1>py)!=(y2>py) and px<(x2-x1)*(py-y1)/(y2-y1)+x1: w+=1 if y2>y1 else -1
                m[r,x]=w!=0
        DP[c]=(m,round(t['hmtx'][g][0]/q))
DP[' ']=(np.zeros((1,1),np.uint8),5)
DP['?']=(np.array([[0,1,1,1,1,0],[1,0,0,0,0,1],[0,0,0,0,0,1],[0,0,0,1,1,0],[0,0,1,0,0,0],[0,0,0,0,0,0],[0,0,1,0,0,0]],np.uint8),7)
DP['J']=(np.array([[0,0,0,0,1]]*5+[[1,0,0,0,1],[0,1,1,1,0]],np.uint8),6)
def lw(F,t,k): return sum(F[c][1] for c in t)*k-k
def scrivi(im,F,t,x,y,k,col,n=None):
    for c in t if n is None else t[:max(0,n)]:
        m,a=F[c]
        for r,s in zip(*np.nonzero(m)):
            yy,xx=y+r*k,x+s*k
            im[max(0,yy):yy+k,max(0,xx):xx+k]=col
        x+=a*k
def centro(im,F,t,y,k,col,n=None): scrivi(im,F,t,540-lw(F,t,k)//2,y,k,col,n)
# ---------- carte ----------
CW,CH=840,1204; U=14
mask=np.ones((CH,CW),np.uint8)*255
for r,c in enumerate((3,2,1)):
    for a,b in((slice(r*U,r*U+U),slice(0,c*U)),(slice(r*U,r*U+U),slice(CW-c*U,CW)),(slice(CH-r*U-U,CH-r*U),slice(0,c*U)),(slice(CH-r*U-U,CH-r*U),slice(CW-c*U,CW))): mask[a,b]=0
PAD=30
def carta(rgb):
    m=cv2.copyMakeBorder(mask,PAD,PAD,PAD,PAD,cv2.BORDER_CONSTANT,value=0)
    est=cv2.dilate(m,np.ones((19,19),np.uint8))
    im=np.zeros(m.shape+(4,),np.uint8);im[...,:3]=(24,20,36);im[...,3]=est
    big=cv2.copyMakeBorder(rgb,PAD,PAD,PAD,PAD,cv2.BORDER_CONSTANT)
    im[m>0,:3]=big[m>0]; return im
bar=np.asarray(Image.open('bar.png'));game=np.asarray(Image.open('game.png').convert('RGB'));foto=np.asarray(Image.open('foto.png').convert('RGB'))
h,w=game.shape[:2]
gb=game.copy();e=(game[...,0]>200)&(game[...,1]>120)&(game[...,1]<190)&(game[...,2]<70);e[:int(.33*h)]=0;e[int(.42*h):]=0;gb[e]=(84,93,154)
ys,xs=np.nonzero(e);
for a,b in((xs.min(),xs[xs<w*.56].max()),(xs[xs>w*.56].min(),xs.max())): gb[ys.max()-16:ys.max()+1,a:b+1]=(42,49,73)
GAME,GAMEB=carta(game),carta(gb)
def reale(z):
    cw=775-60*z; hh=cw*(CH-96)/CW; x=(775-cw)*.5; y=300+(1019-hh)*.42
    M=np.array([[cw/CW,0,x],[0,cw/CW,y]],np.float32)
    ph=cv2.warpAffine(foto,M,(CW,CH-96),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
    c=np.zeros((CH,CW,3),np.uint8);c[96:]=ph; a=bar[...,3:].astype(np.uint16);c[:]=((bar[...,:3]*a+c*(255-a))//255); return carta(c)
_c={}
def posa(im,card,cx,cy,larg,ang,luce=1.):
    s=larg/CW;H,Wd=card.shape[:2];src=card
    k=1.
    if s<.62:  # riduzione pulita
        key=id(card),round(s,3)
        src=cv2.resize(card,None,fx=s*1.25,fy=s*1.25,interpolation=cv2.INTER_AREA);k=1/1.25
    else: k=s
    hh,ww=src.shape[:2];M=cv2.getRotationMatrix2D((ww/2,hh/2),ang,k);M[0,2]+=cx-ww/2;M[1,2]+=cy-hh/2
    r=np.hypot(ww,hh)*k/2+4;x0,x1,y0,y1=max(0,int(cx-r)),min(1080,int(cx+r)),max(0,int(cy-r)),min(1920,int(cy+r))
    if x1<=x0 or y1<=y0:return
    M[0,2]-=x0;M[1,2]-=y0
    o=cv2.warpAffine(src,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(24,20,36,0))
    a=o[...,3:].astype(np.uint16);c=o[...,:3]
    if luce<1:c=cv2.convertScaleAbs(c,alpha=luce)
    # ombra piena, come sul sito
    d=12;sh=im[y0:y1,x0:x1];am=np.pad(o[...,3],((d,0),(d,0)))[:-d,:-d].astype(np.uint16)[...,None]
    sh[:]=((np.array((8,7,26),np.uint16)*am+sh*(255-am))//255)
    sh[:]=((c*a+sh*(255-a))//255)
ease=lambda t:1-(1-np.clip(t,0,1))**3
io=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
back=lambda t:(lambda t:1+2.2*(t-1)**3+1.2*(t-1)**2)(np.clip(t,0,1))
mix=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b))
FAN={'r':(338,985,470,8.5),'g':(742,985,470,-8.5)}
FRONT=(540,900,560,-2.5)
BACK={'r':(330,850,430,11),'g':(750,850,430,-11)}
SW=[(15*BT,16),(25*BT,11),(26*BT,11),(27*BT,11)]   # scambi
T1=5*BT; T2=28*BT
stelle=[(124,250,'g',6),(985,300,'m',6),(70,640,'p',3),(1000,560,'S',6),(60,1000,'m',6),(1010,1010,'p',3),(90,1330,'g',6),(985,1330,'m',6),(300,1790,'g',6),(760,1740,'p',3),(180,1650,'p',3),(905,1650,'S',6),(540,1820,'m',6),(420,120,'p',3),(820,150,'g',6),(230,110,'m',6),(1000,1800,'p',3)]
NEVE=[]
logo=R.logo
TESTI={'r':('IN REAL LIFE',WHITE,['JUST MOVED IN','OWNS ALL THE BOXES','MELTS HEARTS, THEN NAPS']),
       'g':('IN THE GAME',TEAL,['DREAMSPACE LTD ASSISTANT','ONLY ONE HEART','WEAKENS YOUR ENEMIES'])}
def chi(f):
    d='r'
    for t,l in SW:
        if f>=t+l*.5:d='g' if d=='r' else 'r'
    return d
def scheda(im,k,f,t0,veloce=False):
    tit,col,righe=TESTI[k]
    centro(im,R.GL,tit,372,10,col,None if veloce else int((f-t0)/1.6)+1)
    if veloce:return
    BL=(1080-max(lw(DP,r,5) for r in righe)-44)//2+44
    for i,r in enumerate(righe):
        t=t0+BT*(1+2*i)
        if f<t:continue
        x=BL;y=1376+i*66
        u=5
        for a,b in((0,0),(1,0),(-1,0),(0,1),(0,-1)): im[y+15+b*u:y+15+b*u+u,x-44+a*u:x-44+a*u+u]=TEAL if k=='g' else (249,163,15)
        scrivi(im,DP,r,x,y,5,WHITE,int((f-t)/.7)+1)
def frame(f):
    im=np.empty((1920,1080,3),np.uint8);im[:]=BG
    for i,(x,y,t,u) in enumerate(stelle):
        fl=(f+i*23)%90<12
        tt={'g':'S','S':'g','m':'s'}.get(t,t) if fl else t
        R.stella(im,x,y,tt,u,TEAL if t=='S' else WHITE)
    a=logo[...,3:];y,x=176,(1080-logo.shape[1])//2;q_=im[y:y+logo.shape[0],x:x+logo.shape[1]].astype(np.uint16);im[y:y+logo.shape[0],x:x+logo.shape[1]]=((logo[...,:3]*a+q_*(255-a))//255)
    bob=lambda p:4*np.sin(f/BT*np.pi+p)
    cr=reale(io((f-T1)/(10*BT)) if f<T2 else .3); bl=any(t<=f<t+5 for t in(2*BT+8,18*BT,22*BT+6,31*BT,34*BT+6)); cg=GAMEB if bl else GAME
    C={'r':cr,'g':cg}
    if f<T1:
        t=ease((f-2)/20);tg=ease((f-9)/20)
        P={k:list(FAN[k]) for k in 'rg'};P['r'][1]+=(1-t)*1200;P['g'][1]+=(1-tg)*1200;P['r'][3]+=(1-t)*25;P['g'][3]-=(1-tg)*25
        for k,p in(('r',0),('g',1)): posa(im,C[k],P[k][0],P[k][1]+bob(p),P[k][2],P[k][3])
        centro(im,R.GL,'IS PROUD TO SHARE',338,5,WHITE);centro(im,R.GL,'THE ORIGIN OF OUR ALLY',382,5,WHITE)
        centro(im,R.GL,'PIXEL',440,14,TEAL,None)
        for k,tx,cx,co in(('r','IN REAL LIFE',338,WHITE),('g','IN THE GAME',742,TEAL)):
            if f>30: scrivi(im,DP,tx,cx-lw(DP,tx,4)//2,1400,4,co,int((f-30)/1)+1)
        return fade(im,f)
    if f>=T2:
        t=back((f-T2)/16);d='r'
        for k in 'rg':
            st=FRONT if k==chi(T2) else BACK[k]; p=mix(st,FAN[k],t); 
            C[k]=(C[k],p)
        for k,ph in(('r',0),('g',1)): posa(im,C[k][0],C[k][1][0],C[k][1][1]+bob(ph)*t,C[k][1][2],C[k][1][3])
        if f>=T2+6:
            centro(im,R.GL,'TWO VERSIONS',352,8,WHITE);
        if f>=T2+BT: centro(im,R.GL,'ONE PIXEL',420,12,TEAL)
        for k,tx,cx,co in(('r','IN REAL LIFE',338,WHITE),('g','IN THE GAME',742,TEAL)):
            if f>T2+14: scrivi(im,DP,tx,cx-lw(DP,tx,4)//2,1400,4,co)
        if f>=T2+2*BT: centro(im,DP,'WHICH ONE WOULD YOU PICK?',1490,5,(249,163,15),int((f-T2-2*BT)/.8)+1)
        return im
    # una davanti, una dietro; negli scambi si incrociano
    cur=chi(f);oth='g' if cur=='r' else 'r'
    sw=[(t,l) for t,l in SW if t<=f<t+l]
    if f<T1+14:
        t=io((f-T1)/14);pr=mix(FAN['r'],FRONT,t);pg=mix(FAN['g'],BACK['g'],t)
        posa(im,C['g'],*pg,1-.45*t);posa(im,C['r'],*pr)
    elif sw:
        t0,l=sw[0];t=(f-t0+1)/l;prima=chi(t0);dopo='g' if prima=='r' else 'r';e=io(t);s=np.sin(np.pi*e);dx=1 if prima=='g' else -1
        a=mix(FRONT,BACK[prima],e);b=mix(BACK[dopo],FRONT,e)
        A=(a[0]+dx*105*s,a[1]+30*s,a[2],a[3]-dx*14*s);B=(b[0]-dx*105*s,b[1]-40*s,b[2],b[3]+dx*14*s)
        L=[(prima,A,1-.45*e),(dopo,B,.55+.45*e)]
        if e<.5:L=L[::-1]
        for k,p,lu in L: posa(im,C[k],*p,lu)
    else:
        o=BACK[oth];posa(im,C[oth],o[0],o[1],o[2],o[3],.55)
        posa(im,C[cur],FRONT[0],FRONT[1]+bob(0),FRONT[2],FRONT[3]+.6*np.sin(f/BT*np.pi/2))
    if f<15*BT: scheda(im,'r',f,T1+8) if f>=T1+8 else None
    elif f<25*BT: scheda(im,'g',f,16*BT) if f>=16*BT else None
    else: scheda(im,cur,f,0,True)
    return im
def fade(im,f): return im
# ---------- musica 8-bit originale ----------
def audio():
    sr=44100;n=int(N/30*sr);o=np.zeros(n+sr);rg=np.random.default_rng(3);b=BT/30
    hz=lambda m:440*2**((m-69)/12)
    def nota(t,d,m,v=.12,du=.25,sl=0,kind='q'):
        k=int(d*sr);x=np.arange(k)/sr;fr=hz(m)*2**(sl*x/d/12);ph=np.cumsum(fr)/sr
        y=np.where(ph%1<du,1.,-1.) if kind=='q' else 2*np.abs(2*(ph%1)-1)-1
        env=np.minimum(1,x*200)*np.exp(-x*3.2/d*.8)*np.minimum(1,(d-x)*80); i=int(t*sr); 
        if i<n:o[i:i+k]+=(y*env*v)[:len(o)-i]
    def rum(t,d,v,al=1.):
        k=int(d*sr);x=np.arange(k)/sr;y=np.repeat(rg.uniform(-1,1,k//int(4*al)+1),int(4*al))[:k]*np.exp(-x*5/d)*v;i=int(t*sr)
        if i<n:o[i:i+k]+=y[:len(o)-i]
    def cassa(t):
        k=int(.16*sr);x=np.arange(k)/sr;o[int(t*sr):int(t*sr)+k]+=np.sin(2*np.pi*(150*np.exp(-x*22)+45)*x*1.0)*np.exp(-x*18)*.42
    AC=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)]
    mel=[76,None,79,76,72,None,74,76, 72,None,76,72,69,None,71,72, 77,None,81,77,72,None,74,77, 79,None,83,79,74,71,74,79]
    for bt in range(NB-1):
        c=AC[(bt//4)%4];t=bt*b
        nota(t,b*.9,c[0]-24,.2,kind='t');nota(t+b/2,b*.45,c[0]-12,.15,kind='t')
        for j in range(4): nota(t+j*b/4,b/4,c[j%3]+(12 if j==3 else 0),.035,.125)
        if bt>=2 or 1:
            if bt%2==0:cassa(t)
            else:rum(t,.13,.16)
            rum(t+b/2,.04,.05,.3)
        for j in range(2):
            m=mel[(bt*2+j)%32]
            if m and bt<NB-3: nota(t+j*b/2,b/2*.95,m,.075,.5 if bt>=16 and bt<25 else .25)
    for t in[2/30,9/30,T1/30]+[x/30 for x,_ in SW]+[T2/30]: rum(t,.28,.13,2.5);nota(t,.2,60,.05,.5,14)
    for t0 in(T1+8,16*BT):
        for i in range(3): 
            for j in range(5): nota((t0+BT*(1+2*i))/30+j*.045,.035,88,.035,.5)
    def miao(t,v=.2):
        k=int(.42*sr);x=np.arange(k)/sr/.42;f0=np.interp(x,[0,.25,.6,1],[620,900,820,520]);ph=np.cumsum(f0)/sr;w=np.interp(x,[0,.3,.7,1],[.12,.45,.35,.15])
        y=np.where(ph%1<w,1.,-1.)*np.interp(x,[0,.08,.7,1],[0,1,.7,0]);y=np.convolve(y,np.ones(9)/9,'same');o[int(t*sr):int(t*sr)+k]+=y*v
    miao((T1+4)/30,.16);miao((T2+BT*4)/30,.16)
    for i,m in enumerate((72,76,79,84)): nota((NB-1)*b+i*.07,.5-.05*i,m,.08,.25)
    o=o[:n];o[-int(.25*sr):]*=np.linspace(1,0,int(.25*sr));o=np.tanh(o*1.25);o*=.8/np.abs(o).max()
    with wave.open('a.wav','wb') as W_:W_.setnchannels(1);W_.setsampwidth(2);W_.setframerate(sr);W_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if len(_a)>1:
        L=[int(x) for x in _a[1].split(',')];o=np.concatenate([np.concatenate([cv2.resize(frame(n),(324,576),interpolation=cv2.INTER_AREA) for n in L[i:i+6]],1) for i in(0,6)],0);cv2.imwrite('t.png',o[...,::-1]);sys.exit()
    audio()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','a.wav','-c:a','aac','-b:a','192k','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-shortest','Pixel_Two_Versions_Reel.mp4'],stdin=subprocess.PIPE)
    for n in range(N):p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait()
