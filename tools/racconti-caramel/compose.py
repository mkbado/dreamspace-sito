import numpy as np
from PIL import Image
exec(open('build_card.py').read().split("if __name__")[0])
INK=(35,31,32)
def word_alpha2(word,gap=4):
    gs=[norm(src[c]) for c in word]; H=max(g.shape[0] for g in gs); W=sum(g.shape[1] for g in gs)+gap*(len(gs)-1)
    out=np.zeros((H,W)); x=0
    for g in gs: out[:g.shape[0],x:x+g.shape[1]]=np.maximum(out[:g.shape[0],x:x+g.shape[1]],g); x+=g.shape[1]+gap
    return out
# parole del testo: (file, x0, x1, captop) — altezza maiuscole 27 px
def wcrop(path,x0,x1,top,icon=False,y0=None,y1=None):
    a=load(path) if isinstance(path,str) else path
    if icon:
        return ('icon',a[y0:y1,x0:x1].copy(),top-y0)
    reg=a[top-3:top+31,x0-2:x1+2].astype(float)
    al=np.clip((200-reg.mean(2))/150,0,1)
    return ('txt',al,3)
VT=P+'vampiric-touch.webp'; VTI=P+'vampiric-touch-it.webp'; PGI=P+'plasma-gun-it.webp'
W={
 'RECOVER':wcrop(VT,378,575,883),'1':wcrop(VT,601,613,883),'HEART':wcrop(VT,630,677,883,True,873,917),
 'WHEN':wcrop(SS,547,679,852),'YOU':wcrop(VT,462,548,826),'DEAL':wcrop(VT,570,679,826),'DAMAGE':wcrop(VT,169,355,883),
 'RECUPERA':wcrop(VTI,328,556,903),'1i':wcrop(VTI,579,591,903),'HEARTi':wcrop(VTI,620,667,903,True,894,938),
 'QUANDO':wcrop(PGI,161,342,878),'INFLIGGI':wcrop(VTI,487,657,846),'DANNI':wcrop(VTI,170,305,903),
}
def clean_icon(c):
    c=c.astype(int); white=(c.min(2)>225); c[white]=255; return c
def render(base,lines,tops=(852,908),sp=24,isp=18):
    img=np.asarray(base).astype(float).copy()
    l,r=100,740
    # pulisce il riquadro
    for ln,top in zip(lines,tops):
        parts=[W[k] for k in ln]
        widths=[p[1].shape[1] for p in parts]
        gaps=[]
        for a,b in zip(ln,ln[1:]): gaps.append(isp if ('HEART' in a or 'HEART' in b) else sp)
        tot=sum(widths)+sum(gaps); x=int(round(420-tot/2))
        for i,(k,p) in enumerate(zip(ln,parts)):
            kind,arr,off=p
            if kind=='txt':
                h,w=arr.shape; y=top-off
                sub=img[y:y+h,x:x+w]; a=arr[...,None]; img[y:y+h,x:x+w]=sub*(1-a)+np.array(INK)*a
            else:
                c=clean_icon(arr); h,w=c.shape[:2]; y=top-off
                m=(c.min(2)<235)[...,None]; img[y:y+h,x:x+w]=np.where(m,c,img[y:y+h,x:x+w])
            x+=widths[i]+(gaps[i] if i<len(gaps) else 0)
        print(ln,'larghezza',tot,'da',int(420-tot/2),'a',int(420+tot/2))
    return Image.fromarray(img.round().astype('uint8'))
base=NT
en=render(base,[['RECOVER','1','HEART','WHEN'],['YOU','DEAL','DAMAGE']])
# titolo inglese: quello originale della carta
ss=Image.open('ss.png').convert('RGB'); en.paste(ss.crop((150,215,690,330)),(150,215))
en.save('carta-spada-en.png')
it=render(base,[['RECUPERA','1i','HEARTi','QUANDO'],['INFLIGGI','DANNI']])
for word,top in [('SPADA',228),('ZUCCHERATA',284)]:
    al=word_alpha2(word); x=int(round(420-al.shape[1]/2))
    it=paste_alpha(it,al,x,top-2,TEAL)
it.save('carta-spada-it.png')
