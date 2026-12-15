# Lord Caramel: scudo simmetrico (bordo, orlo crema, interno e carta della caramella dal lato sinistro, specchiati a destra)
import numpy as np, sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert('RGBA')).copy(); o = a.copy()
AX2 = 115  # colonna sinistra + colonna destra = 115 (asse a 57,5)
K = lambda c: tuple(int(v) for v in c[:3]) if c[3] else None
A, C, D, I = (255, 250, 216), (59, 32, 40), (45, 54, 77), (126, 57, 52)
H, M, F = (255, 204, 16), (207, 118, 42), (253, 225, 67)
INNER = {I, D, H, M, F, (242, 148, 190), (238, 46, 123), (255, 255, 255)}
MAP = {H: F, M: H}
CANDY = range(53, 63)
def extent(y, step):
    x = 57 if step < 0 else 58; seen_rim = False
    while 0 <= x < a.shape[1]:
        c = K(a[y, x])
        if c in INNER and not seen_rim: x += step; continue
        if c == A: seen_rim = True; x += step; continue
        if c in (C, D) and seen_rim: return x
        return None
    return None
for y in range(43, 86):
    l = extent(y, -1); r = extent(y, 1)
    if l is None or r is None: continue
    nr = AX2 - l
    for x in range(l, 58):
        xr = AX2 - x
        if xr in CANDY and x in CANDY: continue
        c = K(a[y, x]); cc = MAP.get(c, c)
        o[y, xr] = list(cc) + [255]
    o[y, nr] = list(C) + [255]
    # fuori dal nuovo bordo: ciò che c'era fuori dal vecchio (mantello o vuoto), col contorno blu
    out = a[y, r + 1] if r + 1 < a.shape[1] else np.zeros(4, np.uint8)
    for x in range(nr + 1, r + 1): o[y, x] = out
    if nr + 1 < a.shape[1] and (o[y, nr + 1, 3] == 0 or K(a[y, r]) == D): o[y, nr + 1] = list(D) + [255]
Image.fromarray(o).save(dst)
