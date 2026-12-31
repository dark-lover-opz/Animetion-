# cuts the brother's characters out of his frames: anime cut-out net on a close crop, then colour and the black outline
import numpy as np,cv2,sys,os
sys.path.insert(0,'/home/claude/p4'); from seg import Isnet
fr=lambda i: cv2.imread(f'/home/claude/p3/bro/{i:04d}.jpg')
EL=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def lab(f): L=cv2.cvtColor(f.astype(np.float32)/255,cv2.COLOR_BGR2LAB); return L[...,0],L[...,1],L[...,2]
def blue(f): l,a,b=lab(f); m=((b<-9)&(a<14)&(l>8)).astype(np.uint8); return cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))
def boxes(f,mn=260):
    m=cv2.dilate(blue(f),EL(31)); n,lb,st,_=cv2.connectedComponentsWithStats(m); b0=blue(f); o=[]
    for k in range(1,n):
        if b0[lb==k].sum()<mn: continue
        x,y,w,h=st[k,:4]; o.append([x,y,x+w,y+h])
    return o
NET=None
def net(f): 
    global NET
    NET=NET or Isnet(); return NET(f)
def matte(f,boxs=None,keep=None):
    H,W=f.shape[:2]; A=np.zeros((H,W),np.float32); l,a,b=lab(f); bl=blue(f)
    for x0,y0,x1,y1 in (boxs or boxes(f)):
        w,h=x1-x0,y1-y0; m=int(.16*max(w,h))+14; X0,Y0,X1,Y1=max(0,x0-m),max(0,y0-m),min(W,x1+m),min(H,y1+m); c=f[Y0:Y1,X0:X1]
        s=max(c.shape[:2]); p=np.full((s,s,3),(70,60,120),np.uint8); oy,ox=(s-c.shape[0])//2,(s-c.shape[1])//2; p[oy:oy+c.shape[0],ox:ox+c.shape[1]]=c; q=net(p)[oy:oy+c.shape[0],ox:ox+c.shape[1]]; A[Y0:Y1,X0:X1]=np.maximum(A[Y0:Y1,X0:X1],q)
    # second look: sure parts, sure ground, and the rest decided by colour
    near=cv2.dilate(bl,EL(41))>0; g=np.full((H,W),cv2.GC_BGD,np.uint8); g[near]=cv2.GC_PR_BGD; g[A>.35]=cv2.GC_PR_FGD; g[(A>.92)]=cv2.GC_FGD; g[(cv2.erode(bl,EL(3))>0)&near]=cv2.GC_FGD; g[(a>22)&(b>2)&(A<.6)]=cv2.GC_BGD; g[(A<.04)&(bl==0)&~(cv2.dilate(bl,EL(17))>0)]=cv2.GC_BGD
    if (g==1).sum()<50: return A
    try: cv2.grabCut(f,g,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
    except cv2.error: return A
    M=((g==1)|(g==3)).astype(np.uint8); ring=(cv2.dilate(M,EL(5))>0)&(M==0)&(l<24); M[ring]=1; M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((3,3)))
    n,lb,st,_=cv2.connectedComponentsWithStats(M)
    for k in range(1,n):
        if st[k,4]<90 or bl[lb==k].mean()<.03: M[lb==k]=0
    co,h=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if h is not None:
        for c_,hh in zip(co,h[0]):
            if hh[3]!=-1 and cv2.contourArea(c_)<60: cv2.drawContours(M,[c_],-1,1,-1)
    return M.astype(np.float32),A
def soft(f,M,A):   # soft edge; the colour of the edge is the ink, never the red place behind
    a=cv2.GaussianBlur(M,(0,0),.8); a=np.clip((a-.25)/.6,0,1); return a
def show(f,a): return (f*a[...,None]+np.array([90,190,90])*(1-a[...,None])).astype(np.uint8)
if __name__=='__main__':
    R=[]
    for i in [int(v) for v in sys.argv[2:]]: f=fr(i); r=matte(f); M,A=r if isinstance(r,tuple) else (r,r); o=cv2.resize(show(f,soft(f,M,A)),(640,309),interpolation=cv2.INTER_AREA); cv2.putText(o,str(i),(5,20),0,.6,(0,0,0),2); R.append(o)
    k=3; R+=[np.zeros_like(R[0])]*(-len(R)%k); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]),[1,90])
