import sys, json, re
sys.path.insert(0,'/tmp/ce')
from map import M, BASE
from al_map import AL
M.update(AL)
import numpy as np, pdfplumber
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
S = 1172/206.929; XOFF = (153.071*S - 840)/2
BODY = ImageFont.truetype('/tmp/ce/DePixel-Breit.cff', round(6*S))
TIT = lambda pt: ImageFont.truetype('/tmp/ce/8-bit-Arcade-In.ttf', round(pt*S))
COST = ImageFont.truetype('/tmp/ce/8-bit-Arcade-In.ttf', round(14*S))
TT8 = set(__import__('fontTools.ttLib',fromlist=['TTFont']).TTFont('/tmp/ce/8-bit-Arcade-In.ttf').getBestCmap())
testi = json.load(open('/home/claude/dreamspace-sito/tools/carte-it/testi.json'))
nomi = json.load(open('/home/claude/dreamspace-sito/tools/carte-it/nomi.json'))
INK = (35, 31, 32)

def box(a):
    g = a.mean(2)
    col = g[:, 200]; ys = np.where(col < 90)[0]; ys = ys[ys > 640]
    top = ys[ys < 760].max() + 1 if (ys < 760).any() else 701
    bot = ys[ys > 900].min() - 1
    row = g[top + 8]; xs = np.where(row < 90)[0]
    left = xs[xs < 200].max() + 1; right = xs[xs > 640].min() - 1
    return left, top, right, bot

def icons(a, b):
    l, t, r, bo = b
    sub = a[t+6:bo-40, l+6:r-6].astype(int)
    nonwhite = (sub.min(2) < 235)
    lab, n = ndimage.label(ndimage.binary_dilation(nonwhite, iterations=3))
    out = []
    for sl in ndimage.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) < 14: continue
        crop = Image.fromarray(a[t+6+y0:t+6+y1, l+6+x0:l+6+x1].astype('uint8'))
        out.append(((t+6+y0+y1)/2, l+6+x0, crop))
    out.sort(key=lambda o: (round(o[0] / 30), o[1]))
    return [o[2] for o in out]

def tokens(s):
    return re.findall(r'\{\d+\}[,.;:]*|[^\s{]+', s)

def layout(text, icos, maxw, font):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    sp = d.textlength(' ', font=font)
    def w(tok):
        m = re.fullmatch(r'\{(\d+)\}([,.;:]*)', tok)
        return icos[int(m.group(1))].size[0] + (d.textlength(m.group(2), font=font) + 2 if m.group(2) else 0) if m else d.textlength(tok, font=font)
    lines = []
    for forced in text.split('|'):
        cur = []
        for tok in tokens(forced):
            trial = cur + [tok]
            # la punteggiatura resta attaccata all'icona prima
            tw = sum(w(x) for x in trial) + sp * (len(trial) - 1)
            if cur and tw > maxw: lines.append(cur); cur = [tok]
            else: cur = trial
        if cur: lines.append(cur)
    return lines, w, sp

def draw_line(img, d, line, w, sp, font, cx, ymid, icos):
    total = sum(w(x) for x in line) + sp * (len(line) - 1)
    x = cx - total / 2
    asc = d.textbbox((0, 0), 'H', font=font)
    for i, tok in enumerate(line):
        m = re.fullmatch(r'\{(\d+)\}([,.;:]*)', tok)
        if m:
            ic = icos[int(m.group(1))]
            img.paste(ic, (round(x), round(ymid - ic.size[1] / 2)))
            if m.group(2): d.text((round(x + ic.size[0] + 2), round(ymid - (asc[1] + asc[3]) / 2)), m.group(2), font=font, fill=INK)
        else:
            # i segni di punteggiatura dopo un'icona stanno attaccati
            d.text((round(x), round(ymid - (asc[1] + asc[3]) / 2)), tok, font=font, fill=INK)
        x += w(tok) + sp

def title_color(slug):
    with pdfplumber.open(BASE + M[slug]) as pdf:
        for c in pdf.pages[0].chars:
            if '8-bit' in c['fontname'] and c['top'] < 60:
                C, Mm, Y, K = c['non_stroking_color']
                return tuple(round(255 * (1 - v) * (1 - K)) for v in (C, Mm, Y)), c['top']
    return (7, 160, 183), 30

