import bpy,math,sys,numpy as np
from mathutils import Vector
S=.1                                   # 1 unita' = 1 cm; misure in mm
D='/tmp/pg/stl/Prof_Giraf_STL/';T='/tmp/cl/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES'
cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=8;cy.diffuse_bounces=4;cy.glossy_bounces=4;cy.denoising_prefilter='ACCURATE';cy.transmission_bounces=2;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.015
sc.render.use_persistent_data=True;sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=.0;sc.render.image_settings.file_format='PNG'
lin=lambda c:tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in c)+(1,)
def mat(n,col=None,img=None,ro=.5,roimg=None,himg=None,hd=.0,coat=0.,spec=.5,sc_=(1,1),off=(0,0),extra=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(q for q in N if q.type=='BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value=ro;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.25
    if col:b.inputs['Base Color'].default_value=lin(col)
    if img or roimg or himg:
        tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*sc_,1);mp.inputs['Location'].default_value=(*off,0);L.new(tc.outputs['UV'],mp.inputs['Vector'])
        def im(p,cs):
            t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p,check_existing=True);t.interpolation='Linear';t.extension='REPEAT'
            if cs:t.image.colorspace_settings.name='Non-Color'
            L.new(mp.outputs['Vector'],t.inputs['Vector']);return t
        if img:L.new(im(img,0).outputs['Color'],b.inputs['Base Color'])
        if roimg:L.new(im(roimg,1).outputs['Color'],b.inputs['Roughness'])
        if himg:
            bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=hd;bu.inputs['Strength'].default_value=1;L.new(im(himg,1).outputs['Color'],bu.inputs['Height']);L.new(bu.outputs['Normal'],b.inputs['Normal'])
    if extra:extra(N,L,b)
    return m
def lino(N,L,b):     # stampa plastificata opaca: grana finissima e riflessi irregolari
    tc=N.new('ShaderNodeTexCoord');q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=26.;q.inputs['Detail'].default_value=3;bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0016;L.new(tc.outputs['Object'],q.inputs['Vector']);L.new(q.outputs[0],bu.inputs['Height'])
    q2=N.new('ShaderNodeTexNoise');q2.inputs['Scale'].default_value=.45;q2.inputs['Detail'].default_value=2;b2=N.new('ShaderNodeBump');b2.inputs['Distance'].default_value=.012;L.new(tc.outputs['Object'],q2.inputs['Vector']);L.new(q2.outputs[0],b2.inputs['Height']);L.new(b2.outputs['Normal'],bu.inputs['Normal']);L.new(bu.outputs['Normal'],b.inputs['Normal'])
    m=N.new('ShaderNodeMapRange');m.inputs['To Min'].default_value=.34;m.inputs['To Max'].default_value=.50;q3=N.new('ShaderNodeTexNoise');q3.inputs['Scale'].default_value=1.1;q3.inputs['Detail'].default_value=4;L.new(tc.outputs['Object'],q3.inputs['Vector']);L.new(q3.outputs[0],m.inputs['Value']);L.new(m.outputs[0],b.inputs['Roughness'])
def lastra(n,w,h,sp,rag,mt,mb,x,y,z,ang,gx=0,bev=.25):
    """pezzo di cartoncino con angoli tondi: sopra la stampa, bordo a vista"""
    P=[]
    for cx,cy_,a in((w/2-rag,h/2-rag,0),(-w/2+rag,h/2-rag,90),(-w/2+rag,-h/2+rag,180),(w/2-rag,-h/2+rag,270)):
        for t in np.linspace(a,a+90,14):P.append((cx+rag*math.cos(math.radians(t)),cy_+rag*math.sin(math.radians(t))))
    k=len(P);V=[(p[0]*S,p[1]*S,0) for p in P]+[(p[0]*S,p[1]*S,sp*S) for p in P];F=[list(range(k))[::-1],list(range(k,2*k))]+[[i,(i+1)%k,k+(i+1)%k,k+i] for i in range(k)]
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);uv=me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices:v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(v.x/S/w+.5,v.y/S/h+.5)
    me.materials.append(mb);me.materials.append(mt);me.polygons[1].material_index=1
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.location=(x*S,y*S,z*S);o.rotation_euler=(math.radians(gx),0,math.radians(ang))
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev*S;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(60);b.material=0 if False else -1
    return o
