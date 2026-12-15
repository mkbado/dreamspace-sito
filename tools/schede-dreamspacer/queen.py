import numpy as np
from PIL import Image
from scipy import ndimage
a = np.asarray(Image.open('/tmp/sh/r/queen-illuminati-native.png').convert('RGB')).astype(int)
code = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
pal = set(np.unique(code[:, 0:30])) | set(np.unique(code[:, 100:125]))
inpal = np.isin(code, list(pal))
lab, n = ndimage.label(inpal)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, 100]]))) - {0}
new = ~np.isin(lab, list(border)) & ~inpal; new[:, 100:] = False
lab2, n2 = ndimage.label(new); sizes = ndimage.sum(new, lab2, range(1, n2 + 1))
new = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 30])
ys, xs = np.where(new); print('nuova regina', xs.min(), xs.max(), ys.min(), ys.max())
old = np.asarray(Image.open('/tmp/sh/r/queen-old-native.png'))
oys, oxs = np.where(old[..., 3] > 0)
# piedi allineati, centro allineato sul corpo
bx = int(round((xs.min() + xs.max()) / 2 - (oxs.min() + oxs.max()) / 2)); by = ys.max() - oys.max()
oldm = np.zeros_like(new); placed = a.copy()
for y, x in zip(oys, oxs):
    Y, X = y + by, x + bx
    if 0 <= Y < a.shape[0] and 0 <= X < a.shape[1]: oldm[Y, X] = True
left = new & ~oldm
print('pixel da ricostruire', left.sum())
# ricostruzione dello sfondo: per ogni pixel scoperto prendiamo il colore della scena più vicino nella stessa riga
scene = ~new
for y, x in zip(*np.where(left)):
    row = np.where(scene[y])[0]
    if len(row): placed[y, x] = a[y, row[np.argmin(np.abs(row - x))]]
for y, x in zip(oys, oxs):
    Y, X = y + by, x + bx
    if 0 <= Y < a.shape[0] and 0 <= X < a.shape[1]: placed[Y, X] = old[y, x, :3]
Image.fromarray(placed.astype(np.uint8)).save('/tmp/sh/r/queen-illuminati-native-fix.png')
Image.fromarray((left * 255).astype(np.uint8)).save('/tmp/sh/qleft.png')
