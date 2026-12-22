# blender -b -P tools/wall.py -- OUTDIR N samples scale [список кадров]
# кусочек стенки барьерного лотка: ПП + EVOH + ПП, поворот срезом к камере и расслоение края
import bpy,sys,math
import numpy as np
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];OUT,N,SMP,SC=a[0],int(a[1]),int(a[2]),int(a[3]);only=[int(x) for x in a[4].split(',')] if len(a)>4 else range(N)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
W,D=3.2,1.6;TP,TE=.062,.012;NS=640;PITCH=.4;AMP=.03;X0=-.45
def mat(name,build):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(build(n),o.inputs['Surface']);return m
def pr(col,r,coat=0):
    def f(n):
        p=n.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=r
        p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.12;return p.outputs[0]
    return f
def film(n):
    t=n.nodes.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.83,.93,.82,1)
    g=n.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.06
    fr=n.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.55
    mx=n.nodes.new('ShaderNodeMixShader');n.links.new(fr.outputs[0],mx.inputs[0]);n.links.new(t.outputs[0],mx.inputs[1]);n.links.new(g.outputs[0],mx.inputs[2])
    d=n.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(.66,.90,.62,1);m2=n.nodes.new('ShaderNodeMixShader');m2.inputs[0].default_value=.17
    n.links.new(mx.outputs[0],m2.inputs[1]);n.links.new(d.outputs[0],m2.inputs[2]);return m2.outputs[0]
M=dict(pp=mat('pp',pr((.010,.010,.011),.24,.5)),cut=mat('cut',pr((.035,.036,.038),.5)),film=mat('film',film),fcut=mat('fcut',pr((.62,.86,.58),.3)))
s=np.linspace(0,1,NS)
def curve(kappa):
    x=-W/2+W*s;u=np.clip((x-X0)/(W/2-X0),0,1);th=kappa*u**1.25
    dx=np.gradient(x);px=x[0]+np.concatenate([[0],np.cumsum(np.cos(th[:-1])*dx[1:])]);pz=np.concatenate([[0],np.cumsum(np.sin(th[:-1])*dx[1:])])
    c=np.cos(2*np.pi*x/PITCH);h=AMP*np.tanh(1.3*c)/np.tanh(1.3)
    px=px-np.sin(th)*h;pz=pz+np.cos(th)*h
    tx,tz=np.gradient(px),np.gradient(pz);l=np.hypot(tx,tz);return px,pz,-tz/l,tx/l
def layer(name,t0,t1,kappa,mf,mc,lift=0):
    px,pz,nx,nz=curve(kappa);lo=np.stack([px+nx*t0,pz+nz*t0],1);hi=np.stack([px+nx*t1,pz+nz*t1],1)
    V=[];
    for y in(-D/2,D/2):
        for c in(lo,hi):V+= [(p[0],y,p[1]) for p in c]
    A,B,C,E=0,NS,2*NS,3*NS;F=[];mi=[]
    for i in range(NS-1):
        F+=[(A+i,C+i,C+i+1,A+i+1),(B+i,B+i+1,E+i+1,E+i),(A+i,A+i+1,B+i+1,B+i),(C+i,E+i,E+i+1,C+i+1)];mi+=[0,0,1,1]
    for i in(0,NS-1):F.append((A+i,B+i,E+i,C+i));mi.append(1)
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.materials.append(M[mf]);me.materials.append(M[mc])
    me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[k==0 for k in mi]);me.update()
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    # острый срез
    es=ob.modifiers.new('e','EDGE_SPLIT');es.split_angle=math.radians(50);return ob
def area(loc,size,sy,e,tgt=(0,0,0)):
    from mathutils import Vector
    L=bpy.data.lights.new('l','AREA');L.shape='RECTANGLE';L.size=size;L.size_y=sy;L.energy=e;o=bpy.data.objects.new('l',L);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
area((-1.5,1.5,6),6,.8,170);area((-6,-2,3),1,5,200);area((6,-1,3.5),1,5,240);area((0,-7,2.2),5,.7,120);area((2,6,3),6,1.2,170)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.77,.79,1);w.node_tree.nodes['Background'].inputs[1].default_value=.22
cam=bpy.data.cameras.new('c');cam.lens=70;co=bpy.data.objects.new('c',cam);co.location=(0,-9.2,0);co.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(co);sc.camera=co
r=sc.render;r.engine='CYCLES';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=16
r.film_transparent=True;r.resolution_x,r.resolution_y=1280,720;r.resolution_percentage=SC;r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.cycles.device='CPU'
def ease(v):v=min(1,max(0,v));return v*v*(3-2*v)
for f in only:
    t=f/(N-1);ro=ease(t/.62);pe=ease((t-.42)/.58)
    for o in[o for o in sc.objects if o.type=='MESH']:bpy.data.objects.remove(o)
    m=TE/2
    obs=[layer('top',m,m+TP,1.6*pe,'pp','cut'),layer('evoh',-m+.001,m-.001,.80*pe,'film','fcut'),layer('bot',-m-TP,-m,-.16*pe,'pp','cut')]
    # 90° - стенка анфас, 27° - лежит срезом к камере
    T=Matrix.Translation((0,0,-.35*pe))@Matrix.Rotation(math.radians(90-66*ro),4,'X')@Matrix.Rotation(math.radians(-17*ro),4,'Z')
    for o in obs:o.matrix_world=T
    r.filepath=f'{OUT}/w{f:03d}.png';bpy.ops.render.render(write_still=True)
