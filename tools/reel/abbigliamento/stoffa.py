# Simula il capo che si adagia sul piano: python3 stoffa.py tee|hoodie fronte|retro [seme]
import sys,time;_a=sys.argv[1:];sys.argv=sys.argv[:1]
import bpy,numpy as np,bmesh
from capi import *
capo,lato=_a[0],_a[1];seme=int(_a[2]) if len(_a)>2 else 1;rn=np.random.default_rng(seme);PS=1.0 if capo=='tee' else 1.15
F=(tee if capo=='tee' else hoodie)
su_,gi=(F('fronte'),F('retro')) if lato=='fronte' else (F('retro'),F('fronte'))     # sopra / sotto
def pannello(G):
    P=rada(G['out'],PS*.95);B_=None if G['buco'] is None else rada(G['buco'],PS*.95);g=[]
    y0=P[:,1].min();r=0
    for y in np.arange(y0,P[:,1].max(),PS*.866):
        for x in np.arange(-60+(r%2)*PS/2,60,PS):
            if dentro(P,(x,y))>PS*.55 and (B_ is None or dentro(B_,(x,y))<-PS*.55):g.append((x,y))
        r+=1
    g=np.array(g)+rn.normal(0,PS*.06,(len(g),2));V=np.vstack([P]+([B_] if B_ is not None else [])+[g]);T=Delaunay(V).simplices;c=V[T].mean(1)
    k=np.array([dentro(P,q)>0 and (B_ is None or dentro(B_,q)<0) for q in c]);T=T[k];a=V[T];e1=a[:,1]-a[:,0];e2=a[:,2]-a[:,0];ar=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];T=T[np.abs(ar)>1e-3];ar=ar[np.abs(ar)>1e-3];T[ar<0]=T[ar<0][:,::-1];return V,T,len(P)
def aperto(p):            # bordi non cuciti: collo, orlo, polsi
    x,y=abs(p[0]),p[1]
    if y<(-35.6 if capo=='tee' else -36.6):return True
    a,b=map(np.array,su_['polso']) if capo=='tee' else (np.array((50,-29)),np.array((41.8,-31)));u=b-a;t=np.dot((x,y)-a,u)/np.dot(u,u);d=abs((x-a[0])*u[1]-(y-a[1])*u[0])/np.hypot(*u)
    if d<.5 and .03<t<.97:return True
    return capo=='tee' and x<8.9 and y>24
V1,T1,n1=pannello(su_);V2,T2,n2=pannello(gi)
# unisce i bordi cuciti: ogni punto del contorno sotto coincide col piu' vicino sopra
from scipy.spatial import cKDTree
kd=cKDTree(V1[:n1]);mp=np.arange(len(V2))+len(V1);cu=0
for i in range(n2):
    if not aperto(V2[i]):
        d,j=kd.query(V2[i])
        if d<PS*1.2 and not aperto(V1[j]):mp[i]=j;cu+=1
VV=np.vstack([V1,V2]);TT=np.vstack([T1,mp[T2][:,::-1]]);TT=TT[(TT[:,0]!=TT[:,1])&(TT[:,1]!=TT[:,2])&(TT[:,0]!=TT[:,2])];us=np.unique(TT);ri=-np.ones(len(VV),int);ri[us]=np.arange(len(us));TT=ri[TT];lay=np.r_[np.zeros(len(V1)),np.ones(len(V2))][us];VV=VV[us]
S=.01;print('vertici',len(VV),'cuciti',cu,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=24
D=np.zeros((len(VV),3));D[:,:2]=VV*S;fuori=np.array([min(6,max(0,min(dentro(su_['out'],p),6))) for p in VV]);D[:,2]=.03+np.where(lay==0,1,-1)*np.minimum(1,fuori/3)*.007
me=bpy.data.meshes.new('c');me.from_pydata(D.tolist(),[],TT.tolist());ob=bpy.data.objects.new('c',me);sc.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob
ob.shape_key_add(name='base');kb=ob.shape_key_add(name='st')
# parte piu' stretta di com'e' tagliato: la stoffa in piu' forma le pieghe
def rum(p,s,k):
    a=0
    for _ in range(k):th=rn.uniform(0,np.pi);a=a+np.sin((p[:,0]*np.cos(th)+p[:,1]*np.sin(th))/s*rn.uniform(.6,1.4)+rn.uniform(0,6.3))
    return a/np.sqrt(k)
ST=(.960,.982) if capo=='tee' else (.950,.974);E=D.copy();E[:,0]*=ST[0]+.008*rum(VV,30,4)*0;E[:,1]*=ST[1];E[:,0]+=.0030*rum(VV,9,6);E[:,1]+=.0030*rum(VV,9,6);E[:,2]+=(.0060*rum(VV,7,8)*(1.7 if capo=='hoodie' else 1.15)+.0018*rum(VV,2.4,8))*np.where(lay==0,1,.4)+.006
for i,v in enumerate(E):kb.data[i].co=v
kb.value=1.
m=ob.modifiers.new('cl','CLOTH');s=m.settings;s.quality=9;s.mass=.18 if capo=='tee' else .34;s.air_damping=2.2;s.tension_stiffness=s.compression_stiffness=22;s.shear_stiffness=9;s.bending_stiffness=.10 if capo=='tee' else .30;s.tension_damping=s.compression_damping=12;s.shear_damping=8;s.bending_damping=.6;s.rest_shape_key=ob.data.shape_keys.key_blocks['base']
c=m.collision_settings;c.collision_quality=4;c.distance_min=.0022;c.use_self_collision=True;c.self_distance_min=.0022;c.self_friction=6;c.friction=18 if hasattr(c,'friction') else 5
pm=bpy.data.meshes.new('p');pm.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]);pl=bpy.data.objects.new('p',pm);sc.collection.objects.link(pl);pl.modifiers.new('co','COLLISION');pl.collision.thickness_outer=.002;pl.collision.cloth_friction=25
NF=70;m.point_cache.frame_start=1;m.point_cache.frame_end=NF;sc.frame_start=1;sc.frame_end=NF;t=time.time()
for f in range(1,NF+1):
    sc.frame_set(f)
    if f in(1,2,20,45,NF):
        e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;R=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',R);R=R.reshape(-1,3);print(f,'z',R[:,2].min().round(4),R[:,2].max().round(4),'x',R[:,0].max().round(3),round(time.time()-t),flush=True)
np.savez(f'{capo}_{lato}.npz',V=R*100,T=TT,P=VV,L=lay)
