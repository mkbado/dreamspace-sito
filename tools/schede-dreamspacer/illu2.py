# illustrazione della scheda = render originale del PDF; si ridisegna solo la zona del personaggio
# a partire dai livelli vettoriali esatti (scena, ombra, personaggio), ognuno sulla sua griglia.
import pdfplumber, numpy as np, os, pickle, sys
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, '/tmp/sh'); from common import SH
SCL = 3  # px per pt nella scheda
BOX = (25, 55, 360, 235)
def rgb(c):
    if isinstance(c, (int, float)): c = (c,)
    c = tuple(c)
    if len(c) == 1: return (round(c[0] * 255),) * 3
    if len(c) == 3: return tuple(round(v * 255) for v in c)
    C, M, Y, K = c; return tuple(round(255 * (1 - v) * (1 - K)) for v in (C, M, Y))
def rects(k):
    f = f'/tmp/sh/L/{k}-rects.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    out = []
    with pdfplumber.open(f'/mnt/user-data/uploads/{SH[k]}.pdf') as P:
        for r in P.pages[0].rects:
            if r.get('fill') and BOX[0] <= r['x0'] <= BOX[2] and BOX[1] <= r['top'] <= BOX[3]:
                out.append((round(r['width'], 2), r['x0'], r['top'], r['width'], r['height'], rgb(r['non_stroking_color'])))
    pickle.dump(out, open(f, 'wb')); return out
def grid(k, widths, main=None):
    R = [r for r in rects(k) if r[0] in widths]
    M = [r for r in R if r[0] == (main or widths[0])]
    cw = float(np.median([r[3] for r in M])); ch = float(np.median([r[4] for r in M]))
    ox = min(r[1] for r in M); oy = min(r[2] for r in M)
    W = int(round((max(r[1] + r[3] for r in R) - ox) / cw)) + 2; H = int(round((max(r[2] + r[4] for r in R) - oy) / ch)) + 2
    a = np.zeros((H, W, 4), np.uint8)
    for _, x, y, w, h, c in R:
        i = int(round((x - ox) / cw)); j = int(round((y - oy) / ch))
        ni = max(1, int(round(w / cw))); nj = max(1, int(round(h / ch)))
        if i < 0 or j < 0: continue
        a[j:j + nj, i:i + ni, :3] = c; a[j:j + nj, i:i + ni, 3] = 255
    return a, (ox, oy, cw, ch)
def main_part(a):
    m = a[..., 3] > 0; lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2))
    sz = ndimage.sum(m, lab, range(1, n + 1)); keep = lab == (np.argmax(sz) + 1)
    b = a.copy(); b[~keep] = 0; return b
def bbox(a):
    ys, xs = np.where(a[..., 3] > 0); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
def fill_holes_rows(a, region):
    x0, y0, x1, y1 = region; b = a.copy()
    for y in range(max(0, y0), min(a.shape[0], y1)):
        have = np.where(a[y, :, 3] > 0)[0]
        if not len(have): continue
        for x in range(max(0, x0), min(a.shape[1], x1)):
            if a[y, x, 3] == 0: b[y, x] = a[y, have[np.argmin(np.abs(have - x))]]
    return b
def draw_cells(img, a, geo, clip=None, alpha_only=True):
    ox, oy, cw, ch = geo; d = ImageDraw.Draw(img)
    for j, i in zip(*np.where(a[..., 3] > 0)):
        x0 = ox + i * cw; y0 = oy + j * ch
        if clip and (x0 + cw < clip[0] or x0 > clip[2] or y0 + ch < clip[1] or y0 > clip[3]): continue
        d.rectangle((round(x0 * SCL), round(y0 * SCL), round((x0 + cw) * SCL) - 1, round((y0 + ch) * SCL) - 1), fill=tuple(int(v) for v in a[j, i, :3]))
