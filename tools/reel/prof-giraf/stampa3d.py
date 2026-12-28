# Prof Giraf: standee a strati per stampa FDM. Unita': mm. Stampa sdraiato sul retro, senza supporti.
from shapely.geometry.polygon import orient
import shapely,numpy as np,trimesh,zipfile,cv2,os
from shapely.geometry import box,Polygon,Point
from shapely.ops import unary_union
from shapely import affinity
g=np.load('g.npy');H,W=g.shape[:2];al=g[...,3]>128
PX=.6; RETRO=.6; CORPO=2.4; RIL=.8        # lato pixel, intarsio sul retro, spessore nero, rilievo davanti
BASE_R,BASE_H,FESS,GIOCO=20.,3.2,2.4,.12  # basetta, profondita' fessura, gioco per lato
FIL=[('1_Nero',(33,33,39),[(45,54,77)]),('2_Marrone_scuro',(84,48,38),[(75,38,36),(111,66,42)]),('3_Cuoio',(168,92,60),[(156,82,56),(185,106,64)]),
 ('4_Rosso',(204,58,34),[(192,76,39),(192,41,61)]),('5_Arancione',(247,140,31),[(247,140,31),(225,151,57)]),('6_Giallo',(253,208,64),[(253,225,67),(247,184,86)]),
 ('7_Avorio',(246,233,212),[(246,233,212),(201,181,139)]),('8_Blu',(24,92,138),[(11,62,95),(34,111,150),(115,199,166)])]
def indici(g):
    a=g[...,3]>128;o=np.full((H,W),-1)
    for i,(n,c,l) in enumerate(FIL):
        for q in l:o[a&(np.abs(g[...,:3].astype(int)-q).sum(-1)==0)]=i
    assert (o[a]>=0).all();return o
idx=indici(g);idr=indici(np.load('gb.npy')[:,::-1])      # davanti e retro (specchiato: visto dal davanti)
def celle(m):
    B=[]
    for y in range(H):
        x=0
        while x<W:
            if m[y,x]:
                a=x
                while x<W and m[y,x]:x+=1
                B.append(box(a*PX,(H-1-y)*PX,x*PX,(H-y)*PX))
            else:x+=1
    return unary_union(B)
poligoni=lambda p:[q for q in (p.geoms if hasattr(p,'geoms') else [p]) if q.geom_type=='Polygon' and q.area>.02]
fig=celle(al);fuoco=fig.intersection(box(-1,0,42*PX,(H+1)*PX))
sag=unary_union([fig.buffer(.85,quad_segs=6),fuoco.buffer(2.3,quad_segs=6).buffer(-1.45,quad_segs=6)])
sag=sag.buffer(-.35).buffer(.35)                       # niente punte piu' sottili di un ugello
sag=unary_union([Polygon(q.exterior,[r for r in q.interiors if Polygon(r).area>6]) for q in poligoni(sag)]).simplify(.01)
sag=sag.intersection(box(-50,0,200,200));pz=poligoni(sag);print('pezzi della sagoma:',len(pz),[round(p.area) for p in pz]);sag=max(pz,key=lambda p:p.area)
def colori(idx):
    col=[None]+[celle(idx==i).buffer(.012,join_style=2).intersection(sag) for i in range(1,8)]
    for i in range(1,8):                               # nessuna sovrapposizione tra colori
        for j in range(1,i):col[i]=col[i].difference(col[j])
    t=unary_union(col[1:])                             # e stacca gli spigoli che si toccano appena
    return [None]+[unary_union(poligoni(c.buffer(-.005,join_style=2))) for c in col[1:]],t
col,_=colori(idx);ret,tutti=colori(idr)
import manifold3d as MF
def est(p,z0,z1):   # estrusione sempre chiusa (manifold)
    c=[np.array(a.coords)[:-1] for q in map(orient,poligoni(shapely.set_precision(p,.001))) for a in [q.exterior,*q.interiors]]
    return [MF.CrossSection(c).extrude(z1-z0).translate((0,0,z0))]
def tri(m):
    m=m.to_mesh();return trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts,process=False)
