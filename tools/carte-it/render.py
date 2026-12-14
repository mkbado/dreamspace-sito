import numpy as np, pickle, json, re, sys
from PIL import Image
import cv2
sys.path.insert(0,'/tmp/itc')
import harvest as H
H.X0,H.Y0,H.X1,H.Y1=42,352,378,486
G=pickle.load(open('/tmp/itc/glyphs.pkl','rb'))
INK=np.array([28,28,32])
def glyph(ch,bold=False):
    k=('B' if bold else 'R')+ch
    if k in G: g=G[k][0]; return g['alpha'],g['dy']
    if ch=='Q':
        a,dy=glyph('O'); h,w=a.shape; b=np.zeros((h+3,w)); b[:h]=a
        for t in range(4): b[h-2+t if h-2+t<h+3 else h+2, w-5+t]=1; b[min(h+2,h-1+t), w-4+t]=1
        return b,dy
    if ch in 'ÀÈÙÌÒ':
        base={'À':'A','È':'E','Ù':'U','Ì':'I','Ò':'O'}[ch]; a,dy=glyph(base); h,w=a.shape
        b=np.zeros((h+6,w)); b[6:]=a; cx=w//2
        for t in range(3): b[t:t+2, cx-3+t*2:cx-1+t*2]=1
        return b,dy-6
    if ch=="'":
        a=np.zeros((6,3)); a[:,0:2]=1; return a,0
    if ch==';':
        c,dy=glyph(','); h,w=c.shape; b=np.zeros((h+9,w)); b[9:]=c; b[0:3,max(0,w-3):]=1; return b,dy-9
    if ch==':':
        a=np.zeros((12,3)); a[2:5,0:3]=1; a[9:12,0:3]=1; return a,4
    raise KeyError(k)
GAP,SPACE=3,8
def tokens(text):
    # parole e icone {n}; la punteggiatura dopo un'icona resta attaccata, e «+1 {icona}» non si divide
    raw=re.findall(r'\{\d+\}[,.;:!?)]*|[^\s{]+', text); out=[]
    for t in raw:
        if out and t.startswith('{') and re.fullmatch(r'[+-]?\d+',out[-1]): out[-1]+='\u00a0'+t
        else: out.append(t)
    return out
def tok_w(t,icons,bold=False):
    if '\u00a0' in t:
        ps=t.split('\u00a0'); return sum(tok_w1(p,icons,bold) for p in ps)+(SPACE+GAP)*(len(ps)-1)
    return tok_w1(t,icons,bold)
def tok_w1(t,icons,bold=False):
    m=re.match(r'\{(\d+)\}(.*)',t)
    if m:
        w=icons[int(m.group(1))]['w']
        for ch in m.group(2): w+=2+glyph(ch)[0].shape[1]
        return w
    return sum(glyph(ch,bold)[0].shape[1] for ch in t)+GAP*(len(t)-1)
def wrap(text,icons,maxw=310,bold=False):
    lines=[];cur=[];cw=0
    for t in tokens(text):
        w=tok_w(t,icons,bold); add=w+(SPACE+GAP if cur else 0)
        if cur and cw+add>maxw: lines.append(cur); cur=[t]; cw=w
        else: cur.append(t); cw+=add
    if cur: lines.append(cur)
    return lines
def draw_line(out,toks,icons,top,cx,bold=False,ink=INK):
    toks=[p for t in toks for p in t.split('\u00a0')]
    ws=[tok_w(t,icons,bold) for t in toks]; W=sum(ws)+(SPACE+GAP)*(len(toks)-1)
    x=int(round(cx-W/2))
    for t,w in zip(toks,ws):
        m=re.match(r'\{(\d+)\}(.*)',t)
        if m:
            ic=icons[int(m.group(1))]; p=ic['patch']; h=p.shape[0]
            y=int(round(top+7.5-h/2)); paste_rect(out,p,x,y); xx=x+p.shape[1]
            for ch in m.group(2):
                a,dy=glyph(ch); xx+=2; blend(out,a,xx,top+dy,ink); xx+=a.shape[1]
        else:
            xx=x
            for ch in t:
                a,dy=glyph(ch,bold); blend(out,a,xx,top+dy,ink); xx+=a.shape[1]+GAP
        x+=w+SPACE+GAP
