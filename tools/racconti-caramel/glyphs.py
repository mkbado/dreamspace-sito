import numpy as np
from PIL import Image
from scipy import ndimage
P='/home/claude/dreamspace-sito/public/img/marsylvania/carte/'
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
def title_letters(path, y0=215, y1=335):
    a=load(path); reg=a[y0:y1,100:740]
    ink=(reg[...,2]-reg[...,0]>40)&(reg[...,0]<170)&(reg[...,1]>90)
    lab,n=ndimage.label(ndimage.binary_closing(ink,iterations=3)|ink)
    objs=[s for s in ndimage.find_objects(lab) if (s[0].stop-s[0].start)>20]
    rows={}
    for s in objs:
        k=round((s[0].start)/45); rows.setdefault(k,[]).append(s)
    out=[]
    for k in sorted(rows):
        r=sorted(rows[k],key=lambda s:s[1].start)
        out.append([(s[0].start+y0,s[0].stop+y0,s[1].start+100,s[1].stop+100) for s in r])
    return a,out
if __name__=='__main__':
    for f in ['/home/claude/work/card/ss.png',P+'surfurius-jetpack-it.webp',P+'multiverse-goggles-it.webp',P+'yathos-sword-it.webp']:
        a,rows=title_letters(f)
        print(f.split('/')[-1],[[ (b[2],b[3]-b[2],b[0],b[1]-b[0]) for b in r] for r in rows])
