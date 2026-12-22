import bpy,bmesh,math,random
from mathutils import Vector,noise,Matrix
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
exec(open('helpers.py').read())
# three.js (x,y,z) -> blender (x,-z,y)
def B(x,y,z):return Vector((x,-z,y))
skin=mat(0,.5,vc=True)
G,GD,CREAM,PINK=lin(0xa6d86c),lin(0x5f9a45),lin(0xfbebb4),lin(0xff8f88)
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
HC=B(0,1.05,1.58)
def V(x,y,z):return HC+Vector((x,-z,y))
head=blob([(V(0,.04,0),(.8,.7,.72),(0,0,0)),(V(0,-.2,.28),(.56,.44,.36),(0,0,0)),(V(-.34,-.18,.16),(.38,.36,.3),(0,0,0)),(V(.34,-.18,.16),(.38,.36,.3),(0,0,0))],skin,.035,10)
def surf(x,y):
    ok,loc,nor,_=head.ray_cast(V(x,y,4)-head.location,Vector((0,1,0)));assert ok,(x,y);return loc+head.location
def hc(p):
    q=p-HC;c=G
    c=mix(c,CREAM,(-.22-q.z)/.28)
    n=noise.noise(p*4.2)
    if q.z>.34 and n>.08:c=mix(c,GD,(n-.08)*5*min(1,(q.z-.34)/.2))
    for s in(-1,1):
        t=surf(s*.5,-.2)
        c=mix(c,PINK,(1-(p-t).length/.24)*1.5)
    return c
paint(head,hc);decimate(head,.45)
mouth=[surf(-.15+.3*i/12,-.22-.085*math.sin(math.pi*i/12))+Vector((0,-.01,0)) for i in range(13)]
m=solid(tube(mouth,[.01+.016*math.sin(math.pi*i/12) for i in range(13)],skin,10),0x6a2a2a)
nose=[solid(ico(surf(s*.075,-.04),.022,skin,2),0x4a7a32) for s in(-1,1)]
head=join([head,m]+nose,'head',HC)
# ---- eyes
opn=[];shut=[]
for s in(-1,1):
    p=surf(s*.33,.09);d=Vector((s*.2,-1,.04)).normalized();q=d.to_track_quat('-Y','Z').to_euler();c=p+d*-.035
    opn.append(solid(ico(c+d*-.03,(.2,.1,.235),skin,4,q),0xfff6e8))
    opn.append(solid(ico(c+d*.02,(.165,.11,.205),skin,4,q),0x2a1410))
    opn.append(solid(ico(c+d*.1+Vector((-.055,0,.08)),.052,skin,3),0xffffff))
    opn.append(solid(ico(c+d*.11+Vector((.05,0,-.07)),.024,skin,2),0xffffff))
    pts=[surf(s*.33-.15+.3*i/10,.09-.07*math.sin(math.pi*i/10))+Vector((0,-.02,0)) for i in range(11)]
    shut.append(solid(tube(pts,[.012+.022*math.sin(math.pi*i/10) for i in range(11)],skin,8),0x35521f))
eo=join(opn,'eyesOpen',HC);es=join(shut,'eyesShut',HC)
# ---- shell
def dome():
    o=ico((0,0,0),1,skin,6);me=o.data
    seeds=[Vector((0,0,1))]
    for n,el,off in((6,48,0),(11,13,.3)):
        for k in range(n):
            a=2*math.pi*k/n+off;e=math.radians(el);seeds.append(Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))))
    base,hi,gr,edge=lin(0x8c5528),lin(0xe3a24c),lin(0x3f2210),lin(0xb57432);cols=[]
    for v in me.vertices:
        u=v.co.normalized();d=sorted((u-s).length for s in seeds);e=d[1]-d[0]
        groove=max(0,1-e/.06);bul=min(1,e/.36);ring=.5+.5*math.cos(e*70)
        k=1+.07*math.sin(bul*math.pi/2)-.035*groove+.006*ring*(1-bul)
        col=mix(edge,base,bul*2.2);col=mix(col,hi,(bul-.4)*1.7);col=mix(col,base,ring*.35*(1-bul));col=mix(col,gr,groove*1.3)
        n=noise.noise(u*7);col=mix(col,base,max(0,n)*.8*(1-groove))
        x,y,z=u
        if z<0:z*=.18
        tail=max(0,y)  # 뒤(+y)로 갈수록 좁아지는 물방울 모양
        v.co=Vector((x*1.17*k*(1-.2*tail**3),y*1.32*k*(1+.07*tail**6),z*1.02*k));cols.append(col)
    at=me.color_attributes.new('c','FLOAT_COLOR','POINT')
    for i,c in enumerate(cols):at.data[i].color=c
    o.location=B(0,.55,-.1);return o
d=dome();decimate(d,.45);d.name='shell';apply(d)
def ring(a):
    t=max(0,math.sin(a))
    return Vector((math.cos(a)*1.17*(1-.2*t**3),math.sin(a)*1.32*(1+.07*t**6),0))+B(0,.53,-.1)
parts=[]
for k in range(30):
    a=2*math.pi*k/30
    parts.append(solid(ico(ring(a),(.15,.15,.105),skin,3,(0,0,a)),0xf3cd74))
parts.append(solid(tube([ring(2*math.pi*i/72)*1 for i in range(73)],[.095]*73,skin,10),0xf3cd74))
parts.append(solid(ico(B(0,.46,-.1),(1.03,1.18,.3),skin,4),0xfae6ac))
rim=join(parts,'rim')
# ---- neck & tail
neck=blob([(B(0,.62,.85),(.45,.5,.36),(0,0,0)),(B(0,.82,1.2),(.4,.4,.4),(0,0,0)),(B(0,.95,1.38),(.37,.37,.37),(0,0,0))],skin,.05,6)
paint(neck,lambda p:mix(G,CREAM,(.72-p.z)/.25));decimate(neck,.4)
tail=solid(tube([B(0,.45,-1.3),B(0,.44,-1.62),B(0,.46,-1.85)],[.17,.1,.01],skin,10),0xa6d86c)
body=join([neck,tail],'body')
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
        n=noise.noise(p*6.5)
        c=mix(G,CREAM,(-p.z)/.09)
        if p.z>0 and n>.05:c=mix(c,GD,(n-.05)*6)
        return mix(c,CREAM,(abs(p.y-.55*t*t*length)/(width*1.1)-.8)*4)
    paint(o,col)
    me.transform(Matrix.Rotation(sweep,4,'Z'))
    if sx<0:
        me.transform(Matrix.Scale(-1,4,Vector((1,0,0))));me.flip_normals()
    decimate(o,.4);o.location=B(sx*.82,.42,z);o.name=name;o.data.name=name;return o
for sx,n in((-1,'R'),(1,'L')):
    flipper('flipF'+n,sx,.62,1.08,.34,.3)
    flipper('flipB'+n,sx,-.95,.6,.3,.75)
print('verts',sum(len(o.data.vertices) for o in S.collection.objects),[o.name for o in S.collection.objects])
bpy.ops.export_scene.gltf(filepath='turtle.glb',export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_active_vertex_color_when_no_material=True,export_materials='NONE',export_texcoords=False,export_normals=True,export_yup=True)
