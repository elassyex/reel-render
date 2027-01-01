"""render.py out.mp4 (cloud) | render.py --still T out.jpg (one frame). ffmpeg only."""
import json,subprocess,sys,os
P=json.load(open("plan.json")); os.makedirs("tmp",exist_ok=True)
def vf(a,n):
    img=a["f"].endswith(".jpg"); z=a["z"]; g=a.get("eq"); pre=(g+"," if g else "")
    sp=a.get("sp",1); mv=a.get("mv",.05)
    def crop(ar,w,h,px=None):  # crop of aspect ar centred on cx,cy; slow push done on an oversampled frame
        return (f"{pre}crop='min(iw,ih*{ar:.5f})/{z}':'min(ih,iw/{ar:.5f})/{z}':'max(0,min(iw-ow,iw*{a['cx']}-ow/2))':'max(0,min(ih-oh,ih*{a['cy']}-oh/2))',scale={w*2}:{h*2}:flags=lanczos,"
                f"zoompan=z='1+{mv}*on/{max(n,1)}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={n if img else 1}:s={w}x{h}:fps=30")
    if a.get("mode")=="band":
        ar=a.get("ar",.96); h=int(1080/ar)//2*2; top=a.get("top",max(150,int((1920-h)/2)-190))
        return f"[0:v]{'fps=30,' if not img else ''}split[a][b];[a]{pre}crop='min(iw,ih*0.5625)':ih,scale=270:480,gblur=sigma=14,eq=brightness=-0.16,scale=1080:1920,setsar=1[bg];[b]{crop(ar,1080,h)},setsar=1[fg];[bg][fg]overlay=0:{top}:shortest=1,format=yuv420p[v]"
    return f"[0:v]{'fps=30,' if not img else ''}{crop(.5625,1080,1920)},setsar=1,format=yuv420p[v]"
def inp(a):
    if a["f"].endswith(".jpg"): return ["-i",a["f"]]
    return ["-ss",f"{a['abs']:.3f}","-i",a["f"]]
def shot(i,a,out,n=None):
    n=n or a["n"]; f=vf(a,a["n"])
    if a["f"].endswith(".jpg"): pass
    subprocess.run(["ffmpeg","-v","error","-y"]+inp(a)+["-filter_complex",f+(f";[v]tpad=stop_mode=clone:stop_duration=3[w]" if 1 else ""),"-map","[w]","-frames:v",str(n),"-r","30","-c:v","libx264","-preset","fast","-crf","14","-pix_fmt","yuv420p",out],check=True)
if sys.argv[1]=="--still":
    from PIL import Image
    for T,o in zip(sys.argv[2].split(","),sys.argv[3].split(",")):
        T=float(T); k=max(i for i,a in enumerate(P["shots"]) if a["t"]<=T+.001); a=P["shots"][k]; n=int((T-a["t"])*30)+1; tmp=o+".mp4"
        b=dict(a)
        if not b["f"].endswith(".jpg"): b["abs"]=a["abs"]+(n-1)/30; 
        shot(k,b,tmp,1); subprocess.run(["ffmpeg","-v","error","-y","-i",tmp,"-frames:v","1",o],check=True); os.remove(tmp)
        c=next(c for c in P["caps"] if c[1]<=T<c[2]); im=Image.open(o).convert("RGB"); q=Image.open("caps/"+c[0]); im.paste(q,(0,a.get("cap",P["cy"])),q); im.save(o,quality=88)
    sys.exit()
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda x:shot(x[0],x[1],f"tmp/s{x[0]:02}.mp4"),enumerate(P["shots"])))
open("tmp/l.txt","w").write("".join(f"file 's{i:02}.mp4'\n" for i in range(len(P["shots"]))))
# captions: split at shot changes so each shot can place its own; ffmpeg concat of PNG stills
def ypos(t): return next(a.get("cap",P["cy"]) for a in reversed(P["shots"]) if a["t"]<=t+.02)
ys=sorted({a.get("cap",P["cy"]) for a in P["shots"]}); ev=sorted({0,P["total"]}|{c[1] for c in P["caps"] if c[1]<P["total"]}|{a["t"] for a in P["shots"]}); ev=[round(e*30) for e in ev]; ev=sorted(set(ev))
ins=[];fc="";last="0:v"
for j,y in enumerate(ys):
    with open(f"tmp/c{j}.txt","w") as f:
        for a,b in zip(ev,ev[1:]):
            m=(a+.5)/30; c=next((c[0] for c in P["caps"] if c[1]<=m<c[2]),"blank.png"); f.write(f"file '../caps/{c if ypos(m)==y else 'blank.png'}'\nduration {(b-a)/30:.6f}\n")
        f.write("file '../caps/blank.png'\n")
    ins+=["-f","concat","-safe","0","-i",f"tmp/c{j}.txt"]; fc+=f"[{j+1}:v]format=rgba,fps=30[c{j}];[{last}][c{j}]overlay=0:{y}:eof_action=repeat[o{j}];"; last=f"o{j}"
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i","tmp/l.txt"]+ins+["-i","out/mix.wav","-filter_complex",fc.rstrip(";"),"-map",f"[{last}]","-map",f"{len(ys)+1}:a","-t",str(P["total"]),"-r","30","-c:v","libx264","-preset","medium","-crf","15","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",sys.argv[1]],check=True)
