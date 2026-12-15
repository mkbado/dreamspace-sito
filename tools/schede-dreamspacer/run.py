import sys; sys.path.insert(0, '/tmp/sh')
from build import compose, load_icons
from common import SH
from PIL import Image
ic = load_icons()
for lang in ('en', 'it'):
    pages = []
    for k in SH:
        img, _ = compose(k, lang, ic)
        img = img.convert('RGB'); img.save(f'/tmp/sh/out-{k}-{lang}.png'); pages.append(img)
    name = '/tmp/sh/Dreamspacer_Character_Sheets_EN.pdf' if lang == 'en' else '/tmp/sh/Schede_Dreamspacer_IT.pdf'
    pages[0].save(name, save_all=True, append_images=pages[1:], resolution=216)
print('ok')
