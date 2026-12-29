# finitura fotografica: nitidezza, vignettatura lieve, grana
import cv2,numpy as np,sys,os
NM={'1':'Prof_Giraf_Mockup_1_Set','2':'Prof_Giraf_Mockup_2_Scheda','3':'Prof_Giraf_Mockup_3_Standee','4':'Prof_Giraf_Mockup_4_Savanya_Dart','5':'Prof_Giraf_Mockup_5_Racconto'}
def finisci(a,g=1.7,seme=1):
    h,w=a.shape[:2];a=a.astype(np.float32);a=a*1.35-cv2.GaussianBlur(a,(0,0),1.1)*.35;y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j];a*=(1-.07*np.clip(x*x+y*y,0,2)**1.3)[...,None]
    n=cv2.GaussianBlur(np.random.default_rng(seme).normal(size=(h,w)).astype(np.float32),(0,0),.6);return np.clip(a+n[...,None]*g*1.6,0,255).astype(np.uint8)
if __name__=='__main__':
    for q in sys.argv[1:]:cv2.imwrite(f'/tmp/bl/{NM[q]}.png',finisci(cv2.imread(f'/tmp/bl/v2/s{q}_1080.png')))
