# blender -b -P tools/supply.py -- OUTDIR имя samples ширина
# предметы для страниц «Поставщикам» и «Услуги» (svcpad, svclab) в одном свете и ракурсе
import bpy,sys,math,random
import numpy as np
from mathutils import Matrix,Vector
OUT,NAME,SMP,RW=sys.argv[sys.argv.index('--')+1:][:4];SMP=int(SMP);RW=int(RW);random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def pr(name,col,r=.4,coat=0,sss=0,tr=0,noise=0,nscale=60,sheen=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;p=n.nodes['Principled BSDF'];I=p.inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=r;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.06
    I['Transmission Weight'].default_value=tr
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.08,.08,.08)
    if noise:
        t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=nscale;t.inputs['Detail'].default_value=6
        b=n.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=noise;b.inputs['Distance'].default_value=.01
        n.links.new(t.outputs[0],b.inputs['Height']);n.links.new(b.outputs[0],I['Normal'])
    return m
def film(name,tint,d=.12,rough=.05,ior=1.7):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial')
    t=n.nodes.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*tint,1);g=n.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=rough
    fr=n.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=ior;a=n.nodes.new('ShaderNodeMixShader');b=n.nodes.new('ShaderNodeMixShader');b.inputs[0].default_value=d
    df=n.nodes.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.8,.84,.86,1)
    n.links.new(fr.outputs[0],a.inputs[0]);n.links.new(t.outputs[0],a.inputs[1]);n.links.new(g.outputs[0],a.inputs[2]);n.links.new(a.outputs[0],b.inputs[1]);n.links.new(df.outputs[0],b.inputs[2]);n.links.new(b.outputs[0],o.inputs[0]);return m
def rings(name,c1,c2,scale=60):
    # торец рулона: тонкие витки
    m=pr(name,c1,.5);n=m.node_tree;p=n.nodes['Principled BSDF'];tc=n.nodes.new('ShaderNodeTexCoord');w=n.nodes.new('ShaderNodeTexWave');w.wave_type='RINGS';w.rings_direction='Y'
    w.inputs['Scale'].default_value=scale;w.inputs['Distortion'].default_value=.6;w.inputs['Detail'].default_value=3;r=n.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1)
    n.links.new(tc.outputs['Object'],w.inputs['Vector']);n.links.new(w.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],p.inputs['Base Color']);return m
def mesh(name,V,F,mats,mi=None,smooth=True,split=35):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],F)
    for m in mats:me.materials.append(m)
    if mi:me.polygons.foreach_set('material_index',mi)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons));me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    if smooth and split:e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=math.radians(split)
    return o
def lathe(prof,mats,mi,seg=160):
    # профиль (r,y), ось Y
    V=[];F=[];M=[];k=len(prof)
    for j in range(seg):
        a=2*math.pi*j/seg
        for r,y in prof:V.append((r*math.cos(a),y,r*math.sin(a)))
    for j in range(seg):
        q=(j+1)%seg
        for i in range(k):
            i2=(i+1)%k;F.append((j*k+i,q*k+i,q*k+i2,j*k+i2));M.append(mi[i])
    return mesh('lathe',V,F,mats,M)
def roll(R,r,w,mw,ms,mc,over=.05,c=.05):
    b=.012
    a=lathe([(r,-w/2),(R-b,-w/2),(R,-w/2+b),(R,w/2-b),(R-b,w/2),(r,w/2)],[mw,ms],[1,0,0,0,1,1])
    o=lathe([(r-c,-w/2-over),(r,-w/2-over),(r,w/2+over),(r-c,w/2+over)],[mc],[0]*4,96);return[a,o]
def place(obs,loc=(0,0,0),rz=0,rx=0):
    T=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(rx),4,'X')
    for o in obs:o.matrix_world=T@o.matrix_world
def strip(path,w,mat,y0=0,th=0):
    V=[];F=[]
    for x,z in path:V+=[(x,y0-w/2,z),(x,y0+w/2,z)]
    for i in range(len(path)-1):F.append((2*i,2*i+2,2*i+3,2*i+1))
    o=mesh('strip',V,F,[mat],split=0)
    if th:s=o.modifiers.new('s','SOLIDIFY');s.thickness=th;s.offset=0
    return o
