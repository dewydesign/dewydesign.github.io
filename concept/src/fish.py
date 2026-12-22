# 배경에서 헤엄치는 예쁜 물고기들 -> pretty.glb. 머리는 -y 쪽, 꼬리는 따로 떼어 흔든다
import bpy,bmesh,math,random
from mathutils import Vector,noise,Matrix
random.seed(5);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
exec(open('helpers.py').read())
sk=mat(0,.5,vc=True)
def solid(o,h):
    a=o.data.color_attributes.get('c') or o.data.color_attributes.new('c','FLOAT_COLOR','POINT');c=lin(h) if isinstance(h,int) else h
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
def cr(P,t):
    # 점들을 부드럽게 잇는 곡선
    n=len(P)-1;x=t*n;i=min(int(x),n-1);f=x-i;a,b,c,d=(P[max(0,min(n,i+k))] for k in(-1,0,1,2))
    return tuple(.5*((2*b[k])+(c[k]-a[k])*f+(2*a[k]-5*b[k]+4*c[k]-d[k])*f*f+(-a[k]+3*b[k]-3*c[k]+d[k])*f**3) for k in range(len(b)))
def body(P,col,N=30,K=18):
    V=[];F=[]
    for i in range(N+1):
        y,h,w,z=cr(P,i/N);h=max(h,.004);w=max(w,.004)
        for k in range(K):
            a=2*math.pi*k/K;V.append(Vector((math.cos(a)*w,y,z+math.sin(a)*h)))
    for i in range(N):
        for k in range(K):F.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
    F+=[tuple(range(K))[::-1],tuple(range(N*K,(N+1)*K))];o=obj('b',V,F,sk);paint(o,col);return o
def fin(A,B,c1,c2,wave=.03,x=0,out=0,N=12,M_=6,rays=.18):
    # 뿌리 곡선 A 에서 끝 곡선 B 로 펼쳐지는 얇은 지느러미. 살 무늬와 물결이 있다
    A=[Vector((x,*p)) if len(p)==2 else Vector(p) for p in A];B=[Vector((x+out,*p)) if len(p)==2 else Vector(p) for p in B];V=[];F=[];C=[];a,b=lin(c1),lin(c2)
    for i in range(N+1):
        p,q=Vector(cr(A,i/N)),Vector(cr(B,i/N))
        for j in range(M_+1):
            t=j/M_;v=p.lerp(q,t);v.x+=math.sin(i*1.5+t*2)*wave*t;V.append(v);k=mix(a,b,t);r=1-rays*(i%2)*t;C.append([k[0]*r,k[1]*r,k[2]*r,1])
    for i in range(N):
        for j in range(M_):F.append((i*(M_+1)+j,(i+1)*(M_+1)+j,(i+1)*(M_+1)+j+1,i*(M_+1)+j+1))
    o=obj('f',V,F,sk);at=o.data.color_attributes.new('c','FLOAT_COLOR','POINT')
    for i,c in enumerate(C):at.data[i].color=c
    return o
def eyes(b,y,z,r,iris=0x2a1a30):
    out=[]
    for s in(-1,1):
        ok,l,n,_=b.ray_cast(Vector((s*3,y,z)),Vector((-s,0,0)));d=Vector((s,-.45,.08)).normalized();q=d.to_track_quat('-Y','Z').to_euler();p=l-Vector((s*r*.25,0,0))
        out+=[solid(ico(p,(r,r*.6,r),sk,2,q),0xffffff),solid(ico(p+d*r*.3,(r*.68,r*.46,r*.72),sk,2,q),iris),solid(ico(p+d*r*.7+Vector((0,-r*.12,r*.28)),r*.24,sk,1),0xffffff)]
    return out
def sides(f):return [f(s) for s in(-1,1)]
def pec(y,z,w,l,c1,c2):
    return sides(lambda s:fin([(s*w,y-.07,z),(s*w,y,z-.03),(s*w,y+.05,z-.08)],[(s*(w+l*.55),y+l*.5,z+.1),(s*(w+l*.75),y+l*.8,z-.08),(s*(w+l*.4),y+l*.6,z-.24)],c1,c2,.01,N=6,M_=4))
