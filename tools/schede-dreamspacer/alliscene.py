import numpy as np
from PIL import Image
from scipy import ndimage
a = np.asarray(Image.open('/tmp/sh/r/alligactor-native.png').convert('RGB')).astype(int).copy()
H, W = a.shape[:2]
# 1) luna rotonda e simmetrica
moon = (abs(a[..., 0] - 246) < 20) & (abs(a[..., 1] - 184) < 30) & (a[..., 2] < 120)
box_ = np.zeros_like(moon); box_[4:33, 90:126] = True; moon &= box_
ys, xs = np.where(moon); print('luna', xs.min(), xs.max(), ys.min(), ys.max())
mc = tuple(np.median(a[moon], 0).astype(int)); sky = (31, 43, 92)
a[moon] = sky
cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; r = (xs.max() - xs.min() + 1 + ys.max() - ys.min() + 1) / 4
for y in range(int(cy - r - 1), int(cy + r + 2)):
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        if (x - cx) ** 2 + (y - cy) ** 2 <= (r - 0.15) ** 2: a[y, x] = mc
# 2) via l'Alligactor con la carta in mano, al suo posto quello che lancia le 3 carte
code = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
pal = set(np.unique(code[:, 2:36])) | set(np.unique(code[:, 92:130]))
inpal = np.isin(code, list(pal)); lab, n = ndimage.label(inpal)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, 92]]))) - {0}
new = ~np.isin(lab, list(border)); new[:, 92:] = False; new[:, :30] = False
lab2, n2 = ndimage.label(new); sz = ndimage.sum(new, lab2, range(1, n2 + 1))
new = np.isin(lab2, [i + 1 for i, s in enumerate(sz) if s > 60])
sky_c = np.isin(code, [(31<<16)|(43<<8)|92, 0x0d1e42, (79<<16)|(130<<8)|182, 0x044d65])
box = np.zeros_like(new); box[36:47, 80:90] = True
new = ((new | box) & ~sky_c)
new = ndimage.binary_dilation(new, iterations=1) & ~sky_c
ys, xs = np.where(new)
old = np.asarray(Image.open('/tmp/sh/r/alli-old-native.png'))
oys, oxs = np.where(old[..., 3] > 0)
bx = int(round((xs.min() + xs.max()) / 2 - (oxs.min() + oxs.max()) / 2)); by = ys.max() - oys.max()
scene = ~new
for y, x in zip(*np.where(new)):
    row = np.where(scene[y])[0]
    if len(row): a[y, x] = a[y, row[np.argmin(np.abs(row - x))]]
for y, x in zip(oys, oxs):
    Y, X = y + by, x + bx
    if 0 <= Y < H and 0 <= X < W: a[Y, X] = old[y, x, :3]
Image.fromarray(a.astype(np.uint8)).save('/tmp/sh/r/alligactor-native-fix.png')
Image.fromarray(a.astype(np.uint8)).resize((W * 6, H * 6), Image.NEAREST).save('/tmp/sh/alli-fix6.png')
