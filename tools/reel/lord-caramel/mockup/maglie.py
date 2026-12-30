# Lord Caramel: standee piatto a strati (personaggio di 5 cm, solo per i rendering)
import numpy as np,shapely,trimesh,os,json,manifold3d as MF
from shapely.geometry import box,Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
g=np.load('g.npy');H,W=g.shape[:2];al=g[...,3]>128;PX=.6;CORPO,RIL=2.4,.7;BR,BH=20.,3.2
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
pol=lambda p:[q for q in (p.geoms if hasattr(p,'geoms') else [p]) if q.geom_type=='Polygon' and q.area>.02]
def est(p,z0,z1):return [MF.CrossSection([np.array(a.coords)[:-1] for q in map(orient,pol(shapely.set_precision(p,.001))) for a in [q.exterior,*q.interiors]]).extrude(z1-z0).translate((0,0,z0))]
def tri(m):m=m.to_mesh();return trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts,process=False)
U=lambda l:MF.Manifold.batch_boolean(l,MF.OpType.Add)
rows=[np.flatnonzero(al[y]) for y in range(H)];pie=rows[H-1];low=[y for y in range(H) if len(rows[y])];b=low[-1];print('piede',rows[b].min(),rows[b].max(),b,H,W)
x0=int(np.flatnonzero(al[H-12:].any(0)).min());x1=int(np.flatnonzero(al[H-10:].any(0)).max())
terra=box((x0+3)*PX,0,(x1-2)*PX,3.7).buffer(.5)
fig=celle(al);sag=unary_union([fig.buffer(.85,quad_segs=6),terra]).buffer(1.2).buffer(-1.2);sag=unary_union([Polygon(q.exterior,[r for r in q.interiors if Polygon(r).area>8]) for q in pol(sag)]).intersection(box(-50,0,200,200)).simplify(.01);sag=max(pol(sag),key=lambda p:p.area)
D='stl/';os.makedirs(D,exist_ok=True);tri(U(est(sag,0,CORPO))).export(D+'nero.stl');L=[('nero',(24,25,34))]
C=np.unique(g[al][:,:3],axis=0)
for c in map(tuple,C):
    if c in((59,32,40),(45,54,77)):continue
    m=al&(g[...,:3]==c).all(-1);n='c_%d_%d_%d'%c;p=celle(m).buffer(.02,join_style=2).buffer(-.025,join_style=2);tri(U(est(p,CORPO-.01,CORPO+RIL))).export(D+n+'.stl');L.append((n,tuple(int(v) for v in c)))
pr=np.array([(0,0),(BR-.3,0),(BR,.3),(BR,BH-.6),(BR-.6,BH),(0,BH)]);tri(MF.CrossSection([pr]).revolve(160)).export(D+'base.stl')
json.dump(dict(L=L,cx=(x0+x1)/2*PX),open('m.json','w'));print(L,(x0+x1)/2)
