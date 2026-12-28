import sys,time;sys.path.insert(0,'/tmp/bl')
from scena import *
q=sys.argv[-4];W,H,SP=int(sys.argv[-3]),int(sys.argv[-2]),int(sys.argv[-1])
ROT=40
def luci(k=1.):
    ambiente(205,.95);fondale(ROT,.42);luce(-360,300,380,240,250*k,(1,.92,.82),(0,0,0));luce(-190,-520,300,300,215*k,(1,.97,.93),(0,0,20));luce(60,430,240,160,70*k,(1,.86,.70),(0,0,20))
def ceppo(x,y,ang,w=78,d=24,h=11):
    m=mat('noce',(58,34,22),ro=.38);return lastra('ceppo',w,d,h,2.5,m,m,x,y,0,ang,0,.8)
if q=='1':
    luci();scheda(0,56,2);carta(-55,-82,6);standee(45,-76,-8,1.12);camera((0,-2,6),760,40,-4,60,(30,-60,18),6.3)
def lucib():
    ambiente(205,.8);fondale(150,.55);luce(-330,-160,300,220,260,(1,.94,.86),(0,0,30));luce(240,-380,240,260,300,(1,.97,.93),(0,0,40));luce(-60,420,300,130,45,(1,.84,.66),(0,0,40))
if q=='2':
    luci();scheda(0,-4,-4);standee(48,128,-12,1.1);camera((0,20,6),795,46,3,60,(0,-14,0),5)
if q=='3':
    lucib();scheda(-36,150,8);standee(0,0,-10,1.);camera((0,2,29),315,17,-3,60,(0,0,30),4.)
if q=='4':
    lucib();ceppo(0,0,-7,78,24,7);carta(0,3.5,-7,48.2,80);scheda(40,180,6);camera((0,2,48),440,17,2,60,(0,0,48),3.8)
if q=='5':
    luci();cv=mat('cov',img=T+'cover.png',ro=.5);pg=mat('pag',(236,228,210),ro=.9)
    # libretto: blocco pagine e copertina
    a=-9;lastra('pagine',117,177,7,.6,pg,pg,-27,38,.5,a,0,.1);lastra('dietro',120,180,.5,.8,cv,mat('c2',(22,20,58),ro=.4),-27,38,0,a,0,.1);lastra('davanti',120,180,.5,.8,cv,mat('c3',(22,20,58),ro=.4),-27,38,7.6,a,0,.1)
    standee(58,-58,-10,1.12);camera((4,14,6),700,42,-3,60,(20,0,10),6.3)
t=time.time();rendi(f'/tmp/bl/s{q}_{W}.png',W,H,SP);print('TEMPO',q,time.time()-t)
