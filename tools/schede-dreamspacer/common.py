import sys, subprocess, pikepdf
sys.path.insert(0, '/tmp/ce')
SH = {'prof-giraf': 'f1ad32fb-Prof_Giraf', 'lord-caramel': 'db60f44a-Lord_Caramello', 'chat-blob': '42355184-Chatblob',
      'queen-illuminati': '8f1a93af-QUeen_Illuminati', 'venusian-ronin': 'bb595b5e-Venusian_Ronin', 'alligactor': '329e5e4b-Alligactor'}
def src(k): return f'/mnt/user-data/uploads/{SH[k]}.pdf'
SC = 3.0   # pixel per punto
def strip(srcf, dst):
    pdf = pikepdf.open(srcf)
    def clean(obj):
        # togliamo solo gli operatori che disegnano il testo: colori e stato restano (valgono anche dopo ET)
        out = [(a, o) for a, o in pikepdf.parse_content_stream(obj) if str(o) not in ('Tj', 'TJ', "'", '"')]
        return pikepdf.unparse_content_stream(out)
    seen = set()
    def walk(res):
        for name, x in (res.get('/XObject') or {}).items():
            if x.get('/Subtype') == '/Form' and x.objgen not in seen:
                seen.add(x.objgen); x.write(clean(x)); walk(x.get('/Resources', {}))
    pg = pdf.pages[0]; pg.obj.Contents = pdf.make_stream(clean(pg)); walk(pg.Resources)
    pdf.save(dst)
def raster(srcf, out):
    subprocess.run(['pdftoppm', '-png', '-singlefile', '-r', str(int(SC * 72)), srcf, out[:-4]], check=True)