SPEC = {
    'prof-giraf': dict(scene=[1.43], char=[1.37], over=[0.53], scale=1.12, char_png='/tmp/sh/L/prof-giraf-char.png'),
    'chat-blob': dict(scene=[1.43], char=[1.47, 1.48], over=[1.03], scale=1.15),
    'queen-illuminati': dict(scene=[1.81, 1.8], char=[0.72], over=[0.53], new='/tmp/sh/r/queen-old-native-clean.png', px=1.75),
    'venusian-ronin': dict(scene=[1.07, 1.06], char=[1.2], over=[0.53], scale=1.1),
    'alligactor': dict(scene=[1.84, 1.23], char=[0.67, 0.78], over=[], new='/tmp/sh/r/alli-bent-native.png', px=1.36, moon=True),
}
def fix_moon(sc):
    a = sc.astype(int); H, W = a.shape[:2]
    moon = (np.abs(a[..., 0] - 246) < 25) & (np.abs(a[..., 1] - 184) < 35) & (a[..., 2] < 120) & (a[..., 3] > 0)
    box = np.zeros_like(moon); box[: H // 3, W // 3: 2 * W // 3] = True; moon &= box
    lab, n = ndimage.label(moon)
    if not n: return sc
    big = lab == (np.argmax(ndimage.sum(moon, lab, range(1, n + 1))) + 1)
    ys, xs = np.where(big); mc = np.median(a[big][:, :3], 0).astype(int)
    around = a[max(0, ys.min() - 2), xs.min():xs.max() + 1, :3]; sky = np.median(around, 0).astype(int)
    out = sc.copy(); out[big, :3] = sky
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; r = (xs.max() - xs.min() + 1 + ys.max() - ys.min() + 1) / 4
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (r - 0.15) ** 2: out[y, x, :3] = mc; out[y, x, 3] = 255
    return out
def illustration(img, k):
    S = SPEC.get(k)
    if not S: return  # resta il disegno originale del grafico
    ch, cg = grid(k, S['char']); ch = main_part(ch)
    bx0, by0, bx1, by1 = bbox(ch); cox, coy, ccw, cch = cg
    old_pt = (cox + bx0 * ccw, coy + by0 * cch, cox + bx1 * ccw, coy + by1 * cch)
    feet = ((old_pt[0] + old_pt[2]) / 2, old_pt[3])
    if 'char_png' in S: ch = np.asarray(Image.open(S['char_png']).convert('RGBA')); bx0, by0, bx1, by1 = bbox(ch)
    if 'new' in S:
        new = np.asarray(Image.open(S['new']).convert('RGBA')); px = S['px']
        nx0, ny0, nx1, ny1 = bbox(new); feet_new = ((nx0 + nx1) / 2, ny1)
        new_geo = (feet[0] - feet_new[0] * px, feet[1] - feet_new[1] * px, px, px); newch = new
    else:
        px = ccw * S['scale']; newch = ch
        new_geo = (feet[0] - ((bx0 + bx1) / 2) * px, feet[1] - by1 * px, px, px)
    # scena sotto il personaggio: buchi riempiti in orizzontale, sulla griglia della scena
    sc, sg = grid(k, S['scene']); sox, soy, scw, sch = sg
    m = 1.5
    clip = (old_pt[0] - m, old_pt[1] - m, old_pt[2] + m, old_pt[3] + m)
    reg = (int((clip[0] - sox) / scw) - 1, int((clip[1] - soy) / sch) - 1, int((clip[2] - sox) / scw) + 2, int((clip[3] - soy) / sch) + 2)
    sc = fill_holes_rows(sc, reg)
    if S.get('moon'):
        sc2 = fix_moon(sc); diff = np.any(sc2 != sc, axis=2); sc = sc2
        ys, xs = np.where(diff)
        if len(ys):
            draw_cells(img, sc, sg, clip=(sox + xs.min() * scw - 1, soy + ys.min() * sch - 1, sox + (xs.max() + 1) * scw + 1, soy + (ys.max() + 1) * sch + 1))
    draw_cells(img, sc, sg, clip=clip)
    for w in S['over']:
        o, og = grid(k, [w]); draw_cells(img, o, og, clip=clip)
    draw_cells(img, newch, new_geo)
    return dict(old=old_pt, new_geo=new_geo)

def hairlines(img, box_pt=(29, 63, 352, 234)):
    """toglie le righe chiare di 1 px che il rasterizzatore lascia tra i rettangoli della scena"""
    a = np.asarray(img).astype(int); x0, y0, x1, y1 = [int(v * SCL) for v in box_pt]
    b = a.copy()
    for axis in (0, 1):
        A = a if axis == 0 else a.transpose(1, 0, 2)
        B = b if axis == 0 else b.transpose(1, 0, 2)
        lo, hi = (y0, y1) if axis == 0 else (x0, x1)
        alo, ahi = (x0, x1) if axis == 0 else (y0, y1)
        for y in range(lo + 1, hi - 1):
            up, mid, dn = A[y - 1, alo:ahi], A[y, alo:ahi], A[y + 1, alo:ahi]
            same = np.abs(up - dn).sum(1) < 40
            lighter = (mid.sum(1) - (up.sum(1) + dn.sum(1)) / 2) > 30
            bad = same & lighter
            lab, n = ndimage.label(bad)
            for i in range(1, n + 1):
                idx = np.where(lab == i)[0]
                if len(idx) >= 4: B[y, idx + alo] = A[y - 1, idx + alo]
    return Image.fromarray(b.astype(np.uint8))
