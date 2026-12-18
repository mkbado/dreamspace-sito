# Aggiunge a BM army le lettere accentate italiane e la punteggiatura tipografica, disegnate sulla stessa griglia (1 pixel = 100 unità)
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
src, out = sys.argv[1], sys.argv[2]
f = TTFont(src); gs = f.getGlyphSet(); cm = f.getBestCmap(); hmtx = f['hmtx']; glyf = f['glyf']
P = 100
def rects(pen, cells):
    for (cx, cy) in cells:  # cella: colonna cx, riga cy (riga 1 = sopra la linea di base)
        x0, y0, x1, y1 = cx*P, (cy-1)*P, (cx+1)*P, cy*P
        pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
def art(rows, top):  # rows: stringhe dall'alto, top = numero della riga più alta
    return [(x, top-i) for i, r in enumerate(rows) for x, c in enumerate(r) if c == '#']
def new(name, uni, adv, base=None, cells=(), drop_above=None):
    pen = TTGlyphPen(None)
    if base:
        rp = DecomposingRecordingPen(gs); gs[cm[ord(base)]].draw(rp)
        # se serve, toglie i contorni sopra una certa riga (il puntino della i)
        contours=[]; cur=[]
        for op,a in rp.value:
            cur.append((op,a))
            if op in ('closePath','endPath'): contours.append(cur); cur=[]
        for c in contours:
            ys=[pt[1] for op,a in c for pt in a]
            if drop_above is not None and ys and min(ys) >= drop_above: continue
            for op,a in c: getattr(pen, op)(*a)
    rects(pen, cells)
    glyf[name] = pen.glyph(); hmtx[name] = (adv, 0)
    order = f.getGlyphOrder()
    if name not in order: order.append(name); f.setGlyphOrder(order)
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap[uni] = name
grave_l = art(['.##.....', '..##....'], 9); acute_l = art(['...##...', '..##....'], 9)
grave_u = art(['..##....'], 10); acute_u = art(['...##...'], 10)
adv = lambda ch: hmtx[cm[ord(ch)]][0]
for ch, base, acc in [('à','a',grave_l),('è','e',grave_l),('é','e',acute_l),('ò','o',grave_l),('ó','o',acute_l),('ù','u',grave_l),('ú','u',acute_l),
                      ('À','A',grave_u),('È','E',grave_u),('É','E',acute_u),('Ò','O',grave_u),('Ó','O',acute_u),('Ù','U',grave_u),('Ú','U',acute_u)]:
    new('uni%04X' % ord(ch), ord(ch), adv(base), base, acc)
# i accentate: la i senza puntino + accento stretto
new('uni00EC', 0xEC, 400, 'i', art(['##.', '.##'], 8), drop_above=600)
new('uni00ED', 0xED, 400, 'i', art(['.##', '##.'], 8), drop_above=600)
new('uni00CC', 0xCC, adv('I'), 'I', art(['#.'], 10)); new('uni00CD', 0xCD, adv('I'), 'I', art(['.#'], 10))
# apostrofi e virgolette tipografiche: stessa forma dell'apostrofo dritto / delle virgolette
q = cm[ord("'")]; dq = cm[ord('"')]
for uni in (0x2019, 0x2018): 
    t=[t for t in f['cmap'].tables if t.isUnicode()]; [tt.cmap.__setitem__(uni, q) for tt in t]
for uni in (0x201C, 0x201D):
    [tt.cmap.__setitem__(uni, dq) for tt in f['cmap'].tables if tt.isUnicode()]
# lineette, puntini, puntino centrale, virgolette basse
new('endash', 0x2013, 700, None, art(['######'], 4))
new('emdash', 0x2014, 1100, None, art(['##########'], 4))
new('ellipsis', 0x2026, 900, None, art(['##.##.##', '##.##.##'], 2))
new('periodcentered', 0xB7, 400, None, art(['##', '##'], 5))
new('guillemotleft', 0xAB, 900, None, art(['..#..#', '.#..#.', '#..#..', '.#..#.', '..#..#'], 6))
new('guillemotright', 0xBB, 900, None, art(['#..#..', '.#..#.', '..#..#', '.#..#.', '#..#..'], 6))
# solo maiuscole, come la scritta del logo: le minuscole (anche accentate) usano il disegno della maiuscola
for t in f['cmap'].tables:
    if not t.isUnicode(): continue
    for lo in list(t.cmap):
        up = ord(chr(lo).upper()) if len(chr(lo).upper()) == 1 else lo
        if up != lo and up in t.cmap: t.cmap[lo] = t.cmap[up]
# nome della famiglia
for r in f['name'].names:
    if r.nameID in (1, 16): r.string = 'BM army'
f['maxp'].numGlyphs = len(f.getGlyphOrder())
f.flavor = 'woff2'; f.save(out)
print('ok', len(f.getGlyphOrder()))
