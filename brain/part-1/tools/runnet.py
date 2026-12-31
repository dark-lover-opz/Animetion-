import sys,os; sys.path.insert(0,'/home/claude/p4')
from mat import *
R=[(101,135),(163,163),(590,595),(957,987),(1031,1056),(1062,1062),(1114,1118),(1138,1142)]   # first and last frame of every cut-out
for a,b in R:
    for i in range(a,b+1):
        o=f'net/{i:04d}.png'
        if os.path.exists(o): continue
        f=fr(i); B=boxes(f); H,W=f.shape[:2]
        if B:
            B=np.array(B); x0,y0=B[:,:2].min(0); x1,y1=B[:,2:].max(0); w,h=x1-x0,y1-y0; m=int(.12*max(w,h))+12; X0,Y0,X1,Y1=max(0,x0-m),max(0,y0-m),min(W,x1+m),min(H,y1+m)
        else: X0,Y0,X1,Y1=0,0,W,H
        c=f[Y0:Y1,X0:X1]; s=max(c.shape[:2]); p=np.full((s,s,3),(70,60,120),np.uint8); oy,ox=(s-c.shape[0])//2,(s-c.shape[1])//2; p[oy:oy+c.shape[0],ox:ox+c.shape[1]]=c; A=np.zeros((H,W),np.float32); A[Y0:Y1,X0:X1]=net(p)[oy:oy+c.shape[0],ox:ox+c.shape[1]]
        cv2.imwrite(o,(A*255).astype(np.uint8))
    print(a,b,flush=True)
