import re
from PIL import Image
s=open('/mnt/user-data/uploads/2a222e86-Soldato_dell_Alleanza.svg').read()
px=re.findall(r'<rect x="(\d+)" y="(\d+)" width="1" height="1" fill="(#[0-9A-Fa-f]{6})"',s)
W,H=112,100
MAP={'#2C354D':'#2A2130','#404973':'#4B4655','#686F99':'#7A7380','#D4F0C8':'#D2603F','#5CF0E2':'#FFB347','#20B8AC':'#E0442E'}
g={}
for x,y,f in px: g[(int(x),int(y))]=MAP[f.upper()]
O='#2A2130'; DARK='#4B4655'; MID='#7A7380'; PLATE='#D2603F'; PLATE_HI='#F08A5D'
# luce sulle placche: bordo superiore-sinistro più chiaro
for (x,y),c in list(g.items()):
    if c==PLATE and g.get((x,y-1)) not in (PLATE,PLATE_HI) and g.get((x,y-1)) is not None:
        g[(x,y)]=PLATE_HI
# faro sul petto (lente tonda)
cx,cy=50,34
lamp={}
for dy in range(-3,4):
    for dx in range(-3,4):
        r=dx*dx+dy*dy
        if r<=12:
            lamp[(cx+dx,cy+dy)]=O if r>6 else ('#FFF6D0' if r<=1 else '#FFD94A' if r<=3 else '#F2A81D')
g.update(lamp); g[(cx-1,cy-1)]='#FFFFFF'
# antenna sulla testa
for y in range(6,13): g[(66,y)]=O
g[(65,12)]=O; g[(67,12)]=O
for (x,y) in [(65,4),(66,4),(67,4),(65,5),(67,5),(65,6),(67,6),(66,3)]: g[(x,y)]=O
g[(66,5)]='#FF5A3C'
# baionetta sotto la canna
for x in range(84,108):
    t=108-x  # assottiglia verso la punta
    top=51; bot=54 if t>6 else 53 if t>3 else 52
    for y in range(top,bot+1):
        if (x,y) in g and x<92: continue
        g[(x,y)]='#E8E4EE' if y==top+1 and x<105 else '#B9B4C4'
    g[(x,top-1)]=O if (x,top-1) not in g or x>=94 else g[(x,top-1)]
    g[(x,bot+1)]=O if (x,bot+1) not in g or x>=92 else g[(x,bot+1)]
g[(108,52)]=O; g[(107,52)]='#B9B4C4'
# attacco della baionetta
for y in range(49,56): g[(84,y)]=O; g[(85,y)]=MID if 50<=y<=54 else O
im=Image.new('RGBA',(W,H),(0,0,0,0))
for (x,y),c in g.items():
    if 0<=x<W and 0<=y<H: im.putpixel((x,y),tuple(int(c[i:i+2],16) for i in (1,3,5))+(255,))
im.save('soldato_impero_native.png')
im.resize((W*6,H*6),Image.NEAREST).save('soldato_impero_x6.png')
# SVG come quello originale
rows=[]
for (x,y),c in sorted(g.items(), key=lambda k:(k[0][1],k[0][0])):
    if 0<=x<W and 0<=y<H: rows.append(f'  <rect x="{x}" y="{y}" width="1" height="1" fill="{c}"/>')
open('Soldato_dell_Impero_di_Ferro.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*10}" height="{H*10}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">\n'+'\n'.join(rows)+'\n</svg>\n')
