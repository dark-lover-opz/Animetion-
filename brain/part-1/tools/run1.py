# the first small drawings of the run: bright or blue, and connected (the net does not see the back leg there)
import sys; sys.path.insert(0,'/home/claude/p4')
from cutout import *
def rmask(i):
    f=fr(i); l,a,b=lab(f); H,W=l.shape; bl=((b<-9)&(a<8)&(l>40)).astype(np.uint8); bl=cv2.morphologyEx(bl,cv2.MORPH_OPEN,np.ones((3,3))); n,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(bl,EL(15))); k=1+np.argmax([bl[lb==q].sum() for q in range(1,n)]); x,y,w,h=st[k,:4]; q=np.zeros((H,W),bool); m=int(.75*h); q[max(0,y-int(1.3*h)):y+h+14,max(0,x-m):x+w+30]=1
    red=cv2.dilate((((a>38)&(l>30)&(l<70))).astype(np.uint8),EL(9))>0
    wh=((l>87)&(a<8.5)&q&~red); ink=((l<44)&(np.abs(a)<17)&q); m=((bl>0)&q|wh).astype(np.uint8); m|=mask(i,red=False); near=cv2.dilate(m,EL(7))>0; M=m|(near&ink).astype(np.uint8); M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((3,3))); n,lb,st,_=cv2.connectedComponentsWithStats(M); M=np.isin(lb,[k for k in range(1,n) if st[k,4]>.02*st[1:,4].max() and (bl[lb==k].sum()>10 or st[k,4]>.06*st[1:,4].max())]).astype(np.uint8); M=fillholes(M,90); return cv2.morphologyEx(M,cv2.MORPH_OPEN,EL(3))
if __name__=='__main__':
    o=[]
    for i in range(101,107):
        M=rmask(i); cv2.imwrite(f'net/t{i}.png',M*255); c=show(cut(i,M)); ys,xs=np.nonzero(M); f=fr(i); y0,y1,x0,x1=max(0,ys.min()-12),ys.max()+12,max(0,xs.min()-30),xs.max()+12
        q=np.hstack([f[y0:y1,x0:x1],c[y0:y1,x0:x1]]); r=min(630/q.shape[1],440/q.shape[0]); q=cv2.resize(q,None,fx=r,fy=r); b=np.zeros((450,640,3),np.uint8); b[:q.shape[0],:q.shape[1]]=q; cv2.putText(b,str(i),(5,440),0,.6,(255,255,255),2); o.append(b)
    cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack(o[i:i+3]) for i in (0,3)]))
