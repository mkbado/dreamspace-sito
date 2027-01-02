# Reel "legenda" delle Spell: una per sottotipo. python3 magie.py t f,f,f scala colonne | v da a file.mp4
import sys;_c=sys.argv[1:];sys.argv=sys.argv[:1];sys.path[:0]=['/tmp/tv','/tmp/pg']
from tavolo_vero import *
import tavolo as TA,glob,os,subprocess
from functools import lru_cache
io_=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)));back=lambda t:1+2.2*(min(1,max(0,t))-1)**3+1.2*(min(1,max(0,t))-1)**2
W,H=1080,1920;P='/tmp/ce/zip/Carte_Equipaggiamento/Magie/';CW=900
if not os.path.exists('/tmp/sp/hi'):
    os.makedirs('/tmp/sp/hi')
    for f in glob.glob(P+'*.pdf'):subprocess.run(['pdftoppm','-r','514','-png','-singlefile',f,'/tmp/sp/hi/'+os.path.basename(f)[:-4]])
L_={os.path.basename(f)[:-4]:cv2.imread(f)[...,::-1] for f in sorted(glob.glob('/tmp/sp/hi/*.png'))}
h0,w0=L_['Fly'].shape[:2];L_={k:v for k,v in L_.items() if v.shape[:2]==(h0,w0)}
_S=np.stack(list(L_.values())).astype(np.int16);_b=np.full(_S.shape[1:3],-1,np.int16);MED=np.zeros(_S.shape[1:],np.uint8)
for i in range(len(_S)):                        # sfondo comune: il valore su cui concordano piu' carte
    n=(np.abs(_S-_S[i]).max(-1)<12).sum(0);m=n>_b;_b[m]=n[m];MED[m]=_S[i][m]
_ok=(_S[...,2]>=_S[...,1]-3)&(_S[...,1]>=_S[...,0]-3)&(_S[...,0]>175)&(_S[...,2]>228)          # nel riquadro valgono solo i toni dello sfondo (bianco-azzurri)
_F=np.where(_ok[...,None],_S,-1).astype(np.float32);_n=_ok.sum(0);_F[~_ok]=np.nan
import warnings;warnings.simplefilter('ignore')
_y0,_y1,_x0,_x1=int(106*h0/563.),int(308*h0/563.),int(68*w0/420.),int(362*w0/420.);_z=np.nanmedian(_F[:,_y0:_y1,_x0:_x1],0);_g=~np.isnan(_z).any(-1);MED[_y0:_y1,_x0:_x1][_g]=_z[_g].astype(np.uint8)
_t=np.zeros(_b.shape,bool);_t[int(100*h0/563.):int(166*h0/563.)]=True;_t&=np.arange(w0)[None]>w0*.2;_t&=np.arange(w0)[None]<w0*.8;MED[_t]=_S.max(0).astype(np.uint8)[_t]
s=w0/420.;X0,X1,Y0=int(41*s),int(385*s),int(40*s);CW=X1-X0;CH=int(CW*88/63)
taglia=lambda a:a[Y0:Y0+CH,X0:X1].copy();BASE=taglia(MED);u=CW/346.
Q=lambda x0,y0,x1,y1:tuple(int(v*u) for v in(x0-41,y0-40,x1-41,y1-40))            # riquadri nelle coordinate della prima anteprima
BOX=Q(62,102,368,312);TXT=Q(62,343,368,493);ICO=Q(194,474,235,515)
# residui delle illustrazioni rimasti nello sfondo: si ricostruiscono dai pixel vicini
_i=BASE[BOX[1]+int(8*u):BOX[3]-int(8*u),BOX[0]+int(8*u):BOX[2]-int(8*u)];_a=_i.astype(int);_e=((_a[...,2]<232)|(_a[...,0]<150)|(_a[...,0]>_a[...,2]+2)|(_a[...,1]<_a[...,0]+1)&(_a[...,2]<253)|(np.abs(_a-cv2.medianBlur(_i,31)).sum(-1)>42)).astype(np.uint8)
_e[:int(62*u)]=0;_q=np.hypot(*(np.mgrid[:_e.shape[0],:_e.shape[1]]-np.array([_e.shape[0]*.66,_e.shape[1]*.5])[:,None,None]));_e[_q>58*u]=0;_i[:]=cv2.inpaint(_i.copy(),cv2.dilate(_e,np.ones((5,5),np.uint8)),3,cv2.INPAINT_TELEA)
# le lettere col bordo netto: nome (GL) e sottotipo (DP)
def scritta(F,t,k,sp=1):
    w=sum(F[c][1] for c in t)+8;hh=max(np.array(F[c][0]).shape[0] for c in t);m=np.zeros((hh,w+8),np.uint8);x=0
    for c in t:
        a=np.array(F[c][0],np.uint8);z=m[:,x:x+a.shape[1]];z[:a.shape[0]]|=a[:,:z.shape[1]];x+=F[c][1]
    co=np.flatnonzero(m.any(0));ro=np.flatnonzero(m.any(1));m=m[:ro[-1]+1,:max(co[-1]+1,1)] if len(co) else m[:,:1];return np.repeat(np.repeat(m,k,0),k,1)
