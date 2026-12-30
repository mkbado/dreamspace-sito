# Standee fotorealistico su sfondo trasparente, per la scena nello spazio
import sys,os;sys.path.insert(0,'/tmp/cl');A_=sys.argv[1:]
from scena2 import *
tav.hide_render=True;sc.view_settings.exposure=.75;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
ambiente(205,1.0);luce(-260,-330,300,170,620,(1,.95,.86),(0,0,34));luce(230,-260,140,220,190,(1,.90,.80),(0,0,34));luce(0,240,240,200,300,(.86,.74,1),(0,0,36))
E=standee(0,0,0,1.)
W,H,SP=int(A_[0]),int(A_[1]),int(A_[2]);NS=7
for f in ([int(x) for x in A_[3].split(',')] if len(A_)>3 else range(NS)):
    out=f'/tmp/cl/v2/gi/{W}_{f:03d}.png'
    if os.path.exists(out):continue
    E.rotation_euler=(0,0,math.radians(-3.5*f));camera((2.5,0,29),208,12,0,60);rendi(out,W,H,SP);print('F',f,flush=True)
