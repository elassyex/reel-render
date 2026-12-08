# h70: Muse video region-blocked -> animate keyframes locally (SJ limited animation: slow drift, then a snap)
# python3 kfanim.py [sNN ...]  -> clips/sNN.mp4 (1080x1920, 24 fps, 8 s, held on twos)
# ponytail: camera-only motion (no in-frame animation); swap in real Muse clips when video access returns.
import cv2, numpy as np, subprocess, sys, os
W,H,FPS,D=1080,1920,24,8.0
# name: (z0, z1, (x0,y0), (x1,y1), snap_t or None)  centre offsets in fraction of frame
MOV={
 's01':(1.00,1.18,(0,0),(0,.05),1.4),   # runs at lens -> punch
 's02':(1.04,1.10,(-.02,0),(.02,0),None),
 's03':(1.12,1.00,(0,.03),(0,0),None),    # pull out wide harbour
 's04':(1.00,1.10,(0,.04),(0,-.02),1.0),  # lifts head
 's05':(1.06,1.06,(-.04,0),(.04,0),None), # pan across boats
 's06':(1.02,1.20,(0,0),(0,.03),1.5),     # charge snap
 's07':(1.00,1.08,(0,-.02),(0,.03),1.45),  # grenade drops
 's08':(1.05,1.25,(0,0),(0,0),0.6),       # snatch snap
 's09':(1.15,1.00,(0,0),(0,-.02),None),   # shrinks into distance
 's10':(1.00,1.06,(0,0),(0,0),0.78),       # flash
 's11':(1.00,1.07,(0,.02),(0,-.02),None),
 's12':(1.00,1.12,(0,0),(0,0),None),
 's13':(1.04,1.10,(.02,0),(-.02,0),None),
 's14':(1.00,1.15,(0,0),(0,0),None),
}
ease=lambda u:u*u*(3-2*u)
def clip(n):
    z0,z1,(x0,y0),(x1,y1),snap=MOV[n]
    im=cv2.imread(f'kf/{n}.png'); k=max(W/im.shape[1],H/im.shape[0])*1.0
    im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); ih,iw=im.shape[:2]
    os.makedirs('clips',exist_ok=True)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-pix_fmt','yuv420p','-crf','16',f'clips/{n}.mp4'],stdin=subprocess.PIPE)
    rng=np.random.default_rng(70); last=None
    for f in range(int(D*FPS)):
        if f%2==0:  # on twos
            t=f/FPS; u=ease(t/D)
            if snap is not None:  # slow drift to snap point, then a 3-frame punch and a held new framing
                u=ease(min(t,snap)/snap)*0.35 + (0.65*min(1,max(0,(t-snap)*FPS/3)) if t>=snap else 0)
            z=z0+(z1-z0)*u; cx=x0+(x1-x0)*u; cy=y0+(y1-y0)*u
            M=np.float32([[z,0,W/2-z*iw/2+cx*W],[0,z,H/2-z*ih/2+cy*H]])
            fr=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
            g=rng.normal(0,4,(H//4,W//4,1)).astype(np.float32); g=cv2.resize(g,(W,H))[...,None]
            fr=fr.astype(np.float32)+g
            if n=='s10' and t>=snap:  # distant blast: white-orange flash that decays
                a=np.exp(-(t-snap)*1.6); fr=fr*(1+1.2*a)+np.float32([40,120,255])*a*0.5
            last=np.clip(fr,0,255).astype(np.uint8)
        p.stdin.write(last.tobytes())
    p.stdin.close(); p.wait(); print('ok',n)
if __name__=='__main__':
    for n in (sys.argv[1:] or sorted(m for m in MOV if os.path.exists(f'kf/{m}.png'))): clip(n)
