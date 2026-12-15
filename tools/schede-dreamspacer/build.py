import sys, json, re
sys.path.insert(0, '/tmp/sh'); sys.path.insert(0, '/tmp/ce')
import numpy as np, pdfplumber
from PIL import Image, ImageDraw, ImageFont
from common import src, SH, SC
from fontTools.ttLib import TTFont
F8 = '/tmp/ce/8-bit-Arcade-In.ttf'; FD = '/tmp/ce/DePixel-Breit.cff'; FR = '/tmp/sh/Rockwell-Regular.ttf'; FM = '/tmp/sh/MyriadPro-Regular.cff'
TT8 = set(TTFont(F8).getBestCmap())
def font(path, pt): return ImageFont.truetype(path, max(6, round(pt * SC)))

IT = {
 'Job Title': 'Ruolo', 'Planet': 'Pianeta', 'briefcase': 'Valigetta',
 'SPELLCASTER': 'INCANTATORE', 'FIGHTER': 'COMBATTENTE', 'EXPLORER': 'ESPLORATORE', 'VENUS B-41': 'VENERE B-41',
 'weapon': 'ARMA', 'ARMOR': 'ARMATURA', 'SPELL': 'MAGIA', 'ALLY': 'ALLEATO', 'other': 'ALTRO',
 'STAts': 'STATISTICHE', 'starter': 'starter', 'ABILITIES LV1': 'ABILITÀ LV 1', 'ABILITIES LV 1': 'ABILITÀ LV 1',
 'Life': 'VITA', 'mana': 'MANA', 'Speed': 'VELOCITÀ', 'attack': 'ATTACCO', 'defense': 'DIFESA',
}
STARTER = {'prof-giraf': ('SAVANNAH DART', 'DARDO DI SAVANYA'), 'lord-caramel': ('SUGAR SWORD', 'SPADA ZUCCHERATA'), 'chat-blob': ('LAPTOP', 'LAPTOP'),
           'queen-illuminati': ('MENTAL BURST', 'MENTAL BURST'), 'venusian-ronin': ('RONIN ARMOR', 'CORAZZA DEL RONIN'), 'alligactor': ("CHEATER'S CARDS", 'CARTE DEL BARO')}
AB = json.load(open('/tmp/sh/abilita.json'))

def rgb_of(chars, orig, nt):
    xs0 = int(min(c['x0'] for c in chars) * SC); xs1 = int(max(c['x1'] for c in chars) * SC)
    ys0 = int(min(c['top'] for c in chars) * SC); ys1 = int(max(c['bottom'] for c in chars) * SC)
    o = orig[ys0:ys1, xs0:xs1].reshape(-1, 3).astype(int); n = nt[ys0:ys1, xs0:xs1].reshape(-1, 3).astype(int)
    diff = np.abs(o - n).sum(1) > 60
    if diff.sum() < 4: return None
    v, c = np.unique(o[diff], axis=0, return_counts=True)
    return tuple(int(x) for x in v[c.argmax()])

