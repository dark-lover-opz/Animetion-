import sys; sys.path.insert(0,'/home/claude/p4')
from cutout import *
SP={**{i:dict(box=(490 if i<1044 else 560,0,1519,734),drop=[],nav=1) for i in range(1041,1057)},966:dict(box=(60,280,640,640),drop=[(516,380,700,520),(0,560,240,734),(60,470,170,640)]),968:dict(box=(60,150,560,600),drop=[(0,480,230,734),(430,360,560,470),(330,560,420,734)]),970:dict(box=(60,60,470,560),drop=[]),973:dict(box=(60,60,470,560),drop=[]),963:dict(box=(150,330,700,640),drop=[])}
def tmask(i):
    f=fr(i); l,a,b=lab(f); H,W=l.shape; x0,y0,x1,y1=SP[i]['box']; q=np.zeros((H,W),bool); q[y0:y1,x0:x1]=1
    for d in SP[i]['drop']: q[d[1]:d[3],d[0]:d[2]]=0
    nv=cv2.morphologyEx(((l<46)&(b<-18)).astype(np.uint8),cv2.MORPH_OPEN,EL(5)); n,lb,st,_=cv2.connectedComponentsWithStats(nv); nv=cv2.dilate(np.isin(lb,[k for k in range(1,n) if st[k,4]>420]).astype(np.uint8),EL(9))>0; q=(q&~nv) if SP[i].get('nav') else q; bl=((b<-9)&(a<8)&(l>40))&q; wh=(l>81)&(a<15)&q; ink=((l<34)&(np.abs(a)<17))&q; m=(bl|wh).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2)))
    near=cv2.dilate(m,EL(7))>0; M=m|(near&ink).astype(np.uint8); M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,EL(5)); n,lb,st,_=cv2.connectedComponentsWithStats(M); o=np.zeros_like(M)
    for k in range(1,n):
        s=lb==k
        if st[k,4]>60 and bl[s].sum()>30: o[s]=1
    if SP[i].get('nav'): n,lb,st,_=cv2.connectedComponentsWithStats(o); o=np.isin(lb,[k for k in range(1,n) if st[k,4]>.02*st[1:,4].max()]).astype(np.uint8)
    o=fillholes(o,40 if not SP[i].get('nav') else 3200); o=cv2.morphologyEx(o,cv2.MORPH_OPEN,EL(3)); return o
if __name__=='__main__':
    o=[]
    for i in ([int(v) for v in sys.argv[1:]] or SP):
        M=tmask(i); M=np.maximum(M,0); cv2.imwrite(f'net/t{i}.png',M*255); c=cut(i,M); q=show(c); x0,y0,x1,y1=SP[i]['box']; f=fr(i)[y0:y1,x0:x1]; q=q[y0:y1,x0:x1]
        for z in (f,q): r=min(630/z.shape[1],440/z.shape[0]); z=cv2.resize(z,None,fx=r,fy=r); p=np.zeros((450,640,3),np.uint8); p[:z.shape[0],:z.shape[1]]=z; cv2.putText(p,str(i),(5,440),0,.6,(255,255,255),2); o.append(p)
    cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack((o+[o[0]*0]*2)[i:i+4]) for i in range(0,len(o),4)]))
