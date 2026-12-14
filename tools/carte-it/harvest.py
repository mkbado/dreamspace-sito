import numpy as np, json, pickle
from PIL import Image
from scipy import ndimage
P='/home/claude/dreamspace-sito/public/img/marsylvania/carte/'
def load(n): return np.array(Image.open(P+n+'.webp').convert('RGB')).astype(int)
X0,Y0,X1,Y1=46,356,374,500   # interno del riquadro basso (sotto il bordo, sopra il bollino)
def comps(a,x0=X0,y0=Y0,x1=X1,y1=Y1):
    reg=a[y0:y1,x0:x1]; lum=reg.mean(2); sat=reg.max(2)-reg.min(2)
    ink=(lum<215)|(sat>40)
    lab,n=ndimage.label(ink, structure=np.ones((3,3)))
    out=[]
    for i,sl in enumerate(ndimage.find_objects(lab),1):
        m=lab[sl]==i; ys,xs=sl
        out.append(dict(x=xs.start+x0,y=ys.start+y0,w=xs.stop-xs.start,h=ys.stop-ys.start,n=int(m.sum()),col=float((sat[sl][m]>60).mean())))
    return out
def classify(cs):
    icons=[c for c in cs if c['h']>18 or c['col']>0.2]
    # i pezzi piccoli dentro un'icona (pallini del dado) si uniscono all'icona
    def inside(c,i): return c['x']>=i['x']-1 and c['y']>=i['y']-1 and c['x']+c['w']<=i['x']+i['w']+1 and c['y']+c['h']<=i['y']+i['h']+1
    letters=[c for c in cs if c not in icons and not any(inside(c,i) for i in icons)]
    # icone vicine (es. le tre righe di «zona nascosta») diventano una sola
    icons=sorted(icons,key=lambda c:c['x']); merged=[]
    for i in icons:
        if merged and i['x']<=merged[-1]['x']+merged[-1]['w']+3 and abs((i['y']+i['h']/2)-(merged[-1]['y']+merged[-1]['h']/2))<14:
            m=merged[-1]; x0=min(m['x'],i['x']); y0=min(m['y'],i['y']); x1=max(m['x']+m['w'],i['x']+i['w']); y1=max(m['y']+m['h'],i['y']+i['h'])
            m.update(x=x0,y=y0,w=x1-x0,h=y1-y0,col=max(m['col'],i['col']))
        else: merged.append(dict(i))
    return letters,merged
def lines_of(letters,icons):
    items=sorted(letters+[dict(i,icon=True) for i in icons],key=lambda c:c['y']+c['h']/2)
    L=[]
    for c in items:
        cy=c['y']+c['h']/2
        for l in L:
            if abs(l['cy']-cy)<11: l['items'].append(c); break
        else: L.append(dict(cy=cy,items=[c]))
    for l in L:
        l['items'].sort(key=lambda c:c['x'])
        lt=[c for c in l['items'] if not c.get('icon') and c['h']>=12]
        l['top']=min(c['y'] for c in lt) if lt else min(c['y'] for c in l['items'])
        l['bot']=max(c['y']+c['h'] for c in lt) if lt else max(c['y']+c['h'] for c in l['items'])
    return L
if __name__=='__main__':
    H=[('guards-helmet',0,'WHEN YOU ARE ABOUT TO'),
       ('cloak-of-invisibility',0,'ENEMIES GET -1 # AND'),('cloak-of-invisibility',1,'YOU ARE IMMUNE TO'),('cloak-of-invisibility',2,'THEFTS'),
       ('reactive-shield-harness',2,'YOU MUST KEEP THE NEW'),('reactive-shield-harness',3,'RESULTS'),
       ('multiverse-goggles',0,'AT THE START OF YOUR'),('multiverse-goggles',1,'TURN YOU CAN SPY A'),('multiverse-goggles',2,'HIDDEN ZONE, IGNORE #'),
       ('surfurius-jetpack',1,'DISTRACTIONS'),
       ('laser-dart',3,'ROUND (MIN. 1)'),
       ('plasma-gun',0,'ADD 1 #, IF YOU ARE AN'),('plasma-gun',1,'EXPLORER, RECOVER 1 #'),('plasma-gun',2,'AFTER YOU DEFEAT AN'),
       ('druidic-staff',2,'WHEN YOU CAST A'),('druidic-staff',3,'HEALING SPELL, RECOVER'),
       ('full-energy-drink',0,'RECOVER 2 # AND 4 #'),('fiery-ray',1,'ROLL 3 #'),('plasma-blast',1,'ROLL 5 #'),
       ('service-rifle-b-43',0,'GET +1 #'),('fiery-ray',0,'COST 1 #'),('plasma-blast',0,'COST 3 #'),('mamas-magic-bile',0,'COST 2 #')]
    G={}; dbg=[]
    for card,li,s in H:
        a=load(card); L=lines_of(*classify(comps(a)))
        l=L[li]; its=l['items']; chars=[ch for ch in s if ch!=' ']
        if len(its)!=len(chars): print('MISMATCH',card,li,s,len(its),len(chars),[ (c['x'],c['w'],c['h'],c.get('icon')) for c in its]); continue
        bold=s.startswith('COST')
        for c,ch in zip(its,chars):
            if ch=='#': continue
            key=('B' if bold else 'R')+ch
            patch=a[c['y']:c['y']+c['h'],c['x']:c['x']+c['w']]
            lum=patch.mean(2); alpha=np.clip((236-lum)/(236-50),0,1)
            G.setdefault(key,[]).append(dict(alpha=alpha,dy=c['y']-l['top'],w=c['w'],h=c['h']))
    print(sorted(k for k in G))
    pickle.dump(G,open('/tmp/itc/glyphs.pkl','wb'))