def U(l):return MF.Manifold.batch_boolean(l,MF.OpType.Add)
# piedini a incastro sotto le due scarpe
piedi=[box(22*PX,-2.2,30.5*PX,.4),box(62.5*PX,-2.2,70*PX,.4)]
nero=U(est(sag.difference(tutti),0,RETRO)+est(sag,RETRO,CORPO)+est(unary_union(piedi),0,CORPO))
parti=[nero]+[U(est(ret[i],0,RETRO)+est(col[i],CORPO,CORPO+RIL)) for i in range(1,8)]
# basetta: disco con spigolo smussato e due fessure (coordinate proprie, appoggiata sul piano)
cx=(22+70)/2*PX;prof=np.array([(0,0),(BASE_R-.3,0),(BASE_R,.3),(BASE_R,BASE_H-.6),(BASE_R-.6,BASE_H),(0,BASE_H)])
disco=MF.CrossSection([prof]).revolve(160);tagli=[]
for q in piedi:
    a,_,b,_=q.bounds;s=box(a-cx-GIOCO,-CORPO/2-GIOCO,b-cx+GIOCO,CORPO/2+GIOCO);tagli+=est(s,BASE_H-FESS,BASE_H+1)
base=tri(disco-U(tagli))
unico=tri(U(parti));parti=[tri(m) for m in parti]
D='stl/Prof_Giraf_STL';os.makedirs(D+'/Colori_separati',exist_ok=True)
for (n,c,_),m in zip(FIL,parti):
    print(n,'chiuso' if m.is_watertight else 'APERTO',round(m.volume,1),'mm3',np.round(m.extents,1));m.export(f'{D}/Colori_separati/Figura_{n}.stl')
unico.export(D+'/Prof_Giraf_figura_pezzo_unico.stl');base.export(D+'/Prof_Giraf_basetta.stl')
print('unico',unico.is_watertight,np.round(unico.extents,2),'corpi',len(unico.split()),'| basetta',base.is_watertight,np.round(base.extents,2))
# 3MF a colori: figura (8 parti) + basetta
def mesh(m,i,p):
    v=''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(q) for q in m.vertices);t=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(q) for q in m.faces)
    return f'<object id="{i}" type="model" name="{p[0]}" pid="1" pindex="{p[1]}"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'
x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="it" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'
x+=''.join('<base name="%s" displaycolor="#%02X%02X%02XFF"/>'%(n,*c) for n,c,_ in FIL)+'</basematerials>'
x+=''.join(mesh(m,10+i,(FIL[i][0],i)) for i,m in enumerate(parti))+mesh(base,30,('Basetta',0))
x+='<object id="20" type="model" name="Prof Giraf"><components>'+''.join(f'<component objectid="{10+i}"/>' for i in range(8))+'</components></object></resources><build><item objectid="20" transform="1 0 0 0 1 0 0 0 1 60 90 0"/><item objectid="30" transform="1 0 0 0 1 0 0 0 1 88 55 0"/></build></model>'
with zipfile.ZipFile(D+'/Prof_Giraf_a_colori.3mf','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model',x)
# controllo: ridisegno i file STL salvati, davanti e dietro
k=17
def vista(dietro):
    im=np.full((int(56*k),int(60*k),3),236,np.uint8);T=[]
    for n,c,_ in FIL:
        m=trimesh.load(f'{D}/Colori_separati/Figura_{n}.stl');nz=m.face_normals[:,2]
        for t,q in zip(m.triangles,nz):
            if (q<-.5 if dietro else q>.5):T.append((-t[:,2].mean() if dietro else t[:,2].mean(),t,c))
    for z,t,c in sorted(T,key=lambda a:a[0]):
        X=(53-t[:,0] if dietro else t[:,0]+4)*k;Y=(52-t[:,1])*k;f=1. if (z>2.5 or dietro) else .85
        cv2.fillPoly(im,[np.int32(np.c_[X,Y]*16)],tuple(int(v*f) for v in c),cv2.LINE_AA,4)
    return im
b=np.full((int(56*k),int(46*k),3),236,np.uint8)
for t,q in sorted(zip(base.triangles,base.face_normals),key=lambda a:a[0][:,2].mean()):
    if q[2]>.3:z=t[:,2].mean();cv2.fillPoly(b,[np.int32(np.c_[(t[:,0]+23)*k,(28-t[:,1])*k]*16)],(70,70,80) if z>3 else ((25,25,28) if z<2 else (110,110,122)),cv2.LINE_AA,4)
cv2.imwrite('stl/Anteprima_STL.png',np.concatenate([vista(False),vista(True),b],1)[...,::-1])
