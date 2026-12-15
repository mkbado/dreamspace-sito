# personaggio dalle sue forme vettoriali: disegnato fine in punti, poi campionato sulla sua griglia
import sys; sys.path.insert(0, '/tmp/sh'); import illu2, numpy as np
from PIL import Image, ImageDraw
from collections import Counter
F = 12  # px per pt per il disegno fine
def fine(k, widths):
    R = [r for r in illu2.rects(k) if r[0] in widths]
    x0 = min(r[1] for r in R); y0 = min(r[2] for r in R)
    x1 = max(r[1] + r[3] for r in R); y1 = max(r[2] + r[4] for r in R)
    im = Image.new('RGBA', (int((x1 - x0) * F) + 2, int((y1 - y0) * F) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for _, x, y, w, h, c in R:
        d.rectangle((round((x - x0) * F), round((y - y0) * F), round((x + w - x0) * F) - 1, round((y + h - y0) * F) - 1), fill=tuple(c) + (255,))
    return np.asarray(im), (x0, y0)
def sample(k, widths, cell, ox, oy, sub=3):
    a, (fx, fy) = fine(k, widths)
    H, W = a.shape[:2]
    # griglia che copre tutto
    i0 = int(np.floor((fx - ox) / cell)); j0 = int(np.floor((fy - oy) / cell))
    i1 = int(np.ceil((fx + W / F - ox) / cell)); j1 = int(np.ceil((fy + H / F - oy) / cell))
    out = np.zeros((j1 - j0, i1 - i0, 4), np.uint8)
    offs = [(s + .5) / sub for s in range(sub)]
    for j in range(j1 - j0):
        for i in range(i1 - i0):
            vals = []
            for u in offs:
                for v in offs:
                    px = int(((ox + (i + i0 + u) * cell) - fx) * F); py = int(((oy + (j + j0 + v) * cell) - fy) * F)
                    vals.append(tuple(a[py, px]) if 0 <= px < W and 0 <= py < H else (0, 0, 0, 0))
            cnt = Counter(vals).most_common()
            top = [c for c, n in cnt if n == cnt[0][1]]
            if len(top) > 1:  # pareggio: vince il colore più scuro (contorni) se opaco
                top = sorted(top, key=lambda c: (c[3] == 0, sum(c[:3])))
            out[j, i] = top[0]
    return out, (ox + i0 * cell, oy + j0 * cell, cell)
