import numpy as np, sys
from PIL import Image
def to_native(path):
    s = np.asarray(Image.open(path).convert('RGBA')).astype(int)
    res = []
    for axis in (1, 0):
        d = np.any(np.abs(np.diff(s, axis=axis)) > 40, axis=2).sum(axis=1 - axis).astype(float); d -= d.mean(); n = np.arange(len(d))
        best = max(((abs(np.sum(d * np.exp(-2j * np.pi * n / p))), p) for p in np.arange(4, 12, 0.002)))
        p = best[1]; ph = np.angle(np.sum(d * np.exp(-2j * np.pi * n / p))); res.append((p, (-ph / (2 * np.pi) * p) % p + 0.5))
    (px, ox), (py, oy) = res
    xs = np.arange(ox + px / 2 - px, s.shape[1], px); ys = np.arange(oy + py / 2 - py, s.shape[0], py)
    xs = xs[(xs >= 0) & (xs < s.shape[1])]; ys = ys[(ys >= 0) & (ys < s.shape[0])]
    out = s[ys.astype(int)[:, None], xs.astype(int)[None, :]].astype(np.uint8)
    out[..., 3] = np.where(out[..., 3] > 127, 255, 0)
    return out, (px, py)
if __name__ == '__main__':
    o, p = to_native(sys.argv[1]); Image.fromarray(o).save(sys.argv[2]); print(o.shape, p)
