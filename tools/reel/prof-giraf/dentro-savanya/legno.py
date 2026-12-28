import numpy as np,cv2
r=np.random.default_rng(11);PM=6;W,H=760*PM,560*PM      # 760x560 mm
def n(sx,sy,a=1.,s=None):
    m=r.standard_normal((max(4,int(H/sy)+3),max(4,int(W/sx)+3))).astype(np.float32);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC);return m/m.std()*a
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);yy/=PM;xx/=PM
L=np.zeros((H,W),np.float32);ton=np.zeros((H,W),np.float32);giunto=np.zeros((H,W),np.float32)
y0=0
while y0<560:                      # assi larghe, ognuna un taglio diverso del tronco
    w=float(r.uniform(120,165));a,b=int(y0*PM),int(min(560,y0+w)*PM);Y=yy[a:b]-y0-w*r.uniform(.25,.75);X=xx[a:b]
    d=r.uniform(8,26);slope=r.uniform(-.035,.035);wob=n(520,120,5.)[a:b]+n(150,46,1.5)[a:b]+n(46,20,.35)[a:b]
    z=d+slope*(X-380)+7*np.sin(X/r.uniform(170,260)+r.uniform(0,6));R=np.sqrt((Y+wob)**2+z**2*r.uniform(1.5,3.))
    p=R/r.uniform(4.2,5.6)+n(260,60,.10)[a:b];f=p-np.floor(p);an=np.where(f<.86,(f/.86)**2.4,1-((f-.86)/.14))   # legno primaverile chiaro -> riga scura
    L[a:b]=an*(.75+.25*np.sin(np.floor(p)*2.4+1));ton[a:b]=r.uniform(-.10,.10)
    e=np.minimum(np.arange(b-a),np.arange(b-a)[::-1])[:,None]/PM;giunto[a:b]=np.exp(-(e/.55)**2)
    y0+=w
fib=cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),sigmaX=26,sigmaY=.8);fib/=fib.std()
fib2=cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),sigmaX=90,sigmaY=2.4);fib2/=fib2.std()
por=cv2.GaussianBlur((r.random((H,W))>.9985).astype(np.float32),(0,0),sigmaX=9,sigmaY=.75);por=np.clip(por/.012,0,1)*(.35+.65*L)
v=np.clip(.62-.36*L+ton+.050*fib+.055*fib2+n(420,160,.045)-.26*por,0,1)[...,None]
c0,c1,c2=[np.array(q,np.float32) for q in((44,24,14),(118,72,42),(186,130,84))]          # noce
col=np.where(v<.5,c0+(c1-c0)*v*2,c1+(c2-c1)*(v-.5)*2);col*=(1-.80*giunto)[...,None]
cv2.imwrite('legno_c.png',np.clip(col,0,255).astype(np.uint8)[...,::-1])
h=np.clip(.62-.10*L+.030*fib-.34*por-.6*giunto,0,1);cv2.imwrite('legno_h.png',(h*255).astype(np.uint8))
ro=np.clip(.36+.10*L+.02*fib+.18*por+n(200,140,.028)+.2*giunto,0,1);cv2.imwrite('legno_r.png',(ro*255).astype(np.uint8))
cv2.imwrite('leg_s.jpg',cv2.resize(col[...,::-1],(1140,840),interpolation=cv2.INTER_AREA))
