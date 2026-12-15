import numpy as np
from PIL import Image
from scipy import ndimage
a = np.asarray(Image.open('/tmp/sh/r/prof-giraf-native-fix.png').convert('RGB')).astype(int)
H, W = a.shape[:2]
code = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
# colori della scena: quelli presenti lontano dal personaggio (colonne 82-105) e nella striscia a sinistra (0-2)
pal = set(np.unique(code[:, 95:115])) | set(np.unique(code[:, 0:2]))
pal.discard((45 << 16) | (54 << 8) | 77)   # il contorno scuro non è sfondo
inpal = np.isin(code, list(pal))
lab, n = ndimage.label(inpal)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, 93]]))) - {0}
bg = np.isin(lab, list(border))
m = ~bg & ~inpal; m[:, 93:] = False   # i colori della scena rimasti chiusi dentro (cielo nel vortice) sono sfondo
# ombra a terra (retino) e ritagli piccoli fuori
lab2, n2 = ndimage.label(m)
sizes = ndimage.sum(m, lab2, range(1, n2 + 1))
keep = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 60])
rgba = np.dstack([a.astype(np.uint8), (keep * 255).astype(np.uint8)])
ys, xs = np.where(keep)
crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(crop).save('/tmp/sh/r/giraf-sprite-native.png'); print(crop.shape, len(pal))
# via il retino dell'ombra sotto i piedi (grigio-beige, poco saturo)
c = crop.astype(int); h = c.shape[0]
sat = c[..., :3].max(2) - c[..., :3].min(2)
shadow = (sat < 60) & (c[..., :3].mean(2) > 90) & (c[..., :3].mean(2) < 200)
shadow[:h - 6] = False
crop[shadow, 3] = 0
ys, xs = np.where(crop[..., 3] > 0); crop = crop[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(crop).save('/tmp/sh/r/giraf-sprite-native.png'); print('dopo ombra', crop.shape)
