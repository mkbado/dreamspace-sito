# Alligactor dritto con la carta in mano: dalla scheda del grafico (griglia 0,67 pt), a blocchi 2x2 -> 1,34 pt come gli altri
import sys; sys.path.insert(0, '/tmp/sh'); import illu2, charpx, numpy as np
from PIL import Image
from collections import Counter
a, g = illu2.grid('alligactor', [0.67]); ox, oy, cw, ch = g
b = a[1:, 0:]; H = b.shape[0] // 2 * 2; W = b.shape[1] // 2 * 2; b = b[:H, :W]
freq = Counter(tuple(int(v) for v in p) for p in b.reshape(-1, 4) if p[3])
out = np.zeros((H // 2, W // 2, 4), np.uint8)
for j in range(H // 2):
    for i in range(W // 2):
        blk = [tuple(int(v) for v in p) for p in b[2 * j:2 * j + 2, 2 * i:2 * i + 2].reshape(-1, 4)]
        op = [c for c in blk if c[3]]
        if len(op) <= 1: continue  # quasi vuoto: trasparente
        cnt = Counter(op).most_common(); top = [c for c, n in cnt if n == cnt[0][1]]
        out[j, i] = min(top, key=lambda c: freq[c])  # pareggio: il colore più raro (occhi, fibbia)
c = 2 * cw; gx = ox; gy = oy + cw
cd, cg = charpx.sample('alligactor', [0.78], c, gx, gy, sub=3)
i0 = round((cg[0] - gx) / c); j0 = round((cg[1] - gy) / c)
m = cd[..., 3] > 0; ys, xs = np.where(m); y0, y1, x0, x1 = ys.min() + j0, ys.max() + j0, xs.min() + i0, xs.max() + i0
DARK = (45, 54, 77, 255); CREAM = (255, 250, 216, 255); R = (230, 69, 57, 255)
card = np.zeros_like(out); card[y0:y1 + 1, x0:x1 + 1] = DARK; card[y0 + 1:y1, x0 + 1:x1] = CREAM
for jj, row in enumerate([".R.", "R.R", "RRR", "R.R"]):
    for ii, q in enumerate(row):
        if q == 'R': card[y0 + 2 + jj, x0 + 2 + ii] = R
hole = (out[..., 3] == 0) & (card[..., 3] > 0); out[hole] = card[hole]  # la mano sta davanti alla carta
x0, y0, x1, y1 = illu2.bbox(out); o = out[y0:y1, x0:x1]
Image.fromarray(o).save('/tmp/sh/r/alli-stand-native.png')
np.save('/tmp/sh/L/alli-stand-geo.npy', np.array([gx + x0 * c, gy + y0 * c, c]))
print(o.shape)
# buchi chiusi dentro la figura (colletto): riempiti col colore più frequente dei vicini
from scipy import ndimage
o = np.asarray(Image.open('/tmp/sh/r/alli-stand-native.png')).copy()
al = o[..., 3] > 0; holes = ndimage.binary_fill_holes(al) & ~al
for _ in range(3):
    for y, x in zip(*np.where(holes)):
        nb = [tuple(o[y + dy, x + dx]) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if o[y + dy, x + dx, 3]]
        if nb: o[y, x] = Counter(nb).most_common(1)[0][0]; holes[y, x] = False
Image.fromarray(o).save('/tmp/sh/r/alli-stand-native.png')
