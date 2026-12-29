"""the set: a plain playroom, wooden floor, one big window, a door; and the light rigs"""
from kit import *
def box(name,c,s,m,bev=.006,rot=None,parent=None):
    v=[V((x*s[0]/2,y*s[1]/2,z*s[2]/2)) for x in (-1,1) for y in (-1,1) for z in (-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj(name,v,f,m,smoothf=False,parent=parent); o.location=c
    if rot: o.rotation_euler=rot
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def wood(name,a,b,axis=1):
    if name in MATS: return MATS[name]
    m=mat(name,a,.5,0,spec=.35); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; bs=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); oi=N('ShaderNodeObjectInfo'); mp=N('ShaderNodeMapping'); sc=[14,14,14]; sc[axis]=1.1; mp.inputs['Scale'].default_value=sc
    L(tc.outputs['Object'],mp.inputs['Vector']); cb=N('ShaderNodeCombineXYZ'); ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=37; L(oi.outputs['Random'],ml.inputs[0]); [L(ml.outputs[0],cb.inputs[i]) for i in range(3)]; L(cb.outputs[0],mp.inputs['Location'])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=.6; L(mp.outputs[0],n.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=srgb(a); r.color_ramp.elements[1].color=srgb(b); L(n.outputs['Fac'],r.inputs[0])
    hs=N('ShaderNodeHueSaturation'); mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.78; mr.inputs[4].default_value=1.15; L(oi.outputs['Random'],mr.inputs[0]); L(mr.outputs[0],hs.inputs['Value']); L(r.outputs[0],hs.inputs['Color']); L(hs.outputs[0],bs.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.003; L(n.outputs['Fac'],bp.inputs['Height']); L(bp.outputs[0],bs.inputs['Normal']); return m
def build():
    fl=wood('floorw','7a4a28','b27a48'); wl=mat('wall','e3cfa8',.95,.2,bump=.35,bscale=60,col2='d9c093',cscale=2.5); lo=wood('wains','5f8a8b','6f9c9a',2); wh=wood('trim','efe6d2','f7f0e0',2); ds=wood('door','a5653a','c08250',2)
    rng=random.Random(4); box('under',(0,-.2,-.07),(6,7,.05),mat('under','1a0f08',.9),0)
    for i in range(-18,19):
        for j in (0,1): box(f'fl{i}_{j}',(i*.14,-1.6+j*2.9+(.6 if i%2 else 0),-.02),(.136,2.88,.04),fl,.004)
    # back wall y=1.55 (door opening x .55..1.35), left wall x=-1.75 (window y -.55..0.75, z .75..2.05)
    def wallb(a,b,c,d,z0,z1,ax):
        if ax=='b': box('w',((a+b)/2,1.6,(z0+z1)/2),(b-a,.1,z1-z0),wl,0)
        else: box('w',(-1.8,(a+b)/2,(z0+z1)/2),(.1,b-a,z1-z0),wl,0)
    wallb(-1.85,.55,0,0,0,4.6,'b'); wallb(1.35,3,0,0,0,4.6,'b'); wallb(.55,1.35,0,0,2.0,4.6,'b')
    wallb(-3.4,-.55,0,0,0,4.6,'l'); wallb(.75,1.65,0,0,0,4.6,'l'); wallb(-.55,.75,0,0,0,.75,'l'); wallb(-.55,.75,0,0,2.05,4.6,'l')
    for i in range(24):
        x=-1.68+i*.1
        if x<.5: box(f'wb{i}',(x,1.535,.36),(.094,.03,.72),lo,.006)
    for i in range(12): box(f'wc{i}',(1.42+i*.1,1.535,.36),(.094,.03,.72),lo,.006)
    for i in range(48): box(f'wd{i}',(-1.735,-3.2+i*.1,.36),(.03,.094,.72),lo,.006)
    for a,b in ((-1.72,.53),(1.37,3)): box('rail',((a+b)/2,1.52,.735),(b-a,.05,.035),wh,.006); box('base',((a+b)/2,1.525,.05),(b-a,.04,.1),wh,.006)
    box('rail2',(-1.72,-.85,.735),(.05,4.8,.035),wh,.006)
    for y in (-.55,.1,.75): box('wf',(-1.76,y,1.4),(.09,.05,1.34),wh,.006)
    for z in (.75,1.4,2.05): box('wf',(-1.76,.1,z),(.09,1.34,.05),wh,.006)
    box('sill',(-1.68,.1,.735),(.2,1.45,.035),wh,.008)
    for x in (.53,1.37): box('df',(x,1.53,1.03),(.07,.081,2.075),wh,.006)
    box('df',(.95,1.53,2.03),(.91,.08,.07),wh,.006); piv=bpy.data.objects.new('doorp',None); bpy.context.scene.collection.objects.link(piv); piv.location=(1.33,1.56,0)
    d=box('doorl',(-.39,0,1.0),(.77,.04,1.98),ds,.006,parent=piv); ell('knob',(-.70,-.05,1.0),(.03,.03,.03),mat('brass','c79a3f',.25,0,spec=.8),parent=piv)
    for z in (.5,1.45): box('dp',(-.39,-.025,z),(.52,.02,.72),ds,.012,parent=piv)
    box('hall',(.95,2.9,1.2),(3,.05,3),mat('hall','d8c39a',.95,.1),0)
    # scribble painting by the chimp (she did paint)
    pa=box('paper',(-.35,1.535,1.36),(.46,.012,.56),mat('paper','f4ecd8',.95,.1),0,rot=(0,.035,0))
    for c,k,pts in (('d9512c',0,24),('e6a02a',1,20),('2f6fa8',2,22)):
        cu=bpy.data.curves.new('scr','CURVE'); cu.dimensions='3D'; sp=cu.splines.new('NURBS'); sp.points.add(pts-1); r=random.Random(20+k)
        for i,p in enumerate(sp.points): a=i*1.9+k; p.co=(-.35+(.04*k-.04)+math.cos(a)*(.05+.1*r.random()),1.523-.001*k,1.36+(.07-.06*k)+math.sin(a*1.1)*(.05+.13*r.random()),1)
        sp.use_endpoint_u=True; cu.bevel_depth=.006; o=bpy.data.objects.new('scr',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat('cr'+c,c,.8,0,bump=.6))
    # blanket nest, stool, tyre, ball, book
    sk=box('sky',(-2.9,.1,1.4),(.02,5,4),mat('skym','000000',1,0,spec=0,emit=('cfe0f5',1)),0); sk.visible_shadow=False; sk.visible_diffuse=False
    bl=mat('blank','a8321f',.95,.15,knit=(16,16)); n=60; v=[];f=[];uv=[]; r=random.Random(3); ph=[r.random()*6 for _ in range(12)]
    for j in range(n+1):
        for i in range(n+1):
            x=(i/n-.5)*1.25;y=(j/n-.5)*.95; e=max(abs(i/n-.5),abs(j/n-.5))*2
            z=.012+.012*math.sin(9*x+ph[0]+2*math.sin(5*y))+.010*math.sin(11*y+ph[1]+2*x)+.05*max(0,e-.72)/.28*(.6+.4*math.sin(14*(x+y)+ph[2])); v.append(V((x,y,max(.004,z)))); uv.append((i/n,j/n))
    for j in range(n):
        for i in range(n): f.append((j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i))
    b=obj('blanket',v,f,bl,uv); b.location=(0,.05,0); so=b.modifiers.new('s','SOLIDIFY'); so.thickness=.012; so.offset=1
    st=wood('stoolw','c98f55','dba76c',2); box('stoolt',(.72,.62,.40),(.34,.34,.045),st,.02)
    for a in (-1,1):
        for c in (-1,1): box('stooll',(.72+a*.12,.62+c*.12,.19),(.04,.04,.38),st,.008)
    v=[];f=[]
    for i in range(48):
        a=2*pi*i/48
        for j in range(18): q=2*pi*j/18; rr=.24+.085*math.cos(q); v.append(V((rr*math.cos(a),.085*math.sin(q)*(1.1),rr*math.sin(a))))
    for i in range(48):
        for j in range(18): f.append((i*18+j,((i+1)%48)*18+j,((i+1)%48)*18+(j+1)%18,i*18+(j+1)%18))
    ty=obj('tyre',v,f,mat('rub','2a2928',.75,.2,bump=.4,bscale=90)); ty.location=(-1.08,1.0,.92); ty.rotation_euler=(0,0,.7)
    ro=box('rope',(-1.08,1.0,2.3),(.03,.03,2.2),mat('ropem','c8a468',.95,.5,bump=1,bscale=120),.01)
    ell('ball',(1.02,1.05,.1),(.1,.1,.1),mat('ball','e0a030',.7,.5,bump=.4)); box('bk',(-1.15,.55,.02),(.3,.22,.03),mat('bk','2f6fa8',.6,.1),.004,rot=(0,0,.4)); box('bk2',(-1.13,.57,.045),(.26,.2,.02),mat('bk2','d9512c',.6,.1),.004,rot=(0,0,.1))
L={}
def light(name,kind,loc,aim,power,col,size=1.,size_y=None,ang=None):
    d=bpy.data.lights.new(name,kind); o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); L[name]=o
    if kind=='AREA': d.size=size; d.shape='RECTANGLE'; d.size_y=size_y or size
    setl(name,loc,aim,power,col); 
    if ang: d.angle=ang
    return o
SKIP=False
def setl(name,loc=None,aim=None,power=None,col=None):
    if SKIP: return
    o=L[name]
    if loc is not None: o.location=loc
    if aim is not None: o.rotation_euler=(V(aim)-V(o.location)).to_track_quat('-Z','Y').to_euler()
    if power is not None: o.data.energy=power
    if col is not None: o.data.color=col[:3] if not isinstance(col,str) else srgb(col)[:3]
def lights():
    light('sun','SUN',(-4,-1.2,3.4),(0,.1,.3),5,'ffd9a0',ang=.012); light('key','AREA',(-1.6,-1.5,1.7),(0,0,.5),40,'ffe2b8',1.0,1.2); light('fill','AREA',(1.8,-1.8,1.3),(0,0,.5),10,'c8dcff',1.6); light('rim','AREA',(1.1,1.2,1.7),(0,0,.6),30,'fff0d8',.6,.9); light('hallL','AREA',(1.0,2.6,2.2),(.95,1.6,.6),20,'fff2dc',.8)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=srgb('bcd2ea'); w.node_tree.nodes['Background'].inputs[1].default_value=.35
# (sun power,col,from) (key) (fill) (rim) (world str,col) exposure
RIGS={
 'gold':dict(sun=(6,'ffc983',(-4,-1.0,2.9)),key=(52,'ffd9a6'),fill=(20,'cfdcf5'),rim=(34,'ffe6c0'),w=(.35,'c9d6e8'),hall=22,exp=0),
 'summer':dict(sun=(7,'fff0cf',(-4,-1.4,3.8)),key=(60,'fff1da'),fill=(26,'d8e6ff'),rim=(30,'fff6e4'),w=(.55,'cfe2f5'),hall=30,exp=0),
 'cold':dict(sun=(1.6,'a9c4ff',(-4,.2,2.2)),key=(62,'b4cbf5'),fill=(24,'9fb8e6'),rim=(48,'c6d7ff'),w=(.30,'9db6e2'),sky=2.2,hall=34,exp=0),
 'grey':dict(sun=(.8,'dfe6f0',(-4,-.6,3)),key=(44,'dfe6ef'),fill=(18,'c3cfe0'),rim=(20,'e8eef8'),w=(.34,'b8c6da'),hall=16,exp=0),
 'lamp':dict(sun=(0,'ffffff',(-4,0,3)),key=(40,'ffc27a'),fill=(9,'7f93c8'),rim=(22,'ffb878'),w=(.10,'5b6fa8'),hall=8,exp=0)}
def rig(a,b=None,u=0):
    if SKIP: return
    A=RIGS[a];B=RIGS[b or a]; l=lambda x,y:x+(y-x)*u; c=lambda p,q:tuple(l(x,y) for x,y in zip(srgb(p),srgb(q)))[:3]
    S=V(A['sun'][2]).lerp(V(B['sun'][2]),u); setl('sun',S,(0,.1,.35),l(A['sun'][0],B['sun'][0]),c(A['sun'][1],B['sun'][1]))
    for n in ('key','fill','rim'): setl(n,power=l(A[n][0],B[n][0]),col=c(A[n][1],B[n][1]))
    setl('hallL',power=l(A['hall'],B['hall'])); e=MATS['skym'].node_tree.nodes['Principled BSDF'].inputs; e['Emission Color'].default_value=c(A['w'][1],B['w'][1])+(1,); e['Emission Strength'].default_value=l(A.get('sky',1.6),B.get('sky',1.6)); n=bpy.context.scene.world.node_tree.nodes['Background']; n.inputs[0].default_value=c(A['w'][1],B['w'][1])+(1,); n.inputs[1].default_value=l(A['w'][0],B['w'][0])
