# whisper words (vo/w2.json, AI Studio Mako take1) -> caps.json [[line,t0,t1]] + words.json [[t,word]]; vo.wav = take1 + 0.3 s tail
import json,re,subprocess
TASH=re.compile('[ً-ْ]')
W=[(s['offsets']['from']/1000,s['offsets']['to']/1000,s['text'].strip()) for s in json.load(open('vo/w2.json'))['transcription'] if s['text'].strip()]
lines=[TASH.sub('',l.strip()) for l in open('tts.txt') if l.strip()]
ST=[0,4.0,10.0,14.0,17.0,20.0,25.0,28.0,31.0]   # line start times read off the whisper dump
idx=[min(range(len(W)),key=lambda k:abs(W[k][0]-s)) for s in ST]
caps=[[lines[i],round(max(0,W[s][0]-.03),2),round(W[(idx[i+1] if i+1<len(idx) else len(W))-1][1],2)] for i,s in enumerate(idx)]
json.dump(caps,open('caps.json','w'),ensure_ascii=False)
SP={'60':['ستين'],'1941':['ألف','تسعمية','واحد','وأربعين'],'19':['تسعتاشر'],'59':['تسعة','وخمسين'],'1975':['ألف','وتسعمية','خمسة','وسبعين']}
WO=[]
for a,b,w in W:
    p=SP.get(w,[w]); d=(b-a)/len(p); WO+=[[round(a+i*d,2),x] for i,x in enumerate(p)]
json.dump(WO,open('words.json','w'),ensure_ascii=False)
subprocess.run(['ffmpeg','-v','error','-y','-i','vo/take1.wav','-af','apad=pad_dur=0.3','-ar','48000','-ac','1','vo.wav'],check=True)
for c in caps: print(c[1],c[2],c[0][:30])
