# h70 sound: SFX only (no music, no instruments). Uses vo.wav (ducked) when it exists, else silent preview bed. From h60s/sfx.py.
import numpy as np, subprocess, wave, os, json
SR=48000; DUR=json.load(open('dur.json')) if os.path.exists('dur.json') else 53.5; N=int(SR*DUR); L='../../v3/sfx/'
rd=lambda p: np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',p,'-f','s16le','-ac','1','-ar',str(SR),'-']),np.int16).astype(np.float32)/32768
norm=lambda x: x/(np.abs(x).max()+1e-9); rms=lambda x: np.sqrt(np.mean(x**2)+1e-12)
VO=np.zeros(N,np.float32)
if os.path.exists('vo.wav'): v=rd('vo.wav'); VO[:min(N,len(v))]=v[:N]; VR=rms(v[np.abs(v)>.02])
else: VR=0.1
mix=np.zeros(N,np.float32); rng=np.random.default_rng(70)
def put(n,at,db,fade=.05,dur=None):
    x=norm(rd(L+n)).copy()
    if dur: x=np.tile(x,int(np.ceil(dur*SR/len(x))))[:int(dur*SR)]
    f=int(fade*SR)
    if f and len(x)>2*f: r=np.linspace(0,1,f); x[:f]*=r; x[-f:]*=r[::-1]
    a=int(at*SR); x=x[:max(0,N-a)]; mix[a:a+len(x)]+=x*VR*10**(db/20)
def click(at,db,n=1,gap=.09):
    for k in range(n):
        m=int(.02*SR); x=rng.normal(0,1,m).astype(np.float32)*np.exp(-np.arange(m)/(SR*.003)); a=int((at+k*gap)*SR); mix[a:a+m]+=x/np.abs(x).max()*VR*10**(db/20)
T=json.load(open('sfxt.json'))   # event times keyed by name, written by render.py from SHOTS
def sea(at,dur,db,rate=.13):   # synthesized waves: brown noise, slow swells (no sample library ocean)
    n=int(dur*SR); x=np.cumsum(rng.normal(0,1,n)).astype(np.float32); x-=np.convolve(x,np.ones(2400)/2400,'same'); x=norm(x)
    t=np.arange(n)/SR; x*=(.35+.65*(.5+.5*np.sin(2*np.pi*rate*t+rng.uniform(0,6))))**2
    f=int(.4*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); a=int(at*SR); x=x[:max(0,N-a)]; mix[a:a+len(x)]+=x*VR*10**(db/20)
# hook: Gander runs with the grenade through a night battle
put('imp_big_cinematic.wav',0,-9); put('drone_wind_hum.wav',0,-20,.3,dur=T['hist']); put('sub_bass_rumble_hum.wav',0,-22,.3,dur=T['hist'])
put('whoosh_fast.wav',.5,-14); put('whoosh_fast.wav',T['away'],-16); put('imp_echo.wav',T['wounded'],-14)
# historian on the hill
put('whoosh_windy.wav',T['hist'],-18); put('amb_city_night.wav',T['hist'],-34,.5,dur=T['harbour']-T['hist'])
# harbour + landing
sea(T['harbour'],T['landing']-T['harbour'],-24,.1); put('whoosh_cinematic.wav',T['harbour']-.1,-18)
put('rise_suspense_swell.wav',T['landing'],-20); sea(T['landing'],T['charge']-T['landing'],-26,.2); put('sub_pulsating_bass.wav',T['landing'],-22,.3,dur=T['charge']-T['landing'])
# charge
put('imp_trailer_cool.wav',T['charge'],-10); put('whoosh_stutter.wav',T['charge']+.3,-16); put('drone_suspense.wav',T['charge'],-24,.3,dur=T['snatch']-T['charge'])
# grenade drops, snatch, run, distant flash
put('imp_deep_drum_subtle.wav',T['drop'],-10); put('heart_slow.wav',T['drop'],-16,.2,dur=T['snatch']-T['drop'])
put('whoosh_deep_impact.wav',T['snatch'],-12); put('imp_stomp.wav',T['snatch']+.1,-10); put('whoosh_fast.wav',T['runaway'],-16)
put('rev_swell_hardstop.wav',T['flash']-.7,-16); put('imp_big_cinematic.wav',T['flash'],-7); put('sub_drop_808.wav',T['flash'],-10,0)
mix[int((T['flash']+.6)*SR):int(T['dawn']*SR)]*=.4; put('whoosh_ghostly_slow.wav',T['dawn'],-20); put('drone_wind_hum.wav',T['dawn'],-26,.4,dur=T['medal']-T['dawn'])
# medal + memorial wall
put('rise_mysterious_brass.wav',T['medal'],-20); put('whoosh_windy.wav',T['wall'],-22)
put('imp_suspense_tail.wav',T['close'],-14); put('drone_wind_hum.wav',T['close'],-26,.6,dur=DUR-T['close'])
env=np.convolve(np.abs(VO),np.ones(int(.08*SR))/int(.08*SR),'same')
duck=np.convolve(np.where(env>.01,10**(-5/20),1.).astype(np.float32),np.ones(int(.15*SR))/int(.15*SR),'same')
out=VO+mix*duck; f=int(.8*SR); out[-f:]*=np.linspace(1,0,f); out=out/np.abs(out).max()*.9
with wave.open('mix.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok',round(DUR,2))
