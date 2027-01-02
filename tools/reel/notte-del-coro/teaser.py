# Teaser "La Notte del Coro": sette candele, sette voci. teaser.py it|en  t f,f,f colonne | v | post
import sys
_a=sys.argv[1:];sys.argv=['coro.py',_a[0]];D_='/home/claude/dreamspace-sito/tools/reel/notte-del-coro/'
exec(open(D_+'coro.py').read().split("c=sys.argv[2:]")[0])
import os;os.makedirs('/tmp/ncT',exist_ok=True);os.chdir('/tmp/ncT')
B3=np.repeat(np.repeat(np.tile((BA+.5)/64,(81,46)),3,0),3,1)[:H,:W].astype(np.float32);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);ly,lx=np.mgrid[0:640,0:360].astype(np.float32)*3
CA=[(132,1330,150),(268,1392,210),(404,1300,120),(540,1210,190),(676,1352,170),(812,1290,130),(948,1380,200)]        # x, stoppino, altezza della cera
OFF=[190,262,316,390,292,232,338];FI=392;N=530;BASE=1560           # quando si spegne ogni candela: l'ultima e' quella al centro
fl=lambda f,i:.90+.07*np.sin(f*.61+i*2)+.05*np.sin(f*1.37+i)+.04*np.sin(f*2.9+i*3)
def candele(f,off=OFF,base=BASE):
    o=np.zeros((H,W),np.uint8);G=np.zeros((640,360),np.float32);viva=[f<t for t in off]
    for i,(x,y,h) in enumerate(CA):
        if viva[i]:g=np.hypot(lx-x,(ly-y+44)*.92);q=fl(f,i);G+=.40*np.exp(-(g/(105*q))**2)+.13*np.exp(-(g/(330*q))**2)
    G=np.clip(G,0,.80);o=(np.repeat(np.repeat(G,3,0),3,1)>B3).astype(np.uint8)
    o[base:]=0;j=np.arange(W);l=sum(np.exp(-((j-x)/(190.))**2) for i,(x,_,_) in enumerate(CA) if viva[i])            # il ripiano
    if any(viva):o[base:base+120]=(np.clip(np.minimum(l,1)*.62-np.arange(120)[:,None]/170,0,1)>B3[base:base+120]);o[base-3:base+3]=(np.minimum(l,1)>.12)
    for i,(x,y,h) in enumerate(CA):
        u=np.arange(-27,27);r=np.arange(base-y-16)[:,None];luce=(.97-np.abs(u+9)/58-r/430.) if viva[i] else None
        o[y+16:base,x-33:x+33]=0
        if viva[i]:o[y+16:base,x-27:x+27]=(np.clip(luce,0.06,1)>B3[y+16:base,x-27:x+27])
        elif any(viva):                                            # spenta: resta il bordo illuminato dalle vicine
            k=min((abs(x-CA[j][0]),j) for j in range(7) if viva[j])[1];s=np.sign(CA[k][0]-x);p=max(.06,.62-abs(x-CA[k][0])/900);q=np.clip(p-(27-u*s)/70,0,1);o[y+16:base,x-27:x+27]=(q>B3[y+16:base,x-27:x+27])
        if viva[i] or any(viva):o[y-6:y+18,x-2:x+3]=1
        d=f-off[i]
        if viva[i]:
            an=max(0,1-(off[i]-f)/10.) if off[i]-f<10 else 0;pi=an*1.3+(io((f-352)/24)*(.8+.3*np.sin(f*.9)) if i==3 and off is OFF else 0)
            hh=(104+9*np.sin(f*.5+i*2)+7*np.sin(f*1.23+i))*(1-.55*an);X,Y=slice(max(0,x-110),x+110),slice(y-140,y+8);t=np.clip((y+4-yy[Y,X])/hh,0,1)
            le=(pi*80+6*np.sin(f*.33+i*1.7))*t**1.6+3*np.sin(yy[Y,X]*.05-f*.55+i)*t;w=25*np.sin(np.pi*t**.62)**.95*(1-.4*an)+.01;m=(np.abs(xx[Y,X]-x-le)<w)&(t>0)&(t<1)
            z=o[Y,X];b=cv2.dilate(m.astype(np.uint8),np.ones((9,9),np.uint8))>0;z[b]=0;z[m]=1;nu=np.hypot((xx[Y,X]-x-le*.4)/10,(yy[Y,X]-y+14)/17)<1;z[m&nu]=(B3[Y,X][m&nu]<.45)
        elif 0<=d<46 and any(viva) or (0<=d<30):                   # il filo di fumo
            for q in range(0,int(min(1,d/9.)*260),4):
                v=q/260.;dens=(1-v*.75)*(1-d/46.)
                xq=int(x+(8+44*v)*np.sin(q*.028-d*.16+i)*v**.7)//4*4;yq=(y-10-q-d*2)//4*4;w=4 if v<.35 else 8
                if 0<xq<W-12 and B3[yq%24,xq%24]*.9<dens:o[yq:yq+4,xq:xq+w]=1
    return o