def metti(im,m,cx,y,c,x=None):
    h,w=m.shape;x=int(cx-w/2) if x is None else int(x);y=int(y)
    if y<0:m=m[-y:];h=m.shape[0];y=0
    if h<=0 or y>=im.shape[0]:return x,y,x+w,y
    a,b=max(0,-x),max(0,x+w-im.shape[1]);z=im[y:y+h,x+a:x+w-b];z[m[:z.shape[0],a:w-b]>0]=c;return x,y,x+w,y+h
if "'" not in GL:GL["'"]=(np.array([[1,1],[1,1],[0,0],[0,0],[0,0]],np.uint8),3)
if '?' not in GL:GL['?']=(np.array([[int(c) for c in r] for r in('01111110','11000111','00011110','00000000','00011000')],np.uint8),8)
TEALC=tuple(int(v) for v in L_['Fly'][int(122*s),int(330*s)] ) if 0 else (62,163,187)
SP_=[('Vampiric_Touch',['VAMPIRIC','TOUCH'],'ATTACK',(247,136,28),'FOR THE AGGRO','SPELLCASTER'),('Lycanthropy_Plus',['LYCANTHROPY','PLUS'],'BUFF',(92,170,246),'FLEX FIRST,','FIGHT LATER'),
     ('Alchemical_Healing',['ALCHEMICAL','HEALING'],'HEAL',(92,206,104),'FOR WHEN PLAN A','REALLY HURT'),('Witchs_Eye',["WITCH'S EYE"],'UTILITY',(176,112,236),'HELPS IN WEIRD','BUT USEFUL WAYS')]
