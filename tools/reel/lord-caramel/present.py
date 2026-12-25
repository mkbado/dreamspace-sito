import sys,os,subprocess,wave
_a=sys.argv[1:];sys.argv=sys.argv[:1]
import tavolo as V
from tavolo import *
sys.path.insert(0,'/tmp/lc/m');from mini import mini
os.chdir('/tmp/lc/p2')
BT=14;NB=46;N=BT*NB;B=lambda b:int(round(b*BT))
GIU=B(1.1);TB=B(8);ATT_=TB+22;VIA=TB+34;TS,TG,TI=B(14.5),B(19),B(24.5)
TC=B(27);SL=[B(34),B(34.5),B(35)];TD=SL[2]+4;SU=TD+12;TF=B(40)
def expo(t):t=cl(t,0,1);return 1-2.**(-9*t) if t<1 else 1.
def pop(t):t=cl(t,0,1);return 1+2.7*(t-1)**3+1.7*(t-1)**2
# ---------- camera: scatti secchi, poi scivolate lente ----------
K=[(0,0,0,66,600,34,-64,0),(GIU,0,0,42,470,24,-20,0),(TB-4,0,0,41,395,17,20,0),(TB+18,0,-6,16,650,60,6,0),(B(11),0,-3,0,592,73,0,0),(TS,0,-3,0,578,74,0,0),
 (TS+24,-46,-36,0,300,70,-5,0),(TG,-46,-36,0,290,70,-3,0),(TG+24,46,-33,0,300,70,5,0),(TI,46,-33,0,290,70,3,0),(TI+20,-8,-34,0,215,70,0,0),(TC-1,-8,-34,0,190,70,-2,0),
 (TC+18,0,-30,66,415,45,0,1),(SL[0]-2,0,-30,66,392,45,0,0),(TD,0,-30,66,385,45,0,0)]
K2=[(TD,0,0,48,640,30,-48,0),(SU+8,0,0,50,560,22,-20,1),(TF,0,-2,52,540,19,12,0),(N,0,-2,54,560,16,-12,0)]
def cam(f):
    L=K if f<TD else K2
    for (a,*p,_),(b,*q,e) in zip(L,L[1:]):
        if f<=b:
            t=(f-a)/(b-a);t=expo(t) if e else (io(t) if b-a<40 else t);return camera(*[x+(y-x)*t for x,y in zip(p,q)])
    return camera(*L[-1][1:7])
# ---------- caramelle e zuccherini ----------
rg=np.random.default_rng(8);PAL=[(255,92,160),(255,170,205),(75,223,207),(252,190,60),(255,255,255)]
SCOP=[]
def scoppio(f0,x,y,z,n,v,su):
    for _ in range(n):
        a=rg.uniform(0,6.28);r=v*rg.uniform(.35,1);SCOP.append((f0,x,y,z,r*np.cos(a),r*np.sin(a),su*rg.uniform(.5,1),PAL[int(rg.integers(5))],rg.uniform(1.6,3.2)))
scoppio(GIU,0,-6,3,60,190,230);scoppio(ATT_,0,-6,5,30,150,170);scoppio(TC,-8,-33,6,55,150,330);scoppio(SU+10,34,-34,3,70,200,280);scoppio(TF,0,0,150,60,200,60)
def confetti(im,C,f):
    for f0,x,y,z,a,b,c,col,d in SCOP:
        t=(f-f0)/30
        if t<0 or t>1.7:continue
        zz=z+c*t-330*t*t
        if zz<0:continue
        q=(np.array([x+a*t,y+b*t,zz])-C.p)@C.M.T
        if q[2]<40:continue
        s=max(6,int(F*d/q[2]))//2*2;u,v=int(F*q[0]/q[2]+540)//4*4,int(F*q[1]/q[2]+960)//4*4
        if 0<=u<1080-s and 0<=v<1920-s: im[v:v+s,u:u+s]=col
def raggi(im,cx,cy,f,al):
    for i in range(12):
        a=i*np.pi/6+f*.018;r=1500;poli(im,np.array([(cx,cy),(cx+r*np.cos(a-.13),cy+r*np.sin(a-.13)),(cx+r*np.cos(a+.13),cy+r*np.sin(a+.13))]),(150,40,120),.42*al)
