def lin(h):
    c=[((h>>s)&255)/255 for s in (16,8,0)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
MC={}
def mat(h,rough=.6,sss=0,emit=0,coat=0,vc=False,bump=0,bscale=8):
    k=(h,rough,sss,emit,coat,vc,bump,bscale)
    if k in MC: return MC[k]
    m=bpy.data.materials.new('m');m.use_nodes=True
    nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=rough
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Scale'].default_value=.18
    if emit:
        b.inputs['Emission Color'].default_value=lin(h);b.inputs['Emission Strength'].default_value=emit
    if coat:b.inputs['Coat Weight'].default_value=coat
    if vc:
        a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='c';nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    if bump:
        tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bscale
        bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.12
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']);nt.links.new(n.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    MC[k]=m;return m
def obj(name,verts,faces,m,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def ico(c,r,m,sub=4,rot=(0,0,0),name='s'):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o.location=c;o.scale=(r,r,r) if isinstance(r,(int,float)) else r;o.rotation_euler=rot;return o
def apply(o):
    bpy.context.view_layer.update()
    o.data.transform(o.matrix_world);o.matrix_world=Matrix()
def active(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def blob(parts,m,vox=.04,smooth=8):
    os_=[ico(c,r,m,5,rot) for c,r,rot in parts]
    bpy.context.view_layer.update()
    for o in os_: apply(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_:o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]
    if len(os_)>1:bpy.ops.object.join()
    o=os_[0]
    md=o.modifiers.new('r','REMESH');md.mode='VOXEL';md.voxel_size=vox;md.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH');s.iterations=smooth;s.factor=.6
    bpy.ops.object.modifier_apply(modifier='r');bpy.ops.object.modifier_apply(modifier='s')
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def paint(o,fn):
    a=o.data.color_attributes.new('c','FLOAT_COLOR','POINT')
    for i,v in enumerate(o.data.vertices):a.data[i].color=fn(v.co)
def mix(a,b,t):
    t=max(0,min(1,t));t=t*t*(3-2*t);return [a[i]*(1-t)+b[i]*t for i in range(4)]
def tube(pts,radii,m,n=16,cap=True):
    V=[];F=[]
    for i,p in enumerate(pts):
        p=Vector(p);d=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
        a=d.orthogonal().normalized() if i==0 else (a-d*a.dot(d)).normalized();b=d.cross(a)
        for k in range(n):
            t=2*math.pi*k/n;V.append(p+(a*math.cos(t)+b*math.sin(t))*radii[i])
    for i in range(len(pts)-1):
        for k in range(n):
            F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    if cap:F+=[tuple(range(n))[::-1],tuple(range((len(pts)-1)*n,len(pts)*n))]
    return obj('t',V,F,m)

# ---------- turtle ----------
