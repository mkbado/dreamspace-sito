"""Riscrive il nome in italiano in cima alle carte -it (nomi in nomi.json).

Uso: python3 titoli.py <cartella carte> <cartella di partenza -it> [solo-questa]
Cancella il nome inglese (pixel azzurri nel riquadro in alto) e scrive quello italiano
con il carattere Dreamspace Display, nello stesso colore, centrato.
"""
import json, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

QUI = os.path.dirname(os.path.abspath(__file__))
FONT_WOFF = os.path.join(QUI, '../../src/fonts/DreamspaceDisplay.woff2')
TTF = '/tmp/itc/dd.ttf'
if not os.path.exists(TTF):
    f = TTFont(FONT_WOFF); f.flavor = None; os.makedirs('/tmp/itc', exist_ok=True); f.save(TTF)

COLORE = (7, 160, 183)
X0, X1, Y0, Y1 = 42, 378, 78, 133   # zona del titolo
LARG = 318                            # larghezza massima del testo

def maschera(a):
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    m = (b - r > 60) & (g - r > 40) & (r < 140)
    out = np.zeros(m.shape, np.uint8)
    out[Y0:Y1, X0:X1] = m[Y0:Y1, X0:X1]
    return cv2.dilate(out * 255, np.ones((5, 5), np.uint8))

def righe(testo, font, d, una=False):
    w = lambda s: d.textlength(s, font=font) + 1
    if w(testo) <= LARG: return [testo]
    if una: return None
    parole = testo.split(' ')
    best = None
    for i in range(1, len(parole)):
        a, b = ' '.join(parole[:i]), ' '.join(parole[i:])
        if w(a) <= LARG and w(b) <= LARG:
            score = abs(w(a) - w(b))
            if best is None or score < best[0]: best = (score, [a, b])
    return best[1] if best else None

def scrivi(img, testo, sotto):
    d = ImageDraw.Draw(img)
    testo = testo.upper()
    for size in (25, 24, 23, 22, 21, 20, 19, 18):
        font = ImageFont.truetype(TTF, size)
        r = righe(testo, font, d, una=sotto)
        if r and (len(r) == 1 or size <= 23): break
    cap = round(size * 0.56)
    if len(r) == 1:
        tops = [105 - cap if sotto else round((91 + 105) / 2 - cap / 2)]
    else:
        tops = [87, 113]
    for riga, top in zip(r, tops):
        tw = d.textlength(riga, font=font)
        x = round(210 - tw / 2)
        # in Pillow la y è l'alto della «ascent»: spostiamo in modo che l'alto delle maiuscole sia a top
        bb = d.textbbox((0, 0), 'H', font=font)
        # il carattere del sito è più sottile di quello delle carte: lo ingrassiamo di un pixel
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            d.text((x + dx, top - bb[1] + dy), riga, font=font, fill=COLORE)
    return size, r

def main():
    carte, sorgente = sys.argv[1], sys.argv[2]
    solo = sys.argv[3] if len(sys.argv) > 3 else None
    nomi = json.load(open(os.path.join(QUI, 'nomi.json'), encoding='utf-8'))
    for nome, it in nomi.items():
        if solo and nome != solo: continue
        src = os.path.join(sorgente, f'{nome}-it.webp')
        a = np.asarray(Image.open(src).convert('RGB'))
        m = maschera(a)
        pulita = cv2.inpaint(np.ascontiguousarray(a[..., ::-1]), m, 4, cv2.INPAINT_TELEA)[..., ::-1]
        img = Image.fromarray(np.ascontiguousarray(pulita))
        # carte con il sottotitolo (ATTACCO, CURA…) sotto al nome: il nome deve stare su una riga
        g = a[110:130, 100:320].astype(int)
        sotto = bool(((g.max(2) < 110) & (abs(g[..., 2] - g[..., 0]) < 30)).sum() > 20)
        size, r = scrivi(img, it, sotto)
        img.save(os.path.join(carte, f'{nome}-it.webp'), quality=92)
        print(nome, size, r)

if __name__ == '__main__':
    main()
