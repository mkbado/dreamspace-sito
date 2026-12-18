# Il sito Dreamspace è tutto in maiuscolo (body { text-transform: uppercase }), ma solo i testi in DePixel e BM army:
# le pagine con caratteri a tema (Circolo del Venerdì, Lorwyn, lettura dei romanzi...) restano come sono scritte.
# Questo script trova nei CSS tutte le regole che impostano un altro carattere e scrive in global.css
# un elenco :where(...) { text-transform: none } fra i segni «inizio/fine elenco caratteri a tema».
# Rilanciarlo quando si aggiunge una regola con un carattere diverso:  python3 tools/stile/maiuscolo.py
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
OK = re.compile(r"--font-(body|label|pixel)|DePixel|BM army|inherit|initial|unset", re.I)
sels = set()
files = list((ROOT / 'src').rglob('*.css')) + list((ROOT / 'src').rglob('*.astro'))
for f in files:
    txt = f.read_text(encoding='utf8')
    if f.suffix == '.astro':
        txt = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', txt, re.S))
    txt = re.sub(r'/\*.*?\*/', '', txt, flags=re.S)
    if 'inizio elenco caratteri a tema' in txt:
        txt = re.sub(r':where\([^{]*\)\s*\{\s*text-transform:\s*none;\s*\}', '', txt)
    for m in re.finditer(r'([^{}@;]+)\{([^{}]*)\}', txt):
        sel, body = m.group(1).strip(), m.group(2)
        val = None
        mm = re.search(r'(?:^|;|\s)font-family\s*:\s*([^;]+)', body)
        if mm: val = mm.group(1)
        else:
            mm = re.search(r'(?:^|;|\s)font\s*:\s*([^;]+)', body)
            if mm: val = mm.group(1)
        if not val or OK.search(val): continue
        if not re.search(r"[A-Za-z'\"]", val.replace('var(', '')) and 'var(' not in val: continue
        for s in sel.split(','):
            s = s.strip()
            if not s or '::' in s or re.search(r':(before|after|placeholder|first-letter|first-line|selection|marker)\b', s) or s.startswith(('from', 'to')) or re.fullmatch(r'[\d.]+%', s):
                continue
            if s in ('body', 'html', ':root', '*'): continue   # il maiuscolo di base sta proprio su body
            sels.add(s)
block = ('/* inizio elenco caratteri a tema (generato da tools/stile/maiuscolo.py) */\n:where(' + ',\n  '.join(sorted(sels)) +
         ') { text-transform: none; }\n/* fine elenco caratteri a tema */')
g = ROOT / 'src/styles/global.css'; css = g.read_text(encoding='utf8')
if 'inizio elenco caratteri a tema' in css:
    css = re.sub(r'/\* inizio elenco caratteri a tema.*?/\* fine elenco caratteri a tema \*/', lambda _: block, css, flags=re.S)
else:
    css = css.rstrip() + '\n' + block + '\n'
g.write_text(css, encoding='utf8')
print(len(sels), 'selettori')
