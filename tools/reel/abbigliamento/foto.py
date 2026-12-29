import sys,time;_c=sys.argv[1:];sys.argv=sys.argv[:1];sys.path[:0]=['/tmp/bl','/tmp/mg']
import scena2 as Z
from scena2 import *
from scipy.interpolate import LinearNDInterpolator
MG='/tmp/mg/';tav.hide_render=True
pm=bpy.data.meshes.new('pi');pm.from_pydata([(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[],[(0,1,2,3)]);PIM=Z.mat('pi',Z.FONDO,ro=.92,spec=.25,extra=Z.intonaco);pm.materials.append(PIM);sc.collection.objects.link(bpy.data.objects.new('pi',pm))
def tessuto(n,c,tex=None,h=None,b=None,pelo=.3,grana=.010):
    m=bpy.data.materials.new(n);m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;p=next(q for q in N if q.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.88;p.inputs['Specular IOR Level'].default_value=.22;p.inputs['Sheen Weight'].default_value=pelo;p.inputs['Sheen Roughness'].default_value=.45
    uv=N.new('ShaderNodeTexCoord');lin_=lambda v:tuple(((x/255+.055)/1.055)**2.4 for x in v)+(1,)
    if tex:
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(MG+tex);t.interpolation='Cubic';L.new(uv.outputs['UV'],t.inputs[0]);nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=14.;nz.inputs['Detail'].default_value=3;L.new(uv.outputs['Object'],nz.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=.90;mr.inputs['To Max'].default_value=1.06;L.new(nz.outputs[0],mr.inputs[0]);mu=N.new('ShaderNodeVectorMath');mu.operation='SCALE';L.new(t.outputs[0],mu.inputs[0]);L.new(mr.outputs[0],mu.inputs['Scale']);L.new(mu.outputs[0],p.inputs['Base Color'])
    else:p.inputs['Base Color'].default_value=lin_(c)
    q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=9.;q.inputs['Detail'].default_value=4;q.inputs['Roughness'].default_value=.7;b1=N.new('ShaderNodeBump');b1.inputs['Distance'].default_value=grana;L.new(uv.outputs['Object'],q.inputs[0]);L.new(q.outputs[0],b1.inputs['Height'])
    w=N.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='X';w.inputs['Scale'].default_value=2.6;w.inputs['Distortion'].default_value=.6;w.inputs['Detail Scale'].default_value=4.;b2=N.new('ShaderNodeBump');b2.inputs['Distance'].default_value=grana*.35;L.new(uv.outputs['Object'],w.inputs[0]);L.new(w.outputs[0],b2.inputs['Height']);L.new(b1.outputs[0],b2.inputs['Normal']);u=b2
    if h:
        t2=N.new('ShaderNodeTexImage');t2.image=bpy.data.images.load(MG+h);t2.image.colorspace_settings.name='Non-Color';t2.interpolation='Cubic';L.new(uv.outputs['UV'],t2.inputs[0]);b3=N.new('ShaderNodeBump');b3.inputs['Distance'].default_value=.32;L.new(t2.outputs[0],b3.inputs['Height']);L.new(u.outputs[0],b3.inputs['Normal']);u=b3
    L.new(u.outputs[0],p.inputs['Normal']);return m
import capi as CP
_o={}
def dentro_(p,k,lato):
    if (k,lato) not in _o:_o[(k,lato)]=(CP.tee if k=='tee' else CP.hoodie)(lato)['out']
    return CP.dentro(_o[(k,lato)],p)
def capo(k,lato,x=0,y=0,ang=0,z=0.,seme=''):
    d=np.load(f'{MG}{k}_{lato}{seme}.npz');V,T,P,LY=d['V'],d['T'],d['P'],d['L'];tee_=k=='tee'
    from scipy.sparse import coo_matrix
    e=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);e=np.vstack([e,e[:,::-1]]);G=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),len(V))).tocsr();G.data[:]=1;gr=np.asarray(G.sum(1)).ravel()
    bo=np.array([dentro_(p,k,lato) for p in P])
    for _ in range(4):W_=V*.5+.5*(G@V)/gr[:,None];V=np.where(bo[:,None]<2.2,W_,(V*.60+W_*.40 if tee_ else V*.88+W_*.12))
    B=(-52,52,-42,42) if tee_ else (-56,56,-44,68)
    me=bpy.data.meshes.new(k);me.from_pydata(V.tolist(),[],T.tolist());uv=me.uv_layers.new();vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);U=np.c_[(P[:,0]-B[0])/(B[1]-B[0]),(P[:,1]-B[2])/(B[3]-B[2])];uv.data.foreach_set('uv',U[vi].ravel().astype(np.float32))
    ba=(214,222,235) if tee_ else (36,37,72);me.materials.append(tessuto('su'+k+lato,ba,f'{k}_{lato}_c.png',f'{k}_{lato}_h.png',pelo=.15 if tee_ else .35,grana=.022 if tee_ else .040));me.materials.append(tessuto('giu'+k+lato,(204,211,223) if tee_ else (44,45,84),grana=.012 if tee_ else .05))
    sotto=(LY[T]>.5).any(1);me.polygons.foreach_set('material_index',sotto.astype(np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(T),bool));me.update()
    o=bpy.data.objects.new(k,me);sc.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(0,0,math.radians(ang))
    q=o.modifiers.new('sb','SUBSURF');q.levels=q.render_levels=2;s=o.modifiers.new('so','SOLIDIFY');s.thickness=.10 if tee_ else .26;s.offset=0
    if k=='hoodie' and lato=='fronte':accessori(o,V,P,LY,me,B)
    return o,d
