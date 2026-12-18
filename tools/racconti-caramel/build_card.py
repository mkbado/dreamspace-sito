import numpy as np, json
from PIL import Image
from glyphs import load, P
SS=load('ss.png'); NT=Image.open('ss-notext.png').convert('RGB')
TEAL=None
def inkmask(reg):  # quanto «inchiostro» azzurro c'è
    lum=reg.mean(2); return np.clip((235-reg[...,0])/(235-20),0,1)*(reg[...,2]-reg[...,0]>20)
def split_cols(a,y0,y1,x0,x1,n):
    reg=a[y0:y1,x0:x1]; m=inkmask(reg)>0.5; col=m.sum(0)
    # tagli nei punti di inchiostro minimo vicino alle posizioni teoriche
    w=(x1-x0)/n; cuts=[0]
    for i in range(1,n):
        c=int(round(i*w)); lo,hi=max(1,c-6),min(len(col)-1,c+6)
        k=lo+int(np.argmin(col[lo:hi])); cuts.append(k)
    cuts.append(x1-x0)
    return [(x0+cuts[i],x0+cuts[i+1]) for i in range(n)]
def crop_alpha(a,y0,y1,x0,x1):
    reg=a[y0:y1,x0:x1].astype(float); al=inkmask(reg)
    hi=np.percentile(al[al>0.3],80) if (al>0.3).any() else 1
    return np.clip(al/hi,0,1)
# lettere sorgente
src={}
def take(path_or_arr,y0,y1,x0,x1,n,names):
    a=load(path_or_arr) if isinstance(path_or_arr,str) else path_or_arr
    for (s,e),nm in zip(split_cols(a,y0,y1,x0,x1,n),names):
        if nm: src[nm]=crop_alpha(a,y0-2,y1+2,s,e)
take(SS,228,257,307,528,5,['S','U','G','A','R'])
take(P+'surfurius-jetpack-it.webp',228,257,261,574,7,[None,'E',None,None,None,'C',None])
take(P+'yathos-sword-it.webp',279,308,446,577,3,['T','H',None])
take(P+'yathos-sword-it.webp',228,257,306,528,5,['S2','P','A2','D','A3'])
# Z costruita sulla griglia 7x5 del carattere con pezzi veri: barra della T, gradini della S, gambo della T
def norm(g):  # allinea a sinistra sulla prima colonna d'inchiostro
    c=np.where(g.max(0)>0.5)[0]; return g[:,c[0]:c[-1]+1]
T=norm(src['T']); S_=norm(src['S'])
h=max(T.shape[0],S_.shape[0]); w=T.shape[1]; uw=w/7.0
R=[(2,8),(8,13),(13,19),(19,25),(25,31)]
Z=np.zeros((h,w))
def put(dst_r,src_g,src_r,c0,c1,dc0):
    y0,y1=R[dst_r]; sy0,sy1=R[src_r]; x0=int(round(c0*uw)); x1=int(round(c1*uw)); dx=int(round(dc0*uw))
    p=src_g[sy0:sy0+(y1-y0),x0:x1]; Z[y0:y1,dx:dx+p.shape[1]]=np.maximum(Z[y0:y1,dx:dx+p.shape[1]],p)
put(0,T,0,0,7,0)        # barra in alto
put(1,S_,3,4,7,4)       # gradino a destra (dalla S)
put(2,T,2,2,5,2)        # centro (gambo della T)
put(3,S_,1,0,3,0)       # gradino a sinistra (dalla S)
put(4,T,0,0,7,0)        # barra in basso
src['Z']=Z
json.dump({k:list(v.shape) for k,v in src.items()},open('/tmp/gl.json','w'))
def word_alpha(word,gap=1):
    gs=[src[c] for c in word]; H=max(g.shape[0] for g in gs); W=sum(g.shape[1] for g in gs)+gap*(len(gs)-1)
    out=np.zeros((H,W)); x=0
    for g in gs: out[:g.shape[0],x:x+g.shape[1]]=np.maximum(out[:g.shape[0],x:x+g.shape[1]],g); x+=g.shape[1]+gap
    return out
def title_color():
    reg=SS[228:257,307:528].reshape(-1,3); m=(reg[:,2]-reg[:,0]>80)
    vals,cnt=np.unique(reg[m],axis=0,return_counts=True); return tuple(int(v) for v in vals[cnt.argmax()])
TEAL=title_color()
def paste_alpha(img,al,x,y,col):
    base=np.asarray(img).astype(float); h,w=al.shape
    sub=base[y:y+h,x:x+w]; a=al[...,None]
    base[y:y+h,x:x+w]=sub*(1-a)+np.array(col)*a
    return Image.fromarray(base.round().astype('uint8'))
if __name__=='__main__':
    sheet=Image.new('RGB',(800,140),'white')
    x=10
    for k in ['S','U','G','A','R','E','C','T','H','P','D','Z']:
        sheet=paste_alpha(sheet,src[k],x,10,TEAL); x+=src[k].shape[1]+8
    sheet=paste_alpha(sheet,word_alpha('ZUCCHERATA'),10,70,TEAL)
    sheet.resize((1600,280),Image.NEAREST).save('glyphsheet.png'); print(TEAL)
