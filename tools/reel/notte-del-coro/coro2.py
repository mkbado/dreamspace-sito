# Reel "La Notte del Coro" v2: reperti a lume di candela -> buio -> fumo che scopre la figura -> copertina
import sys
_a=sys.argv[1:];sys.argv=['coro.py',_a[0]];exec(open('/tmp/nc/coro.py').read().split("c=sys.argv[2:]")[0])
import os;os.chdir('/tmp/nc2')
R=166;OFF,OCH=150,335;CPT=R+350;TIT=CPT+34;N=CPT+196
B3=np.repeat(np.repeat(np.tile((BA+.5)/64,(81,46)),3,0),3,1)[:H,:W].astype(np.float32);RAW=np.memmap('f.raw',np.uint8,'r').reshape(-1,2,640,360)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);su=lambda a:np.repeat(np.repeat(a,3,0),3,1)
def rep(p,w):
    a=cv2.cvtColor(cv2.imread(A+'ho/'+p+('' if IT else '-en')+'.webp'),cv2.COLOR_BGR2GRAY);s=w/a.shape[1];a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);a=a.astype(np.float32);a=np.clip((a-70)/(a.max()*.93-70),0,1);a[:3]=a[-3:]=0;a[:,:3]=a[:,-3:]=0;return a
RE=[(rep('telegramma',1010),540,800,-4.,0),(rep('cronaca',900),560,1010,3.5,62),(rep('schizzo',1060),530,900,-2.5,112)]     # reperto, centro, angolo, istante
fl=lambda f:.86+.10*np.sin(f*.61)+.07*np.sin(f*1.37+1)+.05*np.sin(f*2.9)
def reperti(f):
    v=np.zeros((H,W),np.float32)
    for a,cx,cy,an,t0 in RE:
        k=f-t0
        if k<0:continue
        z=1+.55*(1-min(1,k/6))**2;an_=an*(1+1.4*(1-min(1,k/6)));M=cv2.getRotationMatrix2D((a.shape[1]/2,a.shape[0]/2),an_,z);M[0,2]+=cx-a.shape[1]/2;M[1,2]+=cy-a.shape[0]/2
        w=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR);m=cv2.warpAffine(np.ones_like(a),M,(W,H))
        om=cv2.warpAffine(np.ones_like(a),M+np.float32([[0,0,16],[0,0,22]]),(W,H));v=np.where(m>.5,w,np.where(om>.5,v*.12,v))
    # luce di candela che cerca, e poi si allontana
    P=[(0,360,600),(26,440,760),(60,620,840),(74,540,640),(108,620,900),(124,520,760),(160,760,700)];lx=np.interp(f,[p[0] for p in P],[p[1] for p in P])+12*np.sin(f*.21);ly=np.interp(f,[p[0] for p in P],[p[2] for p in P])+10*np.sin(f*.17+1)
    r=690*fl(f)*io((f+3)/10)*(1-io((f-R+16)/15))+1;d=np.hypot((xx-lx),(yy-ly)*.86)/r;L=np.clip(1.32-d*d*1.05,0,1.15);return (v*L>B3).astype(np.uint8)
def fiamma(o,g):            # fiamma a goccia, si piega e poi muore
    ac=io((g-4)/10)*(1-io((g-OFF)/4));pi=io((g-66)/50)
    bx,by=540,1392;o[by+22:,bx-46:bx+46]=(B3[by+22:,bx-46:bx+46]<np.clip(.95-np.abs(np.arange(92)-34)/90-(np.arange(H-by-22)[:,None])/620,0,1)*(.25+.75*ac));o[by-4:by+22,bx-3:bx+3]=1 if ac>.05 or g<OFF+30 else 0
    if ac<=.02:return
    h=(205+16*np.sin(g*.5)+12*np.sin(g*1.23))*ac*(1-.32*pi);t=np.clip((by+6-yy)/h,0,1);le=(pi*150+10*np.sin(g*.33))*t**1.6+5*np.sin(yy*.03-g*.55)*t;w=46*ac*np.sin(np.pi*np.clip(t,0,1)**.62)**.95+.01
    q=np.abs(xx-bx-le)/w;m=(q<1)&(yy<by+6)&(yy>by+6-h);nu=np.hypot((xx-bx-le*.4)/20,(yy-by+22)/34)<1
    gl=np.hypot(xx-bx-pi*50,(yy-by+110)*.92);al=(.55*np.exp(-(gl/(190*fl(g)))**2)+.24*np.exp(-(gl/(430*fl(g)))**2))*ac;o|=(al>B3).astype(np.uint8);o[m]=1;o[m&nu]=(B3[m&nu]<.45)