def accessori(o,V,P,LY,mo,B):
    su=LY<.5;I_=LinearNDInterpolator(P[su],V[su]);f=lambda p:I_(np.atleast_2d(p))
    # tasca a marsupio: segue le pieghe del corpo, aperta sui lati obliqui
    X,Y=np.meshgrid(np.linspace(-15.4,15.4,63),np.linspace(-30.9,-12.4,38));V_=[];U=[];k={};Fa=[]
    lim=lambda y:15.4 if y<-21.4 else 15.4-(y+21.4)/9.*7.4
    for i in range(38):
        l=lim(Y[i,0])
        for j in range(63):
            p=np.array([(j/62*2-1)*l,Y[i,0]]);w=f(p)[0];lat=(1-abs(j/62*2-1))*l;su_=-12.4-p[1];ap=p[1]>-21.4;h=.34+.40*min(1,su_/2.5)*min(1,(p[1]+30.9)/3)*(min(1,lat/2.)if not ap else 1.);h+=.55*np.exp(-(lat/1.6)**2)*(np.sin(np.clip((p[1]+21.4)/9,0,1)*np.pi) if ap else 0)
            if i in(0,) or su_<.05 or(not ap and lat<.05):h=.12
            V_.append(w+[0,0,h]);U.append(((p[0]-B[0])/(B[1]-B[0]),(p[1]-B[2])/(B[3]-B[2])))
    for i in range(37):
        for j in range(62):a=i*63+j;Fa.append((a,a+1,a+64,a+63))
    me=bpy.data.meshes.new('tas');me.from_pydata([tuple(v) for v in V_],[],Fa);uv=me.uv_layers.new()
    for l in me.loops:uv.data[l.index].uv=U[l.vertex_index]
    me.materials.append(mo.materials[0]);me.polygons.foreach_set('use_smooth',np.ones(len(Fa),bool));q=bpy.data.objects.new('tas',me);sc.collection.objects.link(q);q.parent=o;s=q.modifiers.new('sb','SUBSURF');s.levels=s.render_levels=1;s=q.modifiers.new('so','SOLIDIFY');s.thickness=.24;s.offset=0
    # cordini con nodo e occhielli
    co=tessuto('cord',(214,222,235),grana=.03);me_=Z.mat('occ',(190,192,200),ro=.25);me_.node_tree.nodes[0]
    for sg,ptt in((-1,[(-4.6,30.2),(-4.9,27.6),(-5.6,24.6),(-5.2,21.4),(-5.9,18.4)]),(1,[(4.6,30.2),(5.2,27.4),(4.9,24.2),(5.8,21.2),(5.5,17.6)])):
        cu=bpy.data.curves.new('co','CURVE');cu.dimensions='3D';cu.bevel_depth=.30;cu.bevel_resolution=5;s=cu.splines.new('BEZIER');s.bezier_points.add(len(ptt)-1)
        for b,p in zip(s.bezier_points,ptt):w=f(p)[0];b.co=(w[0],w[1],w[2]+.42);b.handle_left_type=b.handle_right_type='AUTO'
        cu.materials.append(co);c=bpy.data.objects.new('co',cu);sc.collection.objects.link(c);c.parent=o
        w=f(ptt[-1])[0];bpy.ops.mesh.primitive_uv_sphere_add(radius=.56,location=(0,0,0));n=bpy.context.object;n.scale=(1,1.15,.9);n.location=(w[0],w[1]+.7,w[2]+.55);n.data.materials.append(co);n.parent=o;bpy.ops.object.shade_smooth()
        w=f(ptt[0])[0];bpy.ops.mesh.primitive_torus_add(major_radius=.62,minor_radius=.16,location=(0,0,0));n=bpy.context.object;n.location=(w[0],w[1],w[2]+.22);n.data.materials.append(me_);n.parent=o;bpy.ops.object.shade_smooth()
sc.view_settings.exposure=.14
def luci(t=(0,0,0),az=-52,el=40,f=3.9,amb=.86):
    ambiente(205,amb);sole(az,el,f,ang=2.2,t=t,foglie=False,telaio=False,col=(1,.91,.80));griglia(az,el,t,dist=2200,passo=330,barra=92,rot=14,x=(-1900,-250),y=(-1700,1700))
def cam_(cx,cy,larg,pitch=84,yaw=0,f=8):          # larghezza inquadrata in cm
    d=larg*10*50/36*1.0;camera((cx*10,cy*10,10),d,pitch,yaw,50,(cx*10,cy*10,10),f)
W,H,SP=int(_c[1]),int(_c[2]),int(_c[3]);q=_c[0]
if q=='t1':luci(el=35);capo('tee','retro',0,0,-3);cam_(0,-1,180)
if q=='t2':luci(el=35);capo('tee','fronte',0,0,3);cam_(0,-1,180)
if q=='t3':luci(el=33,t=(90,150,0));capo('tee','fronte',0,0,3);cam_(11.5,16,44,72,-6,5.6)
if q=='h1':luci(el=35);capo('hoodie','fronte',0,-12,2);cam_(0,-1,207)
if q=='h2':luci(el=35);capo('hoodie','retro',0,-12,-3);cam_(0,-1,207)
if q=='h3':luci(el=33,t=(40,20,0));capo('hoodie','fronte',0,-12,2);cam_(1.5,4,66,70,-4,5.6)
if __name__=='__main__':
    t=time.time();rendi(f'{MG}r_{q}_{W}.png',W,H,SP);print('TEMPO',time.time()-t)
