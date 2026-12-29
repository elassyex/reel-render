"""h82: wool-puppet kit for Blender Cycles. Everything is generated here: meshes, fur, rigs, room."""
import bpy, math, numpy as np, random
from mathutils import Matrix, Vector, Quaternion, Euler
from mathutils.bvhtree import BVHTree
V=Vector; pi=math.pi
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def T(x,y,z): return Matrix.Translation((x,y,z))
def R(a,ax): return Matrix.Rotation(a,4,ax)
def smooth(x): x=min(1,max(0,x)); return x*x*(3-2*x)
# ---------- materials
MATS={}
def mat(name,col,rough=.85,sheen=.5,bump=0,bscale=200,spec=.2,col2=None,cscale=8,coat=0,trans=0,emit=None,img=None,knit=None):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new; N=nt.nodes.new
    c=srgb(col); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough
    b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.5; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=srgb(emit[0]); b.inputs['Emission Strength'].default_value=emit[1]
    tc=N('ShaderNodeTexCoord'); at=N('ShaderNodeAttribute'); at.attribute_name='rest'
    if col2:
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=cscale; n.inputs['Detail'].default_value=5; L(at.outputs['Vector'],n.inputs['Vector'])
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=c; r.color_ramp.elements[1].color=srgb(col2)
        L(n.outputs['Fac'],r.inputs['Fac']); L(r.outputs['Color'],b.inputs['Base Color'])
    if knit:   # knit = (u repeats, v repeats)
        im=knit_image(); t=N('ShaderNodeTexImage'); t.image=im; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(knit[0],knit[1],1); L(tc.outputs['UV'],mp.inputs['Vector']); L(mp.outputs['Vector'],t.inputs['Vector'])
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.006; L(t.outputs['Color'],bp.inputs['Height']); L(bp.outputs['Normal'],b.inputs['Normal'])
        mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=tuple(x*.35 for x in c[:3])+(1,); mx.inputs[7].default_value=c; L(t.outputs['Color'],mx.inputs[0]); L(mx.outputs[2],b.inputs['Base Color'])
    elif bump:
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=6; L(at.outputs['Vector'],n.inputs['Vector'])
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.004; L(n.outputs['Fac'],bp.inputs['Height']); L(bp.outputs['Normal'],b.inputs['Normal'])
    MATS[name]=m; return m
def knit_image():
    if 'knit' in bpy.data.images: return bpy.data.images['knit']
    n=128; y,x=np.mgrid[0:n,0:n]/n; h=np.zeros((n,n))
    for dy in (-1,0,1):
        for s,cx in ((1,.27),(-1,.73)):       # one V stitch = two slanted ovals
            u=(x-cx); v=(y+dy-.5); a=s*.42; uu=u*math.cos(a)-v*math.sin(a); vv=u*math.sin(a)+v*math.cos(a)
            h=np.maximum(h,np.clip(1-(uu/.21)**2-(vv/.66)**2,0,1)**.5)
    im=bpy.data.images.new('knit',n,n,float_buffer=True); im.colorspace_settings.name='Non-Color'; px=np.ones((n,n,4),np.float32); px[...,:3]=h[...,None]; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def furmat(name,root,tip,rough=.55):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
    hi=N('ShaderNodeHairInfo'); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=srgb(root); r.color_ramp.elements[1].color=srgb(tip); L(hi.outputs['Intercept'],r.inputs['Fac'])
    hs=N('ShaderNodeHueSaturation'); mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.65; mr.inputs[4].default_value=1.4; L(hi.outputs['Random'],mr.inputs[0]); L(mr.outputs[0],hs.inputs['Value']); L(r.outputs['Color'],hs.inputs['Color']); L(hs.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Sheen Weight'].default_value=.3
    MATS[name]=m; return m
# ---------- meshes
def obj(name,v,f,m,uv=None,smoothf=True,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]); me.update()
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); 
        for p in me.polygons:
            for li,vi in zip(p.loop_indices,p.vertices): l.data[li].uv=uv[vi]
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for m_ in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(m_)
    if smoothf: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if parent: o.parent=parent
    return o
def sub(o,n=1):
    s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=n; return o
def ellv(c,r,rot=None,nu=32,nv=20):
    v=[];f=[]
    for j in range(nv+1):
        ph=-pi/2+pi*j/nv
        for i in range(nu):
            th=2*pi*i/nu; p=V((r[0]*math.cos(ph)*math.cos(th),r[1]*math.cos(ph)*math.sin(th),r[2]*math.sin(ph)))
            if rot: p=rot@p
            v.append(p+V(c))
    for j in range(nv):
        for i in range(nu): f.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    return v,f
