# Genera src/fonts/DreamspaceDisplay.woff2 dalle lettere del logo (glyphs.py) + lettere disegnate (alpha.py). Uso: python3 tools/font/build.py
import sys;import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from alpha import G
from shapely import affinity
from shapely.geometry.polygon import orient
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
s=560/72; SB=7.5
names={' ':'space','.':'period',',':'comma',':':'colon',';':'semicolon','!':'exclam','?':'question',"'":'quotesingle','’':'quoteright','‘':'quoteleft','"':'quotedbl','“':'quotedblleft','”':'quotedblright','-':'hyphen','–':'endash','—':'emdash','(':'parenleft',')':'parenright','/':'slash','+':'plus','&':'ampersand','…':'ellipsis','%':'percent','«':'guillemotleft','»':'guillemotright','#':'numbersign'}
for d,n in zip('0123456789',['zero','one','two','three','four','five','six','seven','eight','nine']): names[d]=n
acc={'À':'Agrave','È':'Egrave','É':'Eacute','Ì':'Igrave','Ò':'Ograve','Ù':'Ugrave','Á':'Aacute','Í':'Iacute','Ó':'Oacute','Ú':'Uacute'}
names.update(acc)
def gname(ch): return names.get(ch,ch)
order=['.notdef']+[gname(c) for c in G]
glyphs={}; metrics={}
pen=TTGlyphPen(None); glyphs['.notdef']=pen.glyph(); metrics['.notdef']=(500,0)
for ch,g in G.items():
    n=gname(ch); pen=TTGlyphPen(None)
    if g is None:
        glyphs[n]=pen.glyph(); metrics[n]=(int(40*s),0); continue
    t=affinity.affine_transform(g,[s,0,0,-s,SB*s,72*s])
    ps=[t] if t.geom_type=='Polygon' else list(t.geoms)
    for p in ps:
        p=orient(p,-1.0)
        for ring in [p.exterior]+list(p.interiors):
            c=[(round(x),round(y)) for x,y in ring.coords[:-1]]
            pen.moveTo(c[0]); [pen.lineTo(q) for q in c[1:]]; pen.closePath()
    glyphs[n]=pen.glyph()
    adv=round((g.bounds[2]+2*SB)*s); metrics[n]=(adv,round(SB*s))
cmap={}
for ch in G:
    cmap[ord(ch)]=gname(ch)
    lo=ch.lower()
    if lo!=ch and len(lo)==1: cmap[ord(lo)]=gname(ch)
cmap[0x2019]='quoteright'; cmap[0xA0]='space'
fb=FontBuilder(1000,isTTF=True)
fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=800,descent=-200)
fb.setupNameTable({'familyName':'Dreamspace Display','styleName':'Regular','fullName':'Dreamspace Display Regular','psName':'DreamspaceDisplay-Regular','uniqueFontIdentifier':'DreamspaceDisplay-Regular-1.0','version':'Version 1.000','copyright':'(c) 2026 Dreamspace Ltd'})
fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,sTypoLineGap=0,usWinAscent=800,usWinDescent=200,sCapHeight=560,sxHeight=560)
fb.setupPost(); fb.setupDummyDSIG() if False else None
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','src','fonts','DreamspaceDisplay.woff2'); fb.save('/tmp/ds.ttf')
from fontTools.ttLib import TTFont
f=TTFont('/tmp/ds.ttf'); f.flavor='woff2'; f.save(out)
print(len(order),'glyphs')
