# Standee fotorealistico su sfondo trasparente, per la scena nello spazio
import sys,os;sys.path.insert(0,'/tmp/bl');A_=sys.argv[1:]
from scena2 import *
tav.hide_render=True;sc.view_settings.exposure=1.05;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
ambiente(205,.34)
luce(-210,-330,200,190,560,(1,.93,.84),(0,0,34));luce(200,-300,120,200,170,(.84,.88,1),(0,0,34));luce(200,200,130,120,420,(.46,.50,1),(0,0,36));luce(-210,190,120,120,380,(1,.48,.20),(0,0,36))
E=standee(0,0,0,1.)
W,H,SP=int(A_[0]),int(A_[1]),int(A_[2]);NS=64
for f in ([int(x) for x in A_[3].split(',')] if len(A_)>3 else range(NS)):
    out=f'/tmp/bl/v2/sp/{W}_{f:03d}.png'
    if os.path.exists(out):continue
    t=f/(NS-1);E.rotation_euler=(0,0,math.radians(-8-44*(1-t)**2.4));camera((2.5,0,29),208,12,0,60);rendi(out,W,H,SP);print('F',f,flush=True)
