"""Toglie l'abbondanza di stampa (5 mm per lato) dalle carte 840x1172 ricavate dai PDF.
PDF 54x73 mm -> carta finita 44x63 mm -> 706x1012 px. Le carte già rifilate non vengono toccate.
Uso: python3 tools/carte-it/rifila.py [cartella]"""
import sys, glob
from PIL import Image
d = sys.argv[1] if len(sys.argv) > 1 else 'public/img/marsylvania/carte'
n = 0
for f in sorted(glob.glob(d + '/*.webp')):
    im = Image.open(f)
    if im.size != (840, 1172): continue
    im.convert('RGB').crop((67, 80, 773, 1092)).save(f, quality=92, method=6); n += 1
print('rifilate', n)
