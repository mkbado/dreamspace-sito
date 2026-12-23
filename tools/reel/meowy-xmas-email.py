import numpy as np,os
from PIL import Image
import reel
reel.ST=[s for s in reel.ST if s[1]!=520]+[(690,850,'S',6)]
P='/home/claude/dreamspace-sito/public/img/email/pixel-meowy-xmas-2.gif'
fr=[]
for f in range(340,420,4):
    a=reel.frame(f);fr.append(np.concatenate([a[48:208],a[528:1328]]))
pal=Image.fromarray(np.concatenate([x[::2,::2] for x in fr])).quantize(64,dither=0)
q=[Image.fromarray(x).quantize(palette=pal,dither=0) for x in fr]
q[0].save(P,save_all=True,append_images=q[1:],duration=136,loop=0,optimize=False,disposal=1)
print(os.path.getsize(P)//1024,'KB')
