# hkit generic History render (plain Samurai-Jack keyframe look), driven by cfg.json. Curiosity ladder + loop:
# frame 0 = result shot + badge0, re-hook punch on the «والأغرب» line, interrupt every <=2.4 s, last shot = frame-0 shot + badge0.
# python3 render.py [out.mp4 | stills t1,t2 | times]
import cv2, numpy as np, json, subprocess, sys, math, re
W,H,FPS=1080,1920,30
ss=lambda x: (lambda c: c*c*c*(c*(c*6-15)+10))(min(1,max(0,x)))
lerp=lambda a,b,u: a+(b-a)*u
TASH=re.compile('[ً-ْـ]')
CFG=json.load(open('cfg.json')); C=json.load(open('caps.json')); WD=json.load(open('words.json')); CH=json.load(open('chunks.json'))
S=lambda i: max(0,C[i][1]-0.2); E=lambda i: C[i][2]
def Wt(i,w):
    if w is None: return 0.0 if i==0 else S(i)
    for t,x in WD:
        if C[i][1]-.25<=t<=C[i][2]+.05 and TASH.sub('',x).startswith(TASH.sub('',w)): return t-0.06
    raise KeyError((i,w))
L=len(C)-1; END=E(L)+1.3; DUR=round(END,2)
SH=sorted([(Wt(s[1],s[2]),s[0],s[3] if len(s)>3 else 0.0) for s in CFG['shots']])
SHOTS=[(a,SH[k+1][0] if k+1<len(SH) else DUR,n,s0) for k,(a,n,s0) in enumerate(SH)]
OV=[(Wt(l,w),Wt(l,w)+d,k,540,y,sc) for k,l,w,d,y,sc in CFG['ov']]
RH=next((S(i) for i,c in enumerate(C) if 'والأغرب' in c[0] or 'الأغرب' in c[0]), None)
NARR=[(S(i),E(i)) for i in CFG.get('narr',[])]
NODS=[t for t,_ in WD if any(a<=t<b for a,b in NARR)]
EV=sorted([a for a,*_ in SHOTS]+[a for a,*_ in OV]+([RH] if RH else []))
PUNCH=[]
for a,b in zip(EV,EV[1:]+[DUR]):
    k=int((b-a)//2.3)
    PUNCH+=[a+(b-a)*(j+1)/(k+1) for j in range(k)]
json.dump({'cuts':[a for a,*_ in SHOTS],'ov':[(a,k) for a,_,k,*r in OV],'rh':RH,'punch':PUNCH,'end':E(L)+.1,'narr':NARR},open('sfxt.json','w'))
json.dump(DUR,open('dur.json','w'))
_rgba={}
def rgba(n):
    if n not in _rgba: _rgba[n]=cv2.imread(f'txt/{n}.png',cv2.IMREAD_UNCHANGED)
    return _rgba[n]
def put(img,n,cx,cy,a=1.,sc=1.):
    o=rgba(n)
    if abs(sc-1)>.01: o=cv2.resize(o,(max(1,int(o.shape[1]*sc)),max(1,int(o.shape[0]*sc))),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
    if o.shape[1]>1040: o=cv2.resize(o,(1040,int(o.shape[0]*1040/o.shape[1])),interpolation=cv2.INTER_AREA)
    h,w=o.shape[:2]; x=int(cx-w/2); y=int(cy-h/2); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or a<=0: return
    s=o[y0-y:y1-y,x0-x:x1-x]; al=s[...,3:4].astype(np.float32)/255*min(1,a)
    img[y0:y1,x0:x1]=(img[y0:y1,x0:x1]*(1-al)+s[...,:3]*al).astype(np.uint8)
pop=lambda t,t0,d=.12: ss((t-t0)/d)
_CLIP={}
def clipframe(name,src):
    if name not in _CLIP:
        _CLIP.clear()   # ponytail: one decoded clip in RAM; reused clips re-decode
        raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-i',f'clips/{name}.mp4','-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
        _CLIP[name]=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    fr=_CLIP[name]; n=len(fr); i=max(0,int(src*24)); p=max(1,2*(n-1)); i%=p   # boomerang when the shot outlasts the clip
    return fr[p-i if i>=n else i].copy()
def zoom(img,z,cy=.45):
    M=np.float32([[z,0,W/2-W/2*z],[0,z,H*cy-H*cy*z]]); return cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
def frame(t):
    for a,b,nm,s0 in SHOTS:
        if a<=t<b:
            img=clipframe(nm,s0+math.floor((t-a)*12)/12); sa=a; break   # held on twos
    else: img=np.zeros((H,W,3),np.uint8); sa=0
    z=1.0
    p=[x for x in PUNCH if sa<=x<=t]
    if p: z*=1.0+0.07*(len(p)%2 or 2)        # hard punch-in steps between cuts
    if RH is not None and RH<=t<RH+.6: z*=lerp(1.25,1.0,ss((t-RH)/.6))
    if NARR and NODS and any(a<=t<b for a,b in NARR): z*=1+0.025*max(math.exp(-((t-w)/0.09)**2) for w in NODS)
    if abs(z-1)>.001: img=zoom(img,z)
    if RH is not None and RH<=t<RH+.1: img=cv2.addWeighted(img,.35,np.full_like(img,255),.65,0)
    for a,b,n,x,y,sc in OV:
        if a<=t<b: put(img,n,x,y,a=pop(t,a),sc=sc*lerp(1.4,1,pop(t,a,.1)))
    if t<S(1) or t>=E(L)+.15: put(img,'badge0',540,300,sc=1.3*lerp(1.25,1,pop(t,0 if t<5 else E(L)+.15,.15)))
    if t<3: put(img,'tag',540,1660,a=.9)
    for i,(txt,t0,t1) in enumerate(CH):
        if t0<=t<t1: put(img,f'c{i:03d}',540,1330,sc=lerp(.82,1,pop(t,t0,.08)))
    return img
if __name__=='__main__':
    arg=sys.argv[1] if len(sys.argv)>1 else 'v.mp4'
    if arg=='stills':
        for t in [float(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'stills/s_{t:05.1f}.jpg',frame(t))
        sys.exit()
    if arg=='times': print(DUR,'rehook',RH); [print(round(a,2),round(b,2),n) for a,b,n,s in SHOTS]; print('punch',[round(x,1) for x in PUNCH]); sys.exit()
    pr=subprocess.Popen(['ffmpeg','-y','-v','error','-nostdin','-threads','4','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',arg],stdin=subprocess.PIPE)
    for n in range(int(DUR*FPS)): pr.stdin.write(frame(n/FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done',DUR)
