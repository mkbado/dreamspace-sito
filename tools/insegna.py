# Insegna pixel per l'intro: banner blu notte a gradini (come quello arancione), stellina turchese nella linguetta in alto,
# DREAMSPACE nelle lettere del logo e LTD più piccolo. Tutto su griglia: 1 unità = 1 pixel del logo.
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__)); from pixelfont import G
svg=open('public/img/logo-dreamspace.svg').read()
logo={}
for fill,body in re.findall(r'<g fill="(#\w+)">(.*?)</g>',svg,re.S):
    for x,y,w,h in re.findall(r'<rect x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"',body):
        x,y,w,h=map(int,(x,y,w,h))
        for yy in range(y,y+h):
            for xx in range(x,x+w): logo[(xx,yy)]=fill
star={(x,y):c for (x,y),c in logo.items() if x<10}
word={(x-11,y):c for (x,y),c in logo.items() if x>=11}
SW=9; WW=70
S=2  # mezze unità: tutto raddoppiato, così LTD può stare a metà grandezza
cells={}  # (x,y) in mezze unità -> colore
def put(x,y,c): cells[(x,y)]=c
# misure (in unità)
padx, pady = 6, 4
ltd = "LTD"
ltdw = sum(len(G[ch][0]) for ch in ltd) + (len(ltd)-1)   # in pixel del font, poi a metà
textw = WW + 2 + ltdw/2
bw = int(padx*2 + textw + .999); bh = 10 + pady*2
tabw, tabh = 19, 13
W = bw + 2; H = tabh + bh + 2
x0, y0 = 0, tabh       # corpo
tx0 = (bw - tabw)//2   # linguetta
shape=set()
def stepped_rect(x,y,w,h,top=True,bottom=True):
    for yy in range(y,y+h):
        for xx in range(x,x+w):
            dy_top = yy-y; dy_bot = y+h-1-yy; dx = min(xx-x, x+w-1-xx)
            cut = 0
            if top and dy_top < 2: cut = 2-dy_top
            if bottom and dy_bot < 2: cut = max(cut, 2-dy_bot)
            if dx >= cut: shape.add((xx,yy))
stepped_rect(x0,y0,bw,bh)
stepped_rect(tx0,0,tabw,tabh+2,bottom=False)
stepped_rect(tx0-9,tabh-4,tabw+18,6,bottom=False)
NAVY='#1a2050'; EDGE='#2ec4b6'; SHADOW='#0a0d24'
inside=lambda p: p in shape
for (x,y) in shape:
    edge = any((x+dx,y+dy) not in shape for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
    for a in range(S):
        for b in range(S): put(x*S+a,y*S+b, EDGE if edge else NAVY)
# ombra in basso a destra (1 unità)
for (x,y) in list(shape):
    for a in range(S):
        for b in range(S):
            p=((x+1)*S+a,(y+1)*S+b)
            if p not in cells: cells[p]=SHADOW
# stellina nella linguetta
sx = tx0 + (tabw-SW)//2; sy = 2
for (x,y),c in star.items():
    for a in range(S):
        for b in range(S): put((sx+x)*S+a,(sy+y)*S+b,'#2ec4b6')
# DREAMSPACE
wx = x0 + (bw - textw)/2; wy = y0 + pady
for (x,y),c in word.items():
    for a in range(S):
        for b in range(S): put(int((wx+x)*S)+a,(wy+y)*S+b,'#FAF3E5')
# LTD a metà grandezza, allineato in basso
lx = int((wx + WW + 2)*S); ly = (wy+10)*S - 10
for ch in ltd:
    g=G[ch]
    for r,row in enumerate(g):
        for c,v in enumerate(row):
            if v=='#': put(lx+c, ly+r, '#FAF3E5')
    lx += len(g[0]) + 1
# SVG: righe compresse per colore
Wp, Hp = (W)*S, (H)*S
out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wp} {Hp}" width="{Wp*6}" height="{Hp*6}" shape-rendering="crispEdges">']
from collections import defaultdict
bycol=defaultdict(list)
for y in range(Hp):
    x=0
    while x<Wp:
        c=cells.get((x,y))
        if c is None: x+=1; continue
        x1=x
        while x1<Wp and cells.get((x1,y))==c: x1+=1
        bycol[c].append(f'<rect x="{x}" y="{y}" width="{x1-x}" height="1"/>'); x=x1
for c in [SHADOW,EDGE,NAVY,'#2ec4b6','#FAF3E5']:
    if bycol.get(c): out.append(f'<g fill="{c}">'+''.join(bycol[c])+'</g>')
out.append('</svg>')
open('public/img/home/insegna.svg','w').write(''.join(out))
print(Wp,Hp)