L=lin
def band(c,k,y,at,w,edge=.03):
    d=abs(y-at);c=mix(c,L(0x2b1a2a),(w+edge*1.6-d)/edge);return mix(c,k,(w-d)/edge)
# 흰동가리
def f(p):
    c=mix(L(0xff8a2a),L(0xffb14a),(-p.z)/.3);c=mix(c,L(0xff6a1f),(p.z-.1)/.25);w=L(0xffffff);b=.05*math.cos(p.z*5)
    for a,k in((-.38-b,.065),(.12+b,.075),(.52,.045)):c=band(c,w,p.y,a,k)
    return c
b=body([(-.8,.03,.03,0),(-.66,.2,.14,0),(-.3,.37,.23,0),(.15,.35,.2,0),(.5,.19,.1,0),(.66,.13,.06,0)],f)
join([b]+eyes(b,-.58,.08,.085)+[fin([(-.3,.33),(.0,.36),(.4,.22)],[(-.22,.52),(.12,.5),(.56,.38)],0xff7a22,0x3a1d22,.02),fin([(.1,-.32),(.4,-.2)],[(.24,-.52),(.55,-.36)],0xff7a22,0x3a1d22,.02)]+pec(-.22,-.05,.2,.3,0xff8a2a,0x3a1d22),'clown')
join([fin([(.62,.11),(.64,0),(.62,-.11)],[(1.0,.26),(1.1,0),(1.0,-.26)],0xff8a2a,0x3a1d22,.03)],'clownTail',Vector((0,.62,0)))
# 블루탱
def f(p):
    c=mix(L(0x2f7bff),L(0x55b0ff),(-p.z)/.35);e=((p.y-.12)/.52)**2+((p.z-.1)/.2)**2;i=((p.y-.14)/.3)**2+((p.z-.08)/.09)**2
    c=mix(c,L(0x141a4a),(1-e)*3);return mix(c,L(0x3f8dff),(1-i)*3)
b=body([(-.78,.03,.03,-.02),(-.62,.2,.11,0),(-.25,.42,.17,0),(.2,.42,.15,0),(.55,.17,.07,0),(.7,.09,.04,0)],f)
join([b]+eyes(b,-.52,.1,.085)+[fin([(-.35,.36),(.1,.42),(.55,.16)],[(-.25,.52),(.2,.6),(.68,.36)],0x2f7bff,0x9fdcff,.02),fin([(-.05,-.4),(.3,-.36),(.56,-.16)],[(.05,-.54),(.42,-.52),(.68,-.34)],0x2f7bff,0x9fdcff,.02)]+pec(-.2,-.06,.15,.32,0x55b0ff,0xffe14a),'tang')
join([fin([(.66,.08),(.68,0),(.66,-.08)],[(1.1,.34),(.94,0),(1.1,-.34)],0xffcf2e,0xfff08a,.02)],'tangTail',Vector((0,.66,0)))
# 에인절피시: 길게 늘어진 지느러미
def f(p):
    c=mix(L(0xfff6d8),L(0xffd76a),(p.y+.1)/.7);s=math.sin(p.y*17+abs(p.z)*5);c=mix(c,L(0x4fa8ff),(s-.45)*3);return mix(c,L(0xff9fc0),(-.42-p.y)/.25)
