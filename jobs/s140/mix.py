"""mix: voice + quiet room + soft felt piano (synthesized, no licence). cfg: key (semitones), mood (warm|light), hush [[t0,t1]] = one held note only."""
import numpy as np, subprocess, os, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import sys; sys.path.insert(0,'.'); import build
C=build.CFG; SR=48000; N=int(build.TOTAL*SR); B=build.B; rng=np.random.default_rng(170+C.get("key",0)); KEY=C.get("key",0); LIGHT=C.get("mood")=="light"; HUSH=C.get("hush",[])
def load(p,af): return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",p,"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32).astype(float)
def box(x,w): c=np.cumsum(np.concatenate([np.zeros(w//2+1),x,np.zeros(w)])); return (c[w:w+len(x)]-c[:len(x)])/w
def put(d,x,t):
    i=max(0,int(t*SR)); m=min(len(x),N-i)
    if m>0: d[i:i+m]+=x[:m]
def wrms(x): w=int(.4*SR); f=x[:len(x)//w*w].reshape(-1,w); return np.sqrt((f**2).mean(1))
vo=np.zeros(N); put(vo,load("assets/vo.wav","highpass=f=75:poles=2,equalizer=f=220:t=q:w=1:g=1.2,equalizer=f=3000:t=q:w=1:g=1.8"),build.LEAD)
f=wrms(vo); vr=np.sqrt((f[f>f.max()*.1]**2).mean())
F=lambda m:440*2**((m-69)/12)
def key(m,v=1.0,d=4.5):  # felt piano: few partials, fast decay of the high ones, soft hammer
    m+=KEY; n=int(d*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for k,a in enumerate((1,.42,.16,.07,.03),1):
        fr=F(m)*k*np.sqrt(1+.0004*k*k)
        for det in (-.35,.35): x+=.5*a*np.sin(2*np.pi*(fr+det*k*.4)*t+rng.random()*6)*np.exp(-t*(.55+.45*k)*(1+(m-60)/60))
    x*=np.minimum(1,t/.012)*np.minimum(1,(d-t)/.4)
    return x*v
P=np.zeros(N); quiet=lambda t:any(a-.2<=t<b for a,b in HUSH)
def note(m,v,d,t):
    if not quiet(t): put(P,key(m,v,d),t)
CH=[(50,[None,66,69,None,64]),(47,[None,66,62,None,59]),(55,[None,71,74,None,69]),(52,[None,67,64,None,59]),(45,[None,64,61,None,69]),(54,[None,69,66,None,61])]
step=.62 if LIGHT else .92; ci=0
for i in range(len(B)-1):  # chords start on the scene cuts and repeat every ~4 s inside a long scene
    t=B[i]+.02; last=i==len(B)-2
    while t<B[i+1]-1.2 or t==B[i]+.02:
        b,ns=CH[0] if last else CH[ci%len(CH)]; ci+=1; v=.95 if last else (.6,.72,.66)[ci%3]
        note(b,v*.9,6,t)
        for q,m in enumerate(ns):
            if m: note(m,v*(.75+.2*rng.random()),2.2 if LIGHT else 4.5,t+q*step+rng.uniform(-.02,.03))
        t+=len(ns)*step
for a,b in HUSH: put(P,key(69,.55,min(5.5,b-a+1.5)),a+.25)   # one note, held through the silence
ir=rng.standard_normal(int(1.6*SR))*np.exp(-np.arange(int(1.6*SR))/SR*3.6); ir=box(ir,14); ir/=np.sqrt((ir**2).sum())
n2=1<<int(np.ceil(np.log2(N+len(ir)))); wet=np.fft.irfft(np.fft.rfft(P,n2)*np.fft.rfft(ir,n2),n2)[:N]; P=P+.45*wet
P*=vr*10**(-15/20)/wrms(P).max()
room=box(rng.standard_normal(N),60)+.5*box(rng.standard_normal(N),400)*4; room*=vr*10**(-38/20)/wrms(room).max()
e=box(np.abs(vo),2400); talk=box(np.clip(e/(e.max()*.08),0,1),9600)
under=P*10**(-5*talk/20)+room; k=int(.5*SR); under[-k:]*=np.linspace(1,0,k)
mix=vo+under; os.makedirs("out",exist_ok=True); mix.astype(np.float32).tofile("out/t.f32")
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","out/t.f32","-af","loudnorm=I=-14:TP=-1.5:LRA=14,volume=1.6dB,aresample=192000,alimiter=limit=0.8:attack=1:release=60:level=disabled,aresample=48000","-ar","48000","out/mix.wav"],check=True); os.remove("out/t.f32")
v,u=wrms(vo),wrms(under); q=v>vr*.5; worst=20*np.log10(u[q]/v[q]).max()
print("under vs voice worst %.1f dB; TOTAL %.1f"%(worst,build.TOTAL)); assert worst<-9
for a,b in HUSH: print("hush %.1f-%.1f voice %.1f dB, under %.1f dB vs voice"%(a,b,*(20*np.log10(z[int(a/.4)+1:int(b/.4)].max()/vr+1e-9) for z in (v,u))))
print([l.strip() for l in subprocess.run(["ffmpeg","-i","out/mix.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.splitlines() if l.strip().startswith(("I:","Peak:"))])
