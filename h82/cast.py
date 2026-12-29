"""the puppets: Washoe (chimp), Kat and Roger (masked dogs), the baby chimp"""
from kit import *
def torso(ch,h,prof,m,rings=36,n=44,nrep=1,belly=None,split=.45):
    v=[];f=[];uv=[]
    for j in range(rings+1):
        s=j/rings; rx,ry,yo=prof(s); e=1
        if s<.08: e=math.sqrt(max(0,1-((.08-s)/.08)**2))
        if s>.9: e=math.sqrt(max(0,1-((s-.9)/.1)**2))
        for i in range(n): a=2*pi*i/n; v.append(V((max(1e-4,rx*e)*math.cos(a),max(1e-4,ry*e)*math.sin(a)+yo,s*h))); uv.append((2*abs(i/n-.5),s))
    for j in range(rings):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    o=obj(ch.name+'torso',v,f,m,uv)
    if belly:
        o.shape_key_add(name='Basis'); k=o.shape_key_add(name='belly')
        for i,p in enumerate(v):
            d=((p.x/.17)**2+((p.z-belly[0])/.15)**2); w=max(0,1-d)**.8 if p.y<0 else 0; k.data[i].co=p+V((p.x*.18*w,-belly[1]*w,0))
    ch.rig.skin(o,lambda c:(lambda k:{'pelv':1-k,'chest':k})(smooth((c.z/h-split+.22)/.44))); return o
def prof3(pts):
    a=interp([(p[0],p[1]) for p in pts]);b=interp([(p[0],p[2]) for p in pts]);c=interp([(p[0],p[3]) for p in pts]); return lambda s:(a(s),b(s),c(s))
MISS=[]
class Ch:
    def base(s,name,hz,hc,hn,sh,l1,l2): s.name=name;s.rig=Rig(name+'rig');s.hz=hz;s.hc=hc;s.hn=hn;s.sh=sh;s.l1=l1;s.l2=l2;s.head=bpy.data.objects.new(name+'head',None);bpy.context.scene.collection.objects.link(s.head);s.masks=[];s.hs=1
    def objs(s): return [o for o in bpy.data.objects if o.name.startswith(s.name)]
    def show(s,on):
        for o in s.objs():
            if o.type=='MESH': o.hide_render=not on
        s.on=on
    def space(s,sp):
        return {'w':Matrix(),'c':s.Dc,'r':s.M0,'h':s.H}[sp]
    def hand(s,side,h):
        """h: p, sp, f(ingers dir), b(ack dir), pose, pole(optional, root space offset from shoulder)"""
        sg=-1 if side=='R' else 1; S=s.space(h.get('sp','c')); p=S@V(h['p']); r3=S.to_3x3().normalized()
        if h.get('tip'): ps=HANDS[h['pose']] if isinstance(h['pose'],str) else h['pose']; p=p-s.hands[side].tip(frame((0,0,0),r3@V(h['f']),r3@V(h['b'])),ps)      # p is where the fingertip lands
        return p,(r3@V(h['f'])).normalized(),(r3@V(h['b'])).normalized(),(HANDS[h['pose']] if isinstance(h['pose'],str) else h['pose']),s.M0.to_3x3()@V(h.get('pole',(sg*.5,.25,-.45)))
    def pose(s,q):
        """q: root(x,y,z) yaw lean side twist breath head(yaw,pitch,roll) nod(neck offset) L R ears sad cross belly"""
        g=q.get; s.M0=q['M'] if 'M' in q else T(*g('root',(0,0,0)))@R(g('yaw',0),'Z'); Dp=s.M0@T(0,0,s.hz)@R(g('hip',0),'X'); br=g('breath',0)
        Dc=Dp@T(0,0,s.hc)@R(g('twist',0),'Z')@R(g('lean',0),'X')@R(g('side',0),'Y'); s.Dc=Dc@T(0,0,-s.hc)
        s.rig.set('pelv',Dp); s.rig.set('chest',Dc@Matrix.Diagonal((1+br*.5,1+br,1+br*.3,1))@T(0,0,-s.hc))
        hy,hp,hr=g('head',(0,0,0)); n=s.Dc@V((0,g('nod',0)-.01,s.hn)); s.H=T(*n)@s.M0.to_3x3().to_4x4()@R(g('twist',0)*.5,'Z')@R(hy,'Z')@R(hp,'X')@R(hr,'Y'); s.head.matrix_world=s.H@Matrix.Diagonal((s.hs,)*3+(1,))
        for sd in 'LR':
            sg=-1 if sd=='R' else 1; a=s.Dc@V((sg*s.sh[0],s.sh[1],s.sh[2]+g('shrug',0))); h=q[sd]; k=h['k'] if 'k' in h else None
            p,f,b,ps,pole=s.hand(sd,h) if k is None else s.lerp(sd,h)
            mid,p2=ik(a,p,s.l1,s.l2,a+pole); MISS.append((s.name+sd,round((p2-p).length,3))) if (p2-p).length>.03 else 0; n=(mid-a).cross(p2-mid); n=n if n.length>1e-6 else b; s.arm[sd].set(a,mid,p2,n,b if s.name=='Ro' else n); M=frame(p2,f,b); s.hands[sd].set(M,ps); s.HM=getattr(s,'HM',{}); s.HM[sd]=(M,ps)
        s.legs(q)
        for i,(o,sg) in enumerate(s.ears): s.ear(o,sg,g('ears',(0,0))[i])
        for m in s.masks: m.data.shape_keys.key_blocks['sad'].value=max(0,g('sad',0)); m.data.shape_keys.key_blocks['cross'].value=max(0,g('cross',0))
    def lerp(s,sd,h):
        a=s.hand(sd,h['a']);b=s.hand(sd,h['b_']);u=h['k']; arc=V(h.get('arc',(0,0,0)))*math.sin(pi*u)
        q=lambda i:(a[i].lerp(b[i],u)) ; f=frame((0,0,0),a[1],a[2]).to_quaternion().slerp(frame((0,0,0),b[1],b[2]).to_quaternion(),min(1,max(0,u))).to_matrix()
        return q(0)+s.M0.to_3x3()@arc,f.col[1],f.col[2],mixpose(a[3],b[3],u),q(4)
    def legs(s,q): pass
    def ear(s,o,sg,a): pass
