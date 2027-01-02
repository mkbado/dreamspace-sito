# Immagini e GIF per la pagina di pre-lancio su Kickstarter. Uscite in /tmp/ks. Uso: prelancio.py [cover|dati|titoli|team|rotta|turno|item]...
import sys,os,subprocess;_q=sys.argv[1:] or ['cover','dati','titoli','team','rotta','turno','item'];sys.argv=['x']
sys.path.insert(0,'/home/claude/dreamspace-sito/tools/reel/magie')
import magie as M,cv2,numpy as np
from magie import scritta,metti,GL,DP,TA
R='/home/claude/dreamspace-sito/public/img/marsylvania/';O='/tmp/ks/';W,H=1280,720
NAVY=tuple(TA.BG);TEAL=tuple(TA.TEAL);ORO=(245,197,66);CRE=(255,244,220);WHI=(255,255,255);SCU=(22,20,52)
B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
def ret(w,h,p=5):return np.repeat(np.repeat(np.tile(B,(h//p//4+2,w//p//4+2)),p,0),p,1)[:h,:w]
def leggi(f):return cv2.cvtColor(cv2.imread(R+f,-1),cv2.COLOR_BGRA2RGBA if cv2.imread(R+f,-1).shape[2]==4 else cv2.COLOR_BGR2RGBA)
def spr(n,k):a=leggi(f'sprite-{n}.webp');return cv2.resize(a,(a.shape[1]//8*k,a.shape[0]//8*k),interpolation=cv2.INTER_NEAREST_EXACT)
def icona(n,s):a=leggi(f'icons/{n}.png');return cv2.resize(a,(s,s),interpolation=cv2.INTER_NEAREST_EXACT)
def posa(im,a,x,y):
    x,y=int(x),int(y);h,w=a.shape[:2];x0,y0=max(0,x),max(0,y);x1,y1=min(im.shape[1],x+w),min(im.shape[0],y+h)
    if x1<=x0 or y1<=y0:return
    b=a[y0-y:y1-y,x0-x:x1-x];o=b[...,3]>127;im[y0:y1,x0:x1][o]=b[o][:,:3]
def t(im,f,s,x,y,k,c,sx=False):
    m=scritta(f,s,k,1);return metti(im,m,x,y,c,x=x if sx else None)
def cielo(w,h,seme=1,n=None,alone=None,lar=.42,no=()):
    im=np.empty((h,w,3),np.uint8);im[:]=NAVY
    if alone:
        yy,xx=np.mgrid[:h,:w].astype(np.float32);d=np.exp(-(((xx-alone[0])/(w*lar))**2+((yy-alone[1])/(h*(.6 if h<400 else .46)))**2));c=np.array(alone[2]);im[d*.55>ret(w,h)]=(np.array(NAVY)*.72+c*.28).astype(np.uint8)
    r=np.random.default_rng(seme)
    for i in range(w*h//26000 if n is None else n):
        x,y=int(r.integers(20,w-20)),int(r.integers(20,h-20))
        if not any(a-24<x<c+24 and b-24<y<d+24 for a,b,c,d in no):TA.R.stella(im,x,y,'ssmm'[i%4],3,TEAL if i%7==0 else WHI)
    return im
def riq(im,x0,y0,x1,y1,c,bordo=WHI,g=5):                     # riquadro con gli angoli a pixel
    for q,cc in((g,bordo),(0,c)):cv2.rectangle(im,(x0-q,y0+g-q+(g if q==0 else g)),(x1+q,y1-g+q-(g)),cc,-1);cv2.rectangle(im,(x0+g-q+g,y0-q),(x1-g+q-g,y1+q),cc,-1)
back=M.back;io=M.io_
def gif(nome,fr,fps=12,col=96):
    p=O+nome+'.gif';h,w=fr[0].shape[:2]
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf',f'split[a][b];[a]palettegen=max_colors={col}:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle','-loop','0',p],stdin=subprocess.PIPE)
    for f in fr:q.stdin.write(np.ascontiguousarray(f).tobytes())
    q.stdin.close();q.wait();print(nome,len(fr),'fotogrammi',round(len(fr)/fps,1),'s',round(os.path.getsize(p)/1e6,1),'MB')
    cv2.imwrite(O+'_'+nome+'.png',np.concatenate([np.concatenate([cv2.resize(fr[int(i)],(w//2,h//2),interpolation=cv2.INTER_AREA) for i in r],1) for r in np.linspace(2,len(fr)-3,6).reshape(2,3)])[...,::-1])
def salva(n,im):cv2.imwrite(O+n+'.png',im[...,::-1])
CH_=[('prof-giraf','PROF GIRAF','SPELLCASTER','SAVANYA','TAKE NOTES!',(242,140,40)),('lord-caramel','LORD CARAMEL','FIGHTER','CANDYLOON','SWEET VICTORY!',(238,127,176)),('chat-blob','CHAT BLOB','EXPLORER','OOZEDONIA','HUNGRY FOR DATA!',(155,225,93)),('queen-illuminati','QUEEN ILLUMINATI','SPELLCASTER','OTHER EARTH','KNEEL!',(168,124,240)),('venusian-ronin','VENUSIAN RONIN','FIGHTER','VENUS B-41','READY TO FIGHT?',(92,190,106)),('alligactor','ALLIGACTOR','EXPLORER','LIZAURUS','FANCY A GAME?',(232,86,62))]
def cover():
    a=leggi('banner-home.webp')[60:960,:,:3];im=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_LANCZOS4)
    b=leggi('banner.webp')[95:250,430:1165,:3].astype(int);m=((b.min(-1)>150)|((b[...,0]>190)&(b[...,1]>130)&(b[...,2]<120))).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(m);m[np.isin(l,[i for i in range(1,n) if st[i,4]<150])]=0;ri=np.flatnonzero(m[:90].sum(1)>200);m[:ri[0]]=0;c0,c1=585,655;z_=m[ri[0]:ri[0]+70,c0:c1];bb=np.flatnonzero(z_.any(1));m[ri[0]:ri[0]+bb[-1]+1,c0:c1]=np.where(np.arange(bb[-1]+1)[:,None]<=bb[-1]//2,m[ri[0]:ri[0]+bb[-1]+1,c0:c1][::-1],m[ri[0]:ri[0]+bb[-1]+1,c0:c1])   # la C era coperta da Pixel: si specchia la meta' sotto
    k=1.62;h,w=int(m.shape[0]*k),int(m.shape[1]*k);m=cv2.resize(m,(w,h),interpolation=0)>0;gi=cv2.resize((b[...,2]<120).astype(np.uint8),(w,h),interpolation=0)>0;x,y=110,150
    im[y-24:y+h+24,x-24:x+w+40]=np.median(im[y-24:y+h+24],1)[:,None].astype(np.uint8)
    for d in(8,):im[y+d:y+d+h,x+d:x+d+w][m]=(8,7,26)
    gi[:int(h*.6)]=False;z=im[y:y+h,x:x+w];z[m&~gi]=CRE;z[m&gi]=ORO
    p=spr('pixel',5);yt=y+int(ri[0]*k);posa(im,p,x+905,yt-p.shape[0]+10);salva('01_Immagine_principale_1920x1080',im)
def dati():
    im=cielo(W,300,4,alone=(640,150,(120,90,220)))
    for i,(a,b,ic) in enumerate((('1 TO 4','PLAYERS','ally'),('60','MINUTES','speed'),('14','AND UP','die'),('ONE','WINNER','cheaters-card'))):
        x=48+i*304;riq(im,x,46,x+272,254,(30,26,74),TEAL);posa(im,icona(ic,72),x+100,66);t(im,GL,a,x+136,154,6,WHI);t(im,DP,b,x+136,204,4,ORO)
    salva('02_Dati_del_gioco',im)
TIT=[('THE MISSION','prof-giraf',(242,140,40)),('THE TEAM','lord-caramel',(238,127,176)),('THE PLANET','venusian-ronin',(92,190,106)),('HOW A TURN WORKS','alligactor',(232,86,62)),('THE ARSENAL','queen-illuminati',(168,124,240)),('WHO WE ARE','chat-blob',(155,225,93)),('FOLLOW THE MISSION','pixel',TEAL)]
def titoli():
    for i,(s,n,c) in enumerate(TIT):
        im=cielo(W,180,20+i,0,alone=(1120,90,c),lar=.20);a=spr(n,7 if n=='pixel' else 4);posa(im,a,1120-a.shape[1]//2,4 if n=='pixel' else 14)
        cv2.rectangle(im,(0,0),(14,180),c,-1);cv2.rectangle(im,(0,172),(W,180),c,-1);[TA.R.stella(im,int(x_),int(y_),'s',3,TEAL if j_%3==0 else WHI) for j_,(x_,y_) in enumerate(zip(np.random.default_rng(i).uniform(60,940,6),[28,146,34,150,26,142]))];t(im,GL,s,56,68,7 if len(s)>17 else 8,WHI,True);salva(f'titolo_{i+1}_{s.replace(" ","_").title()}',im)
def dissolvi(a,b,v):g=a.copy();m=ret(a.shape[1],a.shape[0],10)<v;g[m]=b[m];return g
def team():
    fr=[];S=[]
    def quadro(i,f):
        n,nome,ruolo,casa,motto,c=CH_[i];b=leggi(f'scena-{n}.webp')[...,:3]
        if i not in BG:
            z=cv2.resize(b,(1280,853),interpolation=cv2.INTER_NEAREST_EXACT)[93:813];z[:,620:]=(z[:,620:]*.55).astype(np.uint8);BG[i]=z
        im=BG[i].copy();a=spr(n,5);e=back(min(1,(f+4)/8.));posa(im,a,330-a.shape[1]//2-(1-e)*200,690-a.shape[0]-(5 if f%12<6 else 0));x=650
        riq(im,x,190,1226,530,NAVY,c,6);k=next(q for q in(6,5,4) if scritta(GL,nome,q,1).shape[1]<=512);t(im,GL,nome,x+34,226,k,c,True)
        for j,(l,v) in enumerate((('JOB',ruolo),('HOME',casa))):t(im,DP,l,x+34,300+j*48,4,ORO,True);t(im,DP,v,x+186,300+j*48,4,WHI,True)
        u='"'+motto+'"';n_=max(0,int((f-5)*1.8));cv2.rectangle(im,(x+34,410),(1192,414),c,-1)
        if n_:t(im,DP,motto[:n_],x+34,444,5,CRE,True)
        return im
    BG={};L=26
    for i in range(6):
        for f in range(L):
            g=quadro(i,f)
            if f<4:g=dissolvi(quadro((i-1)%6,L-1),g,(f+1)/5)
            fr.append(g)
    gif('03_GIF_I_sei_Dreamspacer',fr,12,128)
def rotta():
    P=[('portale','PORTAL'),('deserto','DESERT'),('boss','BOSS'),('foresta','WOODS'),('fortezza','CASTLE')];s=212;X=[52+i*241 for i in range(5)];Y=392
    T=[cv2.resize(leggi(f'rotta/{f}.webp')[...,:3],(s,s),interpolation=cv2.INTER_AREA) for f,_ in P];bg=cielo(W,H,8,34,alone=(640,440,(120,90,220)),no=[(200,40,1080,170),(40,380,1240,660)])
    t(bg,GL,'FLIP. EXPLORE.',640,48,8,WHI);t(bg,GL,'SURVIVE.',640,110,8,TEAL);R_=np.full((s,s,3),(38,32,92),np.uint8);R_[ret(s,s,6)<.28]=(54,46,122);R_[18:-18,18:-18][:5]=(126,92,206);R_[18:-18,18:-18][-5:]=(126,92,206);R_[18:-18,18:23]=(126,92,206);R_[18:-18,-23:-18]=(126,92,206);m=scritta(DP,'?',15,1);metti(R_,m,s/2,s/2-m.shape[0]/2,(190,170,255))
    A=spr('lord-caramel',2);fr=[]
    def q(pos,ape,hop,dim=1):
        im=bg.copy()
        for i in range(5):
            v=np.clip(ape-i,0,1) if i else 1;c=abs(np.cos(np.pi*v));w=max(6,int(s*c));z=cv2.resize(T[i] if v>=.5 else R_,(w,s),interpolation=0);x=int(X[i]+(s-w)/2);cv2.rectangle(im,(x-6,Y-6),(x+w+5,Y+s+5),WHI if v>=.5 else (126,92,206),-1);im[Y:Y+s,x:x+w]=z
            if v>=1:t(im,GL,P[i][1],X[i]+s//2,Y+s+24,4,ORO if i==4 else WHI)
        x=X[0]+s/2+241*pos;posa(im,A,x-A.shape[1]/2,Y+10-A.shape[0]-hop);return im
    fr+=[q(0,0,0)]*8
    for i in range(1,5):
        for f in range(8):v=(f+1)/8;fr.append(q(i-1+io(v),i,np.sin(np.pi*v)*56) if 0 else q(i-1,i-1+io(v) if f<8 else i,0))
        for f in range(7):v=(f+1)/7;fr.append(q(i-1+io(v),i,np.sin(np.pi*v)*46))
        fr+=[q(i,i,0)]*(6 if i<4 else 24)
    z=q(0,0,0);e=fr[-1];fr+=[dissolvi(e,z,(f+1)/7) for f in range(6)];gif('04_GIF_Esplora_il_pianeta',fr,14,128)
def turno():
    F=[('MOVE','die',('ROLL A DIE,','ADD YOUR SPEED'),TEAL),('EXPLORE','speed',('FLIP THE TILE:','REWARD OR DANGER?'),ORO),('FIGHT','attack',('READY YOUR SPELLS,','TRUST THE DICE'),(232,86,62)),('BETRAY','cheaters-card',('STEAL, DUEL OR','DISTRACT A COLLEAGUE'),(168,124,240)),('RECOVER','life',('COLLECT THE BOUNTY','AND HEAL'),(238,127,176))];fr=[];L=26
    def q(i,f):
        n,ic,tx,c=F[i];im=BG[i].copy()
        for j,(m,_,_,cc) in enumerate(F):
            y=150+j*100;on=j==i;riq(im,60+(18 if on else 0),y,440+(18 if on else 0),y+70,cc if on else (30,26,74),WHI if on else (70,62,140),5);t(im,GL,m,92+(18 if on else 0),y+20,5,SCU if on else (150,145,200),True)
        e=back(min(1,(f+3)/7.));s=int(e*16)*16;a=icona(ic,max(16,s));posa(im,a,865-a.shape[1]//2,290-a.shape[0]//2-(8 if f%12<6 else 0))
        for k,u in enumerate(tx):
            z=max(0,int((f-3-k*5)*2.4));w=scritta(DP,u,5,1).shape[1]
            if z:t(im,DP,u[:z],865-w//2,472+k*58,5,WHI,True)
        return im
    BG=[]
    for i in range(5):
        b=cielo(W,H,11,34,alone=(865,320,F[i][3]),no=[(60,40,1220,120),(40,140,470,630),(500,460,1240,590),(740,180,990,400)]);t(b,GL,'A TURN ON MARSYLVANIA',640,48,7,WHI);BG.append(b)
    for i in range(5):
        for f in range(L):fr.append(q(i,f))
    gif('05_GIF_Come_si_gioca_un_turno',fr,12,96)
def item():
    I=[M.TI[0],M.TI[1],M.TI[4],M.TI[2],M.TI[3]];C=[(242,140,40),TEAL,(168,124,240),(92,160,240),(155,225,93)];bg=cielo(W,H,15,40,alone=(640,420,(120,90,220)),no=[(160,40,1120,170),(20,230,1260,690)]);t(bg,GL,'THE ARSENAL OF',640,48,7,WHI);t(bg,GL,'YOUR DREAMSPACER',640,106,7,TEAL);m=M.C[0]['m'];cw,ch=m.shape[1],m.shape[0];fr=[];L=16
    def carta(im,i,x,y,w,b=1):
        h=int(w*ch/cw);a=cv2.resize(I[i][1],(w,h),interpolation=cv2.INTER_AREA);q=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)>127;x,y=int(x-w/2),int(y-h/2);im[y:y+h,x:x+w][q]=(a[q]*b).astype(np.uint8)
    def q(s,v):
        im=bg.copy();X=[140+i*250 for i in range(5)]
        for i in[j for j in range(5) if j!=s]+([s] if s>=0 else []):
            e=v if i==s else 0;w=int(212+96*e);carta(im,i,X[i]+(0 if 0<i<4 else (30 if i==0 else -30)*e),412+4*e,w,1 if s<0 or i==s else 1-.5*min(1,abs(v)))
            if e<.3 and not(s>=0 and i!=s and abs(i-s)==1 and v>.6):t(im,GL,I[i][0],X[i],582,4,WHI if s<0 else (130,125,180))
        if s>=0 and v>.6:t(im,GL,I[s][0],X[s]+(30 if s==0 else -30 if s==4 else 0),650,6,C[s])
        return im
    fr+=[q(-1,0)]*14
    for s in range(5):
        for f in range(L):fr.append(q(s,back(min(1,(f+1)/6.)) if f<L-4 else 1-io((f-L+5)/5.)))
    gif('06_GIF_Gli_Item',fr,12,128)
for x in _q:globals()[x]()