def en_title_block(slug):
    a = np.asarray(Image.open(f'/tmp/ce/out/{slug}.png').convert('RGB')).astype(int)
    reg = a[200:330, 120:720]
    m = (reg[..., 2] - reg[..., 0] > 60) & (reg[..., 1] - reg[..., 0] > 40) & (reg[..., 0] < 150)
    ys = np.where(m.sum(1) > 3)[0]
    return 200 + ys.min(), 200 + ys.max()

def title_layout(d, name, maxw=96):
    grave = [i for i, ch in enumerate(name) if ch in 'àèìòùÀÈÌÒÙ']
    name = name.translate(str.maketrans('àèìòùÀÈÌÒÙ', 'aeiouAEIOU'))
    for pt in (16, 15, 14, 13, 12, 11, 10):
        f = TIT(pt); fb = ImageFont.truetype('/tmp/ce/DePixel-Breit.cff', round(pt * 0.55 * S))
        def tw(s, f=f, fb=fb): return sum(d.textlength(ch, font=f if ord(ch) in TT8 else fb) for ch in s)
        words = name.split(' '); lines = None
        if tw(name) <= maxw * S: lines = [name]
        else:
            best = None
            for i in range(1, len(words)):
                a_, b_ = ' '.join(words[:i]), ' '.join(words[i:])
                if tw(a_) <= maxw * S and tw(b_) <= maxw * S:
                    sc = abs(tw(a_) - tw(b_))
                    if best is None or sc < best[0]: best = (sc, [a_, b_])
            lines = best[1] if best else None
        if lines: break
    pitch = 9 * S * pt / 16
    hb = d.textbbox((0, 0), 'H', font=f); cap = hb[3] - hb[1]
    top = 228 if pt >= 14 else 232
    bottom = top + cap + pitch * (len(lines) - 1)
    return dict(name=name, grave=grave, pt=pt, f=f, fb=fb, tw=tw, lines=lines, pitch=pitch, hb=hb, cap=cap, top=top, bottom=bottom)

def draw_title(img, d, L, col):
    f, fb, tw, lines, pitch, hb, cap = L['f'], L['fb'], L['tw'], L['lines'], L['pitch'], L['hb'], L['cap']
    y0 = L['top'] - hb[1]
    for li, ln in enumerate(lines):
        x = 840 / 2 - tw(ln) / 2; y = y0 + li * pitch
        for ch in ln:
            ff = f if ord(ch) in TT8 else fb
            if ff is f: dy = 0
            else:
                gb = d.textbbox((0, 0), ch, font=ff)
                dy = (hb[1] - gb[1]) if ch in "'’" else (hb[1] + cap / 2 - (gb[1] + gb[3]) / 2)
            d.text((x, y + dy), ch, font=ff, fill=col)
            x += d.textlength(ch, font=ff)
        # accento grave disegnato a mano sopra le vocali (il carattere non lo ha)
        start = sum(len(l) + 1 for l in lines[:li])
        xx = 840 / 2 - tw(ln) / 2
        for ci, ch in enumerate(ln):
            if start + ci in L['grave']:
                cw = d.textlength(ch, font=f); u = max(3, round(cap / 7))
                gx = xx + cw / 2 - u; gy = y + hb[1] - u * 3
                d.rectangle((gx - u, gy, gx, gy + u - 1), fill=col); d.rectangle((gx, gy + u, gx + u, gy + 2 * u - 1), fill=col)
            xx += d.textlength(ch, font=f if ord(ch) in TT8 else fb)

def title_col(slug):
    ea = np.asarray(Image.open(f'/tmp/ce/out/{slug}.png').convert('RGB'))[220:320, 120:720].reshape(-1, 3).astype(int)
    m = (ea[:, 2] - ea[:, 0] > 60) & (ea[:, 1] - ea[:, 0] > 40) & (ea[:, 0] < 150)
    vals, cnt = np.unique(ea[m], axis=0, return_counts=True); return tuple(int(v) for v in vals[cnt.argmax()])

