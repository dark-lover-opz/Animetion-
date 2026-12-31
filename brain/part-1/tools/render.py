# renders every shot in its own process; a shot waits until its drawings are sharp
import os,sys,time,subprocess,json
sys.path.insert(0,'/home/claude/p2')
from film import SH,FR
HERE='/home/claude/p4/'
if len(sys.argv)>1 and sys.argv[1]=='one':
    os.environ['HI']='1'; sys.path.insert(0,HERE)
    import shots,story,base; s=sys.argv[2]; N=dict((b,n) for (_,b,_),n in zip(SH,FR))[s]; f=getattr(shots,s,None) or getattr(story,s); t=time.time(); base.rd(s,N/30,f); print(s,N,round(time.time()-t),'s',flush=True)
else:
    U=json.load(open(HERE+'pershot.json')); todo=sys.argv[1].split(',') if len(sys.argv)>1 else [b for _,b,_ in SH]
    while todo:
        ok=[s for s in todo if all(os.path.exists(f'{HERE}hi/{i:04d}.jpg') for i in U.get(s,[]))]
        if not ok: time.sleep(5); continue
        s=ok[0]; todo.remove(s); subprocess.run([sys.executable,HERE+'render.py','one',s])
    print('ALL',flush=True)