def ell(name,c,r,m,rot=None,parent=None,nu=32,nv=20): v,f=ellv(c,r,rot,nu,nv); return obj(name,v,f,m,parent=parent)
def blob(name,parts,m,vox=.007,smooth_it=12,parent=None):
    """union of ellipsoids -> one soft felted form"""
    v=[];f=[]
    for p in parts:
        a,b=ellv(*p); k=len(v); v+=a; f+=[tuple(i+k for i in q) for q in b]
    o=obj(name,v,f,m); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth_it; s.factor=.5
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old=o.data; o.data=me; bpy.data.meshes.remove(old)
    if not me.materials: me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if parent: o.parent=parent
    return o
def tubev(L,rad,n=20,rings=26,flat=1.,round_ends=(1,1)):
    """tube along +Y, rad(s) radius for s 0..1; flat scales z"""
    v=[];f=[];uv=[]
    for j in range(rings+1):
        s=j/rings; r=rad(s); y=s*L
        if round_ends[0] and s<.12: r*=math.sqrt(max(0,1-((.12-s)/.12)**2))
        if round_ends[1] and s>.88: r*=math.sqrt(max(0,1-((s-.88)/.12)**2))
        for i in range(n):
            a=2*pi*i/n; v.append(V((max(r,1e-4)*math.cos(a),y,max(r,1e-4)*flat*math.sin(a)))); uv.append((2*abs(i/n-.5),s))
    for j in range(rings):
        for i in range(n): f.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
    return v,f,uv
def interp(pts):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    def g(s):
        for i in range(len(xs)-1):
            if s<=xs[i+1]: u=smooth((s-xs[i])/(xs[i+1]-xs[i]+1e-9)); return ys[i]+(ys[i+1]-ys[i])*u
        return ys[-1]
    return g
def fur(o,count,length,m,kids=12,rad=.00055,seed=1,dens=None,lenvg=None,clump=.35,rough=.012,rnd=.35,down=0.,kink=None,comb=(0,0,0),segs=4):
    ps=o.modifiers.new('fur','PARTICLE_SYSTEM').particle_system; s=ps.settings; s.type='HAIR'; ps.seed=seed
    s.count=count; s.hair_length=length; s.hair_step=segs; s.use_advanced_hair=True; s.emit_from='FACE'; s.distribution='RAND'; s.use_modifier_stack=False
    s.child_type='INTERPOLATED'; s.child_percent=1; s.rendered_child_count=kids; s.clump_factor=clump; s.clump_shape=.2; s.roughness_1=rough; s.roughness_1_size=.4; s.roughness_2=rough*1.2; s.roughness_2_size=1; s.roughness_endpoint=rough*.8
    s.length_random=rnd; s.child_length=1; s.normal_factor=length/4; s.brownian_factor=length*.08; s.object_align_factor=tuple(c/4 for c in comb)   # hair_length IS normal_factor*4 in Blender
    if kink: s.kink='CURL'; s.kink_amplitude=kink[0]; s.kink_frequency=kink[1]
    s.root_radius=rad*2000; s.tip_radius=rad*600; s.radius_scale=.001; s.render_step=segs; s.display_step=2
    if m.name not in [x.name for x in o.data.materials]: o.data.materials.append(m)
    s.material=[x.name for x in o.data.materials].index(m.name)+1
    if dens: ps.vertex_group_density=dens
    if lenvg: ps.vertex_group_length=lenvg
    return ps
def vg(o,name,fn):
    g=o.vertex_groups.new(name=name)
    for v in o.data.vertices:
        w=fn(v.co)
        if w>0: g.add([v.index],min(1,w),'REPLACE')
    return name
# ---------- rig: every bone is just a rigid map rest->world
class Rig:
    def __init__(s,name): s.a=bpy.data.armatures.new(name); s.o=bpy.data.objects.new(name,s.a); bpy.context.scene.collection.objects.link(s.o); s.names=[]; s.o.hide_render=True
    def finish(s):
        bpy.context.view_layer.objects.active=s.o; bpy.ops.object.mode_set(mode='EDIT')
        for n in s.names: b=s.a.edit_bones.new(n); b.head=(0,0,0); b.tail=(0,.1,0)
        bpy.ops.object.mode_set(mode='OBJECT'); s.rest={n:s.a.bones[n].matrix_local.copy() for n in s.names}
    def set(s,n,D): s.o.pose.bones[n].matrix=D@s.rest[n]
    def skin(s,o,wfn):
        """wfn(co)->{bone:w}"""
        gs={}
        for v in o.data.vertices:
            for n,w in wfn(v.co).items():
                if w<=.001: continue
                if n not in s.names: s.names.append(n)
                if n not in gs: gs[n]=o.vertex_groups.new(name=n)
                gs[n].add([v.index],w,'REPLACE')
        m=o.modifiers.new('arm','ARMATURE'); m.object=s.o; m.use_deform_preserve_volume=True; return o
