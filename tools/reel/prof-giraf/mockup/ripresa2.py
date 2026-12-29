import sys,time,json,os;sys.path.insert(0,'/tmp/bl');A_=sys.argv[1:]
from scena2 import *
from bpy_extras.object_utils import world_to_camera_view as wc
ambiente(205,.80);fondale(40,.8);T0_=(-30,60,0);sole(-86,40,3.7,ang=2.7,t=T0_,foglie=False,telaio=False,col=(1,.91,.80));griglia(-86,40,T0_,passo=80,barra=22,rot=24,x=(-480,20))
a_=5.;SX,SY=0,48;scheda(SX,SY,a_);standee(50,-92,-12,1.25)
def art():
    o=[];w=math.radians(a_)
    for px,py in((91,196),(905,196),(905,672),(91,672)):
        x=(px/1871-.5)*200;y=(.5-py/1344)*143.7;p=Vector((SX+x*math.cos(w)-y*math.sin(w),SY+x*math.sin(w)+y*math.cos(w),2.2))*S
        q=wc(sc,CO,p);o.append((q.x*sc.render.resolution_x,(1-q.y)*sc.render.resolution_y))
    return o
DF=220.
NL,NA=54,82        # deriva lenta fino a NL, poi il tuffo dentro l'illustrazione
AX,AY=312,409        # punto di arrivo, in pixel della scheda (Prof Giraf stampato)
def posa(f):
    w=math.radians(a_);px=(AX/1871-.5)*200;py=(.5-AY/1344)*143.7;fx,fy=SX+px*math.cos(w)-py*math.sin(w),SY+px*math.sin(w)+py*math.cos(w)
    d=f/NL;a=(2,2-2*d,8,800-46*d,50+3*d,-8+6*d)
    u=max(0,(f-NL+10)/(NA-1-NL+10));e=u*u*u*(u*(6*u-15)+10)
    b=(fx,fy,2.2,DF,89,a_)
    k=[p+(q-p)*e for p,q in zip(a,b)];k[3]=a[3]*(b[3]/a[3])**(e)
    m=1-(1-e)**2.2                # prima si allinea, poi si avvicina
    k[0]=a[0]+(b[0]-a[0])*m;k[1]=a[1]+(b[1]-a[1])*m
    camera(tuple(k[:3]),k[3],k[4],k[5],50,(28*(1-m)+fx*m,-60*(1-m)+fy*m,16*(1-m)+1.8*m),7.1+6*e,0)
if A_[0]=='arco':      # fotogrammi a passo 2, poi interpolati
    W,H,SP=int(A_[1]),int(A_[2]),int(A_[3]);L=list(range(NA))
    if len(A_)>4:L=[int(q) for q in A_[4].split(',')]
    for f in L:
        out=f'/tmp/bl/v2/arco/{W}_{f:03d}.png'
        if os.path.exists(out):continue
        posa(f);rendi(out,W,H,SP);print('F',f,flush=True)
if A_[0]=='fermo':     # largo ad alta qualita' + primo piano dell'illustrazione
    posa(NA-1);sc.render.resolution_x,sc.render.resolution_y=1080,1920;bpy.context.view_layer.update();J={'largo':art()}
    t=time.time();rendi('/tmp/bl/largo.png',1080,1920,int(A_[1]));print('T',time.time()-t,flush=True)
    w=math.radians(a_);x=(498/1871-.5)*200;y=(.5-434/1344)*143.7;camera((SX+x,SY+y,2),300,42,-3,60,(SX+x,SY+y,2),9);sc.render.resolution_x,sc.render.resolution_y=1700,1300;bpy.context.view_layer.update();J['vicino']=art();json.dump(J,open('/tmp/bl/art.json','w'))
    rendi('/tmp/bl/vicino.png',1700,1300,int(A_[1]));print('T',time.time()-t,flush=True)

if A_[0]=='angoli':
    sc.render.resolution_x,sc.render.resolution_y=1080,1920;J=[]
    for f in range(NA):posa(f);bpy.context.view_layer.update();J.append(art())
    json.dump(J,open('/tmp/bl/v2/angoli.json','w'));print('ANG',J[0],J[-1],J[-1][1][0]-J[-1][0][0])
