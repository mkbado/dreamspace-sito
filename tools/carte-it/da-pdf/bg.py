import numpy as np, sys
from PIL import Image
from scipy import ndimage
sys.path.insert(0,'/tmp/ce'); from map import M
Y0, Y1, X0, X1 = 255, 632, 125, 715   # interno del riquadro dell'illustrazione (px, carta 840x1172)
def mode(code):
    n, h, w = code.shape; srt = np.sort(code, axis=0)
    best = srt[0].copy(); bestc = np.ones((h, w), int); cur = srt[0].copy(); curc = np.ones((h, w), int)
    for i in range(1, n):
        same = srt[i] == cur; curc = np.where(same, curc + 1, 1); cur = srt[i]
        upd = (curc > bestc) & (cur >= 0); best = np.where(upd, cur, best); bestc = np.where(upd, curc, bestc)
    bestc = np.where(best < 0, 0, bestc)
    return best, bestc
def build():
    A = np.stack([np.asarray(Image.open(f'/tmp/ce/out/{s}-notext.png').convert('RGB'))[Y0:Y1, X0:X1] for s in M]).astype(np.int32)
    code = (A[..., 0] << 16) | (A[..., 1] << 8) | A[..., 2]
    neg = -1 - np.arange(A.shape[0])[:, None, None]
    light = (A.min(-1) > 150) & (A[..., 2] >= A[..., 0])
    blu = light & (A[..., 2] - A[..., 0] >= 6)
    b1, c1 = mode(np.where(blu, code, neg)); b2, c2 = mode(np.where(light, code, neg))
    # vicino al centro dell'alone lo sfondo è sempre azzurro: lì vince l'azzurro
    yy, xx = np.mgrid[0:Y1 - Y0, 0:X1 - X0]; cx, cy = (X1 - X0) / 2, (Y1 - Y0) / 2 + 20
    centre = np.hypot(xx - cx, yy - cy) < 150
    best = np.where((centre & (c1 >= 1)) | (c1 >= c2), b1, b2)
    bg = np.stack([(best >> 16) & 255, (best >> 8) & 255, best & 255], -1).astype(np.uint8)
    # dove nessuna carta lascia vedere lo sfondo (centro dell'alone) lo ricostruiamo: lì l'alone è una sfumatura liscia
    import cv2
    hole = (centre & (c1 == 0)).astype(np.uint8) * 255
    hole = cv2.dilate(hole, np.ones((5, 5), np.uint8))
    bg = cv2.inpaint(np.ascontiguousarray(bg[..., ::-1]), hole, 9, cv2.INPAINT_TELEA)[..., ::-1]
    bg = np.ascontiguousarray(bg)
    Image.fromarray(bg).save('/tmp/ce/bg.png')
    return bg
def sprite_mask(a, bg):
    d = np.abs(a[Y0:Y1, X0:X1].astype(int) - bg.astype(int)).sum(2) > 24
    lab, n = ndimage.label(ndimage.binary_dilation(d, iterations=2))
    sizes = ndimage.sum(d, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz > 600])
    return ndimage.binary_fill_holes(keep & ndimage.binary_dilation(d, iterations=1))
if __name__ == '__main__':
    bg = build()
    for s in M:
        a = np.asarray(Image.open(f'/tmp/ce/out/{s}-notext.png').convert('RGB'))
        m = sprite_mask(a, bg); ys, xs = np.where(m)
        print(f'{s:28s} sprite y {Y0+ys.min()}-{Y0+ys.max()} x {X0+xs.min()}-{X0+xs.max()}')
