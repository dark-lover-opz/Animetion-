# which of his pictures every shot needs: writes uniq.json (all) and pershot.json (for render.py)
import sys; sys.path.insert(0,'/home/claude/p4'); sys.path.insert(0,'/home/claude/p2')
import shots,story,json,os
from film import SH,FR
class X(Exception): pass
R={}
def fF(i,*a,**k): R.setdefault(cur,set()).add(int(i)); raise X
shots.F=fF; story.F=fF
for q in ('bgp',): pass
tot=set()
for (_,s,_),N in zip(SH,FR):
    cur=s; f=getattr(shots,s,None) if hasattr(shots,s) else getattr(story,s)
    if s in ("s35","s09",'s01','s02','s03','s05','s06','s10','s11','s36','s37','s40'): continue
    if s=='s26': continue
    for n in range(N):
        try: f(n/30,n)
        except X: pass
    print(s,N,len(R.get(s,())),flush=True); tot|=R.get(s,set())
R.setdefault('s39',set()).add(1029); tot.add(1029); tot=sorted(tot); print(len(tot)); json.dump(tot,open('uniq.json','w')); json.dump({k:sorted(v) for k,v in R.items()},open('pershot.json','w'))
