import bpy,math,sys,numpy as np
from mathutils import Vector
S=.1                                   # 1 unita' = 1 cm; misure in mm
D='/tmp/pg/stl/Prof_Giraf_STL/';T='/tmp/bl/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES'
cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=6;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transmission_bounces=2;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03
sc.render.use_persistent_data=True;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=.32;sc.render.image_settings.file_format='PNG'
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
def lino(N,L,b):     # finitura telata delle carte da gioco
    tc=N.new('ShaderNodeTexCoord');w=[]
    for a in('X','Y'):
        q=N.new('ShaderNodeTexWave');q.wave_type='BANDS';q.bands_direction=a;q.inputs['Scale'].default_value=9.;L.new(tc.outputs['Object'],q.inputs['Vector']);w.append(q)
    ad=N.new('ShaderNodeMath');L.new(w[0].outputs['Color'],ad.inputs[0]);L.new(w[1].outputs['Color'],ad.inputs[1]);bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0009;L.new(ad.outputs[0],bu.inputs['Height']);L.new(bu.outputs['Normal'],b.inputs['Normal'])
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
# ---------- tavolo e stanza
me=bpy.data.meshes.new('tav');W_,H_=760*S,560*S;me.from_pydata([(-W_,-H_,0),(W_,-H_,0),(W_,H_*.95,0),(-W_,H_*.95,0)],[],[[0,1,2,3]]);uv=me.uv_layers.new()
for li,v in zip(range(4),((-.5,-.5),(1.5,-.5),(1.5,1.45),(-.5,1.45))):uv.data[li].uv=v
me.materials.append(mat('legno',img=T+'legno_c.png',roimg=T+'legno_r.png',himg=T+'legno_h.png',hd=.012,spec=.45));tav=bpy.data.objects.new('tav',me);sc.collection.objects.link(tav)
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
def scheda(x,y,ang=0,z=0,gx=0):return lastra('scheda',200,143.7,1.8,3.6,ST('sch','scheda.png'),grigio,x,y,z,ang,gx,.18)
def carta(x,y,ang=0,z=0,gx=0):return lastra('carta',63,90.3,.42,3.2,ST('car','carta.png'),bianco,x,y,z,ang,gx,.06)
FIL=[('1_Nero',(26,26,30)),('2_Marrone_scuro',(84,48,38)),('3_Cuoio',(168,92,60)),('4_Rosso',(206,52,30)),('5_Arancione',(247,136,28)),('6_Giallo',(253,206,60)),('7_Avorio',(244,232,212)),('8_Blu',(22,90,140))]
def pla(N,L,b):    # righe di stampa appena visibili
    tc=N.new('ShaderNodeTexCoord');q=N.new('ShaderNodeTexWave');q.wave_type='BANDS';q.bands_direction='Z';q.inputs['Scale'].default_value=15.7;q.inputs['Distortion'].default_value=.15;bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0022;L.new(tc.outputs['Object'],q.inputs['Vector']);L.new(q.outputs['Color'],bu.inputs['Height']);L.new(bu.outputs['Normal'],b.inputs['Normal'])
def leggi(p):
    import trimesh;m=trimesh.load(p);m.merge_vertices();return m
def standee(x,y,ang=0,scala=1.,z=0):
    E=bpy.data.objects.new('standee',None);sc.collection.objects.link(E);E.location=(x*S,y*S,z*S);E.rotation_euler=(0,0,math.radians(ang));E.scale=(scala,)*3
    def add(n,p,c,f):
        m=leggi(p);me=bpy.data.meshes.new(n);me.from_pydata([tuple(q) for q in f(m.vertices)*S],[],m.faces.tolist());me.materials.append(mat(n,c,ro=.46,spec=.45,extra=pla))
        o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.parent=E
        b=o.modifiers.new('b','BEVEL');b.width=.10*S;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(50);b.use_clamp_overlap=True
        for q in me.polygons:q.use_smooth=False
        return o
    add('base',D+'Prof_Giraf_basetta.stl',FIL[0][1],lambda v:v)
    cx=(22+70)/2*.6
    for n,c in FIL:add(n,D+f'Colori_separati/Figura_{n}.stl',c,lambda v:np.c_[v[:,0]-cx,-v[:,2]+1.2,v[:,1]+3.2])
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
