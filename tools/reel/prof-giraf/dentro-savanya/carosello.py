import sys;sys.path[:0]=['/tmp/bl','/tmp/tv','/tmp/pg']
from tavolo_vero import *
os_=__import__('os');os_.chdir('/tmp/bl')
CHI=np.clip(255*(np.arange(256)/255.)**.86,0,255).astype(np.uint8);W_=(255,255,255)
P=[('PROF GIRAF',16,ARA,'SPELLCASTER FROM SAVANYA'),('CHARACTER SHEET',11,W_,None),('STANDEE',13,W_,None),('STARTING ITEM',12,W_,None),('HIS STORY',13,W_,'READ IT FOR FREE ON DREAMSPACELTD.COM')]
for i,(t,k,c,s) in enumerate(P,1):
    a=cv2.LUT(cv2.imread(f's{i}_1080.png')[...,::-1],CHI);a=cv2.addWeighted(a,1.25,cv2.GaussianBlur(a,(0,0),1.3),-.25,0)
    # ombra morbida in alto, per far leggere logo e titolo
    y=np.arange(1350);g=1-.42*np.clip(1-y/330.,0,1)**1.2
    if s:g*=1-.40*np.clip((y-1130)/220.,0,1)
    a=(a*g[:,None,None]).astype(np.uint8).copy()
    logo(a,58);testo(a,GL,t,142,k,c)
    if s:testo(a,DP,s,1262,7 if i==1 else 6,W_)
    cv2.imwrite(f'Prof_Giraf_Carosello_{i}.png',a[...,::-1])
