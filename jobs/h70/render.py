# h70 Gander, Hong Kong 1941: plain Samurai-Jack Muse look (h54p/h60s pattern, no comic layer). Shot times keyed to caps.json lines, so a voice re-time is just new caps/words.
# python3 render.py [out.mp4 | stills t1,t2,...]
import cv2, numpy as np, json, subprocess, sys, math
W,H,FPS=1080,1920,30
ss=lambda x: (lambda c: c*c*c*(c*(c*6-15)+10))(min(1,max(0,x)))
lerp=lambda a,b,u: a+(b-a)*u
C=json.load(open('caps.json')); WD=json.load(open('words.json')); CH=json.load(open('chunks.json'))
S=lambda i: max(0,C[i][1]-0.2); E=lambda i: C[i][2]
def Wt(i,w):   # time of the first word in line i starting with w
    for t,x in WD:
        if C[i][1]-.25<=t<=C[i][2] and x.startswith(w): return t-0.06
    raise KeyError((i,w))
END=E(8)+2.6; DUR=round(END,2)
# (t0, clip, src_start, crop)  -- next shot's t0 ends it. Only face-checked clean seconds.
SH=[(0,'s01',0.0,None),(Wt(0,'جري'),'s09',0.0,None),(Wt(0,'عساكر'),'s07',0.0,None),
    (S(1),'s02',0.0,None),(Wt(1,'رضبته'),'s04',0.0,None),
    (S(2),'s03',0.0,None),
    (S(3),'s05',0.0,None),
    (S(4),'s06',0.0,None),
    (S(5),'s07',0.0,None),
    (S(6),'s08',0.0,None),(Wt(6,'جري'),'s09',1.0,None),
    (S(7),'s10',0.0,None),(Wt(7,'بس'),'s11',0.0,None),
    (S(8)+1.2,'s12',0.0,None),(Wt(8,'اسمه')-.2,'s13',0.0,None),(Wt(8,'جنب'),'s14',0.0,None)]
SHOTS=[(a,SH[k+1][0] if k+1<len(SH) else DUR,*r) for k,(a,*r) in enumerate(SH)]
NARR=[(S(1),Wt(1,'رضبته')),(Wt(8,'اسمه'),Wt(8,'جنب'))]
OV=[(Wt(1,'جاندر'),Wt(1,'كلب'),'n_g',540,1560,1.15),(Wt(1,'ستين'),Wt(1,'رضبته'),'kg',540,600,1.0),(Wt(1,'رقيب')-.1,E(1)+.2,'sgt',540,700,1.3),
    (S(2)+.1,E(2),'date',540,420,1.2),(S(5)+.1,Wt(5,'قنبلة'),'night',540,420,1.15),(Wt(5,'بيقولوا'),E(5)+.2,'seven',540,700,1.2),
    (Wt(7,'مفجرت'),Wt(7,'مفجرت')+1.0,'boom',540,700,1.0),(Wt(7,'عاشوا')-.3,E(7)+.2,'lived',540,420,1.15),
    (Wt(8,'تسعة'),Wt(8,'أخذ'),'yr',540,600,1.0),(Wt(8,'مدلية'),Wt(8,'اسمه'),'medal',540,420,1.15),
    (Wt(8,'جنب'),DUR,'wall',540,430,1.15)]
NODS=[t for t,_ in WD if any(a<=t<b for a,b in NARR)]
json.dump({'run':0,'away':Wt(0,'جري'),'wounded':Wt(0,'عساكر'),'hist':S(1),'harbour':S(2),'landing':S(3),'charge':S(4),'drop':Wt(5,'قنبلة'),
  'snatch':S(6),'runaway':Wt(6,'جري'),'flash':Wt(7,'مفجرت'),'dawn':Wt(7,'بس'),'medal':S(8)+1.2,'wall':Wt(8,'جنب'),'close':E(8)+.1},open('sfxt.json','w'))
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
        _CLIP.clear()   # ponytail: one decoded clip in RAM (~1 GB); reused clips just re-decode
        raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-i',f'clips/{name}.mp4','-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
        fr=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',f'clips/{name}.mp4'],capture_output=True,text=True).stdout.strip().split('/')
        _CLIP[name]=(np.frombuffer(raw,np.uint8).reshape(-1,H,W,3),float(fr[0])/float(fr[1] if len(fr)>1 else 1))
    fr,fps=_CLIP[name]; return fr[min(len(fr)-1,max(0,int(src*fps)))].copy()
st=cv2.imread('refs/n3_hi.png'); sh,sw=st.shape[:2]; k=max(W/sw,H/sh); st=cv2.resize(st,(int(sw*k)+1,int(sh*k)+1),interpolation=cv2.INTER_CUBIC)
STILL=st[(st.shape[0]-H)//2:(st.shape[0]-H)//2+H,(st.shape[1]-W)//2:(st.shape[1]-W)//2+W]
def zoom(img,z,cy=.42):
    M=np.float32([[z,0,W/2-W/2*z],[0,z,H*cy-H*cy*z]]); return cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
def frame(t):
    for a,b,nm,s0,crop in SHOTS:
        if a<=t<b:
            if nm=='STILL': img=zoom(STILL,1+0.05*(t-a)/max(.1,b-a))
            else:
                rate,cr=crop or (1.0,None); img=clipframe(nm,s0+math.floor((t-a)*12)/12*rate)   # held on twos
                if cr: x,y,w,h=cr; img=cv2.resize(img[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC)
            break
    else: img=np.zeros((H,W,3),np.uint8)
    if any(a<=t<b for a,b in NARR) and NODS: img=zoom(img,1+0.025*max(math.exp(-((t-w)/0.09)**2) for w in NODS))
    for a,b,n,x,y,sc in OV:
        if a<=t<b: put(img,n,x,y,a=pop(t,a),sc=sc*lerp(1.5 if n in('boom','sgt','kg','yr') else 1.1,1,pop(t,a,.1)))
    if t<S(1) or t>=E(8)+.15: put(img,'badge0',540,270,sc=1.35*lerp(1.25,1,pop(t,0 if t<5 else E(8)+.15,.15)))
    if t<3: put(img,'tag',540,1660,a=.9)
    for i,(txt,t0,t1) in enumerate(CH):
        if t0<=t<t1: put(img,f'c{i:03d}',540,1330,sc=lerp(.82,1,pop(t,t0,.08)))
    return img
if __name__=='__main__':
    arg=sys.argv[1] if len(sys.argv)>1 else 'v.mp4'
    if arg=='stills':
        for t in [float(x) for x in sys.argv[2].split(',')]: cv2.imwrite(f'stills/s_{t:05.1f}.jpg',frame(t))
        sys.exit()
    if arg=='times': print(DUR); [print(round(a,2),round(b,2),n,s) for a,b,n,s,_ in SHOTS]; sys.exit()
    pr=subprocess.Popen(['ffmpeg','-y','-v','error','-nostdin','-threads','4','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',arg],stdin=subprocess.PIPE)
    for n in range(int(DUR*FPS)): pr.stdin.write(frame(n/FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done',DUR)