import bmesh
def foglio(n,w,h,sp,rag,mt,mb,x,y,z,ang,gx=0,curva=None,passo=6.,bev=.12):
    """come lastra, ma suddivisa e piegata: curva(u,v)->mm, con u,v in -1..1"""
    P=[]
    for cx,cy_,a in((w/2-rag,h/2-rag,0),(-w/2+rag,h/2-rag,90),(-w/2+rag,-h/2+rag,180),(w/2-rag,-h/2+rag,270)):
        for t in np.linspace(a,a+90,10):P.append((cx+rag*math.cos(math.radians(t)),cy_+rag*math.sin(math.radians(t))))
    bm=bmesh.new();f=bm.faces.new([bm.verts.new((p[0],p[1],0)) for p in P])
    for ax,L_ in((0,w),(1,h)):
        for q in np.arange(-L_/2+passo,L_/2-.5,passo):
            no=[0,0,0];no[ax]=1;co=[0,0,0];co[ax]=q;bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no)
    bm.normal_update()
    if bm.faces[:][0].normal.z<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    ex=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]);nv=[q for q in ex['geom'] if isinstance(q,bmesh.types.BMVert)];nf={q for q in ex['geom'] if isinstance(q,bmesh.types.BMFace)}
    for v in nv:v.co.z=sp
    bm.normal_update();bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);uv=bm.loops.layers.uv.new()
    for f in bm.faces:
        f.material_index=1 if f.normal.z>.7 else 0;f.smooth=abs(f.normal.z)>.7
        for l in f.loops:l[uv].uv=(l.vert.co.x/w+.5,l.vert.co.y/h+.5)
    for e in bm.edges:
        if len(e.link_faces)==2 and e.link_faces[0].normal.dot(e.link_faces[1].normal)<.5:e.smooth=False
    for v in bm.verts:
        if curva:v.co.z+=curva(v.co.x/w*2,v.co.y/h*2)
        v.co*=S
    me=bpy.data.meshes.new(n);bm.to_mesh(me);me.materials.append(mb);me.materials.append(mt)
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.location=(x*S,y*S,z*S);o.rotation_euler=(math.radians(gx),0,math.radians(ang));return o
def spigolo(N,L,b,r=.012):          # spigoli arrotondati: prendono la luce come nella realta'
    q=N.new('ShaderNodeBevel');q.samples=6;q.inputs['Radius'].default_value=r;k=b.inputs['Normal'].links
    if k:
        n=k[0].from_node
        while n.inputs['Normal'].links:n=n.inputs['Normal'].links[0].from_node
        L.new(q.outputs['Normal'],n.inputs['Normal'])
    else:L.new(q.outputs['Normal'],b.inputs['Normal'])
# ---------- tavolo e stanza
FONDO=(198,207,221)
def intonaco(N,L,b):          # superficie opaca con grana e lievi ondulazioni, come nei riferimenti
    tc=N.new('ShaderNodeTexCoord');p=None
    for sc__,di,de in((.16,.05,2),(9.,.0035,5)):
        q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=sc__;q.inputs['Detail'].default_value=de;bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=di;L.new(tc.outputs['Object'],q.inputs['Vector']);L.new(q.outputs[0],bu.inputs['Height'])
        if p:L.new(p.outputs['Normal'],bu.inputs['Normal'])
        p=bu
    L.new(p.outputs['Normal'],b.inputs['Normal'])
_p=[(-2600,0),(520,0)]+[(520+400*math.sin(a),400-400*math.cos(a)) for a in np.linspace(.08,1.57,24)]+[(920,2600)]     # limbo da studio
me=bpy.data.meshes.new('set');me.from_pydata([(x*S,y*S,z*S) for y,z in _p for x in(-2600,2600)],[],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(_p)-1)]);me.materials.append(mat('set',FONDO,ro=.92,spec=.25,extra=intonaco))
for q in me.polygons:q.use_smooth=True
SETM=me.materials[0];tav=bpy.data.objects.new('set',me);tav.visible_shadow=False;sc.collection.objects.link(tav)
wo=bpy.data.worlds.new('w');sc.world=wo;wo.use_nodes=True;N=wo.node_tree.nodes;L=wo.node_tree.links;e=N.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(T+'lebombo_1k.hdr');mp=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Generated'],mp.inputs['Vector']);L.new(mp.outputs['Vector'],e.inputs['Vector'])
bg=next(q for q in N if q.type=='BACKGROUND');L.new(e.outputs['Color'],bg.inputs['Color']);MW,BG_=mp,bg
# lo sfondo che si vede e' piu' scuro e caldo della luce che illumina
bg2=N.new('ShaderNodeBackground');hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.25;gm=N.new('ShaderNodeMix');gm.data_type='RGBA';gm.blend_type='MULTIPLY';gm.inputs[0].default_value=1.;gm.inputs[7].default_value=(1.,.78,.58,1)
e2=N.new('ShaderNodeTexEnvironment');e2.image=e.image;mp2=N.new('ShaderNodeMapping');L.new(tc.outputs['Generated'],mp2.inputs['Vector']);L.new(mp2.outputs['Vector'],e2.inputs['Vector']);L.new(e2.outputs['Color'],hs.inputs['Color']);L.new(hs.outputs['Color'],gm.inputs[6]);L.new(gm.outputs[2],bg2.inputs['Color'])
lp=N.new('ShaderNodeLightPath');mx=N.new('ShaderNodeMixShader');wo_=next(q for q in N if q.type=='OUTPUT_WORLD');L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);L.new(bg.outputs[0],mx.inputs[1]);L.new(bg2.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],wo_.inputs['Surface'])
def fondale(rot,f):mp2.inputs['Rotation'].default_value=(0,0,math.radians(rot));bg2.inputs['Strength'].default_value=f