def carta_(f,nome,sub):
    a=taglia(L_[f]);im=BASE.copy();x0,y0,x1,y1=BOX
    # testo e icone in basso: dall'originale
    d=np.abs(a.astype(int)-BASE).sum(-1)>40;t=np.zeros(d.shape,bool);t[TXT[1]:TXT[3]+int(4*u),TXT[0]:TXT[2]]=True;im[t]=a[t]
    # illustrazione: tutto quello che cambia sotto il titolo
    yt=int((133 if f=='Fiery_Ray' else 164)-40);yt=int(yt*u);yb=y1+int((9 if f=='Lycanthropy_Plus' else -4)*u);r=np.zeros(d.shape,np.uint8);r[yt:yb,x0+int(20*u):x1-int(20*u)]=d[yt:yb,x0+int(20*u):x1-int(20*u)]
    r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((6,6),np.uint8));n_,l_,st_,_=cv2.connectedComponentsWithStats(cv2.dilate(r,np.ones((5,5),np.uint8)));r[np.isin(l_,[q for q in range(1,n_) if st_[q,4]<260*u])]=0;r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));yy,xx=np.nonzero(r);b=(xx.min(),yy.min(),xx.max()+1,yy.max()+1)
    m=r[b[1]:b[3],b[0]:b[2]].copy();ff=np.pad(m,1);cv2.floodFill(ff,None,(0,0),2);m=(ff[1:-1,1:-1]!=2);A_=a[b[1]:b[3],b[0]:b[2]]
    k=int(round(CW/346*1.86));y=y0+int(8*u);nb=[W,H,0,0]
    for n in nome:q=scritta(GL,n,k,1);z=metti(im,q,CW/2,y,TEALC);nb=[min(nb[0],z[0]),min(nb[1],z[1]),max(nb[2],z[2]),max(nb[3],z[3])];y+=q.shape[0]+int(5*u)
    y+=int(2*u);q=scritta(DP,sub,int(round(u*1.62)),1);sb=metti(im,q,CW/2,y,(30,30,38));y=sb[3]+int(7*u)
    av=y1-int(9*u)-y;f_=min(1.,av/m.shape[0]);hh,ww=int(m.shape[0]*f_),int(m.shape[1]*f_);A_=cv2.resize(A_,(ww,hh),interpolation=cv2.INTER_AREA if f_<1 else 0);m=cv2.resize(m.astype(np.uint8),(ww,hh),interpolation=0)>0
    ay=y+(av-hh)//2;ax=(CW-ww)//2;im[ay:ay+hh,ax:ax+ww][m]=A_[m]
    # righe del testo: costo (prima) ed effetto (il resto)
    g=np.abs(im[TXT[1]+int(5*u):TXT[3]-int(22*u),TXT[0]+int(8*u):TXT[2]-int(8*u)].astype(int)-255).sum(-1)>120;ro=np.flatnonzero(g.any(1));gr=np.split(ro,np.flatnonzero(np.diff(ro)>3)+1);co=np.flatnonzero(g.any(0));o_=TXT[1]+int(5*u);c0,c1=o_+gr[0][0],o_+gr[0][-1]
    gg=np.flatnonzero(g[gr[0][0]:gr[0][-1]].any(0));cost=(TXT[0]+int(8*u)+gg[0],c0,TXT[0]+int(8*u)+gg[-1],c1);e=np.flatnonzero(g[gr[1][0]:].any(0));eff=(TXT[0]+int(8*u)+e[0],o_+gr[1][0],TXT[0]+int(8*u)+e[-1],o_+gr[-1][-1])
    pa=lambda b,p=6:tuple(int(v) for v in(b[0]-p*u,b[1]-p*u,b[2]+p*u,b[3]+p*u))
    # angoli tondi e bordo
    M=np.zeros(im.shape[:2],np.uint8);rr=int(13*u);cv2.rectangle(M,(rr,0),(CW-rr,CH),255,-1);cv2.rectangle(M,(0,rr),(CW,CH-rr),255,-1)
    for cx,cy in((rr,rr),(CW-rr,rr),(rr,CH-rr),(CW-rr,CH-rr)):cv2.circle(M,(cx,cy),rr,255,-1,cv2.LINE_AA)
    return dict(im=im,m=M,nome=pa(nb),sub=pa(sb,5),art=pa((ax,ay,ax+ww,ay+hh),4),costo=pa(cost,5),eff=pa(eff,6),ico=pa(ICO,3))
C=[carta_(a,b,c) for a,b,c,*_ in SP_]
# ---------- montaggio (30 fps)
S=770/CW;CX,CY=540,905                         # carta grande al centro
A0=62;D1=[('ico',36,'SPELL ICON'),('nome',32,'NAME'),('sub',44,'SUBTYPE'),('art',28,'ART'),('costo',36,'MANA COST'),('eff',50,'EFFECT')];D2=[('nome',26,'NAME'),('sub',36,'SUBTYPE'),('art',18,'ART'),('costo',26,'MANA COST'),('eff',40,'EFFECT')];DD=[D1,D2[:-1]+[('eff',78,'EFFECT')],D2,D2]   # il lupo ha un effetto lungo: piu' tempo per leggerlo
IN=14;T=[];t=A0
for i in range(4):T.append(t);t+=IN+sum(d[1] for d in DD[i])+4
FI=t;N=FI+100
def incolla(im,a,m,cx,cy,sc,ang=0,al=1.,buio=1.):
    M=cv2.getRotationMatrix2D((a.shape[1]/2,a.shape[0]/2),ang,sc);M[0,2]+=cx-a.shape[1]/2;M[1,2]+=cy-a.shape[0]/2;fl=cv2.INTER_AREA if sc<.6 else cv2.INTER_LINEAR
    if sc<.6:                                  # riduzione pulita
        k=sc*1.0;b=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);n=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);return incolla2(im,b,n,cx,cy,ang,al)
    w=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR);n=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)[...,None]/255*al;return (im*(1-n)+w*buio*n).astype(np.uint8)
