import sys, numpy as np
sys.path.insert(0,'/tmp/sh'); import grid
from PIL import Image
def period(a, axis):
    d = np.any(np.abs(np.diff(a, axis=axis)) > 40, axis=2).sum(axis=1 - axis).astype(float); d -= d.mean()
    n = np.arange(len(d))
    best = max(((np.abs(np.sum(d * np.exp(-2j * np.pi * n / p))), p) for p in np.arange(13.8, 14.8, 0.002)))
    p = best[1]; ph = np.angle(np.sum(d * np.exp(-2j * np.pi * n / p)))
    return p, (-ph / (2 * np.pi) * p) % p + 0.5
def native(k):
    a, o = grid.render_illu(k)
    px, ox = period(a, 1); py, oy = period(a, 0)
    p = (px + py) / 2
    xs = np.arange(ox + p / 2 - p, a.shape[1], p); ys = np.arange(oy + p / 2 - p, a.shape[0], p)
    xs = xs[(xs >= 2) & (xs < a.shape[1] - 2)]; ys = ys[(ys >= 2) & (ys < a.shape[0] - 2)]
    out = np.zeros((len(ys), len(xs), 3), np.uint8)
    r = int(p * 0.25)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            blk = a[int(y) - r:int(y) + r + 1, int(x) - r:int(x) + r + 1].reshape(-1, 3)
            v, c = np.unique(blk, axis=0, return_counts=True); out[j, i] = v[c.argmax()]
    info = dict(p=p, x0=o[0] * grid.R + xs[0] - p / 2, y0=o[1] * grid.R + ys[0] - p / 2)  # angolo della prima cella, in px a R=10
    return out, info
if __name__ == '__main__':
    import json
    k = sys.argv[1]; out, info = native(k)
    Image.fromarray(out).save(f'/tmp/sh/r/{k}-native.png'); json.dump(info, open(f'/tmp/sh/r/{k}-native.json', 'w'))
    print(k, out.shape, info)
