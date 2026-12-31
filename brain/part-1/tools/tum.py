# the net on a very close crop, best for drawing 960 of the fall
import sys; sys.path.insert(0,'/home/claude/p4')
from mat import *; import cutout as CO
def tnet(i,x0,x1):
    f=fr(i); l,a,b=CO.lab(f); bl=((b<-9)&(a<8)&(l>40)).astype(np.uint8); bl[:,:x0]=0; bl[:,x1:]=0; bl=cv2.morphologyEx(bl,cv2.MORPH_OPEN,np.ones((3,3))); n,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(bl,CO.EL(25))); k=1+np.argmax(st[1:,4]); x,y,w,h=st[k,:4]; m=int(.18*max(w,h)); H,W=l.shape; X0,Y0,X1,Y1=max(0,x-m),max(0,y-m),min(W,x+w+m),min(H,y+h+m)
    c=f[Y0:Y1,X0:X1]; s=max(c.shape[:2]); p=np.full((s,s,3),(70,60,120),np.uint8); oy,ox=(s-c.shape[0])//2,(s-c.shape[1])//2; p[oy:oy+c.shape[0],ox:ox+c.shape[1]]=c; p2=p
    A=np.zeros((H,W),np.float32); r=net(p2); r=cv2.resize(r,(s,s)) if r.shape[0]!=s else r; A[Y0:Y1,X0:X1]=r[oy:oy+c.shape[0],ox:ox+c.shape[1]]
    M=(A>.5).astype(np.uint8); hug=cv2.dilate(M,CO.EL(9))>0; M[(bl>0)&hug]=1; ink=(l<24)&(np.abs(a)<14); M[(cv2.dilate(M,CO.EL(5))>0)&ink]=1; rr=((a>10)&(l<80)&(l>14)).astype(np.uint8); rr=cv2.morphologyEx(rr,cv2.MORPH_OPEN,np.ones((3,3))); n,lb,st,_=cv2.connectedComponentsWithStats(rr)
    for k in range(1,n):
        if st[k,4]>30: M[lb==k]=0
    M=cv2.morphologyEx(M,cv2.MORPH_OPEN,CO.EL(3)); n,lb,st,_=cv2.connectedComponentsWithStats(M)
    for k in range(1,n):
        if st[k,4]<120: M[lb==k]=0
    return M
if __name__=='__main__': cv2.imwrite('net/t960.png',tnet(960,0,760)*255)