b=body([(-.68,.03,.03,0),(-.55,.17,.09,0),(-.22,.46,.13,0),(.15,.5,.12,0),(.45,.24,.07,0),(.58,.12,.04,0)],f)
join([b]+eyes(b,-.46,.08,.08)+[fin([(-.2,.43),(.12,.5),(.45,.24)],[(.05,.74),(.75,1.12),(.72,.42)],0xffd76a,0x9fd8ff,.03,N=14),fin([(-.2,-.43),(.12,-.5),(.45,-.24)],[(.05,-.74),(.75,-1.12),(.72,-.42)],0xffd76a,0x9fd8ff,.03,N=14)]+pec(-.15,-.08,.11,.28,0xffe9a8,0xffffff)+sides(lambda s:fin([(s*.06,-.22,-.42),(s*.05,-.14,-.44)],[(s*.14,.1,-1.0),(s*.12,.16,-.98)],0xffd76a,0x9fd8ff,.0,N=4)),'angel')
join([fin([(.55,.1),(.57,0),(.55,-.1)],[(1.05,.36),(.95,0),(1.05,-.36)],0xffd76a,0x9fd8ff,.03)],'angelTail',Vector((0,.55,0)))
# 나비고기
def f(p):
    c=mix(L(0xffffff),L(0xffd21f),(p.y+.25)/.45);c=mix(c,L(0x23203a),(.055-abs(p.y+.47))/.03)
    s=math.sin((p.y+p.z*.9)*22);c=mix(c,L(0xffa81f),(s-.6)*2 if p.y>-.3 else 0);q=((p.y-.36)/.1)**2+((p.z-.2)/.1)**2;c=mix(c,L(0xffffff),(1.6-q)*2);return mix(c,L(0x23203a),(1-q)*3)
b=body([(-.92,.03,.03,-.03),(-.74,.07,.05,-.02),(-.52,.24,.1,0),(-.15,.45,.14,0),(.22,.43,.12,0),(.5,.19,.06,0),(.6,.1,.04,0)],f)
join([b]+eyes(b,-.48,.09,.078)+[fin([(-.25,.4),(.1,.46),(.5,.18)],[(-.18,.56),(.28,.68),(.66,.32)],0xffd21f,0xfff3a0,.02),fin([(-.05,-.44),(.25,-.42),(.5,-.18)],[(.05,-.58),(.4,-.6),(.66,-.3)],0xffd21f,0xfff3a0,.02)]+pec(-.18,-.08,.12,.25,0xffe98a,0xffffff),'butter')
join([fin([(.57,.08),(.58,0),(.57,-.08)],[(.92,.24),(.95,0),(.92,-.24)],0xffd21f,0xffffff,.02)],'butterTail',Vector((0,.57,0)))
# 베타: 치맛자락 같은 지느러미
def f(p):
    c=mix(L(0xff5f8f),L(0xff9a6a),(p.y+.3)/.8);d,q=noise.voronoi(p*11);return mix(c,L(0xffd0dc),(.32-d[0])*1.6)
b=body([(-.72,.04,.04,0),(-.58,.16,.12,0),(-.25,.24,.17,0),(.15,.21,.13,0),(.5,.12,.06,0)],f)
join([b]+eyes(b,-.52,.05,.078)+[fin([(-.15,.22),(.1,.22),(.42,.13)],[(.0,.62),(.42,.78),(.72,.44)],0xff5f8f,0xffc27a,.07,N=16),fin([(-.2,-.23),(.1,-.22),(.44,-.12)],[(-.05,-.6),(.45,-.92),(.8,-.5)],0xff5f8f,0xffc27a,.07,N=16)]+pec(-.25,-.05,.15,.26,0xff9ab4,0xfff0d8),'betta')
join([fin([(.44,.11),(.47,0),(.44,-.11)],[(.8,.72),(1.5,.0),(.8,-.72)],0xff5f8f,0xffc27a,.1,N=22,M_=9)],'bettaTail',Vector((0,.46,0)))
# 비늘돔: 무지개빛
def f(p):
    c=mix(L(0x2fd0b8),L(0x3f9cff),(p.z+.1)/.35);c=mix(c,L(0xff8fb8),(-.08-p.z)/.18);d,q=noise.voronoi(p*8);c=mix(c,L(0xc8fff0),(.3-d[0])*1.3);return mix(c,L(0xffb347),(-.5-p.y)/.15)
