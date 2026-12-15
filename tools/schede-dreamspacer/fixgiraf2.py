# Prof Giraf: monocolo pulito (la lente aveva due buchi trasparenti) e fuoco senza puntini staccati
import numpy as np
from PIL import Image
from collections import Counter
src = '/tmp/sh/L/prof-giraf-g1.37.png'
a = np.asarray(Image.open(src)).copy()
B = (45, 54, 77, 255); D = (201, 181, 139, 255); E = (115, 199, 166, 255); T = (0, 0, 0, 0)
G = ["..BBBB..",
     ".BDDDDB.",
     ".BDEEDB.",
     ".BDEEDB.",
     ".BDDDDB.",
     "..BBBB.."]
x0, y0 = 56, 7
for j, row in enumerate(G):
    for i, ch in enumerate(row):
        x, y = x0 + i, y0 + j
        if ch == 'B': a[y, x] = B
        elif ch == 'D': a[y, x] = D
        elif ch == 'E': a[y, x] = E
        elif x >= 62: a[y, x] = T          # fuori dall'anello, verso il muso: sfondo
# il cordino (marrone) arriva all'anello
# fuoco: tolgo i pixel isolati e chiudo i buchi di un pixel (solo nella zona del fuoco)
H, W = a.shape[:2]; op = a[..., 3] > 0; b = a.copy()
for y in range(6, 48):
    for x in range(0, 40):
        nb = [(y + dy, x + dx) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= y + dy < H and 0 <= x + dx < W]
        n_op = sum(op[p] for p in nb)
        if op[y, x] and n_op == 0: b[y, x] = T
        elif not op[y, x] and n_op == 4:
            c = Counter(tuple(a[p]) for p in nb).most_common(1)[0][0]; b[y, x] = c
Image.fromarray(b).save('/tmp/sh/L/prof-giraf-char.png')
show = lambda im: Image.alpha_composite(Image.new('RGBA', (W, H), (150, 120, 180, 255)), Image.fromarray(im)).resize((W * 8, H * 8), Image.NEAREST)
c = Image.new('RGB', (W * 16 + 20, H * 8), 'white'); c.paste(show(a if False else np.asarray(Image.open(src))), (0, 0)); c.paste(show(b), (W * 8 + 20, 0))
c.crop((0, 0, W * 16 + 20, 400)).save('/tmp/sh/gfix_cmp.png')
print('ok')
# la lineetta che saliva a destra del monocolo, sopra il muso
c = np.asarray(Image.open('/tmp/sh/L/prof-giraf-char.png')).copy()
c[8:12, 64] = 0
Image.fromarray(c).save('/tmp/sh/L/prof-giraf-char.png')
