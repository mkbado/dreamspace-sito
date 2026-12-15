# livelli dell'illustrazione ricostruiti dai quadratini vettoriali del PDF (pixel esatti del grafico)
import pdfplumber, numpy as np, json, sys, subprocess, os, glob
from collections import defaultdict
from PIL import Image
sys.path.insert(0, '/tmp/sh'); from common import SH
BOX = (25, 55, 360, 235)   # area dell'illustrazione in pt (x0, top0, x1, top1)
def rgb(c):
    if c is None: return (0, 0, 0)
    if isinstance(c, (int, float)): c = (c,)
    c = tuple(c)
    if len(c) == 1: return (round(c[0] * 255),) * 3
    if len(c) == 3: return tuple(round(v * 255) for v in c)
    C, M, Y, K = c; return tuple(round(255 * (1 - v) * (1 - K)) for v in (C, M, Y))
def build(k):
    pdf = f'/mnt/user-data/uploads/{SH[k]}.pdf'
    out = {'groups': []}
    with pdfplumber.open(pdf) as P:
        pg = P.pages[0]
        groups = defaultdict(list)
        for n, r in enumerate(pg.rects):
            if not r.get('fill'): continue
            if not (BOX[0] <= r['x0'] <= BOX[2] and BOX[1] <= r['top'] <= BOX[3]): continue
            groups[round(r['width'], 2)].append((n, r))
        for w, rs in groups.items():
            if len(rs) < 60 or w in (1.31,): continue
            cw = float(np.median([r['width'] for _, r in rs])); ch = float(np.median([r['height'] for _, r in rs]))
            ox = min(r['x0'] for _, r in rs); oy = min(r['top'] for _, r in rs)
            W = int(round((max(r['x1'] for _, r in rs) - ox) / cw)) + 1; H = int(round((max(r['bottom'] for _, r in rs) - oy) / ch)) + 1
            a = np.zeros((H, W, 4), np.uint8)
            for _, r in rs:
                i = int(round((r['x0'] - ox) / cw)); j = int(round((r['top'] - oy) / ch))
                ni = max(1, int(round(r['width'] / cw))); nj = max(1, int(round(r['height'] / ch)))
                a[j:j + nj, i:i + ni, :3] = rgb(r['non_stroking_color']); a[j:j + nj, i:i + ni, 3] = 255
            name = f'{k}-g{w}'
            Image.fromarray(a).save(f'/tmp/sh/L/{name}.png')
            out['groups'].append(dict(name=name, w=w, cw=cw, ch=ch, ox=ox, oy=oy, n=len(rs), order=min(n for n, _ in rs), size=[W, H]))
        for im in pg.images:
            out['image'] = dict(x0=im['x0'], top=im['top'], x1=im['x1'], bottom=im['bottom'])
    if 'image' in out:
        d = f'/tmp/sh/L/{k}-img'; subprocess.run(['pdfimages', '-png', pdf, d], check=True)
        out['image']['files'] = sorted(glob.glob(d + '*.png'))
    out['groups'].sort(key=lambda g: g['order'])
    json.dump(out, open(f'/tmp/sh/L/{k}.json', 'w'), indent=1)
    return out
if __name__ == '__main__':
    for k in (sys.argv[1:] or SH):
        o = build(k)
        print(k, [(g['name'].split('-g')[1], g['n'], g['size'], round(g['ox']), round(g['oy'])) for g in o['groups']], o.get('image'))