def blend(out,a,x,y,ink):
    h,w=a.shape; reg=out[y:y+h,x:x+w]; al=a[:reg.shape[0],:reg.shape[1],None]
    out[y:y+h,x:x+w]=reg*(1-al)+ink*al
def paste_rect(out,p,x,y):
    # icona copiata col suo sfondo bianco, mischiata col bianco della carta
    h,w,_=p.shape; reg=out[y:y+h,x:x+w]
    out[y:y+h,x:x+w]=np.minimum(reg,p)
def process(name,spec,sub=None):
    a=H.load(name).astype(float); orig=a.copy()
    letters,icons=H.classify(H.comps(a.astype(int)))
    L=H.lines_of(letters,icons)
    # le righe di soli cuori (vita degli alleati) restano dove sono
    keep=[l for l in L if all(c.get('icon') for c in l['items']) and all(c['h']>=30 for c in l['items'])]
    # le righe in basso sono il bollino del tipo di carta, non testo
    text=[l for l in L if l not in keep and not (l['top']>472 and all(c['x']>=168 and c['x']+c['w']<=252 for c in l['items']))]
    ic=[c for l in text for c in l['items'] if c.get('icon')]
    for c in ic: c['patch']=orig[c['y']:c['y']+c['h'],c['x']:c['x']+c['w']]
    ytop=min(min(c['y'] for c in l['items']) for l in text); ybot=max(max(c['y']+c['h'] for c in l['items']) for l in text)
    a[ytop-2:min(ybot+2,486), H.X0:H.X1]=255
    if ybot+2>486:
        a[486:ybot+3, H.X0:176]=255; a[486:ybot+3, 244:H.X1]=255
    oc=(min(l['top'] for l in text)+max(l['bot'] for l in text))/2
    amin=(max(l['bot'] for l in keep)+10) if keep else H.Y0+6; amax=480
    for maxw,lh,blh in [(310,29,33),(322,29,33),(322,27,31),(330,26,30)]:
        blocks=[]
        for part in [p for q in spec for p in q.split('|')]:
            bold=part.startswith('!'); t=part.lstrip('!')
            for ln in wrap(t,ic,maxw=maxw,bold=bold): blocks.append((ln,bold))
        hs=[blh if b else lh for ln,b in blocks]
        total=sum(hs[:-1])+15
        if total<=amax-amin: break
    top=oc-total/2; top=min(max(top,amin),amax-total); cx=(H.X0+H.X1)/2
    for (ln,b),h in zip(blocks,hs):
        draw_line(a,ln,ic,int(round(top)),cx,bold=b); top+=h
    if sub: subtitle(a,orig,*sub)
    return np.clip(a,0,255).astype(np.uint8)
def subtitle(a,orig,old,new):
    # sottotitolo sotto il nome (ATTACK, HEALING): cancellato con inpaint e riscritto
    reg=orig[112:142,60:360].astype(np.uint8)
    lum=reg.mean(2); mask=(lum<170).astype(np.uint8)*255
    ys,xs=np.where(mask>0); top=ys.min()+112
    mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
    fixed=cv2.inpaint(np.ascontiguousarray(reg[:,:,::-1]),mask,4,cv2.INPAINT_TELEA)[:,:,::-1]
    a[112:142,60:360]=fixed
    W=tok_w(new,[]); x=int(round(210-W/2)); 
    for ch in new:
        g,dy=glyph(ch); blend(a,g,x,top+dy,INK); x+=g.shape[1]+GAP
