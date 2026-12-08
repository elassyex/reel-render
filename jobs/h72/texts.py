# hkit: caption chunks (3 words max) + overlay texts from cfg.json -> chunks.json, texts.json (then: node rtexts.mjs)
import json,re
caps=json.load(open('caps.json')); W=json.load(open('words.json')); CFG=json.load(open('cfg.json'))
chunks=[]
for a,t0,t1 in caps:
    ws=re.sub(r'[«»“”"]','',a).replace('…',' ').split()
    st=[t for t,_ in W if t0-0.2<=t<t1-0.05] or [t0]
    n=len(ws); i=0; out=[]
    while i<n:
        k=3 if n-i>4 else (2 if n-i>=2 else 1)
        if sum(len(x) for x in ws[i:i+k])>17: k=max(1,k-1)
        out.append((i,' '.join(ws[i:i+k]))); i+=k
    for j,(i,txt) in enumerate(out):
        s=st[min(len(st)-1,round(i*len(st)/n))]; s=max(s,t0) if j==0 else s
        chunks.append([txt,s,t1])
for j in range(len(chunks)-1): chunks[j][2]=min(chunks[j][2],chunks[j+1][1]) if chunks[j+1][1]>chunks[j][1] else chunks[j][2]
json.dump(chunks,open('chunks.json','w'),ensure_ascii=False)
X={'badge0':['badge',CFG['badge0']],'tag':['tag','إعادة تمثيل بالذكاء الاصطناعي – AI'],**CFG['x']}
json.dump({'caps':[c[0] for c in chunks],'x':X},open('texts.json','w'),ensure_ascii=False)
print(len(chunks),'chunks')