def box(sx,sy,sz,mat,bev=.01,seg=3):
    V=[(x*sx/2,y*sy/2,z*sz/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh('box',V,F,[mat],split=0);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;return o
def granule(mats):
    out=[]
    for m in mats:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12);o=bpy.context.object;me=o.data
        for v in me.vertices:
            z=v.co.z;v.co.z=math.copysign(abs(z)**.75,z)*.62
        for p in me.polygons:p.use_smooth=True
        me.materials.append(m);bpy.data.objects.remove(o);out.append(me)
    return out
def heap(me,c,R,H,g,layers=3):
    # горка: слои по поверхности колпака
    pts=[]
    for l in range(layers):
        Rl,Hl=R-l*g*1.3,H-l*g*1.3;tries=int(16*(Rl/g)**2)
        cell={}
        for _ in range(tries):
            a=random.random()*6.2832;q=math.sqrt(random.random());rr=q*Rl;z=Hl*(1-q**1.7)*(1+.05*math.sin(3*a+1))+g*.4;p=(rr*math.cos(a),rr*math.sin(a),z)
            k=tuple(int(math.floor(v/(1.55*g))) for v in p);ok=True
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dz in(-1,0,1):
                        for s in cell.get((k[0]+dx,k[1]+dy,k[2]+dz),()):
                            if (s[0]-p[0])**2+(s[1]-p[1])**2+(s[2]-p[2])**2<(1.55*g)**2:ok=False
            if ok:cell.setdefault(k,[]).append(p);pts.append(p)
    # тело горки, чтобы не было просветов
    V=[(0,0,H-1.9*g)];F=[];nr,ns=14,48
    for a in range(1,nr+1):
        q=a/nr
        for b in range(ns):t=6.2832*b/ns;V.append((q*(R-g)*math.cos(t),q*(R-g)*math.sin(t),max(0,(H-1.9*g)*(1-q**1.7)*(1+.05*math.sin(3*t+1)))))
    for b in range(ns):F.append((0,1+b,1+(b+1)%ns))
    for a in range(nr-1):
        for b in range(ns):F.append((1+a*ns+b,1+(a+1)*ns+b,1+(a+1)*ns+(b+1)%ns,1+a*ns+(b+1)%ns))
    mesh('body',V,F,[me[0].materials[0]],split=0).location=c
    # отдельные гранулы вокруг
    for _ in range(int(R*26)):
        a=random.random()*6.2832;rr=R*(1.03+.28*random.random()**2);pts.append((rr*math.cos(a),rr*math.sin(a),g*.45))
    for p in pts:
        o=bpy.data.objects.new('g',random.choice(me));sc.collection.objects.link(o);flat=p[2]<g*.5;t=.25 if flat else 1
        o.matrix_world=Matrix.Translation((c[0]+p[0],c[1]+p[1],c[2]+p[2]))@Matrix.Rotation(random.uniform(-1,1)*t,4,'X')@Matrix.Rotation(random.uniform(-1,1)*t,4,'Y')@Matrix.Scale(g*random.uniform(.88,1.08),4)
    print('гранул',len(pts))
def tray(L,W,H,mat,x=0,y=0):
    # лоток: борт, рёбра по стенке, плоское дно
    def ring(l,w,r,n=720,amp=0):
        P=[];sx,sy=l/2-r,w/2-r;seg=[(2*sy,'E'),(math.pi*r/2,0),(2*sx,'N'),(math.pi*r/2,1),(2*sy,'W'),(math.pi*r/2,2),(2*sx,'S'),(math.pi*r/2,3)];tot=sum(a for a,_ in seg)
        cs=[(sx,sy),(-sx,sy),(-sx,-sy),(sx,-sy)];st={'E':((l/2,-sy),(0,1),(1,0)),'N':((sx,w/2),(-1,0),(0,1)),'W':((-l/2,sy),(0,-1),(-1,0)),'S':((-sx,-w/2),(1,0),(0,-1))}
        # одинаковое число точек на каждом участке, чтобы рёбра шли ровно сверху вниз
        for a,k in seg:
            m=round(((W if k in('E','W') else L)-.38)/.115) if isinstance(k,str) else 0;c0={'E':126,'W':126,'N':194,'S':194}.get(k,20)
            for i in range(c0):
                u=a*i/c0
                if m:
                    o,d,nn=st[k];rb=amp*max(0,math.sin(math.pi*((i*m/c0)%1)))**.6;P.append((o[0]+d[0]*u-nn[0]*rb,o[1]+d[1]*u-nn[1]*rb))
                else:
                    t=k*math.pi/2+u/r;c=cs[k];P.append((c[0]+r*math.cos(t),c[1]+r*math.sin(t)))
        return P
    dr=.17;R=[(L+.20,W+.20,.27,H-.055,0),(L+.20,W+.20,.27,H-.012,0),(L+.185,W+.185,.262,H,0),(L+.012,W+.012,.20,H,0),(L,W,.195,H-.012,0),(L-.02,W-.02,.19,H-.07,0),(L-.035,W-.035,.19,H-.10,.030)]
    for k in range(1,9):f=k/8;R.append((L-.035-dr*f,W-.035-dr*f,.19,H-.10-(H-.17)*f,.030))
    R+=[(L-.26,W-.26,.17,.03,.012),(L-.34,W-.34,.15,.012,0)];n=720;V=[];F=[]
    for l,w,r,z,a in R:V+=[(px+x,py+y,z) for px,py in ring(l,w,r,n,a)]
    for j in range(len(R)-1):
        for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    F.append(tuple((len(R)-1)*n+i for i in range(n)));o=mesh('tray',V,F,[mat],split=0);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.016;m.offset=-1
    return ring
white=lambda:pr('white',(.80,.81,.82),.45);kcore=lambda:pr('core',(.50,.40,.29),.8,noise=.2)
BLK=(.011,.011,.012);GRN=(.060,.36,.018)
el,az=24,-28
if NAME=='pp':
    heap(granule([pr('g1',(.86,.88,.89),.22,.4,sss=.6),pr('g2',(.80,.83,.85),.28,.3,sss=.6)]),(0,0,0),1.25,.78,.062)
if NAME=='dye':
    k=granule([pr('b',BLK,.22,.5)]);w=granule([pr('w',(.85,.86,.87),.3,.3)]);g=granule([pr('gr',GRN,.25,.5)])
    heap(k,(-.95,.25,0),.68,.50,.058);heap(w,(.95,.3,0),.68,.50,.058);heap(g,(.05,-.75,0),.68,.50,.058);az=0;el=30
if NAME=='film':
    s=rings('s',(.42,.49,.53),(.80,.84,.87),40);m=pr('f',(.47,.56,.61),.10,1);m2=pr('f2',(.56,.64,.68),.08,1)
    place(roll(.50,.16,2.0,m,s,white()),(-.505,0,.50));place(roll(.50,.16,2.0,m,s,white()),(.505,.05,.50));place(roll(.50,.16,2.0,m2,s,white()),(0,-.06,.50+.866*1.005))
    az=-34;el=20
if NAME=='lam':
    s=rings('s',(.52,.57,.60),(.82,.85,.87),40);m=pr('f',(.52,.60,.64),.09,1)
    place(roll(.62,.18,1.9,m,s,white()),(0,0,.62))
    # полотно сходит с верха рулона и ложится на чёрную ПП-ленту
    R=.624;a1=[(R*math.sin(t),.62+R*math.cos(t)) for t in np.linspace(-.4,.95,50)]
    x0,z0=a1[-1];d=math.tan(.95);b=[]
    x1,z1=2.25,.035
    P0,P1,P2,P3=Vector((x0,z0)),Vector((x0+.42,z0-.42*d)),Vector((x1-.75,z1)),Vector((x1,z1))
    for t in map(float,np.linspace(0,1,60)[1:]):q=(1-t)**3*P0+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*P3;b.append((q.x,q.y))
    strip(a1+b+[(3.0,z1)],1.86,film('fl',(.88,.93,.95),.16))
    o=box(2.35,1.9,.03,pr('pp',BLK,.25,.4),.004);o.location=(1.85,0,.015);az=-34;el=24
if NAME=='pack':
    kr=pr('kr',(.46,.345,.23),.85,noise=.25,nscale=90);ki=pr('ki',(.38,.28,.18),.9)
    L,Wd,H,T=1.7,1.25,1.0,.022
    for sx,sy,x,y in((L,T,0,-Wd/2),(L,T,0,Wd/2),(T,Wd,-L/2,0),(T,Wd,L/2,0)):o=box(sx,sy,H,kr,.004,1);o.location=(x,y,H/2)
    o=box(L,Wd,T,ki,.004,1);o.location=(0,0,.3)
    def flap(l,w,x,y,rz,ang):
        o=box(l,w,T,kr,.004,1);o.matrix_world=Matrix.Translation((x,y,H))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(math.radians(ang),4,'X')@Matrix.Translation((0,-w/2,0))
    flap(L-.02,Wd/2,0,-Wd/2,0,38);flap(L-.02,Wd/2,0,Wd/2,math.pi,-18);flap(Wd-.02,Wd/2,-L/2,0,-math.pi/2,30);flap(Wd-.02,Wd/2,L/2,0,math.pi/2,24)
    tp=pr('tp',(.42,.27,.10),.12,1);ts=rings('ts',(.36,.23,.09),(.50,.33,.15),50)
    place(roll(.34,.235,.24,tp,ts,kcore(),0,.03),(.62,-1.12,.12),20,90)
    m=pr('f',(.66,.72,.76),.12,1);s=rings('s',(.55,.61,.65),(.82,.85,.87),50);place(roll(.23,.09,1.25,m,s,kcore(),.10,.03),(1.42,-.25,.725),0,90);az=-24;el=26
if NAME in('pads','svcpad'):
    # впитывающие вкладыши стопками
    def pad(L,W,x,y,z,mat,rot,top):
        T=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z');o=box(L,W,.052,mat,.024,4);o.matrix_world=T
        if not top:return
        nx,ny=300,200;gx=np.linspace(-L/2+.004,L/2-.004,nx);gy=np.linspace(-W/2+.004,W/2-.004,ny);V=[];F=[]
        for u in gx:
            for v in gy:
                ed=min(L/2-abs(u),W/2-abs(v));e=1-math.exp(-ed/.03);k=(abs(math.sin(u*math.pi/.11))*abs(math.sin(v*math.pi/.11)))**.5;V.append((u,v,.002+e*(.022+.034*k)))
        for i in range(nx-1):
            for j in range(ny-1):a=i*ny+j;F.append((a,a+ny,a+ny+1,a+1))
        o=mesh('top',V,F,[mat],split=0);o.matrix_world=T
    wm=pr('wp',(.83,.84,.85),.75,noise=.15,nscale=140);bm=pr('bp',(.02,.021,.023),.6,noise=.15,nscale=140)
    if NAME=='pads':
        for i in range(11):pad(1.55,1.05,random.uniform(-.012,.012),.0+random.uniform(-.012,.012),.03+i*.056,wm,random.uniform(-.012,.012),i==10)
        for i in range(5):pad(1.55,1.05,.62+random.uniform(-.012,.012),-1.2+random.uniform(-.012,.012),.03+i*.056,bm,random.uniform(-.012,.012),i==4)
        az=-26;el=32
    else:
        tray(2.1,1.5,.62,pr('tr',BLK,.24,.5));pad(1.52,.94,0,0,.055,wm,0,True);az=-26;el=42
if NAME in('labels','svclab'):
    s=rings('s',(.60,.60,.58),(.86,.86,.85),60);paper=pr('paper',(.62,.60,.55),.35,.3);lab=pr('lab',(.86,.87,.88),.35,.3);gr=pr('gg',GRN,.35,.3);ink=pr('ink',(.05,.052,.055),.4)
    place(roll(.60,.24,.86,paper,s,kcore(),0,.04),(0,0,.60))
    R=.604;arc=[(R*math.sin(t),.60+R*math.cos(t)) for t in np.linspace(-1.2,1.05,80)];x0,z0=arc[-1];d=math.tan(1.05);x1=1.7
    P0,P1,P2,P3=Vector((x0,z0)),Vector((x0+.33,z0-.33*d)),Vector((x1-.55,.012)),Vector((x1,.012));b=[]
    for t in map(float,np.linspace(0,1,80)[1:]):q=(1-t)**3*P0+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*P3;b.append((q.x,q.y))
    path=np.array(arc+b+[(2.6,.012)]);strip([tuple(p) for p in path],.86,paper,0,.004)
    ds=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(path,axis=0).T))])
    def at(u):
        i=min(max(np.searchsorted(ds,u)-1,0),len(path)-2);f=(u-ds[i])/(ds[i+1]-ds[i]);p=path[i]*(1-f)+path[i+1]*f;t=path[i+1]-path[i];t=t/np.hypot(*t);return p,np.array([-t[1],t[0]])
    def patch(u0,u1,v0,v1,mat,h,rad):
        # прямоугольник со скруглением, ложится по изгибу ленты
        us=np.linspace(u0,u1,41);V=[];F=[]
        for u in us:
            e=min(u-u0,u1-u);c=rad-math.sqrt(max(0,rad*rad-(rad-e)**2)) if e<rad else 0;p,n=at(u);q=p+n*h
            V+=[(q[0],v0+c,q[1]),(q[0],v1-c,q[1])]
        for i in range(40):F.append((2*i,2*i+2,2*i+3,2*i+1))
        mesh('patch',V,F,[mat],split=0)
    u=.12
    while u+.62<ds[-1]:
        patch(u,u+.58,-.37,.37,lab,.007,.06);patch(u+.07,u+.15,-.30,.30,gr,.010,.02)
        patch(u+.24,u+.275,-.30,.12,ink,.010,.008);patch(u+.33,u+.355,-.30,.24,ink,.010,.006);patch(u+.41,u+.435,-.30,.02,ink,.010,.006);u+=.66
    az=-36;el=30
    if NAME=='svclab':
        # запаянный лоток с этикеткой перед рулоном
        tx,ty=1.0,-1.75;rg=tray(2.0,1.4,.58,pr('tr',BLK,.24,.5),tx,ty);P=rg(2.16,1.56,.25)
        mesh('lid',[(a+tx,b+ty,.586) for a,b in P],[tuple(range(len(P)))],[film('fl2',(.97,.98,.99),.012,.02,1.35)],split=0)
        def flat(l,w,r,cx,cy,z,mat):Q=rg(l,w,r);mesh('fl',[(a+tx+cx,b+ty+cy,z) for a,b in Q],[tuple(range(len(Q)))],[mat],split=0)
        flat(1.05,.74,.06,0,0,.592,lab);flat(.86,.13,.02,0,.21,.595,gr);flat(.6,.05,.01,-.13,.03,.595,ink);flat(.74,.035,.01,-.06,-.09,.595,ink);flat(.45,.035,.01,-.205,-.19,.595,ink);az=-30;el=38
