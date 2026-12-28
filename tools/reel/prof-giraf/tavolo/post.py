import sys;_b=sys.argv[1:];sys.argv=sys.argv[:1]
from tavolo_vero import *
salva=lambda im,n:cv2.imwrite(n,im[...,::-1])
# ---------- 1: i tre pezzi sul tavolo
C=camera(0,-8,14,590,40,-3);im=tavolo(C,170)
pezzo(im,C,'scheda',0,52,200,143.7,1.5,1.8,3.5)
pezzo(im,C,'spada',-53,-84,63,88,5,.5,3.2)
standee_(im,C,47,-88,72,-7,ss=4)
im=luce_calda(im,.5,.52)[285:1635].copy()
logo(im,52,1.15);testo(im,GL,'PROF GIRAF',158,14,WHITE);salva(im,'Prof_Giraf_Post_1.png')
# ---------- 2: il libro
nuova('cover',np.dstack([X.op(X.P+'racconti/giraf/copertina-en.webp','RGB'),np.full((1536,1024),255,np.uint8)]))
C=camera(4,0,62,500,8,24);im=np.empty((1920,1080,3),np.uint8);pianeta(im,C);im=cv2.GaussianBlur(im,(0,0),2.2);lastra(im,C,'terrazza',0,-10,-29,400,580,0,26,76,(92,44,84),om=False)
mini(im,C,50,-30,-2.8,alt=74,yaw=18,suolo=-3.,ss=3)
a=86;lastra(im,C,'cover',-28,10,-3+63*np.sin(np.radians(a)),84,126,14,9,.6,(236,226,206),gx=a)
mini(im,C,50,-30,-2.8,alt=74,yaw=18,suolo=-3.,ss=4,ombra=False)
im=im[285:1635].copy();sfuma(im,0,430,True,VIO,150,1.4);sfuma(im,1080,1350,False,VIO,190,2.4)
logo(im,52,1.15);testo(im,GL,'EVERY DREAMSPACER',156,8,WHITE);testo(im,GL,'HAS A STORY',222,12,ARA)
testo(im,DP,'READ IT FOR FREE ON',1198,5,WHITE);testo(im,DP,'DREAMSPACELTD.COM',1254,7,TEAL);salva(im,'Prof_Giraf_Post_2.png')