COL_=(0,0)
def pg(f):
    sc=1.;x,y,z,yaw,inc=0,-6,-2.8,0,0
    def molla(q):
        k=int(f-q);return [.84,.8,.88,1.05,1.06,1.02,.99][k] if 0<=k<7 else 1.
    if f<GIU: t=f/GIU;z+=125*(1-t**1.9);yaw=720*(1-t)
    elif f<TB:
        z+=salto(f,GIU+1,9,9);sc=molla(GIU);t=(f-B(2.2))/(B(7.4)-B(2.2));t=max(0,min(1,t));yaw=-360*(.5*t+.5*io(t))   # giro completo su se stesso
    elif f<ATT_: t=(f-TB)/22;z+=4*110*t*(1-t)+4.5*t;yaw=360*io(t)
    elif f<VIA: z+=4.5;sc=molla(ATT_)
    else: t=min(1,(f-VIA)/16);z+=4.5*(1-t)+4*50*t*(1-t);x=84*io(t);y=-6+(134 if f>=TC else 205)*io(t);inc=10*np.sin(t*np.pi)
    if f>=TD:
        x,y,z,yaw,inc=40,-36,-2.8,-6,0;q=SU+10;t=(f-TD)/(q-TD)
        if t<1:z+=230*(1-t**1.6);yaw=-6+540*(1-t)
        sc=molla(q)
        for h in(B(38),B(39),TF+4):
            if f>=h:z+=salto(f,h,11,16);yaw+=360*io((f-h)/13) if h==TF+4 else 0;sc*=molla(h+11)
    return x,y,z,yaw,sc,inc