def area(loc,size,sy,e,tgt=(0,0,.4)):
    L=bpy.data.lights.new('l','AREA');L.shape='RECTANGLE';L.size=size;L.size_y=sy;L.energy=e;o=bpy.data.objects.new('l',L);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
A=Matrix.Rotation(math.radians(az),4,'Z')
for l,a,b,e in(((-2.5,1.5,5),4,2.2,260),((-5,-2,2.6),1.2,4,170),((5,-1.2,3),1.2,4,210),((0,-6,3),5,1.2,130),((1.5,5,3),5,1.4,190)):area(A@Vector(l),a,b,e)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.82,.84,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
cam=bpy.data.cameras.new('c');cam.lens=85;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
r=sc.render;r.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=16
r.film_transparent=True;r.resolution_x,r.resolution_y=RW,int(RW*.75);r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
dr=A@Vector((0,-math.cos(math.radians(el)),math.sin(math.radians(el))));co.location=dr*9;co.rotation_euler=(-dr).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();cs=[]
for o in sc.objects:
    if o.type=='MESH':
        for b in o.bound_box:cs+=list(o.matrix_world@Vector(b))
loc,_=co.camera_fit_coords(dg,cs);co.location=loc+dr*.35
r.filepath=f'{OUT}/{NAME}.png';bpy.ops.render.render(write_still=True)