def items(k, orig, nt):
    with pdfplumber.open(src(k)) as pdf:
        ch = [c for c in pdf.pages[0].chars]
    # parole: stessi font/size/colore/riga, separate da spazi o buchi grandi
    rows = {}
    for c in ch:
        key = (c['fontname'].split('+')[-1], round(c['size'], 1), round(c['top']), str(c['non_stroking_color']))
        rows.setdefault(key, []).append(c)
    out = []
    for key, cs in rows.items():
        cs.sort(key=lambda c: c['x0']); cur = []
        def flush():
            t = ''.join(c['text'] for c in cur).strip()
            if t:
                out.append(dict(text=t, font=key[0], size=key[1], top=min(c['top'] for c in cur), bottom=max(c['bottom'] for c in cur),
                                x0=min(c['x0'] for c in cur if c['text'].strip()), x1=max(c['x1'] for c in cur if c['text'].strip()), chars=[c for c in cur if c['text'].strip()]))
        for c in cs:
            if cur and (c['x0'] - cur[-1]['x1'] > key[1] * 0.9):
                flush(); cur = []
            cur.append(c)
        flush()
    # le etichette della valigetta a volte sono un'unica parola ("ARMORSPELLALLY"): le separiamo
    WORDS = ['weapon', 'ARMOR', 'SPELL', 'ALLY', 'other', 'WEAPON', 'OTHER', 'armor', 'spell', 'ally']
    split = []
    for it in out:
        if 195 < it['top'] < 225 and it['font'].startswith('8-bit'):
            cs = it['chars']; i = 0
            while i < len(cs):
                txt = ''.join(c['text'] for c in cs[i:])
                w = next((w for w in WORDS if txt.startswith(w)), None)
                n = len(w) if w else len(cs) - i
                part = cs[i:i + n]
                split.append(dict(it, text=''.join(c['text'] for c in part), x0=part[0]['x0'], x1=part[-1]['x1'], chars=part)); i += n
        else: split.append(it)
    out = split
    vis = []
    for it in out:
        col = rgb_of(it['chars'], orig, nt)
        if col is None: continue
        it['rgb'] = col; vis.append(it)
    return vis

def draw8(d, x, y_top, text, pt, col, center=False, maxw=None):
    """testo col carattere 8-bit (ripiego DePixel per i segni che non ha); y_top = cima delle maiuscole"""
    while True:
        f = font(F8, pt); fb = font(FD, pt * 0.5)
        w = sum(d.textlength(ch, font=f if ord(ch) in TT8 else fb) for ch in text)
        if not maxw or w <= maxw * SC or pt < 7: break
        pt *= 0.94
    hb = d.textbbox((0, 0), 'H', font=f)
    X = x * SC - (w / 2 if center else 0); Y = y_top * SC - hb[1]
    for ch in text:
        if ord(ch) in TT8: d.text((X, Y), ch, font=f, fill=col); X += d.textlength(ch, font=f)
        elif ch in 'ÀÈÌÒÙàèìòù':
            base = {'À': 'A', 'È': 'E', 'Ì': 'I', 'Ò': 'O', 'Ù': 'U'}[ch.upper()]
            d.text((X, Y), base, font=f, fill=col); cw = d.textlength(base, font=f)
            u = max(2, round((hb[3] - hb[1]) / 7)); gx = X + cw / 2 - u; gy = Y + hb[1] - u * 3
            d.rectangle((gx - u, gy, gx, gy + u - 1), fill=col); d.rectangle((gx, gy + u, gx + u, gy + 2 * u - 1), fill=col); X += cw
        else:
            gb = d.textbbox((0, 0), ch, font=fb); d.text((X, Y + (hb[1] + hb[3]) / 2 - (gb[1] + gb[3]) / 2), ch, font=fb, fill=col); X += d.textlength(ch, font=fb)
    return X / SC

def cap_top(it):
    # la cima delle maiuscole nel PDF: top + (ascent - capHeight); la misuriamo dal disegno originale
    return it.get('captop', it['top'])

