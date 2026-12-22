import bpy,bmesh,math,random,sys
from mathutils import Vector,noise,Matrix,Euler
st=int(sys.argv[1]);pct=int(sys.argv[2]);spp=int(sys.argv[3]);out=sys.argv[4]
random.seed(20+st)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
R=random.uniform
def lin(h):
    c=[((h>>s)&255)/255 for s in(16,8,0)];return [x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
# 위(밝은 물) / 가운데 / 바닥 쪽 안개색
WATER=[(0xc9fbf2,0x54c8d8,0x2a9cc0),(0xa9f3f2,0x35b3cf,0x1a86b4),(0xc4f7d8,0x4cc0ac,0x23908f),(0x7fd0f2,0x2674b8,0x123f86)][st]
SAND=[(0xf2dfae,0xd8bb80),(0xf6e4b8,0xdcc088),(0xe9dfae,0xc4b27a),(0xb9b9a8,0x8f94a0)][st]
def fogcolor(nt):
    N=nt.nodes;L=nt.links.new
    tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L(tc.outputs['Window'],sp.inputs[0])
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.22;e[0].color=lin(WATER[2]);e[1].position=1;e[1].color=lin(WATER[0]);m=e.new(.58);m.color=lin(WATER[1])
    L(sp.outputs['Y'],r.inputs[0]);return r.outputs[0]
MC={}
def mat(c1,c2=None,sc=3,rough=.7,bump=.4,bsc=12,tip=None,emit=0,moss=None,trans=0,caus=1):
    k=(c1,c2,sc,rough,bump,bsc,tip,emit,moss,trans,caus)
    if k in MC:return MC[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links.new;b=N['Principled BSDF'];o=N['Material Output']
    tc=N.new('ShaderNodeTexCoord');ge=N.new('ShaderNodeNewGeometry')
    def mix(f,a,bb):
        x=N.new('ShaderNodeMix');x.data_type='RGBA'
        for v,i in((f,0),(a,6),(bb,7)):
            if isinstance(v,(list,tuple,float,int)):x.inputs[i].default_value=v
            else:L(v,x.inputs[i])
        return x.outputs[2]
    def nz(s,d=5):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;L(tc.outputs['Object'],n.inputs['Vector']);return n.outputs['Fac']
    def rng(v,a,bb,t0=0,t1=1):
        n=N.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L(v,n.inputs[0])
        for i,x in enumerate((a,bb,t0,t1)):n.inputs[i+1].default_value=x
        return n.outputs[0]
    col=mix(rng(nz(sc),.35,.65),lin(c1),lin(c2 or c1))
    if tip:
        s=N.new('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],s.inputs[0]);col=mix(rng(s.outputs['Z'],.45,1),col,lin(tip))
    sn=N.new('ShaderNodeSeparateXYZ');L(ge.outputs['Normal'],sn.inputs[0])
    if moss:col=mix(rng(sn.outputs['Z'],.35,.8),col,mix(rng(nz(6),.4,.6),lin(moss),lin(0xd8c890)))
    L(col,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
    if trans:b.inputs['Subsurface Weight'].default_value=trans;b.inputs['Subsurface Scale'].default_value=.12
    if bump:
        bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.08;L(nz(bsc,6),bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    # 물결 빛(코스틱)
    v=N.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=.62
    d=N.new('ShaderNodeTexNoise');d.inputs['Scale'].default_value=.9;L(ge.outputs['Position'],d.inputs['Vector'])
    ad=N.new('ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';L(d.outputs['Color'],ad.inputs[0]);ad.inputs[1].default_value=(1.3,1.3,0);L(ge.outputs['Position'],ad.inputs[2]);L(ad.outputs[0],v.inputs['Vector'])
    cf=rng(v.outputs['Distance'],.0,.10,1,0);up=rng(sn.outputs['Z'],0,.8)
    mm=N.new('ShaderNodeMath');mm.operation='MULTIPLY';L(cf,mm.inputs[0]);L(up,mm.inputs[1])
    ms=N.new('ShaderNodeMath');ms.operation='MULTIPLY_ADD';L(mm.outputs[0],ms.inputs[0]);ms.inputs[1].default_value=.75*caus*(.5 if st==3 else 1);ms.inputs[2].default_value=emit
    L(col,b.inputs['Emission Color']);L(ms.outputs[0],b.inputs['Emission Strength'])
    # 거리 안개
    cd=N.new('ShaderNodeCameraData');em=N.new('ShaderNodeEmission');L(fogcolor(nt),em.inputs[0]);sh=N.new('ShaderNodeMixShader')
    f=rng(cd.outputs['View Distance'],16,54);p=N.new('ShaderNodeMath');p.operation='POWER';L(f,p.inputs[0]);p.inputs[1].default_value=.62;L(p.outputs[0],sh.inputs[0]);L(b.outputs[0],sh.inputs[1]);L(em.outputs[0],sh.inputs[2]);L(sh.outputs[0],o.inputs[0])
    MC[k]=m;return m
class B:
    def __init__(s):s.v=[];s.f=[]
    def tube(s,pts,rad,n=8,cap=True):
        o=len(s.v);a=None;P=[Vector(p) for p in pts]
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();a=d.orthogonal().normalized() if a is None else(a-d*a.dot(d)).normalized();b=d.cross(a)
            for k in range(n):
                t=2*math.pi*k/n;s.v.append(p+(a*math.cos(t)+b*math.sin(t))*rad[i])
        for i in range(len(P)-1):
            for k in range(n):s.f.append((o+i*n+k,o+i*n+(k+1)%n,o+(i+1)*n+(k+1)%n,o+(i+1)*n+k))
        if cap:s.f.append(tuple(range(o+(len(P)-1)*n,o+len(P)*n)))
    def ribbon(s,pts,w,side):
        o=len(s.v)
        for p,ww in zip(pts,w):s.v+=[Vector(p)-side*ww,Vector(p)+side*ww]
        for i in range(len(pts)-1):s.f.append((o+2*i,o+2*i+1,o+2*i+3,o+2*i+2))
    def mesh(s,m):
        me=bpy.data.meshes.new('x');me.from_pydata(s.v,[],s.f);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update();return me
def put(me,loc,s=1,rz=None,rx=0,ry=0):
    o=bpy.data.objects.new('o',me);S.collection.objects.link(o);o.location=loc;o.scale=(s,s,s) if isinstance(s,(int,float)) else s;o.rotation_euler=(rx,ry,R(0,6.28) if rz is None else rz);return o
def ico(m,sub,fn):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts:v.co=fn(v.co.copy())
    me=bpy.data.meshes.new('i');bm.to_mesh(me);bm.free();me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));return me
FZ=-6.4
def gz(x,y):return FZ+.35*noise.noise(Vector((x*.16,y*.16,st)))+.12*noise.noise(Vector((x*.6,y*.6,3)))+max(0,y-8)*.045+.0045*x*x*(1 if y>-2 else .6)
# ---- 바닥
nx,ny=260,300;V=[];F=[]
for j in range(ny):
    y=-12+(j/ny)**1.7*80
    for i in range(nx):
        x=(i/(nx-1)-.5)*(34+j*.25);rp=.045*math.sin((y*3.2+x*.5+2.2*noise.noise(Vector((x*.35,y*.35,1))))*2)
        V.append((x,y,gz(x,y)+rp))
for j in range(ny-1):
    for i in range(nx-1):F.append((j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i))
fl=bpy.data.meshes.new('f');fl.from_pydata(V,[],F);fl.materials.append(mat(SAND[0],SAND[1],.7,.95,.35,40));fl.polygons.foreach_set('use_smooth',[True]*len(F));put(fl,(0,0,0),1,0)
# ---- 부품
def rockmesh(seed,c1,c2,moss,flat=.8):
    def f(p):
        k=1+.42*noise.noise(p*1.3+Vector((seed*9,0,0)))+.2*noise.noise(p*3+Vector((seed,0,0)))+.09*noise.noise(p*7);k-=.12*abs(noise.noise(p*2.2+Vector((0,seed,0))))
        return Vector((p.x*k,p.y*k,p.z*k*flat))
    return ico(mat(c1,c2,2.2,.9,.8,9,moss=moss),6,f)
ROCK=[(0x8d8f86,0x6d7a80,0x9fae6a),(0x9a8f92,0x74808c,0xd58fa0),(0x7f8d80,0x61756e,0x7fae5a),(0x5d6c86,0x44506e,0x5f8fa0)][st]
rocks=[rockmesh(i,*ROCK) for i in range(4)]
def branch(c,tip,depth=5,spread=.62,rad=.1):
    b=B()
    def go(p,d,r,l,k):
        q=p+d*l*.5+Vector((R(-.05,.05),R(-.05,.05),0));e=p+d*l
        b.tube([p,q,e],[r,r*.9,r*.76],8)
        if k==0:
            b.tube([e,e+d*r*.7,e+d*r*1.1],[r*.76,r*.6,r*.05],8);return
        for _ in range(2 if R(0,1)<.72 else 3):
            nd=(d+Vector((R(-1,1),R(-1,1),R(-.1,.7)))*spread).normalized();go(e,nd,r*.8,l*R(.72,.92),k-1)
    for _ in range(5):go(Vector((R(-.12,.12),R(-.12,.12),-.1)),Vector((R(-.7,.7),R(-.7,.7),1)).normalized(),rad,.42,depth-1)
    return b.mesh(mat(c,None,4,.55,.5,30,tip=tip,trans=.25))
def fan(c,tip):
    b=B()
    def go(p,a,r,l,k):
        e=p+Vector((math.sin(a)*l,R(-.03,.03),math.cos(a)*l));b.tube([p,e],[r,r*.8],5)
        if k:
            for da in(R(-.55,-.2),R(.2,.55)):go(e,a+da,r*.78,l*R(.8,.95),k-1)
    for a in(-.5,0,.5):go(Vector((0,0,0)),a,.055,.34,7)
    return b.mesh(mat(c,None,4,.7,.2,30,tip=tip,trans=.2))
def brain(c,g):
    def f(p):
        w=noise.noise(p*3.2)*2.5;r=abs(math.sin((p.x*7+p.y*4+w*2.2)))**.6
        return p*(1+.10*noise.noise(p*1.5)+.045*r)*1
    return ico(mat(c,g,5,.6,.3,25,trans=.2),6,lambda p:Vector((f(p).x,f(p).y,f(p).z*.72)))
def sponge(c,tip):
    b=B()
    for i in range(7):
        a=i*.9;r0=R(.13,.22);h=R(.7,1.7);x,y=math.cos(a)*.32*(i>0),math.sin(a)*.32*(i>0);lx,ly=x*.7,y*.7
        pr=[(0,r0*.7),(.3,r0*.95),(.7,r0),(.95,r0*1.12),(1,r0*1.05),(.97,r0*.8),(.6,r0*.68)]
        b.tube([(x+lx*t,y+ly*t,h*t) for t,_ in pr],[r for _,r in pr],18,False)
    return b.mesh(mat(c,None,3,.75,.9,22,tip=tip,trans=.25))
def anem(c,tip):
    b=B();b.tube([(0,0,-.1),(0,0,.25),(0,0,.32)],[.3,.34,.05],20)
    for i in range(170):
        a=i*2.4;r=.34*math.sqrt(i/170);d=Vector((math.cos(a)*r*2.6,math.sin(a)*r*2.6,1)).normalized();p=Vector((math.cos(a)*r,math.sin(a)*r,.24));s=Vector((R(-.12,.12),R(-.12,.12),0));L=R(.42,.6)
        b.tube([p,p+d*L*.4+s*.4,p+d*L*.8+s,p+d*L*.93+s*1.2,p+d*L+s*1.3],[.032,.028,.025,.04,.012],7)
    return b.mesh(mat(c,None,4,.45,0,30,tip=tip,trans=.4))
def table(c,tip):
    b=B();b.tube([(0,0,-.2),(0,0,.4),(0,0,.62)],[.22,.16,.3],14)
    for i in range(420):
        r=1.1*math.sqrt(R(0,1));a=R(0,6.28);p=Vector((math.cos(a)*r*(1+.15*math.sin(a*3)),math.sin(a)*r,.62+.1*r));b.tube([p-Vector((0,0,.08)),p+Vector((R(-.04,.04),R(-.04,.04),R(.1,.2)))],[.065,.03],6)
    n=48;o=len(b.v)
    for rr,z in((.3,.5),(1.12,.66),(1.08,.72)):
        for i in range(n):
            a=2*math.pi*i/n;b.v.append(Vector((math.cos(a)*rr*(1+.15*math.sin(a*3)),math.sin(a)*rr,z)))
    for j in(0,1):
        for i in range(n):b.f.append((o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i))
    b.f.append(tuple(range(o+2*n,o+3*n)));return b.mesh(mat(c,None,4,.6,.4,30,tip=tip,trans=.2))
def grass(c,tip,h=1.6,n=26,w=.035):
    b=B()
    for i in range(n):
        a=R(0,6.28);r=R(0,.32);p=Vector((math.cos(a)*r,math.sin(a)*r,-.1));L=h*R(.55,1.1);bd=Vector((R(-.3,.5),R(-.25,.25),0))*L*.5;sd=Vector((math.cos(a*3),math.sin(a*3),0))
        b.ribbon([p+Vector((0,0,L*t))+bd*t*t+Vector((math.sin(t*5+a)*.05,0,0)) for t in[k/8 for k in range(9)]],[w*(1-.85*(k/8)**3) for k in range(9)],sd)
    return b.mesh(mat(c,None,2,.5,0,20,tip=tip,trans=.3,caus=.5))
def kelp(c,tip,h=5):
    b=B();P=[Vector((math.sin(t*4)*.18,math.cos(t*3)*.12,h*t)) for t in[k/24 for k in range(25)]];b.tube(P,[.035]*25,6)
    for i in range(2,25):
        for s in(-1,1):
            a=i*1.1+s;d=Vector((math.cos(a),math.sin(a),0));L=R(.55,.85);sd=Vector((-d.y,d.x,.3)).normalized()
            b.ribbon([P[i]+d*L*t+Vector((0,0,.25*t-.35*t*t+.04*math.sin(t*9))) for t in[k/7 for k in range(8)]],[.1*math.sin(math.pi*min(1,.12+t*.88))+.004 for t in[k/7 for k in range(8)]],sd)
    return b.mesh(mat(c,None,2,.45,.2,14,tip=tip,trans=.35,caus=.4))
def star(c):
    b=B()
    for k in range(5):
        a=k*1.2566;b.tube([(0,0,.06),(math.cos(a)*.18,math.sin(a)*.18,.055),(math.cos(a)*.36,math.sin(a)*.36,.02)],[.1,.075,.02],10)
    return b.mesh(mat(c,None,3,.7,1,45))
def shellm(c):
    b=B()
    for k in range(9):
        a=(k-4)*.2;b.tube([(0,0,.02),(math.sin(a)*.14,math.cos(a)*.14,.07),(math.sin(a)*.27,math.cos(a)*.27,.02)],[.015,.036,.04],8)
    return b.mesh(mat(c,0xffffff,6,.4,.2,30))
def fishm(c):
    b=B();b.tube([(-.42,0,0),(-.3,0,0),(0,0,0),(.3,0,0),(.45,0,0)],[.02,.09,.17,.05,.02],10);b.ribbon([(.4,0,0),(.62,0,0)],[.03,.16],Vector((0,0,1)));return b.mesh(mat(c,None,3,.35,0,caus=0))
def at(me,x,y,s,dz=0,**k):
    x*=.76 if y<12 else 1
    return put(me,(x,y,gz(x,y)+dz),s,**k)
def scatter(meshes,n,xr,yr,s,avoid=0,dz=-.03):
    for _ in range(n):
        y=R(*yr);x=R(*xr)*(1+max(0,y)*.035)
        if abs(x)<avoid*(1-min(1,max(0,y)/22)):continue
        at(random.choice(meshes),x,y,R(*s),dz)
peb=[rockmesh(9,0xb9ab92,0x8f8a80,None),rockmesh(11,0xd9cbb0,0xa89a88,None)]
scatter(peb,90,(-9,9),(-5,12),(.03,.11),dz=0)
for c in(0xff8f6a,0xf2b84b):at(star(c),R(-2.8,2.8),R(-2.6,0),R(.8,1.1))
sh=[shellm(0xffb8bd),shellm(0xf3dcc0),shellm(0xe6c2e0)];scatter(sh,9,(-4,4),(-3.2,3),(.7,1.2),dz=0)
if st==0:
    for x,y,s in((-5.6,3,1.7),(5.9,5,2.1),(-9,14,3.2),(9.5,17,3.6),(1.5,24,3.4),(4.1,-1.2,.8),(-4.3,-1.5,.7)):at(random.choice(rocks),x,y,(s*1.2,s,s*.8),-.2)
    gr=[grass(0x5f9c4a,0xc9e07a,1.2),grass(0x4f8f5a,0xa6d66c,1)];scatter(gr,60,(-8,8),(-2,16),(.6,1.1),2.4)
    co=[branch(0xe8927a,0xffd9c0),branch(0xd9a65a,0xfff0c0)];[at(co[i%2],x,y,s) for i,(x,y,s) in enumerate(((-4.2,.4,.8),(4.8,1.3,.9),(-6,6,1),(6.8,8,1.1)))]
elif st==1:
    for x,y,s in((-5.4,2.4,2),(5.6,3.4,2.2),(-8.5,9,3.2),(8.8,11,3.6),(-3,17,2.6),(4,21,3.4),(3.6,-1.4,.8),(-3.9,-1.6,.75),(0,12,1.6)):at(random.choice(rocks),x,y,(s*1.15,s,s*.85),-.2)
    cor=[branch(0xff6f7d,0xffd3c8),branch(0xff9a3d,0xfff0b8),branch(0x9a6fe0,0xe9d2ff),branch(0x3fb7c9,0xd4fff4,4,.5,.12),branch(0xf25fa6,0xffd8ec)]
    fa=[fan(0xc23f8f,0xffa3d2),fan(0xe5642f,0xffc27a),fan(0x7a48c8,0xd0a8ff)];br=[brain(0x9ec95a,0x5f9a4a),brain(0xe3a86a,0xb8744a),brain(0xd886b8,0x9a4f8a)]
    spo=[sponge(0xf0b43a,0xffe99a),sponge(0xb052c8,0xeebcff),sponge(0x3f8fd8,0xb4e4ff)];an=[anem(0xe87aa0,0xfff0c8),anem(0x58c0a0,0xeaffd0)];ta=[table(0xc98f58,0xf7dca8),table(0x5fae9a,0xc8f5dc)]
    for x,y,s,k in((-3.5,-.6,.95,cor[0]),(-5,.4,1.3,cor[2]),(3.3,-.4,.9,cor[1]),(4.9,.6,1.35,cor[4]),(-2.3,1.5,.7,an[0]),(2.2,1.2,.75,an[1]),(-4.3,1.9,.85,br[0]),(4.1,2.2,.95,br[1]),(-6.4,1.3,1.2,spo[0]),(6.4,1.5,1.35,spo[1]),(-3.3,3.6,1.25,fa[0]),(3.6,4.2,1.35,fa[1]),(-6.7,4.6,1.35,ta[0]),(6.6,5.2,1.5,ta[1]),(-1.4,5.8,.9,cor[3]),(1.3,6.6,1,cor[0]),(-4.4,7,1.3,fa[2]),(4.8,8,1.4,spo[2]),(-1.9,-1.9,.42,cor[3]),(2.3,-1.8,.4,an[0]),(0.3,9.5,1.1,br[2]),(-2.4,10.5,1.3,ta[1]),(2.7,12,1.6,cor[4])):at(k,x,y,s,-.04)
    scatter(cor+br+spo+ta,46,(-9,9),(6,26),(.8,1.7),1.2)
    gr=[grass(0x3f9f72,0xaee08a,1)];scatter(gr,26,(-8,8),(-1,10),(.5,.9),2.2)
elif st==2:
    for x,y,s in((-6.2,4,1.8),(6.5,6,2.2),(-10,14,3),(9,18,3.2),(3.9,-1.4,.7),(-4.2,-1,.6)):at(random.choice(rocks),x,y,(s*1.2,s,s*.8),-.2)
    gr=[grass(0x2f8f4a,0xb8e86a,1.9,30,.045),grass(0x3fa455,0xd2f07a,1.6,30,.045),grass(0x23805a,0x8fd878,2.2,30,.05)]
    scatter(gr,620,(-9,9),(.2,24),(.6,1.15),3.2);scatter(gr,60,(-6,6),(-3.2,0),(.35,.6),2.6)
    an=[anem(0xf0a0b8,0xfff4d8)];at(an[0],-2.1,.4,.55);at(an[0],2.7,.8,.6);co=branch(0xffb06a,0xfff0c8);at(co,4,.2,.8);at(co,-4.6,.3,.7)
else:
    def arch(p):
        return p
    b=B();P=[Vector((math.cos(t)*5.2,0,math.sin(t)*6.6-1)) for t in[math.pi*i/60 for i in range(61)]];b.tube(P,[1.35+.35*math.cos(i/60*2*math.pi) for i in range(61)],56)
    for i,v in enumerate(b.v):
        n=v.normalized();b.v[i]=v+n*(.95*noise.noise(v*.55)+.42*noise.noise(v*1.4)+.16*noise.noise(v*3.4))
    o=put(b.mesh(mat(*ROCK[:2],2,.9,.9,7,moss=ROCK[2])),(.6,11,FZ),1.0,.12)
    for x,y,s in((-5.6,2.6,2),(5.8,3.2,2.3),(-9.5,10,4),(10,12,4.4),(3.8,-1.4,.8),(-4,-1.6,.8),(-2.4,24,4),(5,28,5)):at(random.choice(rocks),x,y,(s*1.1,s,s*1.05),-.2)
    cor=[branch(0x3f6fe0,0x9fe8ff),branch(0x8a4fd0,0xf0b8ff),branch(0x2fa7a0,0xc0fff0)];fa=[fan(0x6a3fd0,0xd8a0ff),fan(0xd0508a,0xffb8dc)];an=[anem(0x4fb8e8,0xe8ffff),anem(0xb070f0,0xffe0ff)];spo=[sponge(0x4a7ae0,0xb8e8ff),sponge(0xe07ab0,0xffd8ec)]
    for x,y,s,k in((-3.5,-.6,1,cor[0]),(3.4,-.5,1,cor[1]),(-5,.6,1.3,spo[0]),(5,.6,1.4,spo[1]),(-2.4,1.3,.75,an[0]),(2.3,1.1,.75,an[1]),(-4,2.4,1.4,fa[0]),(4.2,3,1.4,fa[1]),(-1.7,5,1,cor[2]),(1.8,6,1.1,cor[0]),(-6.4,4,1.5,cor[1]),(6.8,5,1.6,cor[2])):at(k,x,y,s,-.04)
    kk=[kelp(0x2f8f6a,0x9fe0a0,7),kelp(0x2a7f7a,0x8fd8c0,6)]
    for x,y in((-6.8,1.5),(-7.6,5),(7.1,1.8),(7.9,6),(-5.4,8),(6.4,9),(-9,8),(9.4,8)):at(random.choice(kk),x,y,R(.9,1.3))
    scatter(cor+spo,26,(-9,9),(6,22),(.9,1.6),2)
if st in(0,1):
    kk=[kelp(0x5f8f3a,0xd8d070,6)]
    for x,y in((-7.4,3.2),(7.6,4.2),(-8.6,8),(9,9),(-6.4,10),(6.6,12)):at(kk[0],x,y,R(.7,1.1))
if st==0: # 물 위에 뜬 모자반
    b=B()
    for i in range(130):
        p=Vector((R(-1,1),R(-.5,.5),R(-.16,.16)));a=R(0,6.28);d=Vector((math.cos(a),math.sin(a)*.6,R(-.7,.3))).normalized();b.ribbon([p+d*.34*t for t in(0,.3,.7,1)],[.01,.05,.045,.004],Vector((-d.y,d.x,.4)).normalized())
    lm=b.mesh(mat(0xb88f2f,0xd9b84a,3,.5,.2,20,trans=.3,caus=0));b=B()
    for i in range(46):
        p=Vector((R(-.9,.9),R(-.5,.5),R(-.22,.1)));b.tube([p+Vector((0,0,-.05)),p+Vector((0,0,-.025)),p+Vector((0,0,.025)),p+Vector((0,0,.05))],[.012,.045,.045,.012],8)
    bm_=b.mesh(mat(0xe6c25a,0xc99a35,3,.3,0,trans=.3,caus=0))
    for i in range(44):
        y=R(-1,16);x=R(-8,8)*(1+y*.05);z=7.3+y*.12+R(-.25,.3);s=R(.7,1.4);r=R(0,6);put(lm,(x,y,z),s,r);put(bm_,(x,y,z),s,r)
fm=[fishm(c) for c in((0xffc24a,0xff8f6a),(0xffd23f,0x4a8fff),(0x9fd8c0,0xf5e08a),(0x8fb8ff,0xb8a0ff))[st]]
for g in range(4):
    cx,cy,cz=R(-6,6),R(14,26),R(-2,5);r=0 if g%2 else math.pi
    for i in range(16):put(fm[g%2],(cx+R(-1.9,1.9),cy+R(-1.5,1.5),cz+R(-.8,.8)),R(.4,.65),r+R(-.15,.15))
# ---- 하늘(물)과 빛
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;N=nt.nodes;L=nt.links.new;bg=N['Background'];b2=N.new('ShaderNodeBackground');mx=N.new('ShaderNodeMixShader');lp=N.new('ShaderNodeLightPath')
L(fogcolor(nt),b2.inputs[0]);bg.inputs[0].default_value=lin([0xbfeef0,0xb4e8f2,0xc4f0dc,0x8fb8e8][st]);bg.inputs[1].default_value=[.75,.75,.75,.62][st]
L(lp.outputs['Is Camera Ray'],mx.inputs[0]);L(bg.outputs[0],mx.inputs[1]);L(b2.outputs[0],mx.inputs[2]);L(mx.outputs[0],N['World Output'].inputs[0])
l=bpy.data.lights.new('s','SUN');l.energy=[3.6,3.6,3.4,2.6][st];l.color=lin([0xfff2d2,0xfff2d8,0xf6ffd8,0xcfe6ff][st])[:3];l.angle=.12;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(math.radians(28),math.radians(-24),0)
c=bpy.data.cameras.new('c');c.sensor_fit='VERTICAL';c.sensor_height=36;c.lens=18/math.tan(math.radians(20));co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
co.location=(0,-20.5,.75);co.rotation_euler=(Vector((0,0,0))-co.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=5
S.render.resolution_x=1344;S.render.resolution_y=1600;S.render.resolution_percentage=pct;S.view_settings.view_transform='Standard';S.render.filepath=out
bpy.ops.render.render(write_still=True)
