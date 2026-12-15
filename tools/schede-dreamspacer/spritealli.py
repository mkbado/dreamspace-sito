import numpy as np
from PIL import Image
from scipy import ndimage
a = np.asarray(Image.open('/tmp/sh/r/alligactor-native.png').convert('RGB')).astype(int)
H, W = a.shape[:2]
code = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
pal = set(np.unique(code[:, 2:36])) | set(np.unique(code[:, 92:130]))
outline = set(np.unique(code[30:100, 45:80])) & pal
print('colori comuni', [hex(c) for c in outline])
inpal = np.isin(code, list(pal))
lab, n = ndimage.label(inpal)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, 92]]))) - {0}
bg = np.isin(lab, list(border))
m = ~bg; m[:, 92:] = False; m[:, :30] = False
lab2, n2 = ndimage.label(m)
sizes = ndimage.sum(m, lab2, range(1, n2 + 1))
keep = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 60])
sky = np.isin(code, [(31<<16)|(43<<8)|92, (13<<16)|(30<<8)|66, (79<<16)|(130<<8)|182, (45<<16)|(54<<8)|77, 0x044d65, 0x0d1e42])
box = np.zeros_like(keep); box[36:47, 80:90] = True
keep = (keep | box) & ~sky
lab3, n3 = ndimage.label(keep); s3 = ndimage.sum(keep, lab3, range(1, n3 + 1))
keep = np.isin(lab3, [i + 1 for i, s in enumerate(s3) if s > 3])
rgba = np.dstack([a.astype(np.uint8), (keep * 255).astype(np.uint8)])
ys, xs = np.where(keep); crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(crop).save('/tmp/sh/r/alli-sprite-native.png'); print(crop.shape)
v = Image.fromarray(crop).resize((crop.shape[1] * 6, crop.shape[0] * 6), Image.NEAREST)
bgc = Image.new('RGBA', v.size, (200, 230, 200, 255)); bgc.alpha_composite(v); bgc.save('/tmp/sh/alli-sprite6.png')
