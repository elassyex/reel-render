# take2 -> vo.wav: every pause > KEEP s shrunk to KEEP s (keeps both edges), 0.25 s lead-in trimmed
import subprocess,re,numpy as np,wave
SRC='vo/take2.mp3'; KEEP=0.34; SR=48000
raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.int16)
log=subprocess.run(['ffmpeg','-hide_banner','-i',SRC,'-af','silencedetect=n=-35dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
st=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',log)]; en=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',log)]
keep=[];p=0
for s,e in zip(st,en):
    if e-s<=KEEP: continue
    h=KEEP/2; keep.append((p,int((s+h)*SR))); p=int((e-h)*SR)
keep.append((p,len(x)))
y=np.concatenate([x[a:b] for a,b in keep])
w=wave.open('vo.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
print(len(x)/SR,'->',len(y)/SR)
