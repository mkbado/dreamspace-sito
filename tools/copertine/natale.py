# «La scomparsa di Babbo Natale» / «Santa Claus is missing»: copertina quadrata e scheda (card) con i titoli in BM army.
# Il disegno senza scritte è public/img/natale/copertina.webp: la copertina quadrata ne è un ritaglio ingrandito 1,33 volte.
# Uso: python3 tools/copertine/natale.py
import io, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
ROOT = pathlib.Path(__file__).resolve().parents[2]; N = ROOT / 'public/img/natale'; O = ROOT / 'tools/copertine/originali'
ttf = io.BytesIO(); f = TTFont(ROOT / 'src/fonts/BMarmy.woff2'); f.flavor = None; f.save(ttf)
def mask(txt, px, track=0):
    ttf.seek(0); fn = ImageFont.truetype(ttf, 12 * px)
    W = sum(fn.getbbox(c)[2] + px + track for c in txt) + 20
    m = Image.new('L', (W, 14 * px), 0); d = ImageDraw.Draw(m); d.fontmode = '1'; x = 0
    for c in txt:
        d.text((x, 0), c, font=fn, fill=255); x += fn.getlength(c) + track
    return m.crop(m.getbbox())
CREMA, ROSSO, ROSSO_SCURO, GIALLINO, OMBRA = (250, 243, 232), (194, 26, 50), (110, 12, 32), (250, 238, 196), (14, 12, 40)
def grande(im, txt, px, cy):
    m = mask(txt, px); pad = 12
    big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    bordo = big.filter(ImageFilter.MaxFilter(9))               # contorno rosso di 4 pixel
    x = (im.width - big.width) // 2; y = round(cy - big.height / 2)
    im.paste(Image.new('RGB', big.size, ROSSO_SCURO), (x, y + 6), bordo)   # ombra sotto
    im.paste(Image.new('RGB', big.size, ROSSO), (x, y), bordo)
    im.paste(Image.new('RGB', big.size, CREMA), (x, y), big)
def piccolo(im, txt, px, track, cy):
    m = mask(txt, px, track); x = (im.width - m.width) // 2; y = round(cy - m.height / 2)
    im.paste(Image.new('RGB', m.size, OMBRA), (x + 3, y + 3), m); im.paste(Image.new('RGB', m.size, GIALLINO), (x, y), m)
import cv2
def base(nome, rects):
    # copertina quadrata originale senza le scritte: i pixel delle lettere (crema e rosso) vengono ricostruiti
    # riga per riga dal cielo a destra e a sinistra
    a = np.array(Image.open(O / nome).convert('RGB')).astype(int); R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    lettere = ((R > 200) & (G > 185) & (B > 150)) | ((R > 70) & (R > G + 40) & (R > B + 15))
    m = np.zeros(R.shape, bool)
    for x0, y0, x1, y1 in rects: m[y0:y1, x0:x1] = lettere[y0:y1, x0:x1]
    m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    o = a.astype(float)
    for y in range(a.shape[0]):
        if not m[y].any(): continue
        xs = np.where(~m[y])[0]
        for ch in range(3): o[y, m[y], ch] = np.interp(np.where(m[y])[0], xs, a[y, xs, ch])
    bl = cv2.GaussianBlur(o.astype(np.float32), (1, 9), 0); o[m] = bl[m]
    return Image.fromarray(o.clip(0, 255).astype(np.uint8))
it = base('natale-copertina-quadrata.webp', [(190, 35, 730, 85), (270, 90, 640, 190), (240, 190, 660, 300)]); piccolo(it, 'LA SCOMPARSA DI', 3, 8, 60); grande(it, 'BABBO', 7, 139); grande(it, 'NATALE', 7, 239)
en = base('natale-copertina-quadrata-en.webp', [(40, 40, 820, 150), (210, 170, 690, 230)]); grande(en, 'SANTA CLAUS', 7, 94); piccolo(en, 'IS MISSING', 3, 16, 200)
for im, n in [(it, 'copertina-quadrata'), (en, 'copertina-quadrata-en')]:
    im.save(N / f'{n}.webp', quality=92)
for im, n in [(it, 'card'), (en, 'card-en')]:
    card = Image.open(O / f'natale-{n}.webp').convert('RGB')    # sfondo sfocato della scheda originale
    card.paste(im.resize((520, 520), Image.LANCZOS), (220, 40)); card.save(N / f'{n}.webp', quality=90)
print('ok')