def frame(p,y,zhint):
    y=V(y).normalized(); z=V(zhint); z=(z-y*z.dot(y)); z=z.normalized() if z.length>1e-5 else y.orthogonal().normalized(); x=y.cross(z); return Matrix(((x.x,y.x,z.x,p[0]),(x.y,y.y,z.y,p[1]),(x.z,y.z,z.z,p[2]),(0,0,0,1)))
def ik(a,b,l1,l2,pole):
    a=V(a);b=V(b);d=b-a;D=d.length;mx=(l1+l2)*.995
    if D>mx: b=a+d*(mx/D); D=mx; d=b-a
    D=max(D,abs(l1-l2)+.01); u=d.normalized(); p=V(pole)-a; p=p-u*p.dot(u); p=p.normalized() if p.length>1e-5 else u.orthogonal().normalized()
    x=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-x*x)); return a+u*x+p*h,b
class Limb:
    """two-bone tube; rest along +Y"""
    def __init__(s,ch,name,l1,l2,rad,m,flat=1,blend=.055,n=20,rings=30,ends=(1,1)):
        s.n=name;s.l1=l1;s.l2=l2;s.ch=ch; v,f,uv=tubev(l1+l2,rad,n,rings,flat,ends); s.o=obj(ch.name+name,v,f,m,uv)
        def w(c): k=smooth((c.y-l1+blend)/(2*blend)); return {name+'1':1-k,name+'2':k}
        ch.rig.skin(s.o,w); s.o['tag']=name
    def set(s,a,mid,b,z1,z2=None):
        s.ch.rig.set(s.n+'1',frame(a,mid-a,z1)); s.ch.rig.set(s.n+'2',frame(mid,b-mid,z2 or z1)@T(0,-s.l1,0))
HANDS={'relax':([.35,.4,.45,.5],[.4,.45,.5,.55],.35),'open':([.05]*4,[.08]*4,-.25),'flat':([0,0,0,0],[.02]*4,.1),'point':([-.05,1.45,1.5,1.5],[0,1.6,1.6,1.6],1.0),'fist':([1.4]*4,[1.6]*4,1.0),'cradle':([.45,.45,.5,.5],[.5]*4,.2),'grab':([.9]*4,[1.1]*4,.7)}
class Hand:
    """palm + 4 fingers + thumb. frame: +Y fingers, +Z back of hand, X across (thumb at -X*side)"""
    def __init__(s,ch,name,side,m,k=1.,fuzz=None):
        s.ch=ch;s.n=name;s.side=side;s.k=k; P=.075*k; W=.033*k; s.P=P; s.obs=[]
        pal=blob(ch.name+name+'palm',[((0,.036*k,0),(.036*k,.05*k,.019*k)),((0,.062*k,-.002*k),(.037*k,.022*k,.016*k)),((-side*.024*k,.028*k,-.006*k),(.018*k,.028*k,.015*k))],m,vox=.0045*k,smooth_it=6)
        ch.rig.skin(pal,lambda c:{name:1}); s.obs.append(pal); s.f=[]
        for i,(x,l,r) in enumerate([(-side*.026,.066,.0118),(-side*.009,.072,.0122),(side*.009,.068,.0118),(side*.026,.056,.0108)]):
            s.f.append((V((x*k,P*.95,0)),l*k)); s._fing(f'{name}f{i}',l*k,r*k,m)
        s.th=(V((-side*.032*k,.022*k,-.004*k)),.052*k); s._fing(name+'ft',s.th[1],.0125*k,m)
        if fuzz:
            for o in s.obs: fur(o,900 if 'palm' in o.name else 350,.0038*k,fuzz,kids=5,rad=.00025,clump=0,rough=.004)
    def _fing(s,n,l,r,m):
        v,f,uv=tubev(l+r,lambda q:r*(1.06-.16*q),12,14); v=[p+V((0,-r*.5,0)) for p in v]; o=obj(s.ch.name+n,v,f,m,uv)
        def w(c): k=smooth((c.y-l*.5+.008)/.016); return {n+'a':1-k,n+'b':k}
        s.ch.rig.skin(o,w); s.obs.append(o)
    def set(s,M,pose):
        s.ch.rig.set(s.n,M); a,b,th=pose; rs=s.ch.rig
        for i,(p,l) in enumerate(s.f):
            A=M@Matrix.Translation(p)@R((i-1.5)*-.07*s.side*-1 if a[i]<.3 else 0,'Z')@R(-a[i],'X'); rs.set(f'{s.n}f{i}a',A); rs.set(f'{s.n}f{i}b',A@T(0,l*.5,0)@R(-b[i],'X')@T(0,-l*.5,0))
        p,l=s.th; A=M@Matrix.Translation(p)@R(s.side*(.75-th*.55),'Z')@R(-.25-th*.5,'X'); rs.set(s.n+'fta',A); rs.set(s.n+'ftb',A@T(0,l*.5,0)@R(-.2-th*.5,'X')@T(0,-l*.5,0))
    def tip(s,M,pose,i=0):
        a,b,_=pose; p,l=s.f[i]; A=M@Matrix.Translation(p)@R(-a[i],'X'); return A@T(0,l*.5,0)@R(-b[i],'X')@V((0,l*.55,0))
