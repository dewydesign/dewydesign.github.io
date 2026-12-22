import bpy,bmesh,math,random
from mathutils import Vector,noise,Matrix
random.seed(5);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
exec(open('helpers.py').read())
sk=mat(0,.5,vc=True)
def dec(o,r):
    active(o);m=o.modifiers.new('d','DECIMATE');m.ratio=r;bpy.ops.object.modifier_apply(modifier='d');o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def solid(o,h):
    a=o.data.color_attributes.get('c') or o.data.color_attributes.new('c','FLOAT_COLOR','POINT');c=lin(h)
    for d in a.data:d.color=c
    return o
def join(objs,name,origin=Vector()):
    bpy.context.view_layer.update()
    for o in objs:apply(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1:bpy.ops.object.join()
    o=objs[0];o.data.transform(Matrix.Translation(-origin));o.location=origin;o.name=name;o.data.name=name;return o
def fin(root,tip,chord,h,th=.05,sweep=.0):
    # 뿌리에서 끝으로 좁아지는 지느러미
    root,tip=Vector(root),Vector(tip);ax=tip-root;f=Vector((0,1,0));n=ax.cross(f).normalized();V=[];F=[];M_=14;K=12
    for i in range(M_+1):
        t=i/M_;w=chord*(1-t)**.65*(1 if t<1 else 0)+.01;c=root+ax*t+f*(sweep*t*t)
        for k in range(K):
            a=2*math.pi*k/K;V.append(c+f*math.cos(a)*w*.5+n*math.sin(a)*th*(1-.8*t))
    for i in range(M_):
        for k in range(K):F.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
    F.append(tuple(range(M_*K,(M_+1)*K)));o=obj('fin',V,F,sk);solid(o,h);return o
def eye(p,d,r,o_):
    d=Vector(d).normalized();q=d.to_track_quat('-Y','Z').to_euler();p=Vector(p)
    return [solid(ico(p,(r,r*.6,r),sk,3,q),0xfdfaf0),solid(ico(p+d*r*.32,(r*.62,r*.45,r*.66),sk,3,q),0x141018),solid(ico(p+d*r*.72+Vector((0,-r*.2,r*.28)),r*.2,sk,2),0xffffff)]
# ---- 상어
b=blob([((0,0,0),(.62,1.35,.62),(0,0,0)),((0,-1.0,.06),(.5,.85,.42),(0,0,0)),((0,-1.45,.12),(.3,.42,.24),(0,0,0)),((0,1.15,.05),(.26,.7,.27),(0,0,0))],sk,.05,8)
G1,G2,W=lin(0x5f7f9e),lin(0x3f5a78),lin(0xf4f7fa)
def sc(p):
    c=mix(G1,G2,(p.z-.15)/.4+.5*noise.noise(p*3));return mix(c,W,(-.08-.06*p.y*(p.y<0)-p.z+.05*noise.noise(p*5))/.1)
paint(b,sc);bod=b
def hit(o,x,z,y0=-5):
    ok,l,n,_=o.ray_cast(Vector((x,y0,z)),Vector((0,1,0)));return l
def side(o,s,y,z):
    ok,l,n,_=o.ray_cast(Vector((s*4,y,z)),Vector((-s,0,0)));return l if ok else Vector((s*.3,y,z))
parts=[b]
for s in(-1,1):
    parts+=eye(side(bod,s,-1.12,.2)-Vector((s*.03,0,0)),(s,-.55,.05),.13,b)
    e=side(bod,s,-1.12,.2);parts.append(solid(tube([e+Vector((s*.05,-.17,.08)),e+Vector((s*.08,0,.16)),e+Vector((s*.03,.17,.22))],[.02,.04,.02],sk,8),0x2c3f56))
    for k in range(4):
        y=-.42+k*.12;parts.append(solid(tube([side(bod,s,y,.22),side(bod,s,y+.03,.06),side(bod,s,y,-.1)],[.004,.017,.004],sk,6),0x2f4560))
    parts.append(fin((s*.45,-.25,-.2),(s*1.35,.35,-.5),.62,0x56748f,.07,.25));parts.append(fin((s*.25,.85,-.2),(s*.6,1.15,-.42),.3,0x56748f,.04))
    parts.append(solid(tube([side(bod,s,-.98,-.16)+Vector((s*.005,0,0)),side(bod,s,-1.2,-.1)+Vector((s*.01,0,0)),side(bod,s,-1.42,-.05)+Vector((s*.01,0,0)),Vector((0,-1.86,-.02)) if False else side(bod,s,-1.6,-.03)],[.012,.024,.024,.012],sk,8),0x8d3040))
    for k in range(6):
        y=-1.02-k*.095;p=side(bod,s,y,-.14+k*.018)+Vector((s*.012,0,-.02));parts.append(solid(tube([p,p+Vector((0,0,-.085))],[.036,.003],sk,6),0xffffff))
parts.append(fin((0,-.1,.45),(0,.5,1.25),.75,0x4f6c89,.07,.1));parts.append(fin((0,1.2,.2),(0,1.45,.45),.25,0x4f6c89,.03))
dec(join(parts,'shark'),.5)
t=join([fin((0,1.7,.05),(0,2.45,.95),.5,0x4f6c89,.06,.1),fin((0,1.7,.05),(0,2.2,-.6),.45,0x4f6c89,.06,.1),solid(ico((0,1.7,.05),(.12,.3,.15),sk,3),0x5f7f9e)],'sharkTail',Vector((0,1.6,.05)))
# ---- 큰 물고기(그루퍼)
b=blob([((0,0,0),(.48,.95,.66),(0,0,0)),((0,-.6,-.04),(.44,.55,.5),(0,0,0)),((0,-1.0,-.12),(.3,.25,.22),(0,0,0)),((0,.85,.02),(.17,.45,.27),(0,0,0))],sk,.045,8)
P1,P2,P3=lin(0xb0563f),lin(0x6d2b35),lin(0xf3d9a8)
def fc(p):
    c=mix(P1,P2,(math.sin(p.y*7+noise.noise(p*2)*2.2)-.1)*1.6);c=mix(c,P3,(-.22-p.z)/.25)
    n=noise.cell(p*7);return mix(c,lin(0xf7c67a),(.35-(Vector(((p.x*6)%1-.5,(p.y*6)%1-.5,(p.z*6)%1-.5))).length)*3 if n>.35 else 0)
paint(b,fc);bod=b;parts=[b]
for s in(-1,1):
    parts+=eye(side(bod,s,-.72,.2)-Vector((s*.03,0,0)),(s,-.5,.1),.15,b);e=side(bod,s,-.72,.2)
    parts.append(solid(tube([e+Vector((s*.05,-.2,.07)),e+Vector((s*.09,0,.18)),e+Vector((s*.04,.19,.23))],[.02,.045,.02],sk,8),0x4a1c24))
    parts.append(fin((s*.42,-.1,-.12),(s*.95,.45,-.25),.5,0xe08a4a,.04,.1))
lip=[]
for z,r in((-.06,.075),(-.2,.085)):
    pts=[]
    for i in range(13):
        a=-1+2*i/12;l=hit(bod,a*.24,z-.05*a*a) if False else hit(bod,a*.24,z);pts.append(l+Vector((0,-.02,0)))
    parts.append(solid(tube(pts,[r*(.35+.65*math.cos((i/12-.5)*2.6)) for i in range(13)],sk,10),0xd9786a))
for i in range(8):
    y=-.35+i*.15;h=.3+.12*math.sin(i*.6);parts.append(fin((0,y,.5),(0,y+.2,.6+h),.24,0xd9743f,.03))
parts.append(fin((0,.45,-.5),(0,.8,-.85),.35,0xd9743f,.03))
dec(join(parts,'fish'),.5)
join([fin((0,1.15,.02),(0,1.7,.42),.42,0xd9743f,.04),fin((0,1.15,.02),(0,1.78,.02),.42,0xe08a4a,.04),fin((0,1.15,.02),(0,1.7,-.38),.42,0xd9743f,.04)],'fishTail',Vector((0,1.1,.02)))
# ---- 꼬치고기
b=blob([((0,0,0),(.27,1.15,.3),(0,0,0)),((0,-.95,.0),(.2,.62,.22),(0,0,0)),((0,-1.45,-.03),(.11,.42,.12),(0,0,0)),((0,1.05,0),(.11,.5,.14),(0,0,0))],sk,.035,7)
B1,B2,B3=lin(0x6fa3a8),lin(0x2f5a6b),lin(0xf1f6f2)
def bc(p):
    c=mix(B1,B2,(p.z-.02)/.2);c=mix(c,lin(0x24414f),(math.sin(p.y*13)-.35)*1.4 if p.z>-.02 else 0);return mix(c,B3,(-.03-p.z)/.1)
paint(b,bc);bod=b;parts=[b]
for s in(-1,1):
    parts+=eye(side(bod,s,-1.12,.07)-Vector((s*.03,0,0)),(s,-.5,.05),.105,b);e=side(bod,s,-1.12,.07)
    parts.append(solid(tube([e+Vector((s*.03,-.15,.05)),e+Vector((s*.06,0,.12)),e+Vector((s*.02,.14,.16))],[.015,.032,.015],sk,8),0x1f3c49))
    parts.append(solid(tube([side(bod,s,-1.15,-.07)+Vector((s*.008,0,0)),side(bod,s,-1.45,-.06)+Vector((s*.01,0,0)),side(bod,s,-1.75,-.05)+Vector((s*.008,0,0))],[.008,.018,.012],sk,8),0x7a2c3a))
    for k in range(7):
        y=-1.2-k*.08;p=side(bod,s,y,-.065)+Vector((s*.01,0,0));up=k%2;parts.append(solid(tube([p,p+Vector((0,0,.055 if up else -.06))],[.022,.002],sk,6),0xffffff))
    parts.append(fin((s*.2,-.55,-.08),(s*.62,-.15,-.22),.26,0x4f8089,.03,.08));parts.append(fin((s*.1,.2,-.22),(s*.26,.45,-.42),.2,0x4f8089,.03))
parts+=[fin((0,-.05,.24),(0,.3,.62),.32,0x3b6a78,.035,.08),fin((0,.72,.14),(0,1.05,.46),.28,0x3b6a78,.03,.08),fin((0,.72,-.12),(0,1.05,-.42),.28,0x3b6a78,.03,.08)]
dec(join(parts,'cuda'),.5)
join([fin((0,1.4,0),(0,2.05,.6),.32,0x3b6a78,.04,.08),fin((0,1.4,0),(0,2.05,-.6),.32,0x3b6a78,.04,.08),solid(ico((0,1.4,0),(.07,.2,.1),sk,3),0x5f949b)],'cudaTail',Vector((0,1.35,0)))
print('verts',[(o.name,len(o.data.vertices)) for o in S.collection.objects])
bpy.ops.export_scene.gltf(filepath='foes.glb',export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_active_vertex_color_when_no_material=True,export_materials='NONE',export_texcoords=False,export_normals=True,export_yup=True)
