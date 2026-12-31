# net + colour + ink outline -> a clean cut-out with alpha, colour of the edge without the red place behind
import numpy as np,cv2,sys,os
sys.path.insert(0,'/home/claude/p4')
fr=lambda i: cv2.imread(f'/home/claude/p3/bro/{i:04d}.jpg')
EL=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def lab(f): L=cv2.cvtColor(f.astype(np.float32)/255,cv2.COLOR_BGR2LAB); return L[...,0],L[...,1],L[...,2]
def fillholes(M,mx):
    co,h=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if h is not None:
        for c_,hh in zip(co,h[0]):
            if hh[3]!=-1 and cv2.contourArea(c_)<mx: cv2.drawContours(M,[c_],-1,1,-1)
    return M
def mask(i,f=None,A=None,thr=.5,red=True,light=True,seed=None,drop=(),box=None,minc=150,only=None):
    f=fr(i) if f is None else f; H,W=f.shape[:2]; A=cv2.imread(f'net/{i:04d}.png',0).astype(np.float32)/255 if A is None else A; l,a,b=lab(f)
    q=None
    if box: q=np.zeros((H,W),bool); q[box[1]:box[3],box[0]:box[2]]=True; A=A*q
    bl=((b<-9)&(a<15)&(l>6)).astype(np.uint8); bl=cv2.morphologyEx(bl,cv2.MORPH_OPEN,np.ones((3,3)))
    if box: bl[~q]=0
    M=((A>thr)|((bl>0)&(A>.12))).astype(np.uint8)
    if (A>.5).sum()<.4*max(1,bl.sum()): M|=bl   # the net did not see him: go by colour
    hug=cv2.dilate(M,EL(9))>0; M[(bl>0)&hug]=1
    if red:   # thin red lines on dark skin
        r=((a>44)&(b<34)&(l>22)&(l<75)).astype(np.uint8); thin=r&(1-cv2.morphologyEx(r,cv2.MORPH_OPEN,EL(23))); C=cv2.morphologyEx(M,cv2.MORPH_CLOSE,EL(27)); M|=(thin&C)
    if light:  # the white H light with its red glow
        wh=(l>88).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(wh); near=cv2.dilate(M,EL(15))
        for k in range(1,n):
            if st[k,4]>60 and st[k,4]<.10*H*W and near[lb==k].mean()>.45: M[lb==k]=1
    if box: M[~q]=0
    ink=(l<22)&(np.abs(a)<14); M[(cv2.dilate(M,EL(5))>0)&ink]=1; M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,EL(5)); M=fillholes(M,110); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,EL(3))
    n,lb,st,_=cv2.connectedComponentsWithStats(M)
    for k in range(1,n):
        if st[k,4]<minc or (bl[lb==k].mean()<.05 and A[lb==k].mean()<.8): M[lb==k]=0
    if not red:   # nothing of the red place may stay between arms and tails
        rr=((a>9)&(l<87)&(l>14)).astype(np.uint8); rr=cv2.morphologyEx(rr,cv2.MORPH_OPEN,np.ones((3,3))); n,lb,st,_=cv2.connectedComponentsWithStats(rr)
        for k in range(1,n):
            if st[k,4]>45: M[lb==k]=0
    else:
        rr=((a>9)&(a<40)&(l<80)&(l>16)&(b>-7)).astype(np.uint8); rr=cv2.morphologyEx(rr,cv2.MORPH_OPEN,EL(7)); n,lb,st,_=cv2.connectedComponentsWithStats(rr)
        for k in range(1,n):
            if st[k,4]>120: M[lb==k]=0
    n,lb,st,_=cv2.connectedComponentsWithStats(M)
    for k in range(1,n):
        if st[k,4]<minc: M[lb==k]=0
    for x0,y0,x1,y1 in drop: M[y0:y1,x0:x1]=0
    if only:   # only the light one or only the dark one
        n,lb,st,_=cv2.connectedComponentsWithStats(M); nv=((l<44)&(b<-18)).astype(np.float32)
        for k in range(1,n):
            d=nv[lb==k].mean()
            if (only=='light' and d>.35) or st[k,4]<.02*st[1:,4].max(): M[lb==k]=0
    return M
def cut(i,M=None,**k):
    f=fr(i); M=mask(i,f,**k) if M is None else M; a=cv2.GaussianBlur(M.astype(np.float32),(0,0),.9); a=np.clip((a-.30)/.55,0,1); 
    # colours of the edge: taken from inside, so that no red place shines through
    ins=cv2.erode(M,EL(3)); w=ins.astype(np.float32); num=cv2.GaussianBlur(f.astype(np.float32)*w[...,None],(0,0),1.6); den=cv2.GaussianBlur(w,(0,0),1.6)[...,None]; g=np.where(ins[...,None]>0,f,np.where(den>.02,num/np.maximum(den,.02),f)); return np.dstack([g,a*255]).clip(0,255).astype(np.uint8)
def show(c,k=(90,190,90)): a=c[...,3:]/255.; return (c[...,:3]*a+np.array(k)*(1-a)).astype(np.uint8)
if __name__=='__main__':
    R=[]
    for i in [int(v) for v in sys.argv[2:]]: o=cv2.resize(show(cut(i)),(640,309),interpolation=cv2.INTER_AREA); cv2.putText(o,str(i),(5,20),0,.6,(0,0,0),2); R.append(o)
    k=3; R+=[np.zeros_like(R[0])]*(-len(R)%k); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]),[1,90])