def incolla2(im,a,m,cx,cy,ang,al):
    M=cv2.getRotationMatrix2D((a.shape[1]/2,a.shape[0]/2),ang,1);M[0,2]+=cx-a.shape[1]/2;M[1,2]+=cy-a.shape[0]/2;w=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR);n=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)[...,None]/255*al;return (im*(1-n)+w*n).astype(np.uint8)
B4=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16;BG4=np.repeat(np.repeat(np.tile(B4,(54,30))[:214,:120],9,0),9,1)[:H,:W]
@lru_cache(8)
def fondo(i):                                  # spazio con un alone del colore del sottotipo, a retino
    im=np.empty((H,W,3),np.uint8);im[:]=TA.BG
    if i>=0:
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32);d=np.exp(-(((xx-540)/560)**2+((yy-CY)/720)**2)*1.3);c=np.array(SP_[i][3]);im[(d*.62>BG4)]=(np.array(TA.BG)*.80+c*.20).astype(np.uint8);im[(d*.62-.30>BG4)]=(np.array(TA.BG)*.62+c*.38).astype(np.uint8)
    return im
def stelle(im,f):
    for i,(x,y,t,q) in enumerate(TA.D.stelle):
        if (y<560 or y>1420 or abs(x-540)>440):TA.R.stella(im,x,y,{'g':'S','S':'g','m':'s'}.get(t,t) if (f+i*23)%90<12 else t,q,TA.TEAL if t=='S' else TA.WHITE)
rn=np.random.default_rng(6);PZ=[(rn.uniform(0,6.28),rn.uniform(5,15),rn.integers(8,26),rn.uniform(0,10)) for _ in range(46)]
def scintille(im,f,i,t0):                      # particelle a pixel nel colore del sottotipo, quando si parla dell'illustrazione
    k=f-t0
    if not 0<=k<34:return
    b=C[i]['art'];cx=CX+((b[0]+b[2])/2-CW/2)*S;cy=CY+((b[1]+b[3])/2-CH/2)*S;c=SP_[i][3]
    for j,(a,v,l,o) in enumerate(PZ):
        q=k-o*.5
        if 0<=q<l:
            r=70+v*q*1.6*(1-q/l*.35);x,y=cx+np.cos(a)*r,cy+np.sin(a)*r*.8+(-q*3 if i in(1,2) else 0);z=9 if q<l*.6 else 5;x,y=int(x)//z*z,int(y)//z*z
            if 0<x<W-30 and 0<y<H-30:
                cc=(255,255,255) if j%4==0 else c
                if i==2 and j%3==0:cv2.rectangle(im,(x-z,y),(x+2*z-1,y+z-1),cc,-1);cv2.rectangle(im,(x,y-z),(x+z-1,y+2*z-1),cc,-1)
                elif i==1 and j%3==0:cv2.rectangle(im,(x,y),(x+z-1,y+3*z),cc,-1);cv2.rectangle(im,(x-z,y+z),(x+2*z-1,y+2*z-1),cc,-1)
                else:cv2.rectangle(im,(x,y),(x+z-1,y+z-1),cc,-1)
def etichetta(im,t,x,y,c,k,sopra=True):        # targhetta attaccata al riquadro
    m=scritta(GL,t,7,1);h,w=m.shape;w0=w+48;h0=h+36;x=int(min(max(40,x-w0/2),W-40-w0))   # centrata sul riquadro
    y=int(y-h0 if sopra else y);n=int(w0*min(1,k/5.));cv2.rectangle(im,(x-6,y-6),(x+n+6,y+h0+6),(22,20,52),-1);cv2.rectangle(im,(x,y),(x+n,y+h0),c,-1)
    if k>=4:metti(im,m,0,y+18,(22,20,52),x=x+24)
