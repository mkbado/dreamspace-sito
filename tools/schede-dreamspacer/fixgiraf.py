from PIL import Image, ImageDraw
import numpy as np
a = np.asarray(Image.open('/tmp/sh/r/prof-giraf-native.png').convert('RGB')).copy()
P = {'A': (45, 54, 77), 'B': (75, 38, 36), 'D': (115, 199, 166), 'F': (147, 113, 178), 'I': (201, 181, 139), 'K': (247, 184, 86), 'J': (225, 151, 57), 'd': (160, 225, 200), '.': None}
# monocolo ridisegnato: anello beige con bordo scuro e lente verde acqua piena, agganciato al laccio (B) e appoggiato sul muso
x0, y0 = 62, 38
G = [
    ".AAAA.",
    "AIdDIA",
    "AIDDIA",
    "AIDDIA",
    ".AAAA.",
]
# prima ripuliamo il cielo dove stava il vecchio monocolo (celle che erano lente/anello sopra il cielo)
for y in range(37, 44):
    for x in range(62, 71):
        if tuple(a[y, x]) in (P['D'], P['I']) : a[y, x] = P['F']
for j, row in enumerate(G):
    for i, ch in enumerate(row):
        if P.get(ch): a[y0 + j, x0 + i] = P[ch]
Image.fromarray(a).save('/tmp/sh/r/prof-giraf-native-fix.png')
x0v, y0v, x1v, y1v = 40, 25, 80, 60
c = Image.fromarray(a).crop((x0v, y0v, x1v, y1v)); o = Image.open('/tmp/sh/r/prof-giraf-native.png').convert('RGB').crop((x0v, y0v, x1v, y1v))
Z = 12; out = Image.new('RGB', (c.size[0] * Z * 2 + 10, c.size[1] * Z), 'white')
out.paste(o.resize((c.size[0] * Z, c.size[1] * Z), Image.NEAREST), (0, 0)); out.paste(c.resize((c.size[0] * Z, c.size[1] * Z), Image.NEAREST), (c.size[0] * Z + 10, 0))
out.save('/tmp/sh/head2.png')

# fiamma: via i pixel isolati e i buchi di un pixel, così il vortice ha bordi più puliti
from collections import Counter
b = a.copy()
def isfire(c):
    r, g, bl = (int(v) for v in c)
    return r > 170 and bl < 110 and r - bl > 100
X0, X1, Y0, Y1 = 3, 46, 36, 69
for _ in range(2):
    src = b.copy()
    for y in range(Y0, Y1):
        for x in range(X0, X1):
            nb = [tuple(src[y + dy, x + dx]) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx)]
            nf = sum(isfire(c) for c in nb)
            if isfire(src[y, x]) and nf <= 1:
                b[y, x] = Counter(c for c in nb if not isfire(c)).most_common(1)[0][0]
            elif not isfire(src[y, x]) and nf >= 7 and tuple(src[y, x]) != (45, 54, 77):
                b[y, x] = Counter(c for c in nb if isfire(c)).most_common(1)[0][0]
a = b
Image.fromarray(a).save('/tmp/sh/r/prof-giraf-native-fix.png')
