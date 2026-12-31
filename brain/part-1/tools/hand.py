import sys; sys.path.insert(0,'/home/claude/p4')
from cutout import *
def white(i,box,amax=5.5,lmin=86,close=9,minc=300,keep=1):   # by colour only: white + blue skin + the ink line around
    f=fr(i); l,a,b=lab(f); H,W=l.shape; q=np.zeros((H,W),bool); q[box[1]:box[3],box[0]:box[2]]=True
    m=(((l>lmin)&(a<amax))|((b<-9)&(a<8)&(l>25)))&q; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,EL(close)); n,lb,st,_=cv2.connectedComponentsWithStats(m); o=np.argsort(-st[1:,4])+1; M=np.isin(lb,[k for k in o[:keep] if st[k,4]>minc]).astype(np.uint8)
    ink=((l<30)&(np.abs(a)<16)).astype(np.uint8); M=M|(cv2.dilate(M,EL(7))&ink); M=fillholes(M,900); rr=((a>9)&(l<87)&(l>14)).astype(np.uint8); rr=cv2.morphologyEx(rr,cv2.MORPH_OPEN,np.ones((3,3))); n,lb,st,_=cv2.connectedComponentsWithStats(rr)
    for k in range(1,n):
        if st[k,4]>45: M[lb==k]=0
    M=cv2.morphologyEx(M,cv2.MORPH_OPEN,EL(3)); return M
if __name__=='__main__':
    o=[]
    for i,box,kw in [(157,(900,100,1519,734),{}),(160,(900,100,1519,734),{}),(163,(900,100,1519,734),{}),(199,(700,280,1519,734),{}),(200,(700,280,1519,734),{}),(201,(600,380,1519,734),{}),(202,(500,480,1519,734),{}),(957,(0,150,760,734),dict(keep=3)),(960,(0,150,760,734),dict(keep=3)),(963,(0,150,760,734),dict(keep=3)),(966,(0,150,560,734),dict(keep=3)),(967,(0,150,560,734),dict(keep=3)),(968,(0,100,560,734),dict(keep=3)),(969,(0,100,560,734),dict(keep=3)),(970,(0,100,560,734),dict(keep=3)),(971,(0,100,560,734),dict(keep=3)),(972,(0,100,560,734),dict(keep=3)),(973,(0,100,560,734),dict(keep=3)),(974,(0,100,560,734),dict(keep=3)),(975,(900,0,1519,734),dict(keep=3))]:
        m_=white(i,box,**kw); (cv2.imwrite(f'net/t{i}.png',m_*255) if i<250 else 0); c=cut(i,m_); q=cv2.resize(show(c),(480,232),interpolation=cv2.INTER_AREA); cv2.putText(q,str(i),(5,20),0,.6,(0,0,0),2); o.append(q)
    cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]))
