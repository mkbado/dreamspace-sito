import sys, subprocess, pikepdf
sys.path.insert(0,'/tmp/ce')
from map import M, BASE
from PIL import Image
H=1172; W=840
def strip(src, dst):
    pdf=pikepdf.open(src)
    def clean(obj):
        ops=pikepdf.parse_content_stream(obj); out=[]; intext=False
        for operands,op in ops:
            o=str(op)
            if o=='BT': intext=True; continue
            if o=='ET': intext=False; continue
            if not intext: out.append((operands,op))
        return pikepdf.unparse_content_stream(out)
    pg=pdf.pages[0]
    pg.obj.Contents = pdf.make_stream(clean(pg))
    for name,x in (pg.Resources.get('/XObject') or {}).items():
        if x.get('/Subtype')=='/Form': x.write(clean(x))
    pdf.save(dst)
def raster(src, out):
    subprocess.run(['pdftoppm','-png','-singlefile','-scale-to-y',str(H),'-scale-to-x','-1',src,out[:-4]],check=True)
    im=Image.open(out).convert('RGB'); w,h=im.size; l=(w-W)//2
    im.crop((l,0,l+W,H)).save(out)
if __name__=='__main__':
    for slug,f in M.items():
        raster(BASE+f, f'/tmp/ce/out/{slug}.png')
        strip(BASE+f, f'/tmp/ce/w/{slug}-notext.pdf'); raster(f'/tmp/ce/w/{slug}-notext.pdf', f'/tmp/ce/out/{slug}-notext.png')
        print(slug)