def mixpose(a,b,u): return ([x+(y-x)*u for x,y in zip(a[0],b[0])],[x+(y-x)*u for x,y in zip(a[1],b[1])],a[2]+(b[2]-a[2])*u)
def band(name,surf,z0,hf,hb,m,parent,off=.006,tilt=0,sad=.012):
    """the green cloth mask: ray-cast onto the head so it hugs brow, nose bridge and skull"""
    bm=[]; 
    for o in surf:
        me=o.data; bm.append(BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons]))
    nu,nv=96,12; v=[];f=[];uv=[]
    for j in range(nv+1):
        for i in range(nu):
            th=2*pi*i/nu; fr=.5+.5*math.cos(th); h=hb+(hf-hb)*fr**1.5; q=(j/nv*2-1); wob=.0022*math.sin(9*th+2*q)
            z=z0+tilt*(1-fr)+q*h+wob; d=V((math.sin(th),-math.cos(th),0)); best=0
            for b in bm:
                hit=b.ray_cast(V((0,0,z))+d*.5,-d)
                if hit[0] is not None: best=max(best,.5-hit[3])
            r=best+off+.003*math.sin(pi*(j/nv)); v.append(V((0,0,z))+d*r); uv.append((i/nu,j/nv))
    P=np.array([tuple(p) for p in v]).reshape(nv+1,nu,3)          # relax radius so cloth bridges hollows
    for _ in range(3): P=np.maximum(P*0+P,0)*0+P if False else (P*2+np.roll(P,1,1)+np.roll(P,-1,1))/4
    v=[V(p) for p in P.reshape(-1,3)]
    for j in range(nv):
        for i in range(nu): f.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    o=obj(name,v,f,m,uv,parent=parent); o.shape_key_add(name='Basis')
    for kn,sg in (('sad',1),('cross',-1)):
        k=o.shape_key_add(name=kn)
        for i_,p in enumerate(v):
            q=(i_//nu)/nv; th=2*pi*(i_%nu)/nu; fr=max(0,math.cos(th))**1.2; xn=abs(math.sin(th)); k.data[i_].co=p+V((0,-.002*fr,1))*sad*sg*fr*(1-2.2*xn)*(.35+.65*q)
    so=o.modifiers.new('sol','SOLIDIFY'); so.thickness=.0045; so.offset=1; sub(o,1)
    back=max(v,key=lambda p:p.y); z=back.z; kn=[ell(name+'kn',(0,back.y+.012,z),(.02,.014,.017),m,parent=parent)]
    for s in (-1,1):
        vv,ff,u=tubev(.11,interp([(0,.008),(.5,.017),(1,.013)]),12,12,.22); t=obj(name+f't{s}',vv,ff,m,u,parent=parent); t.matrix_local=T(s*.012,back.y+.016,z-.004)@R(s*.35,'Y')@R(-pi/2+.25,'X'); kn.append(t)
    return o

def store_rest():
    for me in bpy.data.meshes:
        if 'rest' in me.attributes: continue
        a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); c=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); a.data.foreach_set('vector',c)
def cam(loc,aim,lens=50,focus=None,fstop=2.8,roll=0):
    sc=bpy.context.scene
    if not sc.camera:
        c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); sc.collection.objects.link(o); sc.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_start=.02
    o=sc.camera; o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(V(aim)-V(loc)).to_track_quat('-Z','Y')@Quaternion((0,0,1),roll); o.data.lens=lens
    d=o.data.dof; d.use_dof=True; d.aperture_fstop=fstop; d.focus_distance=(V(focus if focus is not None else aim)-V(loc)).length
def setup(w,h,spp):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=4; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; c.use_light_tree=True
    sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.use_persistent_data=True; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95; sc.render.threads_mode='AUTO'
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_motion_blur=False; sc.view_settings.exposure=.55