def onda(o,L,y,k,g,g0,g1):  # parole che emergono tremando e si disfano
    if not g0<=g<g1+10:return
    e=max(0,1-(g-g0)/12.);u=max(0,(g-g1)/10.);am=70*e**2+110*u*u;p=min(1,(g-g0+1)/11)*(1-u);k=min(larg(t,960,k) for t in L)
    for t in L:
        a=scr(t,k);h,w=a.shape;q=np.zeros((h,W),np.uint8);x=(W-w)//2;q[:,x:x+w]=a;r=np.arange(h)//6*6
        d=(am*np.sin(r*.11+g*.9)+am*.6*np.sin(r*.37-g*1.7)+(1.6*np.sin(r*.05+g*.12))).astype(int);q=np.take_along_axis(q,(np.arange(W)[None]-d[:,None])%W,1);s=(B3[y:y+h]<p);b=cv2.dilate(q,np.ones((13,13),np.uint8));o[y:y+h][(b>0)&s]=0;o[y:y+h][(q>0)&s]=1;y+=h+int(k*2.2)
F1=T(['DI NOTTE','QUALCUNO CANTA'],['AT NIGHT','SOMEONE SINGS']);F2=T(['NON FARE','RUMORE'],["DON'T MAKE",'A SOUND'])
F3=T(['TI STANNO ASPETTANDO'],['THEY ARE EXPECTING YOU']);EY=645
def occ(o,cx,cy,h):
    for s in(-60,60):
        o[cy-22:cy+22,cx+s-22:cx+s+22]=0
        if h>1:o[cy-h:cy+h,cx+s-15:cx+s+15]=1
def fumo(g):
    T_,D_=RAW[min(g,399)].astype(np.float32)/255;D_[-6:]=D_[-7];s=su(np.clip(D_*1.12,0,1)**.85);o=(s>B3).astype(np.uint8) if g>=OFF else np.zeros((H,W),np.uint8)
    if g<OFF+40:
        q=np.zeros((H,W),np.uint8);fiamma(q,g);o|=q
    onda(o,F1,430,15,g,22,128);onda(o,F2,430,17,g,OFF+16,OFF+72)
    ap=0 if g<OCH else min(1,(g-OCH)/2.);ap=.1 if OCH+9<=g<OCH+12 else ap
    if g>=OCH-1:occ(o,540,EY,int(18*ap))
    return o
CX0=545.5*1.5-540
def cop(f):
    k=f-CPT;m=io((k-14)/40);x=CX0;y=(175.5*1.5-EY)+(EY-425)*m;o=taglio(COP,x,y);pioggia(o,f,80);occ(o,int(545.5*1.5-round(x)),int(175.5*1.5-round(y)),2 if k in(80,81,82,150,151,152) else 18)
    if f>=TIT:
        j=f-TIT;gg=np.clip((np.arange(H)-470)/330,0,1)[:,None]*.88*io(j/14);o=(o&(BAY>gg)).astype(np.uint8);L=T(['LA NOTTE','DEL CORO'],['THE NIGHT','OF THE CHOIR']);k_=min(larg(t,980,20) for t in L);y0=560 if IT else 600;onda(o,L,y0,k_,j,2,9999);y1=y0+2*(scr('A',k_).shape[0]+int(k_*2.2))+4
        onda(o,F3,y1,8,j,34,9999);y1+=128
        if j>=62:
            a=scr(T('Avventura per Call of Cthulhu 7e','An adventure for Call of Cthulhu 7e'),4);xs=(W-a.shape[1])//2;b=cv2.dilate(np.pad(a,16),np.ones((17,17),np.uint8));z=o[y1-16:y1+a.shape[0]+16,xs-16:xs+a.shape[1]+16];z[b>0]=0;o[y1:y1+a.shape[0],xs:xs+a.shape[1]][a>0]=1
        righe(o,L9,y1+92,7,j,74,v=1.4,g=10,pausa=4)
    return o