def luce(x,y,z,l,p,c,t=(0,0,0)):
    a=bpy.data.lights.new('l','AREA');a.size=l*S;a.energy=p;a.color=c;o=bpy.data.objects.new('l',a);sc.collection.objects.link(o);o.location=(x*S,y*S,z*S);o.rotation_euler=(Vector(t)*S-o.location).to_track_quat('-Z','Y').to_euler();return o
def ambiente(rot=200,forza=.55):MW.inputs['Rotation'].default_value=(0,0,math.radians(rot));BG_.inputs['Strength'].default_value=forza
# ---------- pezzi
ST=lambda n,p,**k:mat(n,img=T+p,ro=.42,spec=.42,extra=lino,**k)
grigio=mat('cartone',(222,218,210),ro=.85);bianco=mat('carta',(240,240,238),ro=.8)
PIEGA=False
def scheda(x,y,ang=0,z=0,gx=0):return foglio('scheda',200,143.7,1.7,3.6,ST('sch','scheda.png'),grigio,x,y,z,ang,gx,(lambda u,v:.35+.55*u*u*(1+.5*v)+.35*max(0,u*v)**2) if PIEGA else (lambda u,v:.02+.16*u*u*(1+.5*v)))
def carta(x,y,ang=0,z=0,gx=0):return foglio('carta',63,90.3,.34,3.2,ST('car','carta.png'),bianco,x,y,z,ang,gx,(lambda u,v:.10+.75*u*u+.5*max(0,v)**3*max(0,u)) if PIEGA else (lambda u,v:.01+.16*u*u+.10*max(0,v)**3*max(0,u)) if gx==0 else (lambda u,v:.25*u*u),4.)
FIL=[('1_Nero',(26,26,30)),('2_Marrone_scuro',(84,48,38)),('3_Cuoio',(168,92,60)),('4_Rosso',(206,52,30)),('5_Arancione',(247,136,28)),('6_Giallo',(253,206,60)),('7_Avorio',(244,232,212)),('8_Blu',(22,90,140))]
def pla(N,L,b,fig=True):
    tc=N.new('ShaderNodeTexCoord');bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0032 if fig else .002
    def onda(rot,sca,dis=.25):
        mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=rot;q=N.new('ShaderNodeTexWave');q.wave_type='BANDS';q.bands_direction='X';q.inputs['Scale'].default_value=sca;q.inputs['Distortion'].default_value=dis;q.inputs['Detail'].default_value=1;L.new(tc.outputs['Object'],mp.inputs['Vector']);L.new(mp.outputs['Vector'],q.inputs['Vector']);return q.outputs['Color']
    if fig:          # figura stampata sdraiata: la faccia guarda -y
        ge=N.new('ShaderNodeNewGeometry');vt=N.new('ShaderNodeVectorTransform');vt.vector_type='NORMAL';vt.convert_from='WORLD';vt.convert_to='OBJECT';L.new(ge.outputs['True Normal'],vt.inputs[0]);sx=N.new('ShaderNodeSeparateXYZ');L.new(vt.outputs[0],sx.inputs[0]);ab=N.new('ShaderNodeMath');ab.operation='ABSOLUTE';L.new(sx.outputs['Y'],ab.inputs[0]);gt=N.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.6;L.new(ab.outputs[0],gt.inputs[0])
        m=N.new('ShaderNodeMix');m.data_type='RGBA';L.new(gt.outputs[0],m.inputs[0]);L.new(onda((0,0,math.radians(90)),15.7),m.inputs[6]);L.new(onda((0,math.radians(45),0),7.6),m.inputs[7]);L.new(m.outputs[2],bu.inputs['Height'])
    else:L.new(onda((0,0,math.radians(38)),7.6),bu.inputs['Height'])
    L.new(bu.outputs['Normal'],b.inputs['Normal']);spigolo(N,L,b,.011 if fig else .03)