MASK='2c6a3a'
class Chimp(Ch):
    def __init__(s,name='W',k=1.,hair=1.):
        s.base(name,.10*k,.18*k,.47*k,(.155*k,.0,.385*k),.245*k,.245*k); s.k=k
        F=furmat('wfur','1c110c','7a4f36'); B=mat('wbase','1d120d',bump=.5); S=mat('wskin','b98058',.9,.6,bump=.55,bscale=260,col2='a56c49',cscale=18); SF=furmat('wfuzz','b07a55','d7a57c'); Mk=mat('mask',MASK,.9,.8,bump=.6,bscale=420,col2='245831',cscale=30); K=mat('nost','2a1712',.6,.2)
        t=torso(s,.47*k,prof3([(0,.13*k,.12*k,0),(.18,.185*k,.165*k,-.01*k),(.45,.18*k,.16*k,-.012*k),(.75,.165*k,.125*k,0),(.93,.115*k,.095*k,0),(1,.08*k,.075*k,-.005*k)]),B)
        fur(t,int(7000*hair),.045*k,F,kids=13,rad=.0006,comb=(0,0,-.012*k),clump=.45,rough=.01*k)
        s.arm={};s.hands={}
        for sd,sg in (('R',-1),('L',1)):
            l=Limb(s,'arm'+sd,s.l1,s.l2,interp([(0,.066*k),(.2,.062*k),(.5,.05*k),(.72,.053*k),(1,.034*k)]),B); s.arm[sd]=l
            fur(l.o,int(3000*hair),.04*k,F,kids=13,rad=.0006,comb=(0,.014*k,0),clump=.45,rough=.01*k,seed=3+sg)
            s.hands[sd]=Hand(s,'hand'+sd,-sg,S,1.12*k,SF)
        s.leg={}
        for sd,sg in (('R',-1),('L',1)):
            l=Limb(s,'leg'+sd,.23*k,.22*k,interp([(0,.085*k),(.4,.07*k),(.6,.058*k),(1,.036*k)]),B,ends=(1,0)); fur(l.o,int(2400*hair),.038*k,F,kids=12,rad=.0006,comb=(0,.012*k,0),clump=.45,rough=.01*k,seed=9+sg)
            ft=blob(name+'foot'+sd,[((0,.055*k,0),(.034*k,.065*k,.02*k))]+[(((i-1.5)*.017*k,.125*k,0),(.0095*k,.026*k,.011*k)) for i in range(4)]+[((-sg*.038*k,.06*k,0),(.013*k,.034*k,.013*k),R(sg*.5,'Z').to_3x3())],S,vox=.005*k,smooth_it=5); s.rig.skin(ft,lambda c,n='foot'+sd:{n:1}); fur(ft,900,.005*k,SF,kids=4,rad=.00025,clump=0,rough=.003); s.leg[sd]=l
        # head
        h=s.head; sc=blob(name+'scalp',[((0,.022*k,.075*k),(.112*k,.118*k,.112*k)),((0,.03*k,.02*k),(.098*k,.095*k,.09*k))],B,vox=.009*k,parent=h)
        fc=blob(name+'face',[((0,-.068*k,.085*k),(.088*k,.05*k,.042*k)),((0,-.062*k,.045*k),(.082*k,.062*k,.055*k)),((0,-.108*k,.0*k),(.068*k,.062*k,.05*k)),((0,-.075*k,-.03*k),(.066*k,.062*k,.042*k)),((.045*k,-.06*k,.02*k),(.045*k,.045*k,.05*k)),((-.045*k,-.06*k,.02*k),(.045*k,.045*k,.05*k)),((0,-.128*k,.032*k),(.03*k,.034*k,.024*k))],S,vox=.0055*k,smooth_it=10,parent=h)
        z0=.066*k; hw=.027*k
        dz=lambda c:0 if (abs(c.z-z0)<hw*1.1 or (c.y<-.055*k and c.z<.125*k)) else 1
        vg(sc,'d',dz); fur(sc,int(4200*hair),.05*k,F,kids=13,rad=.0006,comb=(0,.012*k,.0),clump=.4,rough=.009*k,dens='d',seed=5)
        vg(fc,'d',lambda c:0 if abs(c.z-z0)<hw else 1); fur(fc,2600,.005*k,SF,kids=5,rad=.00025,clump=0,rough=.003,dens='d')
        for sg in (-1,1): ell(name+f'nos{sg}',(sg*.0125*k,-.163*k,.03*k),(.0075*k,.006*k,.0055*k),K,parent=h,nu=16,nv=10)
        nb=ell(name+'nose',(0,-.148*k,.038*k),(.029*k,.018*k,.017*k),mat('wnose','6b4230',.55,.3,bump=.3),parent=h,nu=24,nv=14)
        s.ears=[]
        for sg in (1,-1):
            e=blob(name+f'ear{sg}',[((0,0,0),(.05*k,.011*k,.058*k)),((sg*.008*k,-.008*k,0),(.052*k,.009*k,.06*k))],S,vox=.005*k,smooth_it=5,parent=h); inn=ell(name+f'eari{sg}',(-sg*.004*k,-.017*k,-.002*k),(.03*k,.006*k,.037*k),mat('wear','8f5a40',.9,.5,bump=.4),nu=20,nv=12); inn.parent=e; fur(e,500,.005*k,SF,kids=4,rad=.00025,clump=0,rough=.003); s.ears.append((e,sg))
        s.masks=[band(name+'mask',[sc,fc],z0,hw,hw*.75,Mk,h,off=.0045*k,tilt=.008*k,sad=.016*k)]
        s.rig.finish()
        bv=BVHTree.FromPolygons([v.co.copy() for v in fc.data.vertices],[tuple(p.vertices) for p in fc.data.polygons]); s.tear=[]
        for i in range(25):
            u=i/24; x=-(.047+.010*u)*k; z=(.041-.082*u)*k; h_=bv.ray_cast(V((x,-.5,z)),V((0,1,0))); s.tear.append((h_[0] if h_[0] else V((x,-.10*k,z)))+V((0,-.0065*k,0)))
        s.thr=None
    def tpt(s,u): u=min(1,max(0,u))*24; i=min(23,int(u)); return s.tear[i].lerp(s.tear[i+1],u-i)
    def thread(s,u):
        if s.thr: bpy.data.objects.remove(s.thr); s.thr=None
        if u<=0: return
        P=[s.tpt(u*i/16) for i in range(17)]; v=[];f=[]
        for j,p in enumerate(P):
            r=.0034*(1-.25*math.sin(j*1.9)**2)*(1.5 if j>13 else 1)
            for i in range(8): a=2*pi*i/8; v.append(p+V((r*math.cos(a),-r*math.sin(a),0)))
        for j in range(16):
            for i in range(8): f.append((j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i))
        s.thr=obj(s.name+'thread',v,f,mat('silk','2f8fe0',.28,.6,spec=.6,emit=('2f8fe0',.12)),parent=s.head)
    def ear(s,o,sg,a): k=s.k; o.matrix_local=T(sg*.112*k,.012*k,.075*k)@R(sg*(-.55+a),'Z')@R(sg*.15,'Y')
    def legs(s,q):
        k=s.k
        for sd,sg in (('R',-1),('L',1)):
            fx=q.get('foot'+sd,(sg*.15*k,-.30*k,.022*k)); a=s.M0@V((sg*.085*k,-.02*k,.095*k)); b=s.M0@V((fx[0],fx[1]+.02*k,fx[2]+.022*k)); mid,b=ik(a,b,.23*k,.22*k,a+s.M0.to_3x3()@V((sg*.35,-.2,.6))); s.leg[sd].set(a,mid,b,s.M0.to_3x3()@V((0,-1,.3))); d=s.M0.to_3x3()@V((sg*.35,-1,.18)); s.rig.set('foot'+sd,frame(b+V((0,0,-.012*k)),d,(0,0,1)))