EN = {"service-rifle-b-43": "Service Rifle B-43", "breach-carbine": "Breach Carbine", "blood-seekers-dagger": "Blood Seekers' Dagger",
      "druidic-staff": "Druidic Staff", "plasma-gun": "Plasma Gun", "blessed-blade": "Blessed Blade", "nuwa-studded-leather": "Nuwa Studded Leather",
      "guards-helmet": "Guards' Helmet", "nuwa-sandmantle": "Nuwa Sandmantle", "alliance-armor": "Alliance Armor", "cloak-of-invisibility": "Cloak of Invisibility",
      "reactive-shield-harness": "Reactive Shield Harness", "fiery-ray": "Fiery Ray", "laser-dart": "Laser Dart", "alchemical-healing": "Alchemical Healing",
      "plasma-blast": "Plasma Blast", "vampiric-touch": "Vampiric Touch", "holy-light": "Holy Light", "full-energy-drink": "Full-Energy Drink",
      "multiverse-goggles": "Multiverse Goggles", "surfurius-jetpack": "Surfurius JetPack", "holy-water": "Holy Water", "mystic-tablet": "Mystic Tablet",
      "vial-of-sunlight": "Vial of Sunlight", "yathos-sword": "Yatho's Sword", "shivas-staff": "Shiva's Staff", "mamas-magic-bile": "Mama's Magic Bile"}
EN.update({'alatar-dreamspace-spellcaster': 'Alatar Dreamspace Spellcaster', 'artur-werebear': 'Artur Werebear', 'bt1084-fearless-android': 'BT1084 Fearless Android', 'bip-multiverse-firefly': 'Bip Multiverse Firefly', 'cisco-dreamspace-steed': 'Cisco Dreamspace Steed', 'ekey-young-alchemist': 'Ekey Young Alchemist', 'endira-vampire-hunter': 'Endira Vampire Hunter', 'juan-tin-can-robot': 'Juan Tin-Can Robot', 'kurian-brave-guard': 'Kurian Brave Guard', 'maali-exiled-savage': 'Maali Exiled Savage', 'pixel-dreamspace-assistant': 'Pixel Dreamspace Assistant', 'tulipa-forest-dryad': 'Tulipa Forest Dryad'})
def en_name(slug): return EN[slug]

import bg as BGM
BG = np.asarray(Image.open('/tmp/ce/bg.png'))
def place_sprite(img, a, target_top):
    """sposta in giù l'illustrazione se è troppo vicina al nome (senza uscire dal riquadro)"""
    m = BGM.sprite_mask(a, BG); ys, xs = np.where(m)
    top, bot = BGM.Y0 + ys.min(), BGM.Y0 + ys.max()
    room = (BGM.Y1 - 1) - bot
    dy = int(max(0, min(target_top - top, room)))
    if dy <= 0: return 0
    reg = np.array(img)[BGM.Y0:BGM.Y1, BGM.X0:BGM.X1].copy()
    out = reg.copy(); out[m] = BG[m]
    m2 = np.zeros_like(m); m2[dy:] = m[:-dy]
    src = np.zeros_like(reg); src[dy:] = reg[:-dy]
    out[m2] = src[m2]
    arr = np.array(img); arr[BGM.Y0:BGM.Y1, BGM.X0:BGM.X1] = out
    img.paste(Image.fromarray(arr))
    return dy

# testi inglesi riscritti dove il linguaggio va uniformato («ADD 1» -> «GET +1»)
EN_T = {'plasma-gun': ['GET +1 {0}, IF YOU ARE AN EXPLORER, RECOVER 1 {1} AFTER YOU DEFEAT AN ENEMY'],
        'holy-light': ['!COST 3 {0}', 'ROLL 5 {1},|GET +1 {2} AGAINST {3}']}
# sottotipo sotto il nome (dal file delle statistiche): incantesimi e consumabili
SUBT = {'fiery-ray': 'ATTACK', 'laser-dart': 'ATTACK', 'plasma-blast': 'ATTACK', 'vampiric-touch': 'ATTACK', 'holy-light': 'ATTACK',
        'alchemical-healing': 'HEALING', 'mamas-magic-bile': 'BUFF', 'full-energy-drink': 'CONSUMABLE', 'holy-water': 'CONSUMABLE'}
SUB_IT = {'SPELL': 'INCANTESIMO', 'ATTACK': 'ATTACCO', 'HEALING': 'CURA', 'CONSUMABLE': 'CONSUMABILE', 'BUFF': 'POTENZIAMENTO'}
GAP = 40   # px tra il fondo del nome (o del sottotitolo) e la cima dell'illustrazione

