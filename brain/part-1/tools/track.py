# follows the painted place behind the characters: how his camera moved (shift, zoom, turn) from picture to picture
import cv2,numpy as np,json,sys,os
fr=lambda i: cv2.imread(f'/home/claude/p3/bro/{i:04d}.jpg')
def bgmask(f):
    L=cv2.cvtColor(f.astype(np.float32)/255,cv2.COLOR_BGR2LAB); l,a,b=L[...,0],L[...,1],L[...,2]; m=((b<-9)&(a<15)).astype(np.uint8)|(l>90).astype(np.uint8)|(l<8).astype(np.uint8); m=cv2.dilate(m,np.ones((3,3))); return (cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))),np.ones((41,41)))==0).astype(np.uint8)*255
def track(a,b):
    T={a:np.eye(3)}; p=fr(a); g0=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY); m0=bgmask(p); A=np.eye(3)
    for i in range(a+1,b+1):
        f=fr(i); g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); m=bgmask(f); P=cv2.goodFeaturesToTrack(g0,500,.004,8,mask=m0); S=np.eye(3); ok=0
        if P is not None and len(P)>12:
            Q,st,_=cv2.calcOpticalFlowPyrLK(g0,g,P,None,winSize=(31,31),maxLevel=5); B,s2,_=cv2.calcOpticalFlowPyrLK(g,g0,Q,None,winSize=(31,31),maxLevel=5); k=(st.ravel()>0)&(s2.ravel()>0)&(np.linalg.norm((B-P).reshape(-1,2),axis=1)<1.5)
            if k.sum()>10:
                M,inl=cv2.estimateAffinePartial2D(P[k],Q[k],method=cv2.RANSAC,ransacReprojThreshold=2.5)
                if M is not None and inl.mean()>.3: S=np.vstack([M,[0,0,1]]); ok=float(inl.mean())
        A=S@A; T[i]=A.copy(); g0,m0=g,m
        s=np.hypot(S[0,0],S[1,0]); T[i,'q']=(round(ok,2) if ok else 0,round(float(s),4),round(float(S[0,2]),1),round(float(S[1,2]),1))
    return T
if __name__=='__main__':
    O={}
    for r in sys.argv[1:]:
        a,b=map(int,r.split('-')); T=track(a,b); O[r]={str(k):v.tolist() for k,v in T.items() if not isinstance(k,tuple)}; bad=[k[0] for k,v in T.items() if isinstance(k,tuple) and v[0]==0]; e=T[b]; print(r,'lost',bad[:20],len(bad),'end scale',round(float(np.hypot(e[0,0],e[1,0])),3),'turn',round(float(np.degrees(np.arctan2(e[1,0],e[0,0]))),1),'shift',e[:2,2].round(0))
    f='track.json'; d=json.load(open(f)) if os.path.exists(f) else {}; d.update(O); json.dump(d,open(f,'w'))
