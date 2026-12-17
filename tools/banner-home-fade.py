# Banner della missione per la home: cielo trasparente (si vede quello della pagina); il terreno si sfalda a pixel
# verso sinistra e in basso, i Dreamspacer restano tutti interi sopra. Ingressi: /tmp/bh-ground.png e /tmp/bh-crew.png
# (vedi tools/banner-home-shot.py).
import numpy as np
from PIL import Image
g = Image.open('/tmp/bh-ground.png').convert('RGBA'); crew = Image.open('/tmp/bh-crew.png').convert('RGBA'); W, H = g.size
B = np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]]) / 64
C = 8; gw, gh = W // C + 1, H // C + 1
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mask(left, bot):
    X, Y = np.meshgrid((np.arange(gw) + .5) * C / W, (np.arange(gh) + .5) * C / H)
    a = (ss(left[0], left[1], X) if left else 1) * (1 - ss(bot[0], bot[1], Y))
    noise = np.random.default_rng(3).random(X.shape) * .18 - .09
    bay = B[np.arange(gh)[:, None] % 8, np.arange(gw)[None, :] % 8]
    return np.asarray(Image.fromarray((a + noise > bay).astype(np.uint8) * 255).resize((gw * C, gh * C), Image.NEAREST).crop((0, 0, W, H)))
def build(left, bot):
    out = g.copy(); out.putalpha(Image.fromarray(np.minimum(np.asarray(g)[..., 3], mask(left, bot))))
    c = crew.copy(); c.putalpha(Image.fromarray(np.minimum(np.asarray(crew)[..., 3], mask(None, (bot[0] + .06, 1.06)))))
    out.alpha_composite(c); return out
build((-0.02, 0.10), (0.82, 1.0)).save('public/img/marsylvania/banner-home-fade.webp', quality=90, method=6)
build((-0.02, 0.10), (0.82, 1.0)).save('public/img/marsylvania/banner-home-fade-m.webp', quality=90, method=6)