def leggi(p):
    import trimesh;m=trimesh.load(p);m.merge_vertices();return m
def standee(x,y,ang=0,scala=1.,z=0):
    E=bpy.data.objects.new('standee',None);sc.collection.objects.link(E);E.location=(x*S,y*S,z*S);E.rotation_euler=(0,0,math.radians(ang));E.scale=(scala,)*3
    def add(n,p,c,f):
        m=leggi(p);me=bpy.data.meshes.new(n);me.from_pydata([tuple(q) for q in f(m.vertices)*S],[],m.faces.tolist());me.materials.append(mat(n,c,ro=.40,spec=.5,extra=pla if n!='base' else (lambda N,L,b:pla(N,L,b,False))))
        o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.parent=E
        b=o.modifiers.new('b','BEVEL');b.width=.10*S;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(50);b.use_clamp_overlap=True
        for q in me.polygons:q.use_smooth=False
        return o
    import json;M_=json.load(open('/tmp/cl/m.json'));DD='/tmp/cl/stl/'
    add('base',DD+'base.stl',(26,26,30),lambda v:v)
    for n,c in M_['L']:add(n,DD+n+'.stl',c,lambda v:np.c_[v[:,0]-M_['cx'],-v[:,2]+1.2,v[:,1]+3.2])
    return E
cam=bpy.data.cameras.new('c');CO=bpy.data.objects.new('c',cam);sc.collection.objects.link(CO);sc.camera=CO;cam.sensor_fit='VERTICAL';cam.sensor_height=24
def camera(t,dist,pitch,yaw,lente=50,fuoco=None,f=5.6,roll=0):
    """t = punto guardato (mm)"""
    a,b=math.radians(pitch),math.radians(yaw);t=Vector(t);p=t+dist*Vector((math.cos(a)*math.sin(b),-math.cos(a)*math.cos(b),math.sin(a)));CO.location=p*S;CO.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.lens=lente
    cam.dof.use_dof=f is not None
    if f:
        d=(t-p).normalized();q=Vector(fuoco) if fuoco else t;cam.dof.focus_distance=(q-p).dot(d)*S;cam.dof.aperture_fstop=f*.1
    return p
def rendi(out,w,h,spp):
    sc.render.resolution_x=w;sc.render.resolution_y=h;cy.samples=spp;sc.render.filepath=out;bpy.ops.render.render(write_still=True)

# ---------- luce di finestra: sole basso, telaio e foglie fuori campo che disegnano le ombre
def sole(az,el,forza,ang=1.6,col=(1,.89,.74),t=(0,0,0),foglie=True,telaio=True,seme=4,dist=420,dens=95):
    d=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))))
    a=bpy.data.lights.new('sole','SUN');a.energy=forza;a.angle=math.radians(ang);a.color=col;o=bpy.data.objects.new('sole',a);sc.collection.objects.link(o);o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    u=d.cross(Vector((0,0,1))).normalized();v=u.cross(d).normalized();c=Vector(t)+d*dist;rn=np.random.default_rng(seme);V=[];F=[]
    if telaio:
        for q in TELAIO:
            x0,x1,y0,y1=q;k=len(V);V+=[c+u*x0+v*y0,c+u*x1+v*y0,c+u*x1+v*y1,c+u*x0+v*y1];F.append((k,k+1,k+2,k+3))
    if foglie:
        for _ in range(dens):
            p=c+u*rn.uniform(*FO[0])+v*rn.uniform(*FO[1])+d*rn.uniform(-60,120);l=rn.uniform(26,58);w=l*rn.uniform(.26,.40);a_=rn.normal(-.9,.55);n1=(u*math.cos(a_)+v*math.sin(a_)+d*rn.normal(0,.35)).normalized();n2=n1.cross(d).normalized();k=len(V);N_=9
            for i in range(N_+1):
                s_=i/N_;q=w*math.sin(math.pi*s_**.8)*(1-.25*s_);V+=[p+n1*l*s_+n2*q*.5,p+n1*l*s_-n2*q*.5]
            for i in range(N_):F.append((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2))
    if V:
        me=bpy.data.meshes.new('ombre');me.from_pydata([tuple(q*S) for q in V],[],F);me.materials.append(mat('fo',(60,80,40),ro=.8));g=bpy.data.objects.new('ombre',me);sc.collection.objects.link(g);g.visible_camera=False;g.visible_glossy=False
    return o