b=body([(-.85,.06,.05,-.02),(-.7,.2,.13,0),(-.35,.32,.2,0),(.1,.3,.18,0),(.5,.16,.09,0),(.7,.11,.05,0)],f)
join([b]+eyes(b,-.6,.08,.085)+[fin([(-.4,.3),(.1,.31),(.55,.15)],[(-.3,.44),(.2,.46),(.68,.3)],0xff8fb8,0x7fe8ff,.02),fin([(.05,-.3),(.5,-.16)],[(.18,-.44),(.64,-.3)],0xff8fb8,0x7fe8ff,.02)]+pec(-.25,-.06,.18,.32,0xffb347,0xff8fb8),'parrot')
join([fin([(.66,.1),(.68,0),(.66,-.1)],[(1.12,.32),(1.0,0),(1.12,-.32)],0x2fd0b8,0xff8fb8,.02)],'parrotTail',Vector((0,.66,0)))
# 해마
P=[(0,-.12,1.0),(0,.08,.98),(0,.16,.8),(0,.02,.55),(0,-.06,.25),(0,.06,-.08),(0,.12,-.4),(0,.02,-.68),(0,-.18,-.8),(0,-.32,-.68),(0,-.28,-.52),(0,-.16,-.54)]
R=[.12,.16,.13,.19,.25,.2,.12,.09,.07,.055,.04,.02];n=46;pts=[cr(P,i/n) for i in range(n+1)];rad=[max(.012,cr([(r,) for r in R],i/n)[0]*(1+.07*math.cos(i*2.2))) for i in range(n+1)]
b=tube(pts,rad,sk,14);paint(b,lambda p:mix(mix(L(0xffb35a),L(0xff8fa8),(p.z+.2)/.9),L(0xfff0c8),(-p.y-.05)/.2 if p.z<.7 else 0))
hd=[b,solid(ico((0,-.14,1.02),(.15,.2,.16),sk,3),0xff9aa8),solid(tube([(0,-.28,1.0),(0,-.46,.95),(0,-.56,.94)],[.07,.05,.065],sk,10),0xffb0a0)]
for k in range(3):hd.append(solid(tube([(0,-.12+k*.09,1.14),(0,-.1+k*.12,1.3-k*.03)],[.045,.008],sk,8),0xffe08a))
for s in(-1,1):
    d=Vector((s,-.35,.1)).normalized();q=d.to_track_quat('-Y','Z').to_euler();p=Vector((s*.115,-.2,1.06));hd+=[solid(ico(p,(.07,.045,.07),sk,2,q),0xffffff),solid(ico(p+d*.02,(.05,.035,.052),sk,2,q),0x2a1a30),solid(ico(p+d*.05+Vector((0,0,.02)),.017,sk,1),0xffffff)]
join(hd,'horse')
join([fin([(.2,.42),(.18,.25),(.22,.08)],[(.44,.46),(.5,.25),(.42,.04)],0xffd08a,0xfff6d8,.02)],'horseTail',Vector((0,.2,.25)))
# 복어 친구: 머리띠를 두른 든든한 싸움 친구
def f(p):
    c=mix(L(0xffc93c),L(0xf59a2a),(p.z-.12)/.35);c=mix(c,L(0xfffaf0),(-.05-p.z)/.16);d,q=noise.voronoi(p*5.2);return mix(c,L(0xb86414),(.2-d[0])*7 if p.z>.1 else 0)
b=body([(-.62,.1,.1,0),(-.5,.3,.3,0),(-.15,.47,.46,-.02),(.22,.42,.4,-.02),(.52,.2,.18,0),(.7,.1,.08,0)],f,34,26)
P_=[b]+eyes(b,-.4,.12,.11)
for k in range(46):   # 짧고 통통한 가시
    a=k*2.39996;z=1-2*(k+.5)/46;r=math.sqrt(1-z*z);n=Vector((r*math.cos(a),r*math.sin(a),z))
    if n.y<-.55 or n.y>.85:continue
    ok,l,nn,_=b.ray_cast(n*3,-n)
    if ok:P_.append(solid(tube([l-nn*.02,l+nn*.085],[.034,.004],sk,7),0xffe9a8 if l.z>-.05 else 0xffffff))
band_=[]
for i in range(41):
    a=2*math.pi*i/40;n=Vector((math.cos(a),-.05,math.sin(a)*1));ok,l,nn,_=b.ray_cast(Vector((n.x*3,-.23,n.z*3)),Vector((-n.x,0,-n.z)));band_.append(l+nn*.012 if ok else band_[-1])
