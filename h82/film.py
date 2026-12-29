from kit import *; import cast,room
W=K=Ro=None
def build():
    global W,K,Ro
    room.build(); room.lights(); W=cast.Chimp('W'); K=cast.Dog('K','d9b27a','f6e3bd',('9a5f33','c98d55'),'d8962f','e9dcc3'); Ro=cast.Dog('Ro','6d655d','b3aa9d',('4a433d','857b70'),'5b6f86','4b3a2c',beard=True,seated=False,watch=True)
A_CR=dict(L=dict(p=(-.02,-.21,.20),f=(-1,-.25,.05),b=(0,-1,.25),pose='relax'),R=dict(p=(.02,-.235,.245),f=(1,-.2,-.05),b=(0,-1,.25),pose='relax'))
REST=dict(L=dict(p=(.13,-.20,.06),f=(-.3,-1,-.2),b=(0,0,1),pose='relax'),R=dict(p=(-.13,-.20,.06),f=(.3,-1,-.2),b=(0,0,1),pose='relax'))
CRAD=dict(L=dict(p=(-.03,-.24,.17),f=(-1,-.1,.1),b=(0,-.6,-1),pose='cradle'),R=dict(p=(.04,-.21,.19),f=(1,-.1,.1),b=(0,-.6,-1),pose='cradle'))
def look(n):
    room.rig('gold'); [c.show(True) for c in (W,K,Ro)]
    W.pose(dict(root=(0,-.15,0),head=(0,.05,0),**A_CR)); K.pose(dict(root=(.55,.0,0),yaw=-.35,head=(-.1,.05,.1),**REST)); Ro.pose(dict(root=(-.6,.35,0),yaw=.3,head=(.1,.15,0),**REST))
    if n=='a_group': cam((0,-3.4,.95),(0,0,.52),50)
    if n=='b_w': Ro.show(0);K.show(0);cam((.12,-1.55,.66),(0,-.15,.47),50,(0,-.3,.62))
    if n=='c_w34': K.show(0); W.pose(dict(root=(0,-.15,0),yaw=.6,head=(.2,.0,.1),sad=1,**CRAD)); cam((.0,-1.75,.74),(0,-.15,.48),50,(0,-.3,.6))
    if n=='d_k': W.show(0);Ro.show(0);K.pose(dict(root=(0,-.1,0),yaw=.15,head=(.1,.05,.12),belly=1,ears=(.1,.1),**CRAD)); cam((.0,-1.45,.70),(0,-.1,.45),50,(0,-.25,.62))
    if n=='e_r': W.show(0);K.show(0);Ro.pose(dict(root=(0,.0,0),yaw=-.2,head=(0,.1,0),L=dict(p=(.1,-.25,.3),f=(-1,-.3,.3),b=(.2,-.3,1),pose='relax'),R=REST['R'])); cam((.0,-1.75,1.25),(0,0,.98),50,(0,-.2,1.1))
    if n=='f_side': Ro.show(0);K.show(0); W.pose(dict(root=(0,-.15,0),yaw=1.35,head=(0,.1,0),R=dict(p=(-.06,-.155,.05),sp='h',f=(.45,-.1,.9),b=(-.5,-.8,.2),pose='point'),L=REST['L'])); cam((.0,-1.75,.72),(0,-.2,.6),65,(0,-.3,.65))
    if n=='g_room': cam((.25,-3.6,1.35),(0,.4,.85),35,fstop=8)
    if n=='h_kf': W.show(0);Ro.show(0);K.pose(dict(root=(0,-.1,0),yaw=0,head=(0,0,0),sad=1,**REST)); cam((.0,-1.25,.66),(0,-.1,.60),70,(0,-.25,.62))
def frame_at(f): pass
