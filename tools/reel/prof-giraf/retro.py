# retro di Prof Giraf in pixel art, sulla stessa griglia dello sprite (visto da dietro)
import numpy as np,cv2
from PIL import Image
g=np.load('/tmp/pg/g.npy');b=g[:,::-1].copy();H,W=b.shape[:2]
NV,C1,C2,DB,TR,SK,SK2,IV,IV2,BL,BL2=(45,54,77),(156,82,56),(185,106,64),(75,38,36),(111,66,42),(247,184,86),(225,151,57),(246,233,212),(201,181,139),(11,62,95),(34,111,150)
is_=lambda c:(np.abs(b[...,:3].astype(int)-c).sum(-1)==0)&(b[...,3]>128)
def p(x,y,c):
    if 0<=x<W and 0<=y<H:b[y,x,:3]=c;b[y,x,3]=255
def poly(*q):m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(q,np.int32)],1);return m>0
al=b[...,3]>128;fuori=np.zeros((H,W),bool);A=np.pad(al,1)
fuori=al&~(A[:-2,1:-1]&A[2:,1:-1]&A[1:-1,:-2]&A[1:-1,2:])      # contorno della figura
def riempi(m,c):
    k=m&al&~(fuori&is_(NV));b[k,:3]=c
# occhialone visto da dietro: coppa di cuoio
for c in(IV2,(115,199,166)):b[is_(c)&poly((22,7),(27,7),(27,12),(22,12)),:3]=TR
p(24,9,C2);p(25,9,C2)
# schiena del cappotto
sch=poly((30,31),(48,31),(48,33),(45,36),(45,46),(28,49),(28,44),(29,40),(29,32));riempi(sch,C1);p(30,48,C1);p(31,48,C1)
for y in range(31,37):p(48-(y>33),y,C2 if y<33 else C1)
for x in range(33,44):p(x,31,IV if 35<=x<=42 else NV)          # colletto della camicia e bavero
for x in range(34,44):p(x,30,IV if b[30,x,3]>0 and not(36<=x<=40 and False) else IV)
for x in range(32,46):p(x,32,NV);p(x,33,C2);p(x,34,C2 if 33<=x<=44 else NV);
for x in range(33,45):p(x,35,NV)
for y in range(36,47):p(38,y,DB)                                # cucitura centrale
for x,y0,y1 in((30,37,43),(45,37,45)):
    for y in range(y0,y1):p(x,y,C2 if x==30 else DB)
for x in range(30,45):p(x,43,NV);p(x,44,DB);p(x,45,DB);p(x,46,NV)   # martingala con due bottoni
for x in(32,43):p(x,44,SK);p(x,45,SK2)
# code del cappotto: da dietro si vede l'esterno, non la fodera
co=poly((28,47),(45,47),(56,49),(61,53),(65,59),(61,60),(54,61),(48,65),(36,65),(32,61),(29,57),(24,56),(24,53),(27,49));riempi(co,C1)
m2=np.pad(co,1);bd=co&~(m2[:-2,1:-1]&m2[2:,1:-1]&m2[1:-1,:-2]&m2[1:-1,2:]);b[bd&al&~fuori,:3]=NV   # orlo
for y in range(47,50):
    for x in range(29,46):
        if al[y,x] and not fuori[y,x]:b[y,x,:3]=C1
for i,(x0,y0,x1,y1,c) in enumerate(((38,47,40,64,NV),(33,49,34,60,DB),(44,49,50,61,DB),(48,50,59,58,DB),(29,49,27,54,DB))):
    m=np.zeros((H,W),np.uint8);cv2.line(m,(x0,y0),(x1,y1),1,1);b[(m>0)&co&al&~fuori,:3]=c
m=np.zeros((H,W),np.uint8);cv2.line(m,(39,48),(41,63),1,1);cv2.line(m,(45,48),(60,54),1,1);cv2.line(m,(60,54),(63,58),1,1);cv2.line(m,(34,49),(35,59),1,1);b[(m>0)&co&al&~fuori&is_(C1),:3]=C2
# libro: da dietro si vedono le pagine
blu=is_(BL)|is_(BL2)|(is_(SK)&poly((13,31),(21,31),(21,39),(16,39),(13,37)))|(is_(NV)&~fuori&poly((3,27),(12,31),(22,30),(23,38),(9,38)))
B=np.pad(blu,1);intr=blu&B[2:,1:-1]&B[1:-1,:-2]&B[1:-1,2:]
b[blu,:3]=BL;b[intr,:3]=IV
for y in range(H):
    for x in range(W):
        if intr[y,x] and y%2==1 and 0<x<W-1 and intr[y,x-1] and intr[y,x+1] and (x*7+y*5)%9>1:b[y,x,:3]=IV2
for y in range(24,41):
    if blu[y,12]:p(12,y,NV)
for x,y in[(q,r) for q in range(3,12) for r in range(26,33)]+[(q,30) for q in range(13,21)]:
    if (b[y,x,:3]==BL).all() and not fuori[y,x] and (b[y+1,x,:3]!=NV).any() and (b[y,x-1,:3]!=NV).any():b[y,x,:3]=IV
for x,y in[(q,r) for q in range(4,11) for r in range(26,32)]+[(q,r) for q in range(13,21) for r in range(27,32)]:
    if not fuori[y,x] and all(not fuori[y+v,x+u] for u,v in((1,0),(-1,0),(0,1),(0,-1))) and tuple(b[y,x,:3]) in(BL,NV):b[y,x,:3]=IV
np.save('/tmp/pg/gb.npy',b)
if __name__=='__main__':
    s=14;o=np.full((H*s,W*2*s+20,3),(150,160,180),np.uint8)
    for k,q in enumerate((g,b)):
        t=cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST);r=o[:,k*(W*s+20):k*(W*s+20)+W*s];m=t[...,3]>128;r[m]=t[m][:,:3]
    Image.fromarray(o).save('/tmp/pg/fr.png')
