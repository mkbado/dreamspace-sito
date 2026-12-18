import sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/claude/dreamspace-sito/tools')
from pixelfont import mask
R='/home/claude/dreamspace-sito/public/img/'
SKY=(20,18,58); CREAM=(250,243,229); GOLD=(246,196,83); TEAL=(48,196,182); OUTL=(10,8,35)
def stars(im,y0,y1,seed,n):
    random.seed(seed); d=ImageDraw.Draw(im)
    for _ in range(n):
        x=random.randrange(8,1016); y=random.randrange(y0,y1)
        c=random.choices([CREAM,TEAL,GOLD],[6,2,2])[0]; s=random.choice([3,4,4,5,6,7])
        d.rectangle((x,y,x+s-1,y+s-1),fill=c)
def text(im,t,unit,y,col):
    m=mask(t,unit); x=(im.width-m.width)//2
    im.paste(Image.new('RGB',m.size,col),(x,y),m); return m.width
def build(lang,out):
    g=Image.open(R+'racconti/giraf/copertina.webp').convert('RGB')
    im=Image.new('RGB',(1024,1536),SKY)
    im.paste(g.crop((0,0,1024,175)),(0,0))      # intestazione «Racconti della Dreamspace Ltd» come nel capitolo 1
    if lang=='en': im.paste(Image.open(R+'racconti/giraf/copertina-en.webp').convert('RGB').crop((0,0,1024,175)),(0,0))
    stars(im,180,1536,11,105)
    L1='LORD CARAMEL'
    L2,L3=(("E L'ULTIMO MOLO",'DI CANDYLOON') if lang=='it' else ('AND THE LAST DOCK','OF CANDYLOON'))
    d=ImageDraw.Draw(im)
    # ripulisce le stelle dietro i titoli
    d.rectangle((0,200,1024,530),fill=SKY); stars(im,200,530,5,20)
    w1=text(im,L1,9,220,CREAM); w2=text(im,L2,7,347,GOLD); w3=text(im,L3,7,445,GOLD)
    print(lang,'larghezze',w1,w2,w3)
    # riquadro con il paesaggio di Candyloon
    d.rectangle((32,848,990,1165),fill=SKY)
    sc=Image.open(R+'marsylvania/scena-lord-caramel.webp').convert('RGB')  # 768x512
    bw,bh=959,318; crop_h=round(768*bh/bw)
    sc=sc.crop((0,95,768,95+crop_h)).resize((bw,bh),Image.NEAREST)
    im.paste(sc,(32,848))
    for k in range(5): d.rectangle((27+k,843+k,995-k,1170-k),outline=OUTL)
    # Lord Caramel davanti al riquadro, pixel ×6 come Prof Giraf
    sp=Image.open(R+'marsylvania/sprite-lord-caramel.webp').convert('RGBA')
    nat=sp.resize((sp.width//8,sp.height//8),Image.NEAREST)
    big=nat.resize((nat.width*6,nat.height*6),Image.NEAREST)
    bb=big.getbbox(); x=300-(bb[0]+bb[2])//2+60; y=1252-bb[3]
    # ombra
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh); cx=x+(bb[0]+bb[2])//2; base=1250
    for j in range(-2,3):
        for i in range(-34,35):
            r=(i/34)**2+(j/2.3)**2
            if r>1 or (r>.5 and (i+j)%2): continue
            sd.rectangle((cx+i*6,base+j*6,cx+i*6+5,base+j*6+5),fill=(4,2,20,150))
    im=im.convert('RGBA'); im.alpha_composite(sh); im.alpha_composite(big,(x,y)); im=im.convert('RGB')
    text(im,'CANDYLOON',3,1395,GOLD)
    im.save(out,quality=92,method=6); im.save(out.replace('.webp','.png'))
build('it','copertina.webp'); build('en','copertina-en.webp')
