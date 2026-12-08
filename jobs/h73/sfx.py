# hkit: SFX-only bed (no music) keyed to sfxt.json from render.py; voice ducks it. Writes mix.wav. (numpy mix, no encode)
import numpy as np, subprocess, wave, os, json
SR=48000; DUR=json.load(open('dur.json')); N=int(SR*DUR); T=json.load(open('sfxt.json')); CFG=json.load(open('cfg.json'))
L='../../v3/sfx/'
rd=lambda p: np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',p,'-f','s16le','-ac','1','-ar',str(SR),'-']),np.int16).astype(np.float32)/32768
norm=lambda x: x/(np.abs(x).max()+1e-9); rms=lambda x: np.sqrt(np.mean(x**2)+1e-12)
v=rd('vo.wav'); VO=np.zeros(N,np.float32); VO[:min(N,len(v))]=v[:N]; VR=rms(v[np.abs(v)>.02])
mix=np.zeros(N,np.float32); _c={}
def put(n,at,db,fade=.05,dur=None):
    if n not in _c: _c[n]=norm(rd(L+n))
    x=_c[n].copy()
    if dur: x=np.tile(x,int(np.ceil(dur*SR/len(x))))[:int(dur*SR)]
    f=int(fade*SR)
    if f and len(x)>2*f: r=np.linspace(0,1,f); x[:f]*=r; x[-f:]*=r[::-1]
    a=int(max(0,at)*SR); x=x[:max(0,N-a)]; mix[a:a+len(x)]+=x*VR*10**(db/20)
cuts=T['cuts']+[DUR]
# ambience per shot (cfg "amb": {shot_index_as_str: file}); default low wind drone
for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
    put(CFG.get('amb',{}).get(str(i),'drone_wind_hum.wav'),a,-27,.3,dur=b-a)
put('imp_big_cinematic.wav',0,-10); put('sub_bass_rumble_hum.wav',0,-22,.3,dur=min(4,DUR))
W=['whoosh_fast.wav','whoosh_cinematic.wav','whoosh_stutter.wav','whoosh_windy.wav']
for i,a in enumerate(T['cuts'][1:]): put(W[i%4],a-.12,-19)
for a in T['punch']: put('imp_deep_drum_subtle.wav',a,-22)
HIT={'stamp':('imp_stomp.wav',-13),'stamp2':('imp_stomp.wav',-15),'big':('sub_drop_808.wav',-12),'boom':('imp_trailer_cool.wav',-10),
     'paper':('paper_pages.wav',-20),'badge':('cam_shutter_hard.wav',-17),'label':('cam_shutter_hard.wav',-17),'name':('latch_gear_lock.wav',-19)}
for a,k in T['ov']:
    c=CFG['x'].get(k,['badge'])[0]; f,db=HIT.get(c,('cam_shutter_hard.wav',-18)); put(f,a,db)
if T['rh'] is not None:
    put('rev_swell_hardstop.wav',T['rh']-.7,-13); put('imp_trailer_cool.wav',T['rh'],-8); put('sub_drop_808.wav',T['rh'],-12)
for l,at,f,db in CFG.get('sfx',[]): put(f,at,db)   # extra: [line(ignored), seconds, file, db]
put('imp_suspense_tail.wav',T['end'],-13)
env=np.convolve(np.abs(VO),np.ones(int(.08*SR))/int(.08*SR),'same')
duck=np.convolve(np.where(env>.01,10**(-5/20),1.).astype(np.float32),np.ones(int(.15*SR))/int(.15*SR),'same')
out=VO+mix*duck; f=int(.6*SR); out[-f:]*=np.linspace(1,0,f); out=out/np.abs(out).max()*.9
with wave.open('mix.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('mix ok',round(DUR,2))
