# PDF del racconto (stesso formato di quello di Prof Giraf): copertina a tutta pagina + testo con intestazione e numeri
import re, sys, html, asyncio
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from playwright.async_api import async_playwright

ROOT = Path('/home/claude/dreamspace-sito')
FS = ROOT / 'node_modules/@fontsource'
W_PT, H_PT = 480.96, 700.08

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    return s

def body_html(md, lang):
    out = []; first = True
    for block in md.strip().split('\n\n'):
        block = block.strip()
        if block == '* * *':
            out.append('<div class="brk"></div>'); continue
        m = re.fullmatch(r'!\[(.*?)\]\((\S+) "(\w+)"\)', block)
        if m:
            alt, src, kind = m.groups(); p = (ROOT / 'public' / src.lstrip('/')).as_uri()
            if kind == 'carta':
                cap = ('Carta del gioco · <span>Dreamspace: Mission to Marsylvania</span>' if lang == 'it'
                       else 'Game card · <span>Dreamspace: Mission to Marsylvania</span>')
                out.append(f'<figure class="card"><img src="{p}" alt=""><figcaption>{cap}</figcaption></figure>')
            else:
                out.append(f'<figure class="wide"><img src="{p}" alt=""><figcaption>{html.escape(alt)}</figcaption></figure>')
            continue
        txt = inline(block)
        if first:
            txt = f'<span class="drop">{txt[0]}</span>{txt[1:]}'; out.append(f'<p class="first">{txt}</p>'); first = False
        else:
            out.append(f'<p>{txt}</p>')
    return '\n'.join(out)

def page_html(md, lang):
    head = 'RACCONTI DELLA DREAMSPACE' if lang == 'it' else 'TALES OF DREAMSPACE'
    fine = 'FINE' if lang == 'it' else 'THE END'
    f = lambda n: (FS / n).as_uri()
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>
@font-face {{ font-family: Spectral; font-weight: 400; src: url({f('spectral/files/spectral-latin-400-normal.woff2')}); }}
@font-face {{ font-family: Spectral; font-weight: 400; font-style: italic; src: url({f('spectral/files/spectral-latin-400-italic.woff2')}); }}
@font-face {{ font-family: Spectral; font-weight: 600; src: url({f('spectral/files/spectral-latin-600-normal.woff2')}); }}
@font-face {{ font-family: Fell; src: url({f('im-fell-english/files/im-fell-english-latin-400-normal.woff2')}); }}
@font-face {{ font-family: Chakra; font-weight: 600; src: url({f('chakra-petch/files/chakra-petch-latin-600-normal.woff2')}); }}
@page {{ size: {W_PT}pt {H_PT}pt; margin: 48pt 40pt 48pt 40pt;
  @top-left {{ content: "{head}"; font: 600 5.6pt Chakra, sans-serif; letter-spacing: .28em; color: #2b2d5c; vertical-align: bottom; padding-bottom: 14pt; }}
  @top-right {{ content: "Candyloon"; font: italic 6.4pt Spectral, serif; color: #8a8580; vertical-align: bottom; padding-bottom: 14pt; }}
  @bottom-center {{ content: counter(page); font: 6.4pt Spectral, serif; color: #8a8580; vertical-align: top; padding-top: 14pt; }} }}
html {{ font-family: Spectral, serif; font-size: {"11.4pt" if lang=="it" else "11.0pt"}; line-height: 1.56; color: #1d1b2a; hyphens: auto; -webkit-hyphens: auto; }}
body {{ margin: 0; }}
p {{ margin: 0; text-indent: 1.4em; text-align: justify; orphans: 2; widows: 2; }}
p.first, .brk + p, figure + p {{ text-indent: 0; }}
.drop {{ float: left; font-family: Fell, serif; font-size: 3.2em; line-height: .8; color: #9b2a52; margin: .06em .1em 0 0; }}
.brk {{ height: 2.2em; }}
figure {{ margin: 0; }}
figure.wide {{ margin: 1.1em 0 1em; break-inside: avoid; }}
figure.wide img {{ width: 100%; display: block; image-rendering: pixelated; }}
figure figcaption {{ text-align: center; font-style: italic; font-size: .86em; color: #77727f; margin-top: .4em; }}
figure.card {{ float: right; width: 34%; margin: .35em 0 .6em 1.2em; break-inside: avoid; }}
figure.card img {{ width: 100%; display: block; filter: drop-shadow(3pt 3pt 0 rgba(30,26,60,.18)); }}
figure.card figcaption {{ font: italic 5.6pt Chakra, sans-serif; letter-spacing: .04em; text-transform: uppercase; color: #77727f; line-height: 1.5; }}
figure.card figcaption span {{ color: #1aa39a; text-decoration: underline; }}
.fine {{ text-align: center; font: 600 7pt Chakra, sans-serif; letter-spacing: .4em; color: #2b2d5c; margin-top: 2.4em; text-indent: 0; }}
strong {{ font-weight: 600; }}
</style></head><body>{body_html(md, lang)}<p class="fine">{fine}</p></body></html>'''

def cover_html(img):
    return f'''<!doctype html><html><head><style>@page {{ size: {W_PT}pt {H_PT}pt; margin: 0; }} html,body {{ margin:0; }}
img {{ width: {W_PT}pt; height: {H_PT}pt; display: block; object-fit: cover; }}</style></head><body><img src="{img.as_uri()}"></body></html>'''

async def render(html_s, out):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(); tmp = Path(out).with_suffix('.html'); tmp.write_text(html_s, encoding='utf-8')
        await pg.goto(tmp.as_uri()); await pg.wait_for_timeout(400)
        await pg.pdf(path=out, prefer_css_page_size=True, print_background=True)
        await b.close()

def build(lang, md_path, cover, out):
    md = Path(md_path).read_text(encoding='utf-8')
    asyncio.run(render(cover_html(cover), '/tmp/pdfwork_cover.pdf'))
    asyncio.run(render(page_html(md, lang), '/tmp/pdfwork_text.pdf'))
    w = PdfWriter()
    for f in ['/tmp/pdfwork_cover.pdf', '/tmp/pdfwork_text.pdf']:
        for pg in PdfReader(f).pages: w.add_page(pg)
    w.add_metadata({'/Title': ('Lord Caramel e l’ultimo molo di Candyloon' if lang == 'it' else 'Lord Caramel and the Last Dock of Candyloon'), '/Author': 'Dreamspace Ltd'})
    with open(out, 'wb') as fh: w.write(fh)
    print(out, len(w.pages), 'pagine')

if __name__ == '__main__':
    R = ROOT / 'public'
    build('it', '/home/claude/work/caramel_it.md', R / 'img/racconti/caramel/copertina.webp', str(R / 'files/racconti/Lord-Caramel-e-l-ultimo-molo-di-Candyloon.pdf'))
    build('en', '/home/claude/work/caramel_en.md', R / 'img/racconti/caramel/copertina-en.webp', str(R / 'files/racconti/Lord-Caramel-and-the-Last-Dock-of-Candyloon.pdf'))
