# Finds where one head drawing sits in every frame, so the new parts move exactly with the old drawing.
#   python3 poses.py f2 1600 1580 1628 340,0,1170,734      name, best frame, first, last, box around the head
# The result (a 2 x 3 matrix per frame) goes into frames.json. "match" must stay above .95. Smoke or flashes in the box can make it fail:
# then add  move  at the end, which only looks for the shift of a small box and keeps size and turn.
import cv2,numpy as np,json,sys,os
rd=lambda n:cv2.imread(f'g/{n}.png'); feat=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,6).astype(np.float32),(0,0),1.5)
name=sys.argv[1]; ref,a,b=map(int,sys.argv[2:5]); x0,y0,x1,y1=map(int,sys.argv[5].split(',')); F=json.load(open('frames.json')) if os.path.exists('frames.json') else {}; cc={}
if sys.argv[-1]=='move':
    A=np.array(F[str(ref)][1] if str(ref) in F else [[1,0,0],[0,1,0]],float); g=lambda n:cv2.cvtColor(rd(n),6); t=g(ref)[y0:y1,x0:x1]; m=60
    for n in range(a,b+1):
        im=cv2.copyMakeBorder(g(n),m,m,m,m,cv2.BORDER_REPLICATE)[y0:y1+2*m,x0:x1+2*m]; r=cv2.matchTemplate(im,t,cv2.TM_CCOEFF_NORMED); _,v,_,(px,py)=cv2.minMaxLoc(r); w=lambda p,q,s:(p-s)/(2*(p-2*q+s)) if p-2*q+s else 0
        B=A.copy(); B[0,2]+=px-m+(w(r[py,px-1],r[py,px],r[py,px+1]) if 0<px<r.shape[1]-1 else 0); B[1,2]+=py-m+(w(r[py-1,px],r[py,px],r[py+1,px]) if 0<py<r.shape[0]-1 else 0); cc[n]=round(v,3); F[str(n)]=[name,B.round(5).tolist()]
else:
    s=.5; t=cv2.resize(feat(rd(ref))[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=3); o=np.array([[1,0,x0*s],[0,1,y0*s],[0,0,1]],np.float32)
    for seq in (range(ref,b+1),range(ref,a-1,-1)):
        M=np.eye(3,dtype=np.float32)
        for n in seq:
            G=cv2.resize(feat(rd(n)),None,fx=s,fy=s,interpolation=3)
            try: c,m=cv2.findTransformECC(t,G,(M@o)[:2].astype(np.float32),cv2.MOTION_AFFINE,(3,150,1e-6),None,5); M=np.vstack([m,[0,0,1]]).astype(np.float32)@np.linalg.inv(o); cc[n]=round(float(c),3)
            except cv2.error: cc[n]=0
            A=M[:2].copy(); A[:,2]/=s; F[str(n)]=[name,A.tolist()]
json.dump({k:F[k] for k in sorted(F,key=int)},open('frames.json','w')); print('match',dict(sorted(cc.items())))