def frame(f):
    if f<R:o=reperti(f)
    elif f<CPT:o=fumo(f-R)
    else:
        o=cop(f)
        if f<CPT+16:             # la copertina affiora attorno agli stessi occhi
            r=(f-CPT+1)/16.;d=np.hypot(xx-540,(yy-EY)*.8)/1250;o=np.where(B3*.55+d<r*1.55,o,fumo(f-R))
    g=f-R
    if OCH<=g<OCH+7:q=[14,-12,9,-7,5,-3,2][g-OCH];o=np.roll(o,(q,-q//2),(0,1))
    if g in(OCH,OCH+1):o=1-o
    if f>=N-10:o=np.where(BAY<(N-f)/10,o,0)
    h,w=LOGO.shape;y,x=128,(W-w)//2;b=cv2.dilate(np.pad(LOGO,14),np.ones((13,13),np.uint8));o=np.ascontiguousarray(o).astype(np.uint8);z=o[y-14:y+h+14,x-14:x+w+14];z[b>0]=0;o[y:y+h,x:x+w][LOGO>0]=1 if f<N-10 else 0
    return BN[o]
def audio():
    sr=44100;n=int(N/30*sr);t=np.arange(n)/sr;r=np.random.default_rng(2);o=np.zeros(n)
    def filt(x,a):X=np.fft.rfft(x);w=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X/(1+(w/a)**2),len(x))
    def env(P):return np.interp(t,[p[0]/30 for p in P],[p[1] for p in P])
    def ru(a,b):x=r.normal(size=n);x=filt(x,a)-filt(x,b);return x/x.std()
    G=lambda g:g+R;of=G(OFF);oc=G(OCH)
    o+=ru(1400,300)*.010*env([(0,.4),(of,1),(of+3,0),(N,0)])          # stanza e candela
    for _ in range(70):
        i=int(r.uniform(0,of/30)*sr);k=int(.012*sr);o[i:i+k]+=r.normal(size=k)*np.exp(-np.arange(k)/sr*500)*r.uniform(.01,.045)
    def colpo(f,v,g=46,ru_=.12):
        i=int(f/30*sr);k=min(n-i,int(2.2*sr));x=np.arange(k)/sr;o[i:i+k]+=v*np.sin(2*np.pi*(g*x+24*(1-np.exp(-x*9))/9))*np.exp(-x*2.1)+v*ru_*r.normal(size=k)*np.exp(-x*30)
    for q in(0,62,112):colpo(q+5,.22,62,.5)
    o+=sum(np.sin(2*np.pi*f_*t+p)*a for f_,p,a in((41.2,0,.5),(41.6,1,.4),(82.4,2,.2),(58.3,.5,.3)))*.14*env([(0,.15),(R,.5),(of-4,1),(of,0),(of+80,0),(oc-6,1.5),(oc,1.2),(CPT+40,.9),(N-30,.8),(N,0)])
    o+=ru(520,90)*.075*(1+.4*np.sin(2*np.pi*.4*t))*env([(0,0),(of+30,0),(of+90,.5),(oc-4,1.7),(oc+4,.6),(CPT+30,.2),(N,0)])       # il fumo respira
    o+=ru(5200,700)*.028*env([(0,0),(CPT,0),(CPT+16,1),(N-30,.9),(N,0)])
    def coro(f0,f1,note,v):
        a0,a1=int(f0/30*sr),int(f1/30*sr);x=np.arange(a1-a0)/sr;co=np.zeros_like(x)
        for f_,d in note:
            ph=2*np.pi*np.cumsum(f_*(1+.004*np.sin(2*np.pi*(5+d*.2)*x+d)))/sr
            for h in range(1,9):fr=f_*h;co+=(np.exp(-((fr-820)/330)**2)+.55*np.exp(-((fr-1250)/300)**2)+.22*np.exp(-((fr-2900)/500)**2)+.1/h)*np.sin(h*ph+d*h)
        return a0,co/np.abs(co).max()*v,x
    a0,co,x=coro(G(10),of,((440,0),(441.7,.4),(438.6,.8),(523.3,1.3)),.15);co*=np.minimum(1,x/2.2);o[a0:a0+len(co)]+=co       # si interrompe di netto con la candela
    a0,co,x=coro(CPT+6,N,((440,0),(441.8,.4),(523.3,.9),(554.4,1.6),(659.3,2.1),(220,.2)),.15);co*=np.minimum(1,x/1.5)*np.interp(x,[0,x[-1]-1,x[-1]],[1,1,0]);o[a0:a0+len(co)]+=co
    d=np.zeros_like(o)
    for s_,g in((.047,.35),(.093,.28),(.171,.22),(.29,.16),(.43,.10)):i=int(s_*sr);d[i:]+=o[:-i]*g
    m=env([(0,1),(of-1,1),(of,.5),(of+14,.0),(of+15,1),(N,1)]);o+=d*m
    colpo(oc,.95,38,.35);colpo(TIT+2,.55,36);f_=int(.6*sr);o[-f_:]*=np.linspace(1,0,f_);o=np.tanh(o*1.3);o*=.82/np.abs(o).max()
    with wave.open(f'a_{LG}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
c=_a[1:]
if c[0]=='a':audio()
elif c[0]=='t':
    fr=[cv2.resize(frame(int(i)),None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA) for i in c[1].split(',')];k=int(c[2])
    while len(fr)%k:fr.append(np.zeros_like(fr[0]))
    cv2.imwrite(f't_{LG}.jpg',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1],[1,92])
else:
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','19','-tune','animation','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',c[3]],stdin=subprocess.PIPE)
    for f in range(int(c[1]),int(c[2])):P.stdin.write(frame(f).astype(np.uint8).tobytes())
    P.stdin.close();sys.exit(P.wait())
