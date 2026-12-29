# Reel "La Notte del Coro": 1 bit, testi su strisce di telegramma. python3 coro.py it|en  t f,f,f | v da a file | a
import sys,json,subprocess,wave,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
LG=sys.argv[1];IT=LG=='it';R='/home/claude/dreamspace-sito/';A=R+'public/img/circolo/'
W,H=1080,1920;NE,OS=(10,10,11),(240,234,218);BN=np.uint8([NE,OS])
FT=ImageFont.truetype('/tmp/nc/vt-latin-400.ttf',16)
from functools import lru_cache
@lru_cache(4000)
def scr(t,k):                      # carattere reso alla dimensione vera e ridotto a 1 bit: tratti sempre netti
    F=ImageFont.truetype('/tmp/nc/vt-latin-400.ttf',16*k);w=int(F.getlength(t))+2;i=Image.new('L',(w,18*k));ImageDraw.Draw(i).text((0,0),t,255,font=F);a=(np.array(i)>127).astype(np.uint8);x=np.flatnonzero(a.any(0))
    return a[int(.5*k):int((15.6 if any(c in t for c in "pqgjy") else 14.3)*k),:x[-1]+1 if len(x) else 1]
def larg(t,mx,k):
    while scr(t,k).shape[1]>mx:k-=1
    return k
T=lambda i,e:i if IT else e
# ---------- tempi (30 fps)
S0,S1,S2,S3,S4,S5,S6,S7,N=0,132,222,322,428,602,704,800,960;PAS=27
BA=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]]);BAY=np.repeat(np.repeat(np.tile((BA+.5)/64,(60,34)),4,0),4,1)[:H,:W]
def img(p,s,y0=0):
    a=cv2.imread(A+p,0)[y0:];a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);return (a>127).astype(np.uint8)
def taglio(a,x,y):
    x,y=int(round(x)),int(round(y));o=np.zeros((H,W),np.uint8);h,w=a.shape;x0,y0=max(0,x),max(0,y);x1,y1=min(w,x+W),min(h,y+H)
    if x1>x0 and y1>y0:o[y0-y:y1-y,x0-x:x1-x]=a[y0:y1,x0:x1]
    return o
io=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
PON=img('ill/ponte.png',4.75);POR=img('ill/porta-sbarrata.png',2.45);SAL=img('ill/salita.png',2.2);BOS=img('px/il-raduno-nel-bosco.png',3.3)
COP=img('px/copertina.png',1.5,200);C0=cv2.imread(A+'px/copertina.png',0)
SCH={}
def _g(o):
    if isinstance(o,dict):
        if 'role' in o and 'name' in o:SCH[o['name']]=(o['image'].split('/')[-1],o['role'][LG])
        for v in o.values():_g(v)
    elif isinstance(o,list):
        for v in o:_g(v)
_g(json.load(open(R+'src/content/rpgs/il-circolo-del-venerdi.json')))
_en=lambda n:n if IT else n.replace('Cap.','Capt.').replace('Dott.','Dr').replace('Conte','Count')
PG=[(_en(n),img('px/'+f,3.0),r) for n,(f,r) in SCH.items()];assert len(PG)==6
def _logo():
    import cairosvg,io as I
    a=np.array(Image.open(I.BytesIO(cairosvg.svg2png(url=R+'public/img/logo/dreamspace-bianco.svg',output_width=300))))[...,3];return (a>110).astype(np.uint8)
