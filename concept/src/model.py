import bpy,bmesh,math,random
from mathutils import Vector,noise,Matrix
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
exec(open('helpers.py').read())
# three.js (x,y,z) -> blender (x,-z,y)
def B(x,y,z):return Vector((x,-z,y))
skin=mat(0,.5,vc=True)
G,GT,GD,CREAM,PINK=lin(0xa9e08c),lin(0x7fd0a0),lin(0x74c08a),lin(0xfff3cf),lin(0xff93a0)
def spots(p,k=3.1,r=.34):
    # 크기가 조금씩 다른 동그란 점무늬. 0~1
    d,q=noise.voronoi(p*k);n=noise.noise(q[0]*3.7)
    return max(0,min(1,(r*(.75+n)-d[0])/.1))
HI={}
def keep_hi(o):
    h=o.copy();h.data=o.data.copy();S.collection.objects.link(h);h.name='hi_'+o.name;HI[o.name]=h;return h
def decimate(o,r):
    active(o);m=o.modifiers.new('d','DECIMATE');m.ratio=r;bpy.ops.object.modifier_apply(modifier='d')
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
def join(objs,name,origin=Vector()):
    bpy.context.view_layer.update()
    for o in objs:apply(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1:bpy.ops.object.join()
    o=objs[0];o.data.transform(Matrix.Translation(-origin));o.location=origin;o.name=name;o.data.name=name;return o
def solid(o,h):
    a=o.data.color_attributes.get('c') or o.data.color_attributes.new('c','FLOAT_COLOR','POINT')
    c=lin(h)
    for d in a.data:d.color=c
    return o
# ---- head
HC=B(0,1.08,1.74)
def V(x,y,z):return HC+Vector((x,-z,y))
# 하나의 매끈한 곡면: 동그란 머리가 뒤로 가면서 살짝 가늘어져 목이 된다
NECK=(-1.42,.5);T0,T1=math.radians(101),math.radians(166)
def profile(t):   # t: 코끝 0 ~ 목 뒤 pi. (앞뒤 위치, 굵기)
    if t<=T0:return math.cos(t),math.sin(t)
    if t<T1:      # 원에서 꺾임 없이 이어지는 곡선
        k=(t-T0)/(T1-T0);a=(math.cos(T0),math.sin(T0));da=(-math.sin(T0)*1.0,math.cos(T0)*1.0);db=(-.8,-.03)
        h=(2*k**3-3*k*k+1,k**3-2*k*k+k,-2*k**3+3*k*k,k**3-k*k);return tuple(h[0]*a[q]+h[1]*da[q]+h[2]*NECK[q]+h[3]*db[q] for q in(0,1))
    k=(t-T1)/(math.pi-T1);return NECK[0]-.12*math.sin(k*math.pi/2),NECK[1]*math.cos(k*math.pi/2)
def smooth_head():
    o=ico((0,0,0),1,skin,6);me=o.data
    for v in me.vertices:
        x,b,z=v.co.normalized();F,r=profile(math.acos(max(-1,min(1,-b))));l=math.hypot(x,z) or 1;x*=r/l;z*=r/l
        t=max(0,min(1,(F+.1)/1.1));t=t*t*(3-2*t);n=max(0,min(1,(-F-.35)/.9))
        v.co=Vector((x*.79*(1-.13*t),-F*(.92 if F>0 else .84),z*(.7 if z<0 else .69)*(1-.1*t)-.05*t+.03-.13*n))
    o.location=HC;apply(o);return o
head=smooth_head()
def surf(x,y):
    ok,loc,nor,_=head.ray_cast(V(x,y,4)-head.location,Vector((0,1,0)));assert ok,(x,y);return loc+head.location
def hc(p):
    q=p-HC;c=mix(G,GT,(q.z-.1)/.75)
    c=mix(c,CREAM,(-.2-q.z)/.34)
    if q.z>.3:c=mix(c,GD,.75*spots(p)*min(1,(q.z-.3)/.15))
    for s in(-1,1):
        t=surf(s*.53,-.2)
        c=mix(c,PINK,(1-(p-t).length/.27)*1.15)
    return c
paint(head,hc)
mouth=[surf(-.15+.3*i/12,-.24-.075*math.sin(math.pi*i/12))+Vector((0,-.01,0)) for i in range(13)]
m=solid(tube(mouth,[.012+.017*math.sin(math.pi*i/12) for i in range(13)],skin,10),0x8a3b45)
nose=[solid(ico(surf(s*.06,-.07),.017,skin,2),0x5a9a5a) for s in(-1,1)]
head=join([head,m]+nose,'head',HC);keep_hi(head);decimate(head,.4)
# ---- eyes
opn=[];shut=[]
def button(p,n,r,h,col,off=(0,0),lift=0):
    # 얼굴 곡면을 그대로 따라 붙는 동그란 단추. 어느 쪽에서 봐도 물방울처럼 일그러지지 않는다
    x=n.cross(Vector((0,0,1))).normalized();x=x if x.x>0 else -x;z=x.cross(n);z=z if z.z>0 else -z
    o=ico((0,0,0),1,skin,5)
    for v in o.data.vertices:
        a,b,c=v.co;w=p+x*(a*r[0]+off[0])+z*(c*r[1]+off[1]);l=head_bvh(w+n*2,-n)[0] or w;v.co=l+n*(lift+(h*max(0,-b) if b<0 else -.03*b))
    o.data.update();return solid(o,col)
from mathutils.bvhtree import BVHTree
_sm=smooth_head();_t=BVHTree.FromPolygons([v.co.copy() for v in _sm.data.vertices],[tuple(f.vertices) for f in _sm.data.polygons]);bpy.data.objects.remove(_sm)
head_bvh=_t.ray_cast
for s in(-1,1):
    p,n,_,_=head_bvh(V(s*.35,.03,4),Vector((0,1,0)))
    n=(n+Vector((0,-.35,0))).normalized()
    opn.append(button(p,n,(.172,.168),.055,0x17131c))
    opn.append(button(p,n,(.056,.056),.02,0xffffff,(-.052,.062),.045))
    opn.append(button(p,n,(.024,.024),.012,0xffffff,(.056,-.06),.043))
    pts=[surf(s*.35-.14+.28*i/10,.05-.07*math.sin(math.pi*i/10))+Vector((0,-.02,0)) for i in range(11)]
    shut.append(solid(tube(pts,[.012+.022*math.sin(math.pi*i/10) for i in range(11)],skin,8),0x35521f))
eo=join(opn,'eyesOpen',HC);es=join(shut,'eyesShut',HC)
# ---- shell
def dome():
    o=ico((0,0,0),1,skin,7);me=o.data
    seeds=[Vector((0,0,1))]
    for n,el,off in((6,48,0),(11,13,.3)):
        for k in range(n):
            a=2*math.pi*k/n+off;e=math.radians(el);seeds.append(Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))))
    base,hi,gr,edge=lin(0xb8703a),lin(0xf6c071),lin(0x7a4626),lin(0xd08c4a);cols=[]
    for v in me.vertices:
        u=v.co.normalized();d=sorted((u-s).length for s in seeds);e=d[1]-d[0]
        groove=max(0,1-e/.075);groove=groove*groove*(3-2*groove);bul=min(1,e/.4);ring=.5+.5*math.cos(e*46)
        k=1+.06*math.sin(bul*math.pi/2)-.022*groove
        col=mix(edge,base,bul*2.2);col=mix(col,hi,(bul-.4)*1.7);col=mix(col,hi,ring*.3*(1-bul));col=mix(col,gr,groove*1.3)
        n=noise.noise(u*7);col=mix(col,base,max(0,n)*.25*(1-groove))
        x,y,z=u
        if z<0:z*=.18
        tail=max(0,y)  # 뒤(+y)로 갈수록 좁아지는 물방울 모양
        v.co=Vector((x*1.17*k*(1-.2*tail**3),y*1.32*k*(1+.07*tail**6),z*1.02*k));cols.append(col)
    at=me.color_attributes.new('c','FLOAT_COLOR','POINT')
    for i,c in enumerate(cols):at.data[i].color=c
    o.location=B(0,.55,-.1);return o