def make(slug, lang, out):
    base = Image.open(f'/tmp/ce/out/{slug}-notext.png').convert('RGB'); a = np.asarray(base)
    orig = np.asarray(Image.open(f'/tmp/ce/out/{slug}.png').convert('RGB'))
    b = box(a)
    if slug in AL:
        # carte Alleato: in cima al riquadro ci sono i cuori della vita, il testo va sotto
        l_, t_, r_, bo_ = b; sub_ = a[t_ + 6:bo_ - 40, l_ + 6:r_ - 6].astype(int)
        red = (sub_[..., 0] > 190) & (sub_[..., 1] < 90) & (sub_[..., 2] < 90)
        rows = np.where(red.sum(1) > 2)[0]; rows = rows[rows < 120]
        b = (l_, t_ + 6 + rows.max() + 8, r_, bo_)
    icos = icons(a, b)
    img = base.copy(); d = ImageDraw.Draw(img)
    l, t, r, bo = b
    # testo del riquadro in basso
    if (lang == 'en' and slug not in EN_T) or not testi[slug]['t']:
        arr = np.array(img); arr[t:bo + 1, l:r + 1] = orig[t:bo + 1, l:r + 1]; img = Image.fromarray(arr); d = ImageDraw.Draw(img)
    else:
        d.rectangle((l + 4, t + (0 if slug in AL else 4), r - 4, bo - 46), fill=(255, 255, 255))
        blocks = []
        for para in (EN_T[slug] if lang == 'en' else testi[slug]['t']):
            if para.startswith('!'):
                ls, w, sp = layout(para[1:], icos, (r - l) - 60, COST); blocks.append((ls, w, sp, COST, 14 * S * 0.9))
            else:
                ls, w, sp = layout(para, icos, (r - l) - 70, BODY); blocks.append((ls, w, sp, BODY, 10 * S))
        if sum(len(bl[0]) for bl in blocks) >= 5:   # testo lungo: righe un po' più strette, così non tocca l'icona del tipo
            blocks = [(a_, b_, c_, f_, p_ * 0.9) for a_, b_, c_, f_, p_ in blocks]
        total = sum(len(bl[0]) * bl[4] for bl in blocks) + 4 * S * (len(blocks) - 1)
        y = (t + bo - (40 if slug in AL else 30)) / 2 - total / 2
        for ls, w, sp, f, pitch in blocks:
            for ln in ls:
                draw_line(img, d, ln, w, sp, f, (l + r) / 2, y + pitch / 2, icos); y += pitch
            y += 4 * S
    # nome, sottotitolo e illustrazione
    nm = nomi[slug] if lang == 'it' else en_name(slug)
    if slug in AL: nm = nm.replace(',', '')   # come sulle carte del grafico: niente virgola
    L = title_layout(d, nm)
    if slug in SUBT and len(L['lines']) > 1:
        # con il sottotitolo serve spazio: se il nome ci sta su una riga (un po' più piccolo) lo mettiamo su una
        L1 = title_layout(d, nm, maxw=104)
        if len(L1['lines']) == 1 and L1['pt'] >= 11: L = L1
    with pdfplumber.open(BASE + M[slug]) as pdf:
        sub = [c for c in pdf.pages[0].chars if 'DePixel' in c['fontname'] and 50 < c['top'] < 80 and c['text'].strip()]
    bottom = L['bottom']
    size = sub[0]['size'] if sub else 6.0
    if slug in SUBT: sub = True
    if sub:
        txt = SUBT.get(slug) or ''.join(c['text'] for c in sub); txt = SUB_IT.get(txt, txt) if lang == 'it' else txt
        fs = ImageFont.truetype('/tmp/ce/DePixel-Breit.cff', round(size * S))
        sb = d.textbbox((0, 0), txt, font=fs); yy = bottom + 18 - sb[1]
        bottom = yy + sb[3]
    dy = place_sprite(img, np.asarray(img), bottom + GAP)
    d = ImageDraw.Draw(img)
    draw_title(img, d, L, title_col(slug))
    if sub: d.text((420 - d.textlength(txt, font=fs) / 2, yy), txt, font=fs, fill=INK)
    img.save(out, quality=92)
    return dy, L['pt'], len(L['lines'])

if __name__ == '__main__':
    only = sys.argv[1:] or list(M)
    for slug in only:
        for lang in ('en', 'it'):
            r = make(slug, lang, f'/tmp/ce/out/{slug}' + ('-it' if lang == 'it' else '') + '-fin.webp')
            print(slug, lang, 'sposta', r[0], 'pt', r[1], 'righe', r[2])
