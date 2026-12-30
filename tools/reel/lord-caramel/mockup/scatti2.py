import sys,time;sys.path.insert(0,'/tmp/cl')
q,W,H,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
from scena2 import *
q,W,H,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
import scena2 as Z_
Z_.PIEGA=q in '24'                     # primi piani: foglio sollevato e piu' curvo
def base(az=-48,el=42,f=3.7,amb=.80,t=(0,0,0),**k):
    ambiente(205,amb);fondale(40,.8);sole(az,el,f,ang=2.7,t=t,foglie=False,telaio=False,col=(1,.91,.80));griglia(az,el,t,**{**dict(barra=22,passo=80,x=(-420,-30)),**k})
if q=='1':base(-86,40,t=(-30,60,0),rot=24,x=(-480,20));scheda(0,54,9);carta(-52,-80,-11);standee(48,-76,-12,1.2);camera((0,-4,6),745,50,0,60,(0,-10,10),6.)
if q=='2':base(t=(-20,40,0));inclina(scheda(0,0,-20,16),5,-4);camera((3,-2,8),880,66,0,60,(0,0,14),7.)
if q=='3':base(-112,38,f=3.9,t=(-20,20,0),rot=30,passo=74,barra=20,x=(-320,320),y=(20,420));standee(0,0,-8,1.);camera((3,4,28),300,20,-4,60,(0,0,28),4.5)
if q=='4':base(t=(-20,20,0),passo=66,barra=18,x=(-420,0));inclina(carta(0,0,-16,14),7,-5);camera((2,-2,8),365,64,0,60,(0,0,12),7.)
if q=='5':base(t=(-20,40,0));libretto(0,0,-14);camera((4,0,4),640,60,0,60,(0,0,6),7.)
t=time.time();rendi(f'/tmp/cl/v2/s{q}_{W}.png',W,H,SP);print('TEMPO',q,time.time()-t)
