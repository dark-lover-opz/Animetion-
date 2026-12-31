# makes every needed picture sharp once; render.py waits for them
import os,json,time; os.environ['HI']='1'
import sys; sys.path.insert(0,'/home/claude/p4')
import base; t=time.time()
for k,i in enumerate(json.load(open('/home/claude/p4/uniq.json'))):
    if not os.path.exists(f'/home/claude/p4/hi/{i:04d}.jpg'): base.full.__wrapped__(i)
    if k%20==0: print(k,i,round(time.time()-t),flush=True)
print('done',flush=True)
