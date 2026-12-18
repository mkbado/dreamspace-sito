# Logo Dreamspace Limited: la scritta DREAMSPACE è composta con BM army (il carattere originale del logo),
# la scritta LIMITED resta quella del logo precedente. Uso:
#   python3 tools/logo/genera.py BMarmy.TTF logo-precedente.svg cartella-di-uscita
# Scrive: dreamspace-<colore>.svg (con e senza stella) e logo-dreamspace.svg per l'intestazione del sito.
import sys, re, os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
ttf, old, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
f = TTFont(ttf); gs = f.getGlyphSet(); cm = f.getBestCmap(); hm = f['hmtx']
X0, X1, TOP = 26, 1005, 16           # stessa larghezza e stesso margine del logo precedente
word = 'DREAMSPACE'
total = sum(hm[cm[ord(c)]][0] for c in word) - 100   # senza lo spazio dopo l'ultima lettera
s = (X1 - X0) / total
CAP = 800
# Effetto curvatura come nel logo originale: il bordo in alto è dritto, quello in basso fa un arco.
# Le lettere ai lati sono alte H_LATI, quelle al centro H_CENTRO, e in mezzo l'altezza cambia come una parabola.
H_LATI, H_CENTRO = 110.5, 73.0
XC, HALF = (X0 + X1) / 2, (X1 - X0) / 2
def alt(X): u = (X - XC) / HALF; return H_CENTRO + (H_LATI - H_CENTRO) * u * u
base = TOP + H_LATI
def glyph_path(ch, x0):
    rp = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(rp)
    d = []
    for op, a in rp.value:
        if op == 'moveTo': d.append('M')
        if op in ('moveTo', 'lineTo'):
            x, y = a[0]; x = round(x / 100) * 100; y = round(y / 100) * 100   # griglia di pixel esatta
            X = X0 + (x0 + x) * s
            d.append(f'{X:.3f},{TOP + (CAP - y) / CAP * alt(X):.3f}')
        elif op == 'closePath': d.append('Z')
    return ' '.join(d).replace('M ', 'M')
paths = []; x = 0
for i, ch in enumerate(word):
    paths.append(f'    <g id="dreamspace-{i+1}-{ch.lower()}"><path d="{glyph_path(ch, x)}" fill-rule="nonzero"/></g>')
    x += hm[cm[ord(ch)]][0]
src = open(old).read()
limited = re.search(r'<g id="limited"[^>]*>(.*?)\n  </g>', src, re.S).group(1)
LIM_OLD_Y = 153; LIM_Y = 153   # LIMITED resta dov'era nel logo originale
limited = limited.replace(f'{LIM_OLD_Y})', f'{LIM_Y})')
H = LIM_Y + 23 + 29                  # stessa altezza totale del logo originale (205)
STAR = 'M4,0 5,0 5,2 6,2 6,3 7,3 7,4 9,4 9,5 7,5 7,6 6,6 6,7 5,7 5,9 4,9 4,7 3,7 3,6 2,6 2,5 0,5 0,4 2,4 2,3 3,3 3,2 4,2Z'
def svg(name, color, star=False, tight=True, title=''):
    vb_y, vb_h = (12, LIM_Y + 23 + 4 - 12 + (77 if star else 0)) if tight else (0, H + (77 if star else 0))
    vb = f'22 {vb_y} 987 {vb_h}' if tight else f'0 0 1032 {vb_h}'
    w, h = vb.split()[2:]
    body = f'  <g id="dreamspace" fill="{color}">\n' + '\n'.join(paths) + f'\n  </g>\n  <g id="limited" fill="{color}">{limited}\n  </g>'
    if star:
        body = (f'  <g id="stella" fill="#08BCBB" transform="translate(486.5 16) scale(6.444444444444)"><path d="{STAR}"/></g>\n'
                f'  <g id="scritta" transform="translate(0 77)">\n' + body.replace('\n', '\n  ') + '\n  </g>')
    open(os.path.join(out, name), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}" role="img" aria-labelledby="titolo">\n  <title id="titolo">{title}</title>\n{body}\n</svg>\n')
svg('dreamspace-bianco.svg', '#FFFFFF', title='Dreamspace Limited - Bianco')
svg('dreamspace-blu.svg', '#101630', title='Dreamspace Limited - Blu notte')
svg('dreamspace-bianco-stella.svg', '#FFFFFF', star=True, title='Dreamspace Limited - Bianco - stella turchese centrata')
svg('dreamspace-blu-stella.svg', '#101630', star=True, title='Dreamspace Limited - Blu notte - stella turchese centrata')
svg('Dreamspace_Blu_Notte.svg', '#101630', tight=False, title='Dreamspace Limited - Blu notte')
svg('Dreamspace_Crema.svg', '#FFF4DC', tight=False, title='Dreamspace Limited - Crema')
svg('Dreamspace_Bianco.svg', '#FFFFFF', tight=False, title='Dreamspace Limited - Bianco')
print('altezza', H, 'limited', LIM_Y)
