"""frames + captions + light film grain -> video. Yellow = words said with hands, white = the narrator."""
import json,sys,os,glob,subprocess,random; import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); W=json.load(open(H+'/words.json')); FPS=24
# line: list of (n words, yellow?)
C=[[(3,0),(3,0),(2,0)],[(2,0),(2,0),(2,0)],[(2,0),(3,0),(1,0),(1,1),(3,0),(1,0),(1,1),(3,0),(1,0),(3,1)],[(4,0),(4,0)],[(3,0),(2,0),(3,0),(1,1)],[(1,0),(2,1),(2,0),(4,0)],[(3,0),(2,0),(3,0),(3,0),(1,0),(1,1)],[(3,0),(2,0),(1,0),(3,0)],[(3,0),(3,1)],[(2,0),(2,0),(3,0),(2,0)],[(2,0),(3,0),(3,0)],[(4,0),(4,0)],[(1,0),(2,1),(3,1),(1,1)]]
def chunks():
    o=[]
    for l,c in zip(W,C):
        i=0
        for n,y in c: ws=l[i:i+n]; o.append([ws[0][1],ws[-1][2],' '.join(w[0] for w in ws),y]); i+=n
        assert i==len(l),(i,len(l),l)
    for a,b in zip(o,o[1:]): a[1]=min(b[0],a[1]+.55)      # hold a little into the pause, never into the silent beat
    o[-1][1]+=.9; return o
CH=chunks(); _c={}
def cap(txt,y,w):
    k=(txt,y,w)
    if k in _c: return _c[k]
    s=w/1080; sz=int((124 if y else 98)*s); f=ImageFont.truetype(H+'/font.ttf',sz,layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    txt=txt.replace('…','').rstrip('،.')
    while f.getlength(txt,direction='rtl',language='ar')>.86*w: sz=int(sz*.94); f=ImageFont.truetype(H+'/font.ttf',sz,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_axes([800])
    im=Image.new('RGBA',(w,int(300*s))); d=ImageDraw.Draw(im); p=(w/2,150*s); a=dict(font=f,anchor='mm',direction='rtl',language='ar')
    sh=Image.new('RGBA',im.size); ImageDraw.Draw(sh).text((p[0],p[1]+5*s),txt,fill=(18,8,2,235),stroke_width=int(13*s),stroke_fill=(18,8,2,235),**a); sh=sh.filter(ImageFilter.GaussianBlur(7*s)); im=Image.alpha_composite(im,sh)
    ImageDraw.Draw(im).text(p,txt,fill=(255,205,64,255) if y else (255,250,240,255),stroke_width=int(4*s),stroke_fill=(40,20,8,255),**a); _c[k]=im; return im
G=[np.random.default_rng(i).normal(0,1,(960,540)).astype(np.float32) for i in range(7)]
def dress(im,f,grain=True):
    t=f/FPS; w,h=im.size
    if grain:
        g=np.asarray(Image.fromarray(G[(f*3)%7]).resize((w,h),Image.BILINEAR)); a=np.asarray(im).astype(np.float32); L=a.mean(2,keepdims=True)/255; a+=g[...,None]*(4.2*(1-.6*L)); im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    for a,b,x,y in [c for c in CH if c[0]-.04<=t<c[1]][-1:]:      # never two at once
        if 1:
            c=cap(x,y,w); u=min(1,(t-a+.08)/.12); k=.86+.14*u+(.05*np.sin(np.pi*u) if y else 0)
            if k!=1: c=c.resize((int(c.width*k),int(c.height*k)),Image.BICUBIC)
            im.paste(c,((w-c.width)//2,int(h*CAPY(t))-c.height//2),c)
    return im
def CAPY(t): return .785
if __name__=='__main__':
    src=sys.argv[1]; fs=sorted(glob.glob(src+'/**/f*.jpg',recursive=True)); ids=[int(os.path.basename(f)[1:-4]) for f in fs]; n=round(json.load(open(H+'/bounds.json'))[-1]*FPS)
    if sys.argv[2]=='stills':
        os.makedirs('dressed',exist_ok=True)
        k=max(1,-(-len(fs)//60))
        for f,i in list(zip(fs,ids))[::k]: dress(Image.open(f).convert('RGB'),i).save(f'dressed/f{i:05d}.jpg',quality=92)
        sys.exit()
    print(len(fs),'frames'); step=json.load(open(H+'/job.json')).get('step',1); at=dict(zip(ids,fs)); src=[at.get(i) or at.get(i-i%step) for i in range(n)]; miss=[i for i,x in enumerate(src) if not x]; assert not miss,('missing',len(miss),miss[:20]); w,h=Image.open(fs[0]).size
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {w}x{h} -r {FPS} -i - -i h82/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart master.mp4'.split(),stdin=subprocess.PIPE)
    for i,f in enumerate(src): p.stdin.write(dress(Image.open(f).convert('RGB'),i).tobytes())
    p.stdin.close(); assert p.wait()==0
    c=Image.open(at[min(at,key=lambda i:abs(i-1104))]).convert('RGB').resize((1080,1920),Image.LANCZOS); a=dict(anchor='mm',direction='rtl',language='ar')     # cover: the tear
    for y,sz,tx,col in ((250,104,'الشمبانزي اللي عملت',(255,250,240)),(385,150,'إشارة «عياط»',(255,205,64))):
        f=ImageFont.truetype(H+'/font.ttf',sz,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_axes([800]); sh=Image.new('RGBA',c.size); ImageDraw.Draw(sh).text((540,y+6),tx,font=f,fill=(18,8,2,220),stroke_width=14,stroke_fill=(18,8,2,220),**a); c.paste(sh.filter(ImageFilter.GaussianBlur(9)),(0,0),sh.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(c).text((540,y),tx,font=f,fill=col,stroke_width=5,stroke_fill=(40,20,8),**a)
    f=ImageFont.truetype(H+'/font.ttf',44,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_axes([700]); d=ImageDraw.Draw(c); d.rounded_rectangle((300,1560,780,1636),38,fill=(255,205,64)); d.text((540,1600),'التاريخ والكلاب • الحلقة ٧٩',font=f,fill=(30,16,6),**a)
    c.save('cover.jpg',quality=93)
    if w>=1080: subprocess.check_call('ffmpeg -v error -y -i master.mp4 -vf scale=1440:2560:flags=lanczos -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a copy -movflags +faststart yt.mp4'.split())
    subprocess.check_call('ffmpeg -v error -y -i master.mp4 -vf scale=1080:-2 -c:v libx264 -preset slow -b:v 1050k -maxrate 2200k -bufsize 4M -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart web.mp4'.split())
    print(subprocess.run('ffmpeg -hide_banner -i master.mp4 -vf blackdetect=d=0.05:pix_th=0.08,freezedetect=n=-62dB:d=0.4 -af ebur128=peak=true -f null -',shell=True,capture_output=True,text=True).stderr[-2600:]); print(os.path.getsize('master.mp4'),os.path.getsize('web.mp4'))