LOGO=_logo()
# ---------- meteo
rn=np.random.default_rng(4);PI=[(rn.uniform(0,W+400),rn.uniform(0,H),rn.uniform(34,62),rn.uniform(34,78)) for _ in range(120)];NV=[(rn.uniform(0,W),rn.uniform(0,H),rn.uniform(3.5,9),rn.uniform(0,6.3),rn.choice([4,8,8,12])) for _ in range(170)]
def pioggia(o,f,n=120):
    for x,y,v,l in PI[:n]:
        yy=(y+v*f)%(H+160)-80;xx=(x-v*.42*f)%(W+200)-100;q=int(l//8)
        for i in range(q):
            a,b=int(xx-i*3.4)//4*4,int(yy+i*8)//4*4
            if 0<=a<W-4 and 0<=b<H-8:o[b:b+8,a:a+4]=1
def neve(o,f):
    for x,y,v,p,s in NV:
        yy=int((y+v*f)%(H+20)-10)//4*4;xx=int((x+26*np.sin(f*.035+p)-f*1.6)%W)//4*4
        if yy>=0:o[yy:yy+s,xx:xx+s]=1
# ---------- strisce di telegramma
def striscia(o,t,y,k,n=None,x=None,inv=False,mx=944):
    k=larg(t,mx,k);a=scr(t,k);h,w=a.shape;px,py=k*4,k*2;w0=w+2*px;x=(W-w0)//2 if x is None else x
    if n is not None:
        c=min(len(t),int(n));
        if c<=0:return y+h+2*py
        w1=scr(t[:c],k).shape[1] if t[:c].strip() else k*4;a=a[:,:w1]
        if c<len(t):w0=w1+2*px
    x0,y0,x1,y1=x,y,min(W,x+w0),y+h+2*py;m=max(4,k-1);o[max(0,y0-m):y1+m,max(0,x0-m):x1+m]=inv;o[y0:y1,x0:x1]=not inv
    b=o[y0+py:y0+py+h,x0+px:x0+px+a.shape[1]];b[a[:b.shape[0],:b.shape[1]]>0]=inv;return y1
def righe(o,L,y,k,f,f0,v=1.25,g=14,pausa=7,inv=False):
    k=min(larg(t,944,k) for t in L);t0=f0
    for t in L:
        n=(f-t0)*v;y=striscia(o,t,y,k,n,inv=inv)+g;t0+=len(t)/v+pausa
def batt(L,f0,v=1.25,pausa=7):     # istanti di battitura, per l'audio
    q=[];t0=f0
    for t in L:
        q+=[t0+i/v for i,c in enumerate(t) if c!=' '];t0+=len(t)/v+pausa
    return q
TG=T(['CONFRATELLO TROVATO MORTO','SETTE SEGNI NELLA CENERE','CARABINIERI NON AVVISATI','SALITE PRIMA DELLA NEVE'],['BROTHER FOUND DEAD','SEVEN SIGNS IN THE ASHES','CARABINIERI NOT INFORMED','COME UP BEFORE SNOW'])
L1=T(['OTTOBRE 1914','VALTORVA, ALPI PIEMONTESI'],['OCTOBER 1914','VALTORVA, PIEDMONTESE ALPS'])
L2=T(['UN FRATE UCCISO','IN UNA CAPPELLA','SBARRATA DA FUORI'],['A FRIAR KILLED','IN A CHAPEL BARRED','FROM THE OUTSIDE'])
L3=T(['LA NEVE CHIUDE IL PASSO','PER TRE GIORNI NESSUNO SALE','E NESSUNO SCENDE'],['SNOW CLOSES THE PASS','FOR THREE DAYS NOBODY GOES UP','AND NOBODY COMES DOWN'])
L5=T(['QUI IL SILENZIO','È PIÙ FORTE'],['HERE THE SILENCE','IS STRONGEST'])
L7=T(['AVVENTURA HORROR PER','CALL OF CTHULHU 7E'],['A HORROR ADVENTURE FOR','CALL OF CTHULHU 7E'])
L8=T(['3-6 GIOCATORI · CIRCA 10 ORE'],['3-6 PLAYERS · ABOUT 10 HOURS'])
L9=T(['IN ARRIVO SU','DREAMSPACELTD.COM'],['COMING SOON ON','DREAMSPACELTD.COM'])
def occhi(o,x,y,ap):      # la presenza: occhi chiusi / aperti
    for ex in(496,576):
        cx,cy=int((ex+9.5)*1.5-x),int((366-200+9.5)*1.5-y);h=int(18*ap);q=o[cy-20:cy+20,cx-20:cx+20];q[:]=0
        if h>1:o[cy-h:cy+h,cx-15:cx+15]=1
def scena(q,f):
    o=np.zeros((H,W),np.uint8)
    if q==0:                             # telegramma
        pioggia(o,f,46);x0,y0,x1,y1=54,470,1026,1452;o[y0-14:y1+14,x0-14:x1+14]=0;o[y0:y1,x0:x1]=(BAY[y0:y1,x0:x1]<.80);o[y0:y0+4,x0:x1]=o[y1-4:y1,x0:x1]=0
        a=scr(T('TELEGRAMMA','TELEGRAM'),9);o[y0+44:y0+44+a.shape[0]+36,x0+30:x0+66+a.shape[1]]=1;b=o[y0+62:y0+62+a.shape[0],x0+48:x0+48+a.shape[1]];b[a>0]=0;o[y0+242:y0+248,x0+48:x1-48]=0
        y=y0+300;t0=6;k=min(larg(t,850,5) for t in TG)
        for t in TG:y=striscia(o,t,y,k,(f-t0)*1.35,x=x0+48)+40;t0+=len(t)/1.35+6
        y=striscia(o,T('LEONE ABATE','LEONE ABBOT'),y,k,(f-t0)*1.35,x=x0+48)
    elif q==1:
        k=f-S1;o=taglio(PON,(PON.shape[1]-W)*(.10+.62*io(k/92)),0);pioggia(o,f);righe(o,L1,330,7,f,S1+10)
    elif q==2:
        k=f-S2;o=taglio(POR,(POR.shape[1]-W)*.52,(POR.shape[0]-H)*(.10+.80*io(k/100)));pioggia(o,f,34);righe(o,L2,1230,7,f,S2+9)
    elif q==3:
        k=f-S3;o=taglio(SAL,(SAL.shape[1]-W)*(.15+.65*io(k/106)),(SAL.shape[0]-H)*.95);neve(o,f);righe(o,L3,360,6,f,S3+8)
    elif q==4:
        k=f-S4;i=min(5,max(0,(k-6)//PAS));j=(k-6)-i*PAS;n,a,r=PG[i];d=(a.shape[1]-W)/2;s=[18,8,0][min(2,max(0,j)//2)] if j>=0 else 0
        o[:]=0;p=taglio(a,d+s*(1 if i%2 else -1),0);o[330:330+a.shape[0]][:H-330]=p[:min(a.shape[0],H-330)];o[:330]=0;pioggia(o,f,60);o[324:330]=1
        striscia(o,T('SEI INVESTIGATORI','SIX INVESTIGATORS'),1500-1260+4,6)
        y=striscia(o,n.upper(),1452,7);striscia(o,r.upper(),y+12,5,inv=True)
    elif q==5:                           # tutto si ferma: niente pioggia, nessun movimento
        k=f-S5;z=[1.,1.12,1.26][0 if k<34 else 1 if k<68 else 2];a=BOS if z==1 else (cv2.resize(BOS*255,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)>127).astype(np.uint8);o=taglio(a,a.shape[1]*.50-W/2,a.shape[0]*.52-H/2);righe(o,L5,300,8,f,S5+20,v=.9)
    elif q==6:
        k=f-S6;x=(COP.shape[1]-W)*(.30-.20*io(k/62));y=(COP.shape[0]-H)*0+520*(1-io(k/62))-270*io(k/62);o=taglio(COP,x,y);pioggia(o,f,70);ap=0 if k<70 else min(1,(k-70)/3)
        if 82<=k<85:ap=.1
        occhi(o,x,y,ap)
    else:
        k=f-S7;x=(COP.shape[1]-W)*.10;y=-270;o=taglio(COP,x,y);pioggia(o,f,70);occhi(o,x,y,.1 if k in(58,59,60,122,123,124) else 1)
        g=np.clip((np.arange(H)-600)/330,0,1)[:,None]*.86*io(k/12);o=(o&(BAY>g)).astype(np.uint8)
        L=T(['LA NOTTE','DEL CORO'],['THE NIGHT','OF THE CHOIR']);kk=min(larg(t,980,20) for t in L);yy=690
        for i,t in enumerate(L):
            a=scr(t,kk);h,w=a.shape;xx=(W-w)//2
            if k>=6+i*7:
                b=cv2.dilate(np.pad(a,20),np.ones((21,21),np.uint8));q_=o[yy-20:yy+h+20,xx-20:xx+w+20];q_[b>0]=0;o[yy:yy+h,xx:xx+w][a>0]=1
            yy+=h+14
        a=scr(T('Il Circolo del Venerdì · Capitolo 0','The Friday Circle · Chapter 0'),4);xx=(W-a.shape[1])//2;o[612:612+a.shape[0]+20,xx-20:xx+a.shape[1]+20]=0;o[622:622+a.shape[0],xx:xx+a.shape[1]][a>0]=1
        yy+=22
        if k>=30:
            kk=min(larg(t,944,5) for t in L7+L8)
            for i,t in enumerate(L7+L8):
                if k>=30+i*7:striscia(o,t,yy,kk,inv=True)
                yy+=kk*18+2
        yy+=26;righe(o,L9,yy,7,f,S7+62,v=1.4,g=10,pausa=4)
    return o
TA=[S1,S2,S3,S4,S5,S6,S7]
def frame(f):
    q=sum(f>=t for t in TA);o=scena(q,f)
    for t in TA:                          # passaggio: retino che si apre
        if t<=f<t+8 and t not in(S6,S7):o=np.where(BAY<(f-t+1)/9,o,scena(q-1,t-1))
    if S6<=f<S6+6:o=np.where(BAY<(f-S6+1)/7,o,0)
    if S7-8<=f<S7-0 and (f//2)%2==0 and f>=S7-4:o=1-o     # lampo
    if f>=N-10:o=np.where(BAY<(N-f)/10,o,0)
    if q!=5 or 1:
        h,w=LOGO.shape;y,x=128,(W-w)//2;b=cv2.dilate(np.pad(LOGO,14),np.ones((13,13),np.uint8));z=o[y-14:y+h+14,x-14:x+w+14];z[b>0]=0;o[y:y+h,x:x+w][LOGO>0]=1 if f<N-10 else 0
    return BN[o]
# ---------- audio: pioggia, tasti, bordone; poi silenzio e una nota di coro
def audio():
    sr=44100;n=int(N/30*sr);t=np.arange(n)/sr;r=np.random.default_rng(1);o=np.zeros(n);F=lambda f:f/30
    def filt(x,a):                       # passa-basso veloce via FFT
        X=np.fft.rfft(x);w=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X/(1+(w/a)**2),len(x))
    def env(P):return np.interp(t,[F(p[0]) for p in P],[p[1] for p in P])
    pi=r.normal(size=n);pi=filt(pi,5200)-filt(pi,700);pi/=pi.std();o+=pi*.030*env([(0,.5),(S1,.8),(S1+20,1.),(S2,.9),(S3,.35),(S4,.5),(S4+10,1),(S5-6,1),(S5+2,0),(S6,0),(S6+10,.8),(S7,1.1),(N-40,.9),(N,0)])
    ve=r.normal(size=n);ve=filt(ve,420)-filt(ve,120);ve/=ve.std();o+=ve*.05*(1+.6*np.sin(2*np.pi*.17*t))*env([(0,0),(S3-10,0),(S3+20,1),(S4,.5),(S4+20,0),(N,0)])
    bo=sum(np.sin(2*np.pi*f_*t+p)*a for f_,p,a in((41.2,0,.5),(41.55,1,.4),(82.4,2,.22),(61.7,.5,.25),(123.9,1.,.07)));o+=bo*.13*env([(0,.2),(S1,.7),(S4,1),(S5-6,1.1),(S5,0),(S6,0),(S6+66,1.2),(S7,1.),(N-50,.9),(N,0)])
    def tic(f,v=.10):
        i=int(F(f)*sr);k=int(.035*sr);x=np.arange(k)/sr;s=(r.normal(size=k)*.6+np.sin(2*np.pi*1900*x)*.4)*np.exp(-x*190)*v*r.uniform(.7,1.1);o[i:i+k]+=s[:max(0,n-i)]
    def colpo(f,v=.6,g=46):
        i=int(F(f)*sr);k=min(n-i,int(1.7*sr));x=np.arange(k)/sr;o[i:i+k]+=v*np.sin(2*np.pi*(g*x+22*(1-np.exp(-x*9))/9))*np.exp(-x*2.6)+v*.12*r.normal(size=k)*np.exp(-x*28)
    for q in batt(TG+['LEONE ABATE'],6,1.35,6)[::2]:tic(q)
    for L_,f0,v,p in((L1,S1+10,1.25,7),(L2,S2+9,1.25,7),(L3,S3+8,1.25,7),(L5,S5+20,.9,7),(L9,S7+62,1.4,4)):
        for q in batt(L_,f0,v,p)[::2]:tic(q,.075)
    for q in(S1,S2,S3):colpo(q,.30)
    for i in range(6):colpo(S4+6+i*PAS,.26,58);tic(S4+6+i*PAS,.16)
    a0,a1=int(F(S5+30)*sr),int(F(S7+20)*sr);x=np.arange(a1-a0)/sr;co=np.zeros_like(x)      # voci bianche: una nota tenuta
    for f_,d in((440,0),(441.6,.3),(438.7,.7),(659.3,1.1),(523.3,1.7)):
        vb=1+.004*np.sin(2*np.pi*(5.1+d*.2)*x+d)
        ph=2*np.pi*np.cumsum(f_*vb)/sr
        for h in range(1,9):
            fr=f_*h;am=np.exp(-((fr-820)/330)**2)+.55*np.exp(-((fr-1250)/300)**2)+.22*np.exp(-((fr-2900)/500)**2)+.10/h;co+=am*np.sin(h*ph+d*h)*(.6 if f_>500 else 1)
    co*=np.interp(x,[0,1.6,x[-1]-1.2,x[-1]],[0,1,1.25,0]);co=co/np.abs(co).max()*.17
    for d,g in((0,1),(.043,.45),(.087,.35),(.151,.28),(.233,.2),(.35,.13)):
        i=a0+int(d*sr);o[i:i+len(co)]+=co[:max(0,n-i)]*g
    colpo(S6+70,.75,40);colpo(S7,.85,36);colpo(S7+62,.3)
    ft=int(.5*sr);o[-ft:]*=np.linspace(1,0,ft);o=np.tanh(o*1.3);o*=.80/np.abs(o).max()
    with wave.open(f'a_{LG}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
c=sys.argv[2:]
if c[0]=='a':audio()
elif c[0]=='t':
    fr=[cv2.resize(frame(int(i)),None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA) for i in c[1].split(',')];k=int(c[2])
    while len(fr)%k:fr.append(np.zeros_like(fr[0]))
    cv2.imwrite(f't_{LG}.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1])
else:
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','19','-tune','animation','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',c[3]],stdin=subprocess.PIPE)
    for f in range(int(c[1]),int(c[2])):P.stdin.write(frame(f).astype(np.uint8).tobytes())
    P.stdin.close();sys.exit(P.wait())
