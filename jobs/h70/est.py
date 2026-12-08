# Estimated timings (no voice yet): ~13 chars/s + pauses. Writes caps.json [[text,t0,t1],...] and words.json [[t,word],...].
import json,re
TASH=re.compile('[ً-ْ]')
lines=[l.strip() for l in open('tts.txt') if l.strip()]
t=0.15; caps=[]; words=[]
for i,l in enumerate(lines):
    txt=TASH.sub('',l)
    ws=txt.replace('…',' … ').split(); n=sum(len(w) for w in ws if w!='…')
    dur=n/13+0.45*txt.count('…')+0.25*txt.count('،')+0.3*max(0,txt.count('.')-1)
    t0=t; cur=t
    for w in ws:
        if w=='…': cur+=.45; continue
        words.append([round(cur,2),w]); cur+=len(w)/13+(.25 if w.endswith('،') else .3 if w.endswith('.') and w is not ws[-1] else 0)
    t=t0+dur; caps.append([txt,round(t0,2),round(t,2)]); t+=0.4
json.dump(caps,open('caps.json','w'),ensure_ascii=False); json.dump(words,open('words.json','w'),ensure_ascii=False)
for c in caps: print(c[1],c[2],c[0][:40])
print('END',round(t,2))