TELAIO=[(-34,-14,-900,900)];FO=((40,420),(-260,320))
# ---------- oggetti di scena
def tornio(n,prof,m,x,y,z=0,seg=72):
    V=[];F=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r_,h in prof:V.append((r_*math.cos(a)*S,r_*math.sin(a)*S,h*S))
    for i in range(seg):
        for j in range(k-1):a,b=i*k+j,((i+1)%seg)*k+j;F.append((a,b,b+1,a+1))
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m)
    for q in me.polygons:q.use_smooth=True
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.location=(x*S,y*S,z*S);return o
def tazza(x,y,ang=0,col=(232,228,218)):
    m=mat('ceram',col,ro=.18,coat=.4);tornio('tazza',[(0,.6),(27,.6),(30,0),(33,2),(38,8),(40.5,20),(41,60),(41,90),(40,92),(38.4,91),(37.6,88),(37.4,20),(34,8),(0,6)],m,x,y)
    tornio('caffe',[(0,76),(37.4,76)],mat('caffe',(44,24,12),ro=.06),x,y)
    cu=bpy.data.curves.new('man','CURVE');cu.dimensions='3D';cu.bevel_depth=5.2*S;cu.bevel_resolution=6;sp=cu.splines.new('BEZIER');P=[(39,76),(63,70),(64,40),(39,24)];sp.bezier_points.add(3)
    for q,(r_,h) in zip(sp.bezier_points,P):q.co=(r_*S,0,h*S);q.handle_left_type=q.handle_right_type='AUTO'
    cu.materials.append(m);o=bpy.data.objects.new('man',cu);sc.collection.objects.link(o);o.location=(x*S,y*S,0);o.rotation_euler=(0,0,math.radians(ang))
def libretto(x,y,ang,w=120,h=180,n=16):
    """libricino in brossura leggera: la copertina e le pagine si sollevano un poco dal lato aperto"""
    pg=mat('pag',(240,232,214),ro=.85);ret=mat('retro',(20,22,58),ro=.5);cv=mat('cov',img=T+'cover.png',ro=.36,extra=lino)
    su=lambda k:(lambda u,v:k*max(0,(u+1)/2)**2.6*(1+.18*v))
    foglio('dietro',w,h,.35,.8,ret,ret,x,y,.1,ang,0,su(.3),8.);rn=np.random.default_rng(2)
    for i in range(n):q=i/(n-1);foglio('p',w-1.6-rn.uniform(0,.5),h-1.8,.16,.6,pg,pg,x-.5,y,.55+i*.27,ang,0,su(.3+2.4*q**1.6),8.)
    foglio('davanti',w,h,.35,.8,cv,ret,x,y,.60+n*.27,ang,0,su(5.2),6.)

def griglia(az,el,t=(0,0,0),dist=520,passo=74,barra=24,rot=8,x=(-400,60),y=(-420,420)):
    """grata di listelli fuori campo: disegna le ombre a quadri sul set"""
    d=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))));u=d.cross(Vector((0,0,1))).normalized();v=u.cross(d).normalized();c=Vector(t)+d*dist;a=math.radians(rot);u,v=u*math.cos(a)+v*math.sin(a),v*math.cos(a)-u*math.sin(a);V=[];F=[]
    def q(x0,x1,y0,y1):k=len(V);V.extend([c+u*x0+v*y0,c+u*x1+v*y0,c+u*x1+v*y1,c+u*x0+v*y1]);F.append((k,k+1,k+2,k+3))
    for p in np.arange(x[0],x[1]+1,passo):q(p,p+barra,y[0],y[1])
    for p in np.arange(y[0],y[1]+1,passo):q(x[0],x[1]+barra,p,p+barra)
    me=bpy.data.meshes.new('gr');me.from_pydata([tuple(p*S) for p in V],[],F);me.materials.append(mat('gr',(150,110,80),ro=.8));g=bpy.data.objects.new('gr',me);sc.collection.objects.link(g);g.visible_camera=False;g.visible_glossy=False
def inclina(o,gx,gy):          # solleva un foglio: rotazione aggiunta nel suo sistema
    from mathutils import Matrix
    M=Matrix.Rotation(o.rotation_euler.z,3,'Z')@Matrix.Rotation(math.radians(gx),3,'X')@Matrix.Rotation(math.radians(gy),3,'Y');o.rotation_euler=M.to_euler();return o
