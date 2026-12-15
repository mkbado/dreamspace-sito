# Pixel dalla carta Alleato: forme vettoriali (griglia 2,22 pt), colori presi dal PDF stampato (CMYK)
import pdfplumber, numpy as np
from PIL import Image
f = '/mnt/user-data/uploads/252f256f-Pixel_Dreamspace_Assistant.pdf'
im = np.asarray(Image.open('/tmp/pxcard-1.png').convert('RGB')); s = 300 / 72
isg = lambda v, c=2.2225: round(v / c) >= 1 and abs(v - round(v / c) * c) < 0.05
with pdfplumber.open(f) as P:
    R = [r for r in P.pages[0].rects if r.get('fill') and isg(r['width']) and isg(r['height'])]
cw = 2.2225; ox = min(r['x0'] for r in R); oy = min(r['top'] for r in R)
W = int(round((max(r['x1'] for r in R) - ox) / cw)); H = int(round((max(r['bottom'] for r in R) - oy) / cw))
a = np.zeros((H, W, 4), np.uint8)
for r in R:
    i = int(round((r['x0'] - ox) / cw)); j = int(round((r['top'] - oy) / cw))
    ni = int(round(r['width'] / cw)); nj = int(round(r['height'] / cw))
    for jj in range(j, j + nj):
        for ii in range(i, i + ni):
            cx = int((ox + (ii + .5) * cw) * s); cy = int((oy + (jj + .5) * cw) * s)
            a[jj, ii, :3] = im[cy, cx]; a[jj, ii, 3] = 255
Image.fromarray(a).save('/tmp/sh/sprites/pixel-native.png'); print(a.shape)