d=dome();d.name='shell';apply(d);keep_hi(d);decimate(d,.1)
def ring(a):
    t=max(0,math.sin(a))
    return Vector((math.cos(a)*1.17*(1-.2*t**3),math.sin(a)*1.32*(1+.07*t**6),0))+B(0,.53,-.1)
parts=[solid(tube([ring(2*math.pi*i/180)*1 for i in range(181)],[.125+.012*math.cos(2*math.pi*i/180*24) for i in range(181)],skin,14),0xffe2a0)]
parts.append(solid(ico(B(0,.46,-.1),(1.03,1.18,.3),skin,4),0xfff0c8))
rim=join(parts,'rim');keep_hi(rim);decimate(rim,.3)
# ---- neck & tail
neck=blob([(B(0,.62,.85),(.45,.5,.36),(0,0,0)),(B(0,.82,1.2),(.4,.4,.4),(0,0,0)),(B(0,.95,1.38),(.37,.37,.37),(0,0,0))],skin,.05,6)
paint(neck,lambda p:mix(G,CREAM,(.72-p.z)/.3))
tail=solid(tube([B(0,.45,-1.3),B(0,.44,-1.62),B(0,.46,-1.85)],[.17,.1,.01],skin,10),0xa9e08c)
body=join([neck,tail],'body');keep_hi(body);decimate(body,.4)
# ---- flippers
def flipper(name,sx,z,length,width,sweep):
    o=ico((0,0,0),1,skin,5);me=o.data
    for v in me.vertices:
        p=v.co;t=(p.x+1)/2
        w=(.45+.75*math.sin(math.pi*min(1,t*.85)))*width
        x=t*length*1.7
        back=.55*(t**2)*length
        v.co=Vector((x,p.y*w+back,p.z*.14*(1-.55*t)))
    def col(p):
        t=p.x/(length*1.7)
        c=mix(mix(G,GT,t*1.1),CREAM,(-p.z)/.09)
        if p.z>0:c=mix(c,GD,.75*spots(p+Vector((sx,z,0)),4.2,.36))
        return mix(c,CREAM,(abs(p.y-.55*t*t*length)/(width*1.1)-.8)*4)
    paint(o,col)
    me.transform(Matrix.Rotation(sweep,4,'Z'))
    if sx<0:
        me.transform(Matrix.Scale(-1,4,Vector((1,0,0))));me.flip_normals()
    o.location=B(sx*.82,.42,z);o.name=name;o.data.name=name;bpy.context.view_layer.update();keep_hi(o);decimate(o,.4);return o
