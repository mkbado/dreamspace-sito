import random
from PIL import Image, ImageDraw
random.seed(7)
W,H=1223,473; U=16
OUT=(255,241,245); SQ=(246,208,222); GAP=(250,226,235); IN=(244,203,218)
im=Image.new('RGB',(W,H),OUT); d=ImageDraw.Draw(im)
ix0,iy0,ix1,iy1=6*U+4,5*U+5,W-6*U-4,H-5*U-5   # riquadro interno
d.rectangle((ix0,iy0,ix1,iy1),fill=IN)
for gy in range(0,H//U+1):
    for gx in range(0,W//U+1):
        x0,y0=gx*U+3,gy*U+5
        cx,cy=x0+U/2,y0+U/2
        dx=max(ix0-cx,cx-ix1,0); dy=max(iy0-cy,cy-iy1,0)
        dist=max(dx,dy)/U
        if dist==0: continue
        p=max(0,1-dist/5.2)**1.3
        if random.random()<p:
            d.rectangle((x0,y0,x0+U-2,y0+U-2),fill=SQ)
# righe di griglia leggere dentro il riquadro, come nelle illustrazioni di Giraf
for gy in range(iy0,iy1,U): d.line((ix0,gy,ix1,gy),fill=(246,210,224))
# scintille
def plus(x,y,c,s=6):
    d.rectangle((x-s//2,y-s*3//2,x+s//2-1,y+s*3//2-1),fill=c); d.rectangle((x-s*3//2,y-s//2,x+s*3//2-1,y+s//2-1),fill=c)
for x,y,c,s in [(150,180,(190,84,120),6),(1020,150,(176,140,230),8),(1080,330,(240,150,80),5),(210,330,(240,190,90),5),(940,390,(190,84,120),5)]:
    plus(x,y,c,s)
rob=Image.open('soldato_impero_native.png'); S=4
rb=rob.resize((rob.width*S,rob.height*S),Image.NEAREST)
bb=rob.getbbox(); 
x=(W-(bb[2]-bb[0])*S)//2-bb[0]*S; y=H-12-bb[3]*S
# ombra a pixel
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
cx=x+(bb[0]+bb[2])/2*S - 30; base=y+bb[3]*S-4
for j in range(-2,3):
    for i in range(-46,47):
        r=(i/46)**2+(j/2.4)**2
        if r>1 or (r>.5 and (i+j)%2): continue
        sd.rectangle((cx+i*S,base+j*S,cx+i*S+S-1,base+j*S+S-1),fill=(90,30,60,90))
im=im.convert('RGBA'); im.alpha_composite(sh); im.alpha_composite(rb,(x,y))
im.convert('RGB').save('soldato.webp',quality=92,method=6); im.convert('RGB').save('soldato_banner.png')
