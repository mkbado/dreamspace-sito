"""Raccoglie i testi scritti nel codice (L('it','en') nei componenti e le voci di src/i18n/ui.ts)
in src/content/testi.json, così si possono modificare dal pannello. Le modifiche già fatte restano:
ogni voce si riconosce dalla sua «chiave» (il testo italiano originale, o ui:<nome> per le voci fisse)."""
import json, re, glob, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
P = 'src/content/testi.json'
ZONE = {
  'pages/[lang]/index.astro': 'Home', 'components/SpaceFX.astro': 'Home: portale d’ingresso', 'components/GameCard.astro': 'Schede dei giochi da tavolo',
  'components/CardNotify.astro': 'Moduli «Avvisami» nelle schede', 'components/WipMedia.astro': 'Copertine «In lavorazione»',
  'pages/[lang]/[section]/index.astro': 'Pagine elenco (Giochi da tavolo, Giochi di ruolo, Romanzi)', 'pages/[lang]/[section]/[slug].astro': 'Pagina di un gioco da tavolo',
  'components/BannerSpots.astro': 'Gioco da tavolo: banner con i personaggi', 'components/DreamspacerSheets.astro': 'Gioco da tavolo: schede dei Dreamspacer',
  'components/DreamTesters.astro': 'Dream-tester', 'components/Playtest.astro': 'Dream-tester', 'components/Quotes.astro': 'Citazioni',
  'components/CircoloPage.astro': 'Il Circolo del Venerdì', 'components/SettingPage.astro': 'Meriggio', 'components/OneShotPage.astro': 'One-shot (Babbo Natale)',
  'components/DownloadGate.astro': 'Download con iscrizione', 'components/DownloadThanks.astro': 'Download: grazie', 'components/NotifyBox.astro': 'Iscrizione alla lista',
  'components/NovelList.astro': 'Romanzi: elenco capitoli', 'components/NovelHome.astro': 'Romanzi: pagina del romanzo', 'pages/[lang]/[section]/[slug]/[chapter].astro': 'Romanzi: pagina di lettura',
}
s1 = r"'((?:[^'\\\n]|\\.)*)'"
pat = re.compile(r"\bL\(\s*" + s1 + r"\s*,\s*" + s1 + r"\s*\)")
unq = lambda x: x.replace("\\'", "'")
found = []
for f in sorted(glob.glob('src/**/*.astro', recursive=True)):
    rel = f[4:]; zona = ZONE.get(rel, rel.split('/')[-1].replace('.astro', ''))
    for m in pat.finditer(open(f).read()):
        it, en = unq(m.group(1)), unq(m.group(2))
        if len(it) < 3: continue
        found.append({'chiave': it, 'zona': zona, 'it': it, 'en': en})
# voci fisse (menu, pulsanti, piè di pagina…)
ui = open('src/i18n/ui.ts').read()
blk = lambda lang: ui.split(f'\n  {lang}: {{', 1)[1].split('\n  },', 1)[0]
kv = re.compile(r"'([\w.]+)':\s*" + s1)
en = {k: unq(v) for k, v in kv.findall(blk('en'))}
ZUI = {'nav': 'Menu', 'footer': 'Piè di pagina', 'home': 'Home', 'game': 'Pagina di un gioco da tavolo', 'rpg': 'Pagina di un gioco di ruolo', 'card': 'Schede', 'list': 'Iscrizione alla lista', 'meta': 'Motori di ricerca', 'crumb': 'Menu'}
for k, v in kv.findall(blk('it')):
    found.append({'chiave': 'ui:' + k, 'zona': ZUI.get(k.split('.')[0], 'Testi generali'), 'it': unq(v), 'en': en.get(k, '')})
old = {}
if os.path.exists(P):
    for v in json.load(open(P)).get('voci', []): old[v['chiave']] = v
seen, voci = set(), []
for v in found:
    if v['chiave'] in seen: continue
    seen.add(v['chiave'])
    o = old.get(v['chiave'])
    voci.append({**v, 'it': o['it'], 'en': o['en']} if o else v)
voci.sort(key=lambda v: v['zona'])
data = json.load(open(P)) if os.path.exists(P) else {}
data['voci'] = voci
data.setdefault('immagini', {'logo': '/img/logo-dreamspace.svg', 'portale': '/img/home/portale.webp', 'insegna': '/img/home/insegna.svg',
                             'carrozza': '/img/circolo/px/la-carrozza.png', 'monete': '/img/meriggio/mo/monete.webp'})
json.dump(data, open(P, 'w'), ensure_ascii=False, indent=2)
print('testi:', len(voci), '· modificati nel pannello e conservati:', sum(1 for v in voci if v['chiave'] in old and (old[v['chiave']]['it'] != v['chiave'] and not v['chiave'].startswith('ui:'))))
