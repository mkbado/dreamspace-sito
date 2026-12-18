# Rifà le immagini delle email Brevo che avevano il vecchio carattere «Dreamspace»: titoli, pulsanti e logo,
# (le immagini nuove hanno il suffisso -2: le caselle di posta tengono in memoria le vecchie con lo stesso nome)
# con BM army tutto maiuscolo (src/fonts/BMarmy.woff2) e il nuovo logo con la curvatura.
# Uso: python3 tools/email/immagini-bmarmy.py   (scrive in public/img/email/ e stampa le larghezze da mettere nell'HTML)
import io, pathlib
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
import cairosvg
ROOT = pathlib.Path(__file__).resolve().parents[2]; OUT = ROOT / 'public/img/email'
ttf = io.BytesIO(); f = TTFont(ROOT / 'src/fonts/BMarmy.woff2'); f.flavor = None; f.save(ttf)
def font(px): ttf.seek(0); return ImageFont.truetype(ttf, 12 * px)   # 1 pixel del carattere = px pixel
def text_mask(txt, px):
    fn = font(px); l, t, r, b = fn.getbbox(txt)
    m = Image.new('L', (r + px, 12 * px), 0); d = ImageDraw.Draw(m); d.fontmode = '1'
    d.text((0, 0), txt, font=fn, fill=255)
    bb = m.getbbox(); return m.crop((0, bb[1], bb[2], bb[3]))
WHITE, NIGHT = (255, 255, 255, 255), (10, 13, 36, 255)
def titolo(nome, righe, px=7, ombra=8, gap=3):
    ms = [text_mask(r, px) for r in righe]
    W = max(m.width for m in ms) + ombra; pitch = ms[0].height + gap * px
    H = pitch * (len(ms) - 1) + ms[-1].height + ombra
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, m in enumerate(ms):
        y = i * pitch
        im.paste(Image.new('RGBA', m.size, NIGHT), (ombra, y + ombra), m)
        im.paste(Image.new('RGBA', m.size, WHITE), (0, y), m)
    im.save(OUT / nome.replace('.png', '-2.png')); print(nome, im.size, 'larghezza nell\'email:', W // 2)
def pulsante(nome, testo, px=4):
    # parte dall'immagine originale (con la scritta vecchia): trova le due stelline ai lati e cancella quello che c'è in mezzo
    im = Image.open(ROOT / 'tools/email/pulsanti-originali' / nome).convert('RGBA'); d = ImageDraw.Draw(im)
    a = im.load(); cols = [x for x in range(40, 600) if any(a[x, y][0] < 120 for y in range(42, 83))]
    gruppi = []; 
    for x in cols:
        if gruppi and x - gruppi[-1][1] <= 3: gruppi[-1][1] = x
        else: gruppi.append([x, x])
    sx0, sx1 = gruppi[0][1] + 6, gruppi[-1][0] - 6
    d.rectangle((sx0, 42, sx1, 82), fill=(245, 197, 66, 255))
    m = text_mask(testo, px); x = (im.width - m.width) // 2; y = 62 - m.height // 2
    im.paste(Image.new('RGBA', m.size, (214, 160, 40, 255)), (x + px, y + px), m)   # ombra oro scuro
    im.paste(Image.new('RGBA', m.size, NIGHT), (x, y), m)
    im.save(OUT / nome.replace('.png', '-2.png')); print(nome, im.size)
titolo('titolo-conferma-it.png', ['CONFERMA LA TUA', 'ISCRIZIONE'])
titolo('titolo-conferma-en.png', ['CONFIRM YOUR', 'SUBSCRIPTION'])
titolo('titolo-benvenuto-it.png', ['BENVENUTO', 'IN AZIENDA!'])
titolo('titolo-benvenuto-en.png', ['WELCOME', 'ABOARD!'])
titolo('titolo-play24-it.png', ['TI RICORDI DI NOI?'])
for n, t in [('btn-confermo.png', 'CONFERMO'), ('btn-confirm.png', 'CONFIRM'), ('btn-firma-qui.png', 'FIRMA QUI'), ('btn-sign-here.png', 'SIGN HERE')]:
    pulsante(n, t)
png = cairosvg.svg2png(url=str(ROOT / 'public/img/logo/dreamspace-bianco.svg'), output_width=480)
Image.open(io.BytesIO(png)).save(OUT / 'logo-bianco-2.png'); print('logo-bianco-2.png')