P_.append(solid(tube(band_,[.05]*41,sk,10,False),0xe8443a))
P_+=[fin([(.44,.0,.12),(.46,.04,.06)],[(.72,.36,.3),(.66,.42,.08)],0xe8443a,0xff7a5a,.03,N=6),fin([(.44,.0,.06),(.45,.04,.0)],[(.7,.3,.02),(.6,.38,-.12)],0xe8443a,0xff7a5a,.03,N=6)]
P_.append(solid(tube([(-.09,-.6,-.07),(0,-.64,-.1),(.09,-.6,-.07)],[.012,.026,.012],sk,8),0x8a3b45))
join(P_+[fin([(.22,.38),(.34,.34),(.48,.22)],[(.3,.6),(.46,.6),(.6,.42)],0xf59a2a,0xffe08a,.02),fin([(.28,-.36),(.46,-.22)],[(.4,-.54),(.6,-.38)],0xf59a2a,0xffe08a,.02)]+pec(-.02,-.02,.42,.3,0xf59a2a,0xffe9a8),'pal')
join([fin([(.66,.1),(.68,0),(.66,-.1)],[(1.0,.28),(1.06,0),(1.0,-.28)],0xf59a2a,0xffe08a,.03)],'palTail',Vector((0,.66,0)))
# 잠자는 바위: 이끼와 분홍 산호말이 낀 둥근 바위 몇 개와 작은 산호
def stone(c,r,seed):
    o=ico((0,0,0),1,sk,5)
    for v in o.data.vertices:
        u=v.co.normalized();q=u*1.3+Vector((seed*7.1,seed*3.3,0));n=noise.fractal(q,1,2,5);k=1+.2*n+.05*noise.noise(q*5);v.co=Vector((u.x*r[0],u.y*r[1],u.z*r[2]))*k
    o.location=c;apply(o);o.data.update();nor=[v.normal.copy() for v in o.data.vertices]
    a=o.data.color_attributes.new('c','FLOAT_COLOR','POINT')
    for i,v in enumerate(o.data.vertices):
        p=v.co;n=noise.fractal(p*3.5,1,2,5);c_=mix(L(0x8a8b90),L(0xa39c90),n+.5);c_=mix(c_,L(0x626a78),(.1-nor[i].z)/1.2);c_=mix(c_,L(0x7fa65a),(nor[i].z-.45)*1.7+noise.noise(p*3)*.7);c_=mix(c_,L(0xd98aa8),(noise.noise(p*3.4+Vector((4,1,8)))-.38)*3);a.data[i].color=c_
    active(o);m=o.modifiers.new('d','DECIMATE');m.ratio=.3;bpy.ops.object.modifier_apply(modifier='d');return o
R_=[stone((-.5,.1,.7),(1.55,.95,1.25),1),stone((1.25,.0,.35),(1.0,.8,.8),2),stone((-1.95,-.1,.2),(.75,.65,.6),3),stone((.55,-.45,.05),(.6,.5,.4),4),stone((2.2,-.2,.05),(.45,.4,.35),5)]
def coral(c,h,k,c1,c2,seed):
    random.seed(seed)
    for i in range(k):
        a=2*math.pi*i/k+random.random();l=h*(.7+.5*random.random());t=Vector((math.cos(a)*.3*h,math.sin(a)*.2*h,l));p=Vector(c);o=tube([p,p+t*.5+Vector((0,0,.05)),p+t],[.075,.065,.05],sk,9);paint(o,lambda q,z=p.z,l=l:mix(L(c1),L(c2),(q.z-z)/l));R_.append(o);R_.append(solid(ico(p+t,.062,sk,2),c2))
coral((1.35,-.35,.95),.62,7,0xe8557a,0xffc0cf,1);coral((-1.95,-.3,.65),.45,6,0xf08a3a,0xffd9a0,2);coral((-1.0,-.3,1.75),.38,5,0x9a6fe0,0xe0ccff,3)
join(R_,'rock')
print('verts',[(o.name,len(o.data.vertices)) for o in S.collection.objects])
bpy.ops.export_scene.gltf(filepath='pretty.glb',export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_active_vertex_color_when_no_material=True,export_materials='NONE',export_texcoords=False,export_normals=True,export_yup=True)
