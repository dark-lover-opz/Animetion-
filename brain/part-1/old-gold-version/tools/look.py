import sys,importlib,cv2,time; sys.path.insert(0,'/home/claude/p2')
from sheet import sheet
m=importlib.import_module(sys.argv[1]); L=[]
for a in sys.argv[3:]:
    s,ts=a.split(':'); D=dict(m.DUR) if hasattr(m,'DUR') else {}; t0=time.time(); fr=m.render(s,99,getattr(m,s),only=[float(x) for x in ts.split(',')]); print(s,round((time.time()-t0)/len(fr),2),'s'); L+=fr
for i,f in enumerate(L): f=f.copy(); cv2.putText(f,str(i),(20,60),0,1.6,(0,0,255),3); L[i]=f
sheet(L,sys.argv[2],int(1920/ (2 if len(L)<5 else 3)),2 if len(L)<5 else 3)
cv2.imwrite('/tmp/full.jpg',L[-1])
