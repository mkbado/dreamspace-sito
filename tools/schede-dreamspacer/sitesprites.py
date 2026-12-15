# sprite del sito = gli stessi pixel dei personaggi delle schede, ingranditi x8
import sys; sys.path.insert(0, '/tmp/sh'); import illu2, numpy as np
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sh/sprites'
import os; os.makedirs(OUT, exist_ok=True)
def crop(a):
    x0, y0, x1, y1 = illu2.bbox(a); return a[y0:y1, x0:x1]
def g(k, w): a, _ = illu2.grid(k, w); return crop(illu2.main_part(a))
src = {
    'prof-giraf': crop(np.asarray(Image.open('/tmp/sh/L/prof-giraf-char.png').convert('RGBA'))),
    'lord-caramel': g('lord-caramel', [1.4]),
    'chat-blob': g('chat-blob', [1.47, 1.48]),
    'queen-illuminati': crop(np.asarray(Image.open('/tmp/sh/r/queen-old-native-clean.png').convert('RGBA'))),
    'venusian-ronin': g('venusian-ronin', [1.2]),
    'alligactor': crop(np.asarray(Image.open('/tmp/sh/r/alli-bent-native.png').convert('RGBA'))),
}
for k, a in src.items():
    a = a.copy(); a[a[..., 3] < 128] = 0; a[a[..., 3] >= 128, 3] = 255
    Image.fromarray(a).save(f'{OUT}/{k}-native.png')
    im = Image.fromarray(a).resize((a.shape[1] * 8, a.shape[0] * 8), Image.NEAREST)
    im.save(f'{OUT}/sprite-{k}.webp', lossless=True, method=6); print(k, a.shape)