class Dog(Ch):
    def __init__(s,name,fur1,fur2,ear2,top,bottom,beard=False,seated=True,watch=False):
        s.base(name,.12,.20,.455,(.128,.0,.352),.205,.205); k=1.; s.stand=not seated
        F=furmat(name+'fur',fur1,fur2); E=furmat(name+'earf',ear2[0],ear2[1]); B=mat(name+'base',fur1,bump=.5); EB=mat(name+'eb',ear2[0]); Mk=MATS['mask'] if 'mask' in MATS else mat('mask',MASK,.9,.8,bump=.6,bscale=420,col2='245831',cscale=30)
        top_m=mat(name+'top',top,.95,.7,knit=(15,17)); arm_m=mat(name+'topa',top,.95,.7,knit=(5,17)); bot=mat(name+'bot',bottom,.95,.7,bump=.5,bscale=300); fz=furmat(name+'tf',top,top)
        t=torso(s,.44,prof3([(0,.135,.11,0),(.25,.142,.115,0),(.55,.14,.112,0),(.8,.132,.1,0),(.93,.085,.075,0),(1,.062,.06,0)]),top_m,belly=(.155,.175)); s.tor=t
        fur(t,1500,.007,fz,kids=5,rad=.00016,clump=0,rough=.006)
        cu=torso_ring(s,.43,.066,.02,mat(name+'cuff',top,.95,.7,knit=(12,2)))
        s.arm={};s.hands={}
        for sd,sg in (('R',-1),('L',1)):
            l=Limb(s,'arm'+sd,s.l1,s.l2,interp([(0,.055),(.3,.051),(.6,.044),(.9,.042),(.93,.047),(1,.045)]),arm_m); s.arm[sd]=l; fur(l.o,500,.007,fz,kids=5,rad=.00016,clump=0,rough=.006)
            s.hands[sd]=Hand(s,'hand'+sd,-sg,B,1.0,None)
            for o in s.hands[sd].obs: fur(o,1500 if 'palm' in o.name else 420,.0065,F,kids=6,rad=.0004,clump=.1,rough=.004,comb=(0,.004,0))
        if watch:
            w=blob(name+'watch',[((0,.0,.034),(.021,.021,.008))],mat('wface','f3ead2',.25,0,coat=1),vox=.003,smooth_it=3); s.rig.skin(w,lambda c:{'armL2':1}); st=ring('%sstrap'%name,.0445,.011,mat('strap','6b3a1f',.5,.1)); s.rig.skin(st,lambda c:{'armL2':1})
            for o in (w,st):
                for v in o.data.vertices: v.co=v.co+V((0,.352,.012 if o is w else 0))
        # skirt / trousers
        if seated:
            v=[];f=[];uv=[];n=72;rg=14
            for j in range(rg+1):
                q=j/rg
                for i in range(n):
                    a=2*pi*i/n; r=.13+.17*q**.8; fold=1+.05*q*math.sin(9*a)+.02*q*math.sin(17*a+1); v.append(V((r*fold*math.cos(a)*1.05,r*fold*math.sin(a)*(1.25 if math.sin(a)<0 else .95),.10-.215*q**1.3+(.03 if False else 0)))); uv.append((i/n,q))
            for j in range(rg):
                for i in range(n): f.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
            sk=obj(name+'skirt',v,f,bot,uv); s.skirt=sk; sk.shape_key_add(name='Basis'); k_=sk.shape_key_add(name='slim')
            for i_,p_ in enumerate(v): k_.data[i_].co=V((p_.x*.62,p_.y*.78,p_.z))
            s.rig.skin(sk,lambda c:{'pelv':1}); so=sk.modifiers.new('so','SOLIDIFY'); so.thickness=.006; fur(sk,2600,.006,furmat(name+'bf',bottom,bottom),kids=5,rad=.00016,clump=0,rough=.005)
        else:
            s.leg={}
            for sd,sg in (('R',-1),('L',1)): l=Limb(s,'leg'+sd,.27,.27,interp([(0,.085),(.5,.066),(1,.062)]),bot,ends=(1,0)); fur(l.o,1200,.006,furmat(name+'bf',bottom,bottom),kids=5,rad=.00016,clump=0,rough=.005); s.leg[sd]=l; sh=ell(name+'shoe'+sd,(0,.05,0),(.05,.10,.045),mat('shoe','3b2417',.45,.1)); s.rig.skin(sh,lambda c,n='foot'+sd:{n:1})
        h=s.head
        sc=blob(name+'skull',[((0,.012,.085),(.112,.11,.105)),((0,-.02,.05),(.10,.095,.085)),((.052,-.05,.03),(.05,.05,.045)),((-.052,-.05,.03),(.05,.05,.045)),((0,-.105,.028),(.052,.075,.043)),((0,-.10,.06),(.036,.06,.03))],B,vox=.0065,smooth_it=10,parent=h)
        z0=.092; hw=.026
        vg(sc,'d',lambda c:0 if abs(c.z-z0+.0)<hw*1.05 else 1); vg(sc,'l',lambda c:.28 if c.y<-.11 else (.45 if c.y<-.06 else (.8 if c.z<.15 else 1)))
        fur(sc,5200,.032,F,kids=12,rad=.0005,comb=(0,.009,-.004),clump=.35,rough=.008,dens='d',lenvg='l',seed=5)
        if beard:
            bd=ell(name+'bd',(0,-.115,-.006),(.045,.05,.026),B,parent=h); fur(bd,1100,.05,furmat(name+'beard','8d8378','d9d2c6'),kids=12,rad=.0005,comb=(0,-.004,-.03),clump=.5,rough=.01)
        else:
            tk=ell(name+'tk',(0,.0,.185),(.055,.055,.03),B,parent=h); fur(tk,1000,.036,F,kids=12,rad=.0005,comb=(0,.0,.0),clump=.6,rough=.012,kink=(.006,3))
        N=mat('nose','120d0d',.18,0,coat=1,spec=.6); nz=blob(name+'nose',[((0,-.182,.052),(.029,.02,.02)),((0,-.182,.04),(.018,.016,.02))],N,vox=.0035,smooth_it=5,parent=h)
        for sg in (-1,1): ell(name+f'nst{sg}',(sg*.011,-.2,.046),(.0055,.005,.0045),mat('blk','030202',.6,0),parent=h,nu=12,nv=8)
        s.ears=[]
        for sg in (1,-1):
            n=f'ear{"L" if sg>0 else "R"}'; l=Limb(s,n,.10,.12,interp([(0,.03),(.3,.05),(.7,.062),(1,.045)]),EB,flat=.3,blend=.05); fur(l.o,2100,.03,E,kids=11,rad=.0005,comb=(0,.014,0),clump=.6,rough=.01,kink=(.005,3),seed=7+sg); s.ears.append((l,sg))
        s.masks=[band(name+'mask',[sc],z0,hw,hw*.8,Mk,h,off=.006,tilt=.006,sad=.016)]
        s.rig.finish()
    def ear(s,l,sg,a):
        """a: 0 hanging, + lifted, - pressed down/back"""
        H=s.H; r=H.to_3x3(); p=H@V((sg*.098,.018,.142)); a1=.75+a*.9; d1=r@V((sg*math.sin(a1),.05,-math.cos(a1)+.35)); m=p+d1.normalized()*.10; dn=V((0,0,-1)); d2=(r@V((sg*.12,-.02,-1))).lerp(dn,.5)+r@V((sg*max(0,a)*.6,0,0)); l.set(p,m,m+d2.normalized()*.12,r@V((sg,-.25,.2)))
    def pose(s,q):
        s.tor.data.shape_keys.key_blocks['belly'].value=q.get('belly',0)
        if not s.stand: s.skirt.data.shape_keys.key_blocks['slim'].value=q.get('slim',0)
        s.hz=.60 if s.stand else .12+q.get('rise',0); super().pose(q)
    def legs(s,q):
        if not s.stand: return
        for sd,sg in (('R',-1),('L',1)):
            fx=q.get('foot'+sd,(sg*.09,0,.05)); a=s.M0@V((sg*.075,0,.62)); b=s.M0@V(fx); mid,b=ik(a,b,.27,.27,a+s.M0.to_3x3()@V((sg*.05,-1,0))); s.leg[sd].set(a,mid,b,s.M0.to_3x3()@V((0,-1,.1))); s.rig.set('foot'+sd,frame(b+V((0,0,-.01)),s.M0.to_3x3()@V((sg*.15,-1,0)),(0,0,1)))
def ring(name,r,w,m,flat=1,n=40):
    v=[];f=[]
    for i in range(n):
        a=2*pi*i/n
        for j in range(8): b=2*pi*j/8; rr=r+.0035*math.cos(b); v.append(V((rr*math.cos(a),w*math.sin(b),rr*math.sin(a)*flat)))
    for i in range(n):
        for j in range(8): f.append((i*8+j,((i+1)%n)*8+j,((i+1)%n)*8+(j+1)%8,i*8+(j+1)%8))
    return obj(name,v,f,m)
def torso_ring(ch,z,r,w,m,n=40):
    v=[];f=[];uv=[]
    for i in range(n):
        a=2*pi*i/n
        for j in range(12): b=2*pi*j/12; rr=r+.016*math.cos(b); v.append(V((rr*math.cos(a),rr*math.sin(a),z+w*math.sin(b)))); uv.append((2*abs(i/n-.5),2*abs(j/12-.5)))
    for i in range(n):
        for j in range(12): f.append((i*12+j,((i+1)%n)*12+j,((i+1)%n)*12+(j+1)%12,i*12+(j+1)%12))
    o=obj(ch.name+'coll',v,f,m,uv); ch.rig.skin(o,lambda c:{'chest':1}); return o