def cornice(im,b,c,k):
    e=int(26*(1-back(k/8.)));x0,y0,x1,y1=b[0]-e,b[1]-e,b[2]+e,b[3]+e;g=9
    for q,cc in((g+5,(22,20,52)),(g,c)):
        cv2.rectangle(im,(x0-q,y0+g),(x0-(0 if cc==c else -0),y1-g),cc,-1);cv2.rectangle(im,(x1,y0+g),(x1+q,y1-g),cc,-1);cv2.rectangle(im,(x0+g,y0-q),(x1-g,y0),cc,-1);cv2.rectangle(im,(x0+g,y1),(x1-g,y1+q),cc,-1)
    for a,b_ in((x0,y0),(x1-g,y0),(x0,y1-g),(x1-g,y1-g)):cv2.rectangle(im,(a,b_),(a+g,b_+g),c,-1)
def sotto(im,i,k):                             # battuta sul sottotipo: due righe sotto la carta
    a,b=SP_[i][4:6]
    for j,t in enumerate((a,b)):
        n=int((k-6-j*8)*1.6)
        if n>0:metti(im,scritta(DP,t[:n],7,1),0,1500+j*62,(255,255,255),x=540-scritta(DP,t,7,1).shape[1]//2)
def carta_grande(im,f,i):
    k=f-T[i];D=DD[i];c=C[i];dx=0;fine=(T[i+1] if i<3 else FI)
    dx=(1-back(k/IN))*1150 if i>0 else 0;f_=f-(fine-0);
    if f>=fine:dx=-io_((f-fine)/11.)*1250
    b0=0;q=k-IN;cur=None
    for n,d,t in D:
        if 0<=q<d:cur=(n,d,t,q);break
        q-=d
    if cur is None or f>=fine:im=incolla(im,c['im'],c['m'],CX+dx,CY,S,0);return im
    n,d,t,q=cur;z=S;bu=1-.50*min(1,q/5. if D[0][0]==n else 1);im=incolla(im,c['im'],c['m'],CX+dx,CY,S,0,buio=bu)
    b=c[n];zz=S*(1+.10*back(q/7.));p=c['im'][max(0,b[1]):b[3],max(0,b[0]):b[2]];w,h=int((b[2]-b[0])*zz),int((b[3]-b[1])*zz);p=cv2.resize(p,(w,h),interpolation=cv2.INTER_LINEAR);x=int(CX+((b[0]+b[2])/2-CW/2)*S-w/2);y=int(CY+((b[1]+b[3])/2-CH/2)*S-h/2);x=min(max(24,x),W-24-w)
    im=np.ascontiguousarray(im);im[y:y+h,x:x+w]=p;col=SP_[i][3];cornice(im,(x,y,x+w,y+h),col,q);so=n!='nome';etichetta(im,t,x+w/2,y-15,col,q)
    if n=='sub' or (n in('art','costo','eff')):
        ks=sum(d_[1] for d_ in D[:[d_[0] for d_ in D].index('sub')]);sotto(im,i,k-IN-ks)
    return im
def frame(f):
    i=max([j for j in range(4) if f>=T[j]] or [-1]) if f<FI else -1;im=fondo(i).copy()
    if i>=0 and f-T[i]<8:m=BG4<(f-T[i]+1)/9;g=fondo(i-1 if i else -1).copy();g[m]=im[m];im=g
    if FI<=f<FI+8:m=BG4<(f-FI+1)/9;g=fondo(3).copy();g[m]=im[m];im=g
    stelle(im,f)
    if f<A0+10:                                # apertura: ventaglio di quattro carte, poi la prima avanza
        q=io_((f-A0+14)/22.)
        for j in(3,2,1,0):
            a=back((f+9-j*4)/13.) if f>=0 else 0;an=(1.5-j)*9;cx,cy=540+(j-1.5)*150,1040+abs(j-1.5)*26;sc=.50
            if j==0:cx,cy,an,sc=cx+(CX-cx)*q,cy+(CY-cy)*q,an*(1-q),sc+(S-sc)*q
            else:cy+=q*1400
            if j==0:continue
            im=incolla(im,C[j]['im'],C[j]['m'],cx,cy+(1-a)*300,sc*(.8+.2*a),an)
        j=0;a=back((f+9)/13.);im=incolla(im,C[0]['im'],C[0]['m'],540-225+(CX-540+225)*q,1079+(CY-1079)*q+(1-a)*300,(.50+(S-.50)*q)*(.8+.2*a),13.5*(1-q)) if f<A0 or q<1 else incolla(im,C[0]['im'],C[0]['m'],CX,CY,S)
        im=np.ascontiguousarray(im)
        if f<A0-10:metti(im,scritta(GL,'FOUR KINDS',13,1),540,370,(255,255,255));metti(im,scritta(GL,'OF SPELLS',13,1),540,470,TA.TEAL)
    elif f<FI+12:
        if i>0 and f-T[i]<11 and T[i]>A0+10:im=carta_grande(im,f,i-1)
        im=carta_grande(im,f,i if i>=0 else 3)
        if i>=0:
            D=DD[i];ka=T[i]+IN;
            for n,d,_ in D:
                if n=='art':im=np.ascontiguousarray(im);scintille(im,f,i,ka)
                ka+=d
    if f>=FI+4:                                # tutte e quattro, e la domanda
        k=f-FI-4;im=np.ascontiguousarray(im)
        for j in range(4):
            a=back((k-j*4)/12.)
            if k-j*4>0:
                x,y=(315,765)[j%2],(812,1384)[j//2];im=np.ascontiguousarray(incolla(im,C[j]['im'],C[j]['m'],x,y+(1-a)*500,.375 if 0 else 392/CW,0));m=scritta(GL,SP_[j][2],6,1);yt=int(y+CH*345/CW/2+(1-a)*500)
        if k>16:metti(im,scritta(GL,"WHAT'S YOUR",12,1),540,322,(255,255,255));metti(im,scritta(GL,'STYLE?',15,1),540,412,TA.TEAL)
    im=np.ascontiguousarray(im);logo(im,176);return im
# ---------- apertura: una carta per tipo di ITEM, poi zoom sulla Spell che si apre nel ventaglio
PZT='/tmp/ce/zip/Carte_Equipaggiamento/'
def intera(f):
    o='/tmp/it/'+os.path.basename(f)[:-4]+'.png'
    if not os.path.exists(o):os.makedirs('/tmp/it',exist_ok=True);subprocess.run(['pdftoppm','-r','514','-png','-singlefile',f,o[:-4]])
    return taglia(cv2.imread(o)[...,::-1])
_px=cv2.imread('/home/claude/dreamspace-sito/public/img/marsylvania/carte/pixel-dreamspace-assistant.webp')[...,::-1];_px=cv2.resize(_px,(CW,int(_px.shape[0]*CW/_px.shape[1])),interpolation=cv2.INTER_CUBIC);_d=(_px.shape[0]-CH);_px=_px[:CH] if _d>=0 else cv2.copyMakeBorder(_px,0,-_d,0,0,cv2.BORDER_REPLICATE)
TI=[('WEAPON',intera(PZT+'Armi/Blessed_Blade.pdf'),212,840),('ARMOR',intera(PZT+'Armature/Alliance_Armor.pdf'),540,840),('ALLY',_px,868,840),('OTHER',intera(PZT+'Altro/Full-Energy_Drink.pdf'),376,1334),('SPELL',C[0]['im'],704,1334)]
SI=292/CW;Z0,Z1,AP,AP1=92,114,122,140;SALTO=16;NT=AP1+N-SALTO            # zoom, pausa, apertura a ventaglio; poi il montaggio dal fotogramma SALTO
rn=np.random.default_rng(3);SC=[(rn.uniform(0,6.28),rn.uniform(22,62),rn.integers(9,20)) for _ in range(70)]
@lru_cache(2)
def cielo(q):
    im=fondo(-1).copy();stelle(im,q*12);im[270:600,930:1060]=TA.BG;return im   # niente stelle addosso al titolo
def apertura(f):
    z=io_((f-Z0)/(Z1-Z0));zo=z*(1-io_((f-AP)/(AP1-AP)));im=cielo(f//12);bz=1+.45*zo
    if zo>0:im=cv2.warpAffine(im,np.float32([[bz,0,540*(1-bz)],[0,bz,CY*(1-bz)]]),(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REFLECT)
    a0=fondo(0);al_=zo*.9;m=BG4<al_;im=im.copy();im[m&(a0!=np.array(TA.BG)).any(-1)]=a0[m&(a0!=np.array(TA.BG)).any(-1)]
    sx,sy=TI[4][2:];k=S/SI;cam=1+(k-1)*z;fx,fy=540+(sx-540)*(1-z),0
    X=lambda x:sx+(540-sx)*z+(x-sx)*cam*(1+.5*z);Y=lambda y:sy+(CY-sy)*z+(y-sy)*cam*(1+.5*z)
    if f<AP:
        for j,(t,a,x,y) in enumerate(TI):
            q=f+10-j*9
            if q<=0:continue
            e=back(q/13.);im=incolla(im,a,C[0]['m'],X(x),Y(y)+(1-e)*260*(0 if z else 1),SI*cam*(.7+.3*e),(1-e)*(-14 if j%2 else 14),buio=1 if j==4 else 1-.55*min(1,max(0,(f-Z0+12)/10.)))
            if q>7 and z<.35:
                im=np.ascontiguousarray(im);m=scritta(GL,t,5,1);hh=min(1,(q-7)/5.);c=(TA.TEAL if j==4 and f>Z0-14 else (255,255,255));yy=int(Y(y)+CH*SI*cam/2+20+(1-hh)*18);metti(im,m,X(x),yy,c)
        if Z0-14<=f<Z0+2:                                                  # la Spell viene scelta: cornice
            im=np.ascontiguousarray(im);w,h=int(CW*SI),int(CH*SI);cornice(im,(sx-w//2,sy-h//2,sx+w//2,sy+h//2),TA.TEAL,f-Z0+14)
    else:                                                                  # la carta si apre nelle quattro del ventaglio
        for j in(3,2,1,0):
            q=back((f-AP-j*1.2)/(AP1-AP-5.));im=incolla(im,C[j]['im'],C[j]['m'],540+(j-1.5)*150*q,CY+(1040+abs(j-1.5)*26-CY)*q,S+(.5-S)*q,(1.5-j)*9*q)
        im=np.ascontiguousarray(im)
        for i,(a,v,l) in enumerate(SC):
            q=f-AP
            if q<l:
                rr=330+v*q*(1-q/l*.4);x,y=int(540+np.cos(a)*rr)//9*9,int(CY+np.sin(a)*rr*1.2)//9*9;g=9 if q<l*.6 else 5
                if 0<x<W-20 and 0<y<H-20:cv2.rectangle(im,(x,y),(x+g-1,y+g-1),[SP_[i%4][3],(255,255,255)][i%5==0],-1)
    im=np.ascontiguousarray(im)
    def svela(im,v,fn):                                                    # titoli e logo entrano ed escono a retino, sul posto
        if v<=0:return im
        g=im.copy();fn(g)
        if v>=1:return g
        m=BG4<v;im[m]=g[m];return im
    def t1(g):
        metti(g,scritta(GL,'GAME ITEMS',13,1),540,312,(255,255,255))
        for i,t in enumerate(('THE ARSENAL OF','YOUR DREAMSPACER')):metti(g,scritta(DP,t,7,1),540,432+i*64,TA.TEAL)
    def t2(g):metti(g,scritta(GL,'FOUR KINDS',13,1),540,370,(255,255,255));metti(g,scritta(GL,'OF SPELLS',13,1),540,470,TA.TEAL)
    im=svela(im,1-(f-Z0+4)/7.,t1);im=svela(im,(f-AP-7)/8.,t2);im=svela(im,1-(f-Z0+2)/6. if f<AP else (f-AP-4)/8.,lambda g:logo(g,176));return im
monta=frame
def frame(f):return apertura(f) if f<AP1 else monta(f-AP1+SALTO)
if __name__=='__main__':
    print('tempi',T,FI,N,'totale',NT)
    if _c[0]=='t':
        F_=[int(x) for x in _c[1].split(',')];k=int(_c[3]);fr=[cv2.resize(frame(i),None,fx=float(_c[2]),fy=float(_c[2]),interpolation=cv2.INTER_AREA) for i in F_]
        while len(fr)%k:fr.append(np.zeros_like(fr[0]))
        cv2.imwrite('/tmp/sp/t.png',np.concatenate([np.concatenate(fr[i:i+k],1) for i in range(0,len(fr),k)])[...,::-1]);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',_c[3]],stdin=subprocess.PIPE)
    for f in range(int(_c[1]),int(_c[2])):p.stdin.write(frame(f).astype(np.uint8).tobytes())
    p.stdin.close();sys.exit(p.wait())
