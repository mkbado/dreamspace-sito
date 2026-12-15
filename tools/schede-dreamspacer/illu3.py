# Illustrazione della scheda: render originale del grafico; nella zona del personaggio si ridisegnano
# la scena (dai suoi rettangoli, sulla sua griglia, o dall'immagine), un'ombra uguale per tutti e il personaggio
# (pixel esatti, ognuno sulla sua griglia, grandezze simili).
import sys; sys.path.insert(0, '/tmp/sh'); import illu2, numpy as np
from illu2 import grid, main_part, bbox, fill_holes_rows, draw_cells, fix_moon, hairlines, SCL
from PIL import Image, ImageDraw
N = lambda p: np.asarray(Image.open(p).convert('RGBA'))
SPEC = {
    'prof-giraf': dict(old=[1.37], shadow=[0.53], scene=[1.43], png='/tmp/sh/L/prof-giraf-char.png', px=1.37 * 1.12),
    'lord-caramel': dict(old=[1.4], shadow=[], image=True, png='/tmp/sh/sprites/lord-caramel-native.png', px=1.397),
    'chat-blob': dict(old=[1.47, 1.48], shadow=[1.03], scene=[1.43], png='/tmp/sh/L/chat-blob-char.png', px=1.475 * 1.15),
    'queen-illuminati': dict(old=[0.72], shadow=[0.53], scene=[1.81, 1.8], png='/tmp/sh/r/queen-old-native-clean.png', px=1.62),
    'venusian-ronin': dict(old=[1.2], shadow=[0.53], scene=[1.07, 1.06], png='/tmp/sh/sprites/venusian-ronin-native.png', px=1.2 * 1.1),
    'alligactor': dict(old=[0.67, 0.78], shadow=[], scene=[1.84, 1.23], png='/tmp/sh/r/alli-stand-native.png', px=1.55, moon=True),
}
def pt_bbox(k, widths):
    a, (ox, oy, cw, ch) = grid(k, widths); a = main_part(a); x0, y0, x1, y1 = bbox(a)
    return (ox + x0 * cw, oy + y0 * ch, ox + x1 * cw, oy + y1 * ch)
def union(a, b): return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
def shadow(img, cx, fy, wpx, p):
    """ombra a pixel sotto i piedi: centro pieno, bordo a scacchi, colore del terreno scurito (non nero)"""
    a = np.asarray(img).astype(int)
    row = a[int((fy + 1.2) * SCL), int((cx - wpx * p / 2) * SCL):int((cx + wpx * p / 2) * SCL)]
    g = np.median(row, 0); col = tuple(int(v) for v in (g * 0.6 + np.array([20, 18, 50]) * 0.4))
    d = ImageDraw.Draw(img); hw = wpx / 2; hh = 2.6
    for j in range(-3, 3):
        for i in range(-int(hw) - 1, int(hw) + 2):
            r = ((i + .5) / hw) ** 2 + ((j + .5) / hh) ** 2
            if r > 1: continue
            if r > 0.45 and (i + j) % 2: continue
            x0 = cx + i * p; y0 = fy - 1.2 * p + j * p
            d.rectangle((round(x0 * SCL), round(y0 * SCL), round((x0 + p) * SCL) - 1, round((y0 + p) * SCL) - 1), fill=col)
def illustration(img, k):
    S = SPEC[k]
    old = pt_bbox(k, S['old']); clip = old
    for w in S['shadow']: clip = union(clip, pt_bbox(k, [w]))
    clip = (clip[0] - 1.5, clip[1] - 1.5, clip[2] + 1.5, clip[3] + 1.5)
    if S.get('image'):
        sc = Image.open('/tmp/sh/L/lord-caramel-img-000.png').convert('RGB'); X0, T0, X1, B0 = 28.9015537, 18.3122796, 351.7751786, 233.5613773
        sx = sc.width / (X1 - X0); sy = sc.height / (B0 - T0)
        bx0, by0, bx1, by1 = [int(v * SCL) for v in clip]
        arr = np.asarray(img).copy(); s = np.asarray(sc)
        for y in range(by0, by1):
            for x in range(bx0, bx1):
                u = int((x / SCL - X0) * sx); v = int((y / SCL - T0) * sy)
                if 0 <= u < sc.width and 0 <= v < sc.height: arr[y, x] = s[v, u]
        img.paste(Image.fromarray(arr))
    else:
        sc, sg = grid(k, S['scene']); sox, soy, scw, sch = sg
        reg = (int((clip[0] - sox) / scw) - 1, int((clip[1] - soy) / sch) - 1, int((clip[2] - sox) / scw) + 2, int((clip[3] - soy) / sch) + 2)
        sc = fill_holes_rows(sc, reg)
        if S.get('moon'):
            sc2 = fix_moon(sc); diff = np.any(sc2 != sc, axis=2); sc = sc2
            ys, xs = np.where(diff)
            if len(ys): draw_cells(img, sc, sg, clip=(sox + xs.min() * scw - 1, soy + ys.min() * sch - 1, sox + (xs.max() + 1) * scw + 1, soy + (ys.max() + 1) * sch + 1))
        draw_cells(img, sc, sg, clip=clip)
    ch = N(S['png']); x0, y0, x1, y1 = bbox(ch); ch = ch[y0:y1, x0:x1]; p = S['px']
    fx = (old[0] + old[2]) / 2; fy = old[3]
    left = fx - ch.shape[1] * p / 2
    feet = np.where(ch[-10:, :, 3].any(0))[0]  # l'ombra sta sotto i piedi, non sotto coda o spada
    cx = left + (feet.min() + feet.max() + 1) / 2 * p; wpx = feet.max() - feet.min() + 1 + 8
    shadow(img, cx, fy, wpx, p)
    draw_cells(img, ch, (left, fy - ch.shape[0] * p, p, p))