# ---------- icone ----------
from scipy import ndimage
def cut(arr, y0, y1, x0, x1, sc=SC):
    reg = arr[int(y0 * sc):int(y1 * sc), int(x0 * sc):int(x1 * sc)].astype(int)
    m = reg.min(2) < 235
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=1))
    big = max(range(1, n + 1), key=lambda i: (lab == i).sum())
    mm = ndimage.binary_fill_holes(lab == big)
    ys, xs = np.where(mm)
    rgba = np.dstack([reg.astype(np.uint8), (mm * 255).astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return Image.fromarray(rgba)
def load_icons():
    nt = np.asarray(Image.open('/tmp/sh/r/prof-giraf-notext.png').convert('RGB'))
    ic = {'life': cut(nt, 271, 295, 42, 67), 'mana': cut(nt, 299, 324, 42, 67), 'speed': cut(nt, 330, 353, 42, 67),
          'atk': cut(nt, 359, 382, 42, 67), 'def': cut(nt, 388, 412, 42, 67)}
    import it as ITM  # carte ITEM: il dado
    sys.path.insert(0, '/tmp/ce')
    a = np.asarray(Image.open('/tmp/ce/out/guards-helmet-notext.png').convert('RGB'))
    b = ITM.box(a); icos = ITM.icons(a, b)
    ic['die'] = icos[1].convert('RGBA')
    d = np.asarray(ic['die']).copy(); d[..., 3] = np.where(np.asarray(ic['die'].convert('RGB')).astype(int).min(2) > 238, 0, 255); ic['die'] = Image.fromarray(d)
    sk = Image.open('/home/claude/dreamspace-sito/public/img/marsylvania/icons/skull.png').convert('RGBA'); ic['skull'] = sk
    return ic

ABOX = (360.7, 268.0, 590.0, 414.7); SBOX = (217.0, 268.0, 348.3, 414.7)
TOKEN = re.compile(r'\{(\w+)\}[,.;:)]*|[^\s{]+')

def ab_layout(d, abil, lang, ink, col, ic, body_pt, name_pt):
    fb = font(FD, body_pt); fm = font(FM, name_pt * 0.75)
    maxw = (ABOX[2] - ABOX[0] - 22) * SC
    lh = body_pt * 1.45 * SC; ih = round(body_pt * 1.35 * SC)
    blocks = []
    for ab in abil:
        name, passive, text = ab[lang]
        tag = (' [PASSIVA]' if lang == 'it' else ' [PASSIVE]') if passive else ''
        if ab.get('cost'): tag = (' [COSTO: ' if lang == 'it' else ' [COST: ') + ab['cost'] + ']'
        # parole e icone
        toks = re.findall(r'\{\w+\}[,.;:)]*|[^\s{]+', text)
        def tw(t):
            m = re.fullmatch(r'\{(\w+)\}(.*)', t)
            if m:
                im = ic[m.group(1)]; return im.size[0] * ih / im.size[1] + (d.textlength(m.group(2), font=fb) + 2 if m.group(2) else 0)
            return d.textlength(t, font=fb)
        sp = d.textlength(' ', font=fb)
        lines, cur, w = [], [], 0
        for t in toks:
            if t == '|':
                if cur: lines.append(cur)
                cur, w = [], 0; continue
            ww = tw(t)
            if cur and w + sp + ww > maxw: lines.append(cur); cur, w = [t], ww
            else: w = w + (sp if cur else 0) + ww; cur.append(t)
        if cur: lines.append(cur)
        blocks.append((name, tag, lines, tw, sp))
    nh = name_pt * 0.5 * SC
    f8 = font(F8, name_pt)
    def namelines(b):
        w = d.textlength(b[0], font=f8) / SC + tag_w(d, b[1], name_pt, ic)
        return 2 if w > (ABOX[2] - ABOX[0] - 22) else 1
    total = sum(namelines(b) * (nh + 4 * SC / 3) + 4 * SC / 3 + len(b[2]) * lh for b in blocks) + (len(blocks) - 1) * 10 * SC
    return blocks, total, lh, ih, fb, fm, nh

def _tag_parts(tag): return re.split(r'(\{\w+\})', tag)
def _tag_icon(d, pt, ic, name):
    f = font(F8, pt); hb = d.textbbox((0, 0), 'H', font=f); h = round((hb[3] - hb[1]) * 1.55)
    im = ic[name]; return im.resize((round(im.size[0] * h / im.size[1]), h), Image.NEAREST), hb
def tag_w(d, tag, pt, ic):
    w = 0
    for p in _tag_parts(tag):
        m = re.fullmatch(r'\{(\w+)\}', p)
        if m: w += _tag_icon(d, pt, ic, m.group(1))[0].size[0] / SC + 1
        elif p:
            f = font(F8, pt); fb = font(FD, pt * 0.5); w += sum(d.textlength(ch, font=f if ord(ch) in TT8 else fb) for ch in p) / SC
    return w
def draw_tag(img, d, x, y_top, tag, pt, col, ic):
    for p in _tag_parts(tag):
        m = re.fullmatch(r'\{(\w+)\}', p)
        if m:
            im, hb = _tag_icon(d, pt, ic, m.group(1)); cap = (hb[3] - hb[1])
            img.paste(im, (round(x * SC), round(y_top * SC + cap / 2 - im.size[1] / 2)), im); x += im.size[0] / SC + 1
        elif p: x = draw8(d, x, y_top, p, pt, col)
    return x

def draw_abilities(img, d, k, lang, col, ic):
    abil = AB[k]
    for body_pt, name_pt in ((9.5, 17), (9, 16), (8.5, 15), (8, 14), (7.5, 13), (7, 12)):
        blocks, total, lh, ih, fb, fm, nh = ab_layout(d, abil, lang, (0, 0, 0), col, ic, body_pt, name_pt)
        if total <= (ABOX[3] - ABOX[1] - 16) * SC: break
    x0 = (ABOX[0] + 11) * SC
    y = (ABOX[1] * SC) + ((ABOX[3] - ABOX[1]) * SC - total) / 2
    for name, tag, lines, tw, sp in blocks:
        endx = draw8(d, x0 / SC, y / SC, name, name_pt, col, maxw=(ABOX[2] - ABOX[0] - 22))
        if tag:
            # [PASSIVA] subito dopo il nome, come sulla scheda; se non ci sta va sotto
            tw_ = tag_w(d, tag, name_pt, ic)
            if endx + tw_ <= ABOX[2] - 10: draw_tag(img, d, endx, y / SC, tag, name_pt, col, ic)
            else: y += nh + 4 * SC / 3; draw_tag(img, d, x0 / SC, y / SC, tag.strip(), name_pt, col, ic)
        y += nh + 8 * SC / 3
        asc = d.textbbox((0, 0), 'H', font=fb)
        for ln in lines:
            x = x0; mid = y + lh / 2
            for t in ln:
                m = re.fullmatch(r'\{(\w+)\}(.*)', t)
                if m:
                    im = ic[m.group(1)]; iw = round(im.size[0] * ih / im.size[1])
                    im2 = im.resize((iw, ih), Image.NEAREST); img.paste(im2, (round(x), round(mid - ih / 2)), im2); x += iw
                    if m.group(2): d.text((x + 2, mid - (asc[1] + asc[3]) / 2), m.group(2), font=fb, fill=(0, 0, 0)); x += d.textlength(m.group(2), font=fb) + 2
                else:
                    d.text((x, mid - (asc[1] + asc[3]) / 2), t, font=fb, fill=(0, 0, 0)); x += d.textlength(t, font=fb)
                x += sp
            y += lh
        y += 10 * SC

ZOOM = {'prof-giraf': (1.1, 50, 106), 'chat-blob': (1.2, 45, 108)}

def illustration(img, k):
    import json as J
    nat = f'/tmp/sh/r/{k}-native-fix.png'
    import os
    if not os.path.exists(nat): nat = f'/tmp/sh/r/{k}-native.png'
    a = Image.open(nat).convert('RGB'); info = J.load(open(f'/tmp/sh/r/{k}-native.json'))
    p = info['p'] * SC / 10; X0 = info['x0'] * SC / 10; Y0 = info['y0'] * SC / 10
    arr = np.asarray(a).astype(int)
    # fin dove arriva la scena piena (prima della dissolvenza a quadretti): misurato sul disegno originale,
    # così gli oggetti chiari aggiunti (le carte di Alligactor) non la accorciano
    orig_arr = np.asarray(Image.open(f'/tmp/sh/r/{k}-native.png').convert('RGB')).astype(int)
    whiteish = (orig_arr.min(2) > 200).mean(0)
    stop = next((i for i in range(arr.shape[1] // 2, arr.shape[1]) if whiteish[i] > 0.05), arr.shape[1]) - 1
    # ingrandimento della scena per i personaggi più piccoli: (fattore, punto fermo x, y in pixel d'arte)
    z, ax, ay = ZOOM.get(k, (1.0, 0, 0))
    box = (ax - ax / z, ay - ay / z, ax + (stop - ax) / z, ay + (a.size[1] - ay) / z)
    big = a.resize((round(stop * p), round(a.size[1] * p)), Image.NEAREST, box=box)
    img.paste(big, (round(X0), round(Y0)))
    if z != 1.0:
        # la dissolvenza a quadretti resta sulla griglia originale, ma prende i colori della scena ingrandita
        for j in range(a.size[1]):
            for i in range(stop, a.size[0]):
                c = arr[j, i]
                if c.min() > 190: continue                      # quadretto di sfondo: resta com'è
                sx = int(ax + (i + 0.5 - ax) / z); sy = int(ay + (j + 0.5 - ay) / z)
                if not (0 <= sx < a.size[0] and 0 <= sy < a.size[1]): continue
                col = tuple(int(v) for v in arr[sy, sx])
                if min(col) > 190: col = tuple(int(v) for v in c)
                x0 = round(X0 + i * p); y0 = round(Y0 + j * p)
                img.paste(col, (x0, y0, round(X0 + (i + 1) * p), round(Y0 + (j + 1) * p)))

def seams(a):
    # righe chiare di 1-2 px che il rendering del PDF lascia dentro le icone della valigetta (es. il gatto dell'Alleato)
    y0, y1, x0, x1 = 420, 660, 1060, 1840
    r = a[y0:y1, x0:x1].astype(int)
    for _ in range(2):
        for t in (1, 2):
            up = r[:-2 * t] if t else r; mid = r[t:-t]; dn = r[2 * t:]
            light = mid.min(2) > 200
            # a questa scala un pixel del disegno è alto ~8 px: una riga chiara di 1-2 px fra due pixel scuri è una giunzione
            dark = (up.max(2) < 190) & (dn.max(2) < 190)
            fix = light & dark
            mid[fix] = up[fix]
    a[y0:y1, x0:x1] = r.astype(np.uint8)
    return a

def compose(k, lang, ic):
    orig = np.asarray(Image.open(f'/tmp/sh/r/{k}.png').convert('RGB'))
    nt = np.asarray(Image.open(f'/tmp/sh/r/{k}-notext.png').convert('RGB'))
    img = Image.fromarray(seams(nt.copy())); import illu2, illu3; illu3.illustration(img, k); img = illu2.hairlines(img); d = ImageDraw.Draw(img)
    its = items(k, orig, nt)
    # cima delle maiuscole misurata sul disegno originale
    for it in its:
        x0, x1 = int(it['x0'] * SC), int(it['x1'] * SC); y0, y1 = int(it['top'] * SC), int(it['bottom'] * SC) + 2
        df = np.abs(orig[y0:y1, x0:x1].astype(int) - nt[y0:y1, x0:x1].astype(int)).sum(2) > 60
        rows = np.where(df.any(1))[0]
        it['capbot'] = (y0 + rows.max()) / SC if len(rows) else it['bottom']
        if it['font'].startswith('8-bit'): ff = font(F8, it['size']); ch = 'H'
        else: ff = font(FD, it['size']); ch = 'H'
        hb = d.textbbox((0, 0), ch, font=ff)
        it['captop'] = it['capbot'] - (hb[3] - hb[1] - 1) / SC
    title_col = next(it['rgb'] for it in its if it['font'].startswith('8-bit') and it['size'] >= 30 and it['top'] < 80)
    its.sort(key=lambda it: 0 if it['font'].startswith('8-bit') else 1)
    for it in its:
        t, f, x, y = it['text'], it['font'], it['x0'], it['captop']
        if it['x0'] >= 355 and it['top'] > 255: continue          # abilità: le ridisegniamo noi
        if SBOX[0] <= it['x0'] < SBOX[2] and it['top'] > 255: continue   # nome dello starter: dopo
        tt = IT.get(t, IT.get(t.strip(':'), t)) if lang == 'it' else t
        if f.startswith('Rockwell'):
            fr = font(FR, it['size']); hb = d.textbbox((0, 0), ':', font=fr)
            # i due punti seguono la parola prima: li rimettiamo dopo di lei
            it['skip'] = True; continue
        if f.startswith('Myriad') or f.startswith('AdobeAr'): continue
        if f.startswith('8-bit'):
            if 195 < it['top'] < 225:   # etichette sotto le caselle della valigetta
                draw8(d, (it['x0'] + it['x1']) / 2, y, tt.upper(), it['size'], it['rgb'], center=True, maxw=(it['x1'] - it['x0']) + 8)
            elif it['x0'] < 205 and it['top'] > 255 and t.isdigit():
                draw8(d, (it['x0'] + it['x1']) / 2, y, tt, it['size'], it['rgb'], center=True)
            else:
                maxw = None
                if 225 < it['top'] < 250:   # intestazioni dei tre riquadri
                    maxw = {0: 130, 1: 100, 2: 200}[0 if it['x0'] < 200 else 1 if it['x0'] < 350 else 2]
                if it['top'] < 80 and it['size'] >= 30: maxw = 230
                endx = draw8(d, x, y, tt.upper() if lang == 'it' else tt, it['size'], it['rgb'], maxw=maxw)
                it['endx'] = endx
                # due punti dopo etichette e intestazioni
                if (60 < it['top'] < 150 and it['size'] >= 20) or (225 < it['top'] < 250):
                    fr = font(FR, 12 if it['top'] < 150 else 18); hb = d.textbbox((0, 0), ':', font=fr)
                    cap = it['capbot'] - it['captop']
                    d.text((endx * SC + 1, (it['capbot'] + 1) * SC - hb[3]), ':', font=fr, fill=it['rgb'])
                    it['colon_end'] = endx + (hb[2] + 2) / SC
        elif f.startswith('DePixel'):
            fd = font(FD, it['size']); hb = d.textbbox((0, 0), 'H', font=fd)
            # i valori (ruolo, pianeta) partono dopo l'etichetta, che in italiano ha un'altra lunghezza
            lab = [o for o in its if o.get('colon_end') and abs(o['capbot'] - it['capbot']) < 4]
            if lab: x = lab[0]['colon_end'] + 4
            d.text((x * SC, y * SC - hb[1]), tt, font=fd, fill=it['rgb'])
    # valori dopo le etichette: riallineati in base alla nuova larghezza dell'etichetta (solo italiano)
    # nome dello starter: centrato nel suo riquadro, sotto l'immagine
    st = [it for it in its if SBOX[0] <= it['x0'] < SBOX[2] and it['top'] > 255 and it['font'].startswith('8-bit')]
    if st:
        name = STARTER[k][1 if lang == 'it' else 0]; size = st[0]['size']; top = min(i['captop'] for i in st)
        words = name.split(' ')
        fx = font(F8, size)
        lines = [name] if d.textlength(name, font=fx) <= (SBOX[2] - SBOX[0] - 16) * SC else None
        if not lines:
            best = None
            for i in range(1, len(words)):
                a_, b_ = ' '.join(words[:i]), ' '.join(words[i:]); sc = max(d.textlength(a_, font=fx), d.textlength(b_, font=fx))
                if best is None or sc < best[0]: best = (sc, [a_, b_])
            lines = best[1]
        pitch = 12.5 * size / 22
        bottom = max(i['capbot'] for i in st)
        top = bottom - (len(lines) - 1) * pitch - (st[0]['capbot'] - st[0]['captop'])
        for li, ln in enumerate(lines):
            draw8(d, (SBOX[0] + SBOX[2]) / 2, top + li * pitch, ln, size, st[0]['rgb'], center=True, maxw=SBOX[2] - SBOX[0] - 14)
    draw_abilities(img, d, k, lang, title_col, ic)
    return img, its
