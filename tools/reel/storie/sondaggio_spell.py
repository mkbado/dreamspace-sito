# Storia: quattro tipi di spell, con lo spazio libero (y 1030-1620) per lo sticker sondaggio. Uscita in /tmp/sp
import sys;sys.argv=['x'];sys.path.insert(0,'/home/claude/dreamspace-sito/tools/reel/magie')
import magie as M,cv2,numpy as np
from magie import *
im=np.empty((1920,1080,3),np.uint8);im[:]=TA.BG
for x,y,t,c in((232,112,'m',0),(822,152,'m',0),(126,262,'g',0),(985,232,'s',1),(60,560,'s',0),(1024,1010,'m',1),(52,1120,'m',0),(1030,1390,'s',0),(48,1560,'s',1),(302,1730,'g',0),(760,1700,'s',0),(900,1800,'m',1),(543,1822,'m',0)):TA.R.stella(im,x,y,t,4 if t=='g' else 3,TA.TEAL if c else (255,255,255))
logo(im,176);metti(im,scritta(GL,"WHAT'S YOUR",12,1),540,312,(255,255,255));metti(im,scritta(GL,'STYLE?',15,1),540,402,TA.TEAL)
w=250
for j in range(4):
    x=540+(j-1.5)*262;im=np.ascontiguousarray(incolla(im,C[j]['im'],C[j]['m'],x,718,w/CW,0))
    m=scritta(GL,SP_[j][2],5,1);metti(im,m,x,918,SP_[j][3])
cv2.imwrite('/tmp/sp/Storia_Sondaggio_Spell.png',im[...,::-1])
