# Copertina dei «Racconti della Dreamspace Ltd» (IT/EN) con il nuovo logo e i testi in BM army.
# Parte dalle copertine originali in tools/copertine/originali: copre logo e titoli con un pezzo di cielo stellato
# preso dalla stessa copertina, poi disegna logo, titolo e sottotitolo. Uso: python3 tools/copertine/racconti.py
import io, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps
from fontTools.ttLib import TTFont
import cairosvg
ROOT = pathlib.Path(__file__).resolve().parents[2]
ttf = io.BytesIO(); f = TTFont(ROOT / 'src/fonts/BMarmy.woff2'); f.flavor = None; f.save(ttf)
def mask(txt, px):
    ttf.seek(0); fn = ImageFont.truetype(ttf, 12 * px); r = fn.getbbox(txt)[2]
    m = Image.new('L', (r + px, 12 * px), 0); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((0, 0), txt, font=fn, fill=255)
    return m.crop(m.getbbox())
def scritta(im, txt, px, y, colore, ombra, off):
    m = mask(txt, px); x = (im.width - m.width) // 2
    im.paste(Image.new('RGB', m.size, ombra), (x + off, y + off), m); im.paste(Image.new('RGB', m.size, colore), (x, y), m)
    return y + m.height
CREMA, ORO, OMBRA = (250, 243, 230), (242, 198, 88), (8, 4, 20)
def copertina(src, out, titolo, sotto):
    im = Image.open(src).convert('RGB')
    cielo = im.crop((0, 760, 1024, 1040))                    # cielo vuoto sotto i titoli
    for i, y in enumerate(range(186, 750, 280)):
        pezzo = cielo if i % 2 == 0 else ImageOps.mirror(cielo)
        im.paste(pezzo.crop((0, 0, 1024, min(280, 750 - y))), (0, y))
    png = cairosvg.svg2png(url=str(ROOT / 'public/img/logo/dreamspace-bianco.svg'), output_width=730)
    lg = Image.open(io.BytesIO(png)).convert('RGBA')
    sh = Image.new('RGBA', lg.size, OMBRA + (255,)); sh.putalpha(lg.getchannel('A'))
    x = (1024 - lg.width) // 2; im.paste(sh, (x + 6, 206 + 6), sh); im.paste(lg, (x, 206), lg)
    m = mask(titolo, 1); px = min(18, 840 // m.width)      # il titolo più grande che sta nella larghezza
    h_tit = 8 * px; h_sot = 8 * 4; spazio = 34
    y0 = 400 + (330 - (h_tit + spazio + h_sot)) // 2          # centrati nello spazio fra logo e cielo
    y = scritta(im, titolo, px, y0, CREMA, OMBRA, max(6, px * 3 // 2))
    scritta(im, sotto, 4, y + spazio, ORO, OMBRA, 4)
    im.save(out, quality=92); print(out, 'pixel titolo', px)
copertina(ROOT / 'tools/copertine/originali/racconti-copertina.webp', ROOT / 'public/img/racconti/copertina.webp', 'RACCONTI', 'DELLA DREAMSPACE LTD')
copertina(ROOT / 'tools/copertine/originali/racconti-copertina-en.webp', ROOT / 'public/img/racconti/copertina-en.webp', 'TALES', 'OF DREAMSPACE LTD')
