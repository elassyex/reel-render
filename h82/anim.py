"""tiny keyframe language. Poses move on twos (12/s) like stop motion; the camera moves on ones."""
from kit import *
def lerp(a,b,u):
    if isinstance(a,(tuple,list)): return tuple(lerp(x,y,u) for x,y in zip(a,b))
    return a+(b-a)*u
def ez(u,k='s'):
    u=min(1,max(0,u))
    if k=='s': return u*u*(3-2*u)
    if k=='o': return 1-(1-u)**3
    if k=='i': return u**2.4
    if k=='b': c=1.9; v=u-1; return 1+(c+1)*v**3+c*v*v      # overshoot then settle
    if k=='a': return u*u*(3-2*u)-.13*math.sin(pi*min(1,u/.38))*(1 if u<.38 else 0)   # anticipation
    return u
def kv(t,*ks):
    """keys (time,value[,ease into it])"""
    if t<=ks[0][0]: return ks[0][1]
    for a,b in zip(ks,ks[1:]):
        if t<=b[0]: return lerp(a[1],b[1],ez((t-a[0])/(b[0]-a[0]),b[2] if len(b)>2 else 's'))
    return ks[-1][1]
def kh(t,*ks):
    """same for hands; a value is a hand dict; optional 4th item = arc offset"""
    if t<=ks[0][0]: return ks[0][1]
    for a,b in zip(ks,ks[1:]):
        if t<=b[0]: return dict(a=a[1],b_=b[1],k=ez((t-a[0])/(b[0]-a[0]),b[2] if len(b)>2 else 's'),arc=b[3] if len(b)>3 else (0,0,0))
    return ks[-1][1]
def hnd(p,f,b,pose='relax',sp='c',pole=None):
    d=dict(p=p,f=f,b=b,pose=pose,sp=sp)
    if pole: d['pole']=pole
    return d
def mir(h): m=lambda v:(-v[0],v[1],v[2]); d=dict(h,p=m(h['p']),f=m(h['f']),b=m(h['b'])); d.update({'pole':m(h['pole'])} if 'pole' in h else {}); return d
def jit(t,i,a): r=random.Random(int(t*12)*7919+i*31); return r.uniform(-a,a)
def breath(t,r=3.1,a=.022,ph=0): return a*math.sin(2*pi*(t/r+ph))
def twos(t): return math.floor(t*12+1e-6)/12
