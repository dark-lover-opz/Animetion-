import sys,importlib,os,time; sys.path.insert(0,'/home/claude/p2')
import film
W=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else [s for _,s,_ in film.SH]; i,k=map(int,(sys.argv[2] if len(sys.argv)>2 else '0/1').split('/'))
# share the work so that both processes finish together
L=[(a,s,d) for a,s,d in film.SH if s in W]; L.sort(key=lambda v:-v[2]); B=[[] for _ in range(k)]; T=[0]*k
for v in L: j=T.index(min(T)); B[j].append(v); T[j]+=v[2]
for a,s,d in sorted(B[i],key=lambda v:v[1]):
    m=importlib.import_module(a); t=time.time(); m.render(s,d,getattr(m,s)); print(s,d,round(time.time()-t),'s',flush=True)