_ss=2
def scena(f):
    im=np.empty((1920,1080,3),np.uint8);im[:]=BG;g=int(f)
    for i,(x,y,t,u) in enumerate(D.stelle):R.stella(im,x,y,{'g':'S','S':'g','m':'s'}.get(t,t) if (g+i*23)%90<12 else t,u,TEAL if t=='S' else WHITE)
    C=cam(f)
    for q,s in((GIU,3.2),(ATT_,1.8),(TC,2.),(SU+10,3.),(SL[0],1.6),(SL[1],1.6)):
        if q<=f<q+9:e=s*(1-(f-q)/9);C.p=C.p+np.array([e*(-1)**g,0,e*(-1)**(g//2)])
    V.SUOLO=-3.
    lastra(im,C,'mat',0,-10,-6,400,581,0,3,8,(18,20,58),om=False)
    P=pg(f);st=lambda om=True:mini(im,C,P[0],P[1],P[2],alt=80,yaw=P[3],schiac=P[4],incl=P[5],suolo=V.SUOLO,ss=_ss,ombra=om)
    fuori=TS+24<=f<TC
    if f<TD:
        if f>=VIA+7 and not fuori:st()      # passato dietro la scheda
        if f>=TB+2:
            p=back((f-TB-2)/17);lastra(im,C,'scheda',430*(1-p),-30*(1-p),-3,200,143.7,-200*(1-p),1.6,3.5)
        if f<VIA+7:
            V.SUOLO=-1.4 if f>=TB+14 else -3.;st()
        if f>=TC:
            t=(f-TC)/20;p=expo(t);cx,cy=C([[0,-38,72]])[0];im[:]=cv2.addWeighted(im,1-.62*min(1,t*2),np.full_like(im,BG),.62*min(1,t*2),0);raggi(im,cx,cy,f,min(1,t*1.5))
            w=f-TC;k=.32+.68*p;gy=9*np.sin(w*.09)*min(1,w/30);x,y,z=-8*(1-p),-33-5*p,2+70*p+3*np.sin(w*.16)
            for q in SL:
                if q-3<=f<q+6:e=np.sin((f-q+3)/9*np.pi);z+=9*e;gy+=22*e
            lastra(im,C,'spada',x,y,z,63*k,88*k,0,.8,3.2*k,(225,228,235),gx=45*p,gy=gy,gz=720*(1-p),om=False)
    else:
        st()
        a=pop((f-TD-2)/18);b=pop((f-TD-7)/18);ga=68*a;gb=64*b
        lastra(im,C,'scheda',0,52,-3+71.85*abs(np.sin(np.radians(ga))),200,143.7,0,1.6,3.5,gx=ga)
        lastra(im,C,'spada',-46,-28,-3+44*abs(np.sin(np.radians(gb)))+(salto(f,B(39.5),10,12)),63,88,7,.8,3.2,(225,228,235),gx=gb,gz=360*(1-expo((f-B(39.5))/14)) if False else 0)
        st(False)
    confetti(im,C,f)
    return im
def fendente(im,f):
    for i,(q,(p0,p1)) in enumerate(zip(SL,(((170,560),(930,1330)),((930,600),(150,1290)),((-60,1240),(1140,700))))):
        if q<=f<q+9:
            k=(f-q)/9;p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;s=p0+d*max(0,k*1.7-.7);e=p0+d*min(1,k*2.4+.15);n=np.array([-d[1],d[0]])/np.linalg.norm(d)*(44*(1-k))
            for m,c in((1,(255,92,160)),(.62,(255,190,220)),(.3,(255,255,255))):poli(im,np.array([s,(s+e)/2+n*m,e,(s+e)/2-n*m]),c)
SC=[(3,GIU,[('MEET',WHITE,12)]),(GIU,TB+4,[('MEET',WHITE,8),('LORD CARAMEL',PINK,14)]),(TB+16,TI+4,[('CHARACTER SHEET',WHITE,10)]),
 (TI+8,TC,[('STARTING ITEM',WHITE,11)]),(TC+5,TD,[('SUGAR SWORD',TEAL,14)]),(SU+10,TF,[('SWEET VICTORY!',PINK,12)]),(TF,N,[('LORD CARAMEL',PINK,14)])]
def testi(im,f):
    velo(im,0,640,True);velo(im,1370,1920,False)
    L=D.logo;a=L[...,3:];y,x=176,(1080-L.shape[1])//2;q=im[y:y+L.shape[0],x:x+L.shape[1]].astype(np.uint16);im[y:y+L.shape[0],x:x+L.shape[1]]=(L[...,:3]*a+q*(255-a))//255
    for a,b,r in SC:
        if a<=f<b:
            y=330
            for i,(t,c,k) in enumerate(r):
                n=None if (a==GIU and i==0) or a==TF else int((f-a)*1.1)+1;ct(im,GL,t,y,k,c,n);y+=5*k+34
    Y=1500;g=lambda s,e:s<=f<e;w=lambda s:int((f-s)*1.4)+1
    if g(B(2.5),TB): ct(im,DP,'WARRIOR OF THE CANDY TRIBE',Y,6,WHITE,w(B(2.5)))
    if f>=TF+8: ct(im,DP,'MISSION TO MARSYLVANIA',Y,7,TEAL,w(TF+8))
    if f>=TF+30: ct(im,DP,'WOULD HE JOIN YOUR CREW?',Y+80,6,WHITE,w(TF+30))
def completo(f):
    # otturatore: tre istanti per fotogramma, cosi' i movimenti veloci scorrono
    global _ss
    vel=any(a<=f<b for a,b in((0,GIU+4),(TB,TB+25),(TC,TC+19),(TD,SU+13)))
    _ss=1 if vel else 2
    S=[scena(f+k*.075).astype(np.uint16) for k in range(7)] if vel else [scena(f).astype(np.uint16)]
    im=((sum(S)+len(S)//2)//len(S)).astype(np.uint8);testi(im,f);fendente(im,f);return im
_v=None
def frame(f):
    global _v
    im=completo(f)
    if TD<=f<TD+11:      # lo schermo si apre lungo il taglio della spada
        if _v is None:_v=completo(TD-1)
        k=(f-TD+1)/11;d=k*k*1250;yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);u=np.array([1200,-540.])/np.hypot(1200,540);n=np.array([-u[1],u[0]])
        for s in(1,-1):
            o=n*d*s+u*d*.35*s;M=np.float32([[1,0,o[0]],[0,1,o[1]]]);v=cv2.warpAffine(_v,M,(1080,1920));dist=(xx-o[0]-540)*n[0]+(yy-o[1]-970)*n[1]
            m=((dist*s>0)&(xx-o[0]>=0)&(xx-o[0]<1080)&(yy-o[1]>=0)&(yy-o[1]<1920));im[m]=v[m];im[m&(dist*s<9)]=(255,190,220)
    return im
def audio():
    sr=44100;n=int(N/30*sr);o=np.zeros(n+sr);rn=np.random.default_rng(4);b=BT/30;hz=lambda m:440*2**((m-69)/12)
    def nota(t,d,m,v=.1,du=.25,sl=0,tri=False):
        k=int(d*sr);x=np.arange(k)/sr;ph=np.cumsum(hz(m)*2**(sl*x/d/12))/sr;y=2*np.abs(2*(ph%1)-1)-1 if tri else np.where(ph%1<du,1.,-1.);i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=(y*np.minimum(1,x*200)*np.exp(-x*2.6/d)*np.minimum(1,(d-x)*80)*v)[:len(o)-i]
    def rum(t,d,v,al=1.,sale=False):
        k=int(d*sr);x=np.arange(k)/sr;q=max(1,int(4*al));e=(x/d)**2 if sale else np.exp(-x*5/d);y=np.repeat(rn.uniform(-1,1,k//q+1),q)[:k]*e*v;i=int(t*sr)
        if 0<=i<n:o[i:i+k]+=y[:len(o)-i]
    def cassa(t,v=.4):k=int(.16*sr);x=np.arange(k)/sr;i=int(t*sr);o[i:i+k]+=np.sin(2*np.pi*(150*np.exp(-x*22)+45)*x)*np.exp(-x*18)*v
    A=[(57,60,64),(53,57,60),(60,64,67),(55,59,62)];M=[81,None,84,81,79,81,None,76, 77,None,81,77,76,77,None,72, 79,None,84,79,88,None,86,84, 83,None,86,83,79,81,83,None]
    F=lambda f:f/30
    for q in range(NB-1):
        t=q*b;c=A[(q//2)%4];pieno=q>=1.5 and not TC-2*BT<=q*BT<TC
        for j in range(4):
            if pieno:nota(t+j*b/4,b/4*.9,c[0]-24+(12 if j%2 else 0),.17,tri=True);nota(t+j*b/4,b/4,c[j%3]+12,.03,.125);rum(t+j*b/4,.03,.05 if j%2==0 else .09,.3)
        if pieno:
            cassa(t);
            if q%2:rum(t,.13,.17)
            for j in range(4):
                m=M[(q*4+j)%32]
                if m:nota(t+j*b/4,b/4*.95,m-(0 if q*BT<TC or q*BT>=TD else 0),.062,.25 if q*BT<TD else .5)
    for q,v in((GIU,.6),(ATT_,.5),(SU+10,.6)):cassa(F(q),v);rum(F(q),.22,v*.45,2.5)
    nota(F(2),F(GIU-2),96,.05,.5,-30);nota(F(TB),F(20),60,.05,.5,19);rum(F(TB),.45,.13,3,True)
    for q in(TS+4,TG+4,TI+4,TD):rum(F(q-2),.2,.16,2);nota(F(q),.09,88,.05,.5)
    rum(F(TI+16),F(TC-TI-16),.16,1.5,True)
    for i in range(8):nota(F(TC-16+i*1.8),.07,64+i*3,.05,.5)
    for i,m in enumerate((72,76,79,84,88,91)):nota(F(TC)+i*.045,.22,m,.07,.5)
    for i,q in enumerate(SL):rum(F(q-1),.17,.34,.7);nota(F(q-1),.16,98+i*2,.07,.5,-26)
    for q in(B(38)+11,B(39)+11,TF+15):cassa(F(q),.25);nota(F(q-10),F(9),67,.035,.5,12)
    for i,m in enumerate((69,72,76,81,84,88)):nota((NB-1)*b+i*.045,.44-.04*i,m,.06,.25)
    o=o[:n];o[-int(.1*sr):]*=np.linspace(1,0,int(.1*sr));o=np.tanh(o*1.2);o*=.8/np.abs(o).max()
    with wave.open('a.wav','wb') as W_:W_.setnchannels(1);W_.setsampwidth(2);W_.setframerate(sr);W_.writeframes((o*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if _a[0]=='a':audio();sys.exit()
    if _a[0]=='t':
        L=[int(x) for x in _a[1].split(',')];s=float(_a[2]);n=int(_a[3]);fr=[cv2.resize(frame(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in L]
        while len(fr)%n:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('t.png',np.concatenate([np.concatenate(fr[i:i+n],1) for i in range(0,len(fr),n)])[...,::-1]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',_a[3]],stdin=subprocess.PIPE)
    for q in range(int(_a[1]),int(_a[2])):p.stdin.write(frame(q).tobytes())
    p.stdin.close();sys.exit(p.wait())