for sx,n in((-1,'R'),(1,'L')):
    flipper('flipF'+n,sx,.62,1.08,.34,.3)
    flipper('flipB'+n,sx,-.95,.6,.3,.75)

# ---- 굽기
def bakemat(kind):
    m=bpy.data.materials.new('b_'+kind);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;Lk=nt.links.new
    b=N['Principled BSDF'];out=N['Material Output'];em=N.new('ShaderNodeEmission')
    a=N.new('ShaderNodeAttribute');a.attribute_name='c';tc=N.new('ShaderNodeTexCoord')
    def math_(op,x,y=None,z=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for k,v in enumerate((x,y,z)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[k].default_value=v
            else:Lk(v,n.inputs[k])
        return n.outputs[0]
    def noise_(sc,det=4):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;Lk(tc.outputs['Object'],n.inputs['Vector']);return n.outputs['Fac']
    def vor(sc,feat='DISTANCE_TO_EDGE'):
        n=N.new('ShaderNodeTexVoronoi');n.feature=feat;n.inputs['Scale'].default_value=sc;Lk(tc.outputs['Object'],n.inputs['Vector']);return n
    if kind=='skin':
        val=math_('ADD',.9,math_('MULTIPLY',noise_(3,2),.12));h=noise_(2,1);dist=.0005 # 매끈한 피부
    elif kind=='shell':
        streak=N.new('ShaderNodeTexNoise');streak.inputs['Scale'].default_value=3;streak.inputs['Detail'].default_value=8;streak.inputs['Distortion'].default_value=2.2
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3.2,3.2,.8);Lk(tc.outputs['Object'],mp.inputs[0]);Lk(mp.outputs[0],streak.inputs['Vector'])
        val=math_('ADD',.82,math_('MULTIPLY',streak.outputs['Fac'],.3))
        h=math_('ADD',math_('MULTIPLY',streak.outputs['Fac'],.5),math_('MULTIPLY',noise_(20),.05));dist=.006
    else:
        val=math_('ADD',.92,math_('MULTIPLY',noise_(5,2),.12));h=noise_(3,1);dist=.001
    mul=N.new('ShaderNodeVectorMath');mul.operation='SCALE';Lk(a.outputs['Color'],mul.inputs[0]);Lk(val,mul.inputs['Scale'])
    Lk(mul.outputs[0],em.inputs['Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=1;bp.inputs['Distance'].default_value=dist;Lk(h,bp.inputs['Height']);Lk(bp.outputs[0],b.inputs['Normal'])
    return m,(nt,em.outputs[0],b.outputs[0],out.inputs[0])
KIND={'shell':'shell','rim':'rim'}
BM={k:bakemat(k) for k in('skin','shell','rim')}
import os
Q=os.environ.get('FAST');SZ=512 if Q else 2048
img={k:bpy.data.images.new(k,SZ,SZ,alpha=False,float_buffer=False) for k in('color','normal','ao')}
img['normal'].colorspace_settings.name='Non-Color';img['ao'].colorspace_settings.name='Non-Color'
img['color'].generated_color=(.4,.6,.25,1);img['normal'].generated_color=(.5,.5,1,1)
low=bpy.data.materials.new('low');low.use_nodes=True;tn=low.node_tree.nodes.new('ShaderNodeTexImage');low.node_tree.nodes.active=tn
names=[n for n in HI];lows=[bpy.data.objects[n] for n in names]
for o in lows:
    o.data.materials.clear();o.data.materials.append(low)
for n,h in HI.items():
    h.data.materials.clear();h.data.materials.append(BM[KIND.get(n,'skin')][0])
bpy.ops.object.select_all(action='DESELECT')
for o in lows:o.select_set(True)
bpy.context.view_layer.objects.active=lows[0]
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=.004)
bpy.ops.object.mode_set(mode='OBJECT')
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=False
allo=list(S.collection.objects)
for pas,typ,spp in(('color','EMIT',1 if Q else 4),('normal','NORMAL',1 if Q else 4),('ao','AO',4 if Q else 24)):
    S.cycles.samples=spp;tn.image=img[pas]
    for nt,em,bs,out in(v[1] for v in BM.values()):nt.links.new(em if pas=='color' else bs,out)
    for n,o in zip(names,lows):
        # 굽는 짝만 남긴다. AO 는 몸 전체의 고해상도 원본을 함께 둔다
        for x in allo:x.hide_render=not(x is o or x is HI[n] or(pas=='ao' and x in HI.values() and not n.startswith('flip')))
        bpy.ops.object.select_all(action='DESELECT');HI[n].select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.object.bake(type=typ,use_selected_to_active=True,cage_extrusion=.035,max_ray_distance=.09,margin=5,use_clear=False)
    img[pas].filepath_raw=f'tex_{pas}.png';img[pas].file_format='PNG';img[pas].save()
for h in list(HI.values()):bpy.data.objects.remove(h)
print('verts',sum(len(o.data.vertices) for o in S.collection.objects),[o.name for o in S.collection.objects])
bpy.ops.export_scene.gltf(filepath='turtle.glb',export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_active_vertex_color_when_no_material=True,export_materials='NONE',export_texcoords=True,export_normals=True,export_yup=True)
