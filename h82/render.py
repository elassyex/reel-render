"""blender -b -P render.py -- <chunk i> <chunks n>   (reads job.json)"""
import sys,os,json,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
i,n=map(int,sys.argv[sys.argv.index('--')+1:][:2]); J=json.load(open(H+'/job.json')); t0=time.time()
from kit import *; import film
setup(J['w'],J['h'],J['spp']); film.build(); store_rest(); print('BUILD',round(time.time()-t0,1),flush=True)
F=J.get('frames'); F=[x for a in F for x in (range(a[0],a[1],a[2] if len(a)>2 else 1) if isinstance(a,list) else [a])] if not J.get('look') else J['look']
mine=F[i::n] if J.get('look') or J.get('stride') else F[len(F)*i//n:len(F)*(i+1)//n]
os.makedirs('out',exist_ok=True); seen=None
if i==0 and not J.get('look'):      # pose the whole film once: catches errors and hands that cannot reach
    import cast; last={}; log=open('out/miss.txt','w')
    for f in range(0,1426,2):
        cast.MISS.clear(); film.frame_at(f)
        for n_,d in cast.MISS:
            if f-last.get(n_,-99)>12: print('MISS %.2f'%(f/24),n_,d,file=log)
            last[n_]=f
    log.close(); print('POSED',round(time.time()-t0,1),flush=True)
for f in mine:
    t1=time.time(); (film.look if J.get('look') else film.frame_at)(f)
    bpy.context.scene.render.filepath=os.path.abspath(f'out/{f if isinstance(f,str) else "f%05d"%f}.jpg'); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t1,1),flush=True)