def onda(o,L,y,k,g,g0,g1):                                         # parole che emergono tremando e si disfano
    if not g0<=g<g1+10:return
    e=max(0,1-(g-g0)/12.);u=max(0,(g-g1)/10.);am=70*e**2+110*u*u;p=min(1,(g-g0+1)/11)*(1-u);k=min(larg(t,960,k) for t in L)
    for t in L:
        a=scr(t,k);h,w=a.shape;q=np.zeros((h,W),np.uint8);x=(W-w)//2;q[:,x:x+w]=a;r=np.arange(h)//6*6
        d=(am*np.sin(r*.11+g*.9)+am*.6*np.sin(r*.37-g*1.7)+(1.6*np.sin(r*.05+g*.12))).astype(int);q=np.take_along_axis(q,(np.arange(W)[None]-d[:,None])%W,1);s=(B3[y:y+h]<p);b=cv2.dilate(q,np.ones((13,13),np.uint8));o[y:y+h][(b>0)&s]=0;o[y:y+h][(q>0)&s]=1;y+=h+int(k*2.2)
F1=T(['OGNI NOTTE','CANTANO'],['EVERY NIGHT','THEY SING']);F2=T(['PREGA CHE','NON SMETTANO'],['PRAY THEY','NEVER STOP']);F3=T(['VALTORVA','OTTOBRE 1914'],['VALTORVA','OCTOBER 1914']);F4=T(['TRAILER IN ARRIVO'],['TRAILER SOON'])
def logo_(o,y=150):
    h,w=LOGO.shape;x=(W-w)//2;b=cv2.dilate(np.pad(LOGO,14),np.ones((13,13),np.uint8));z=o[y-14:y+h+14,x-14:x+w+14];z[b>0]=0;o[y:y+h,x:x+w][LOGO>0]=1
def frame(f):
    o=candele(f);onda(o,F1,430,17,f,-12,84);onda(o,F2,430,17,f,98,214)
    if f>=FI+24:onda(o,F3,720,16,f,FI+24,9999)
    if f>=FI+62:righe(o,F4,1150,8,f,FI+62,v=1.0)
    if f<FI or f>=FI+24:logo_(o)
    if f>=N-8:o=np.where(BAY<(N-f)/8,o,0)
    return BN[np.ascontiguousarray(o).astype(np.uint8)]
def audio():                                                       # sette voci, una per candela
    sr=44100;n=int(N/30*sr);t=np.arange(n)/sr;r=np.random.default_rng(5);co=np.zeros(n)
    for i,f_ in enumerate((220,329.6,440,523.3,392,659.3,554.4)):
        d=i*.37;ph=2*np.pi*np.cumsum(f_*(1+.0045*np.sin(2*np.pi*(4.7+d*.3)*t+d*5)))/sr;v=np.zeros(n)
        for h in range(1,9):fr=f_*h;v+=(np.exp(-((fr-820)/330)**2)+.55*np.exp(-((fr-1250)/300)**2)+.22*np.exp(-((fr-2900)/500)**2)+.1/h)*np.sin(h*ph+d*h)
        te=OFF[i]/30;co+=v/np.abs(v).max()*np.clip((te-t)/.05,0,1)*np.clip(t/.5+.35,0,1)*(.17 if f_!=554.4 else .09)*(1+.12*np.sin(2*np.pi*.23*t+i))*np.where(t>OFF[6]/30,1.5,1)
    o=co.copy()
    for s_,g in((.047,.35),(.093,.28),(.171,.22),(.29,.16),(.43,.10)):q=int(s_*sr);o[q:]+=co[:-q]*g*(t[q:]<FI/30)
    for i in range(7):                                             # il soffio che spegne
        a=int((OFF[i]-4)/30*sr);k=int(.28*sr);x=np.arange(k)/k;z=np.convolve(r.normal(size=k),np.ones(14)/14,'same');o[a:a+k]+=z*np.sin(np.pi*x)**2*.55
    o*=np.where(t<(FI+1)/30,1,np.clip(1-(t-(FI+1)/30)/.12,0,1))
    a=int((FI+24)/30*sr);x=np.arange(n-a)/sr;o[a:]+=.75*np.sin(2*np.pi*(36*x+24*(1-np.exp(-x*9))/9))*np.exp(-x*1.7)
    f_=int(.3*sr);o[-f_:]*=np.linspace(1,0,f_);o=np.tanh(o*1.2);o*=.82/np.abs(o).max()
    with wave.open(f'a_{LG}.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
def post():                                                        # 4:5, resta accesa solo la candela al centro
    o=candele(200,[170,178,186,999,190,182,174]);onda(o,F2,552,17,60,0,9999);o=o[376:1726].copy();logo_(o,52)
    for t_ in F4:striscia(o,t_,1236,5)
    cv2.imwrite(f'Post_Teaser_Notte_del_Coro_{LG.upper()}.png',BN[o.astype(np.uint8)][...,::-1])
c=_a[1:]
if c[0]=='t':
    fr=[cv2.resize(frame(int(i)),None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA) for i in c[1].split(',')];k=int(c[2]);cv2.imwrite(f't_{LG}.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1])
elif c[0]=='post':post()
else:
    audio();P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',f'a_{LG}.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','19','-tune','animation','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'Teaser_Notte_del_Coro_{LG.upper()}.mp4'],stdin=subprocess.PIPE)
    for f in range(N):P.stdin.write(frame(f).astype(np.uint8).tobytes())
    P.stdin.close();sys.exit(P.wait())
