# copertina dei Racconti: la fila dei sei Dreamspacer rifatta con gli sprite delle schede (pixel x2)
import numpy as np
from PIL import Image
from scipy import ndimage
SKY = np.array([20, 18, 58]); LINE = 1421; S = 2
order = ['venusian-ronin', 'prof-giraf', 'lord-caramel', 'chat-blob', 'queen-illuminati', 'alligactor']
for n in ['copertina', 'copertina-en']:
    a = np.asarray(Image.open(f'/tmp/rc_orig_{n}.webp').convert('RGB')).copy()
    y0 = 1150
    reg = a[y0:LINE]; diff = np.abs(reg.astype(int) - SKY).sum(2) > 40
    lab, k = ndimage.label(diff); sz = ndimage.sum(diff, lab, range(1, k + 1))
    big = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 60])
    big = ndimage.binary_dilation(big, iterations=2)
    reg[big] = SKY
    sp = [Image.open(f'/tmp/sh/sprites/{k}-native.png') for k in order]
    tot = sum(s.width for s in sp) * S; gap = (1024 - 40 - tot) // 5
    im = Image.fromarray(a); x = 20 + (1024 - 40 - tot - gap * 5) // 2
    for s in sp:
        big_s = s.resize((s.width * S, s.height * S), Image.NEAREST)
        sh = Image.new('RGBA', big_s.size, (8, 8, 26, 150)); sh.putalpha(big_s.getchannel('A').point(lambda v: 140 if v else 0))
        im.paste(sh, (x + 3, LINE - big_s.height + 3 - 3), sh)
        im.paste(big_s, (x, LINE - big_s.height), big_s); x += big_s.width + gap
    # la linea verde acqua resta sopra le ombre
    im = np.asarray(im).copy(); orig = np.asarray(Image.open(f'/tmp/rc_orig_{n}.webp').convert('RGB')); im[LINE:LINE + 10] = orig[LINE:LINE + 10, 3:4]
    Image.fromarray(im).save(f'/home/claude/dreamspace-sito/public/img/racconti/{n}.webp', quality=92, method=6)
    Image.fromarray(im).crop((0, 1150, 1024, 1460)).save(f'/tmp/rc_new_{n}.png')
