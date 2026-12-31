# Clean background for every shot: all frames of the shot are laid on top of each other, the character is taken out,
# and only the part that he always hides is painted new. One still picture per shot, so nothing flickers.
#   python3 background.py e,f     needs torch, and the LaMa model: LAMA=/path/lama.pt (see README.md)
# Result: pl/<shot>.png (bigger than the frame, 220 px extra on every side) and pl/<shot>.json (camera move for every frame)
import cv2,numpy as np,sys,json,os
from shots import *
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); rd=lambda n:cv2.imread(f'g/{n}.png')
def warp(P,T,n,flags=cv2.INTER_CUBIC): A=np.vstack([T[str(n)],[0,0,1]])@np.array([[1,0,-PAD],[0,1,-PAD],[0,0,1]],float); return cv2.warpAffine(P,A[:2],(W,H),flags=flags)
def rough(f,k): # generous mask of the character and its lights
    h,s,v=cv2.split(cv2.cvtColor(f,cv2.COLOR_BGR2HSV)); m=((h>84)&(h<118)&(s>58)&(v>24)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3))); n,l,st,_=cv2.connectedComponentsWithStats(m); keep=np.zeros(n,np.uint8); keep[1:]=st[1:,4]>250; m=keep[l]; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,el(25))
    pale=(((h>66)&(h<140)&(s>12)&(v>130))|((v>150)&(s<24)&(k=='b'))|((v>205)&(k!='c')&(((h<146)&(s<46))|(s<13)))).astype(np.uint8); near=cv2.dilate(m,el(141 if k in('b','f','g','h','j1','j2','d1','d2') else 75)); near[640:,1000:1300]|=int(k=='f'); q=((pale&near)|m).astype(np.uint8)
    if k in('h','j1','j2'): R,G,B=[f[...,c].astype(int) for c in(2,1,0)]; z=cv2.dilate(m,el(221)); q|=((((R-G>95)&(R>200))|((R>235)&(G>225)))&(z>0)).astype(np.uint8)
    P=120; q=cv2.copyMakeBorder(q,P,P,P,P,cv2.BORDER_REPLICATE)
    if k!='c': q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,el(71 if k in('d1','d2','g','h','j1','j2') else 31)); cs,_=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); big=[c for c in cs if cv2.contourArea(c)>900]; q[:]=0; cv2.drawContours(q,big,-1,1,-1)
    q=q[P:-P,P:-P]
    if k in('d1','j2'):
        y0=560 if k=='d1' else 640; xs=np.where(q[y0]>0)[0]; q[y0:,xs.min():xs.max()+1]=1
    return cv2.dilate(q,el(21 if k=='c' else (27 if k in('h','j1','j2') else 17)))
def feat(f): g=cv2.cvtColor(f,6).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.2); return g-cv2.GaussianBlur(g,(0,0),25)*.8
def build(k):
    a,b=S[k]; ref=(a+b)//2; T={}; sc=.5; F={n:rd(n) for n in range(a,b+1)}; R={n:rough(F[n],k) for n in F}
    t=cv2.resize(feat(F[ref]),None,fx=sc,fy=sc,interpolation=3); cc={}
    # template mask is not possible, so the character of the reference is made flat in both pictures through the moving mask
    for seq in (range(ref,b+1),range(ref,a-1,-1)):
        w=np.eye(2,3,dtype=np.float32)
        for n in seq:
            if n==ref: T[n]=np.eye(2,3); cc[n]=1; continue
            im=cv2.resize(feat(F[n]),None,fx=sc,fy=sc,interpolation=3); mr=cv2.warpAffine(R[ref],np.array([[1,0,0],[0,1,0]],np.float32),(W,H)); m=((cv2.resize(R[n],(im.shape[1],im.shape[0]),interpolation=0)==0)&(cv2.warpAffine(cv2.resize(mr,(im.shape[1],im.shape[0]),interpolation=0),cv2.invertAffineTransform(w),(im.shape[1],im.shape[0]),flags=0)==0)).astype(np.uint8)
            best=None
            for w0 in (w,np.eye(2,3,dtype=np.float32)):
                try: c,x=cv2.findTransformECC(t,im,w0.copy(),cv2.MOTION_AFFINE,(3,120,1e-6),m,5)
                except cv2.error: continue
                if best is None or c>best[0]: best=(c,x)
                if c>.9: break
            if best: w=best[1].copy()
            cc[n]=round(float(best[0]),3) if best else 0; x=w.astype(float).copy(); x[:,2]/=sc; T[n]=x
    ns=sorted(F); pick=ns if len(ns)<=30 else [ns[int(i)] for i in np.linspace(0,len(ns)-1,30)]
    off=np.array([[1,0,-PAD],[0,1,-PAD]],float); PW,PH=W+2*PAD,H+2*PAD; st=np.full((len(pick),PH,PW,3),np.nan,np.float32)
    for i,n in enumerate(pick):
        A=np.vstack([T[n],[0,0,1]])@np.vstack([off,[0,0,1]]); im=cv2.warpAffine(F[n],A[:2],(PW,PH),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP).astype(np.float32); ok=cv2.warpAffine((R[n]==0).astype(np.uint8)*255,A[:2],(PW,PH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=0); im[ok<250]=np.nan; st[i]=im
    P=np.zeros((PH,PW,3),np.float32)
    for y in range(0,PH,64): P[y:y+64]=np.nanmedian(st[:,y:y+64],0)
    seen=~np.isnan(P[...,0]); vis=np.zeros((PH,PW),np.uint8)
    for n in ns: A=np.vstack([T[n],[0,0,1]])@np.vstack([off,[0,0,1]]); vis|=(cv2.warpAffine(np.full((H,W),255,np.uint8),A[:2],(PW,PH),flags=1|cv2.WARP_INVERSE_MAP)>0).astype(np.uint8)
    P[~seen]=0; print(k,'ref',ref,'cc min',min(cc.values()),'low',[n for n in cc if cc[n]<.8][:20],'unseen',round(float(((~seen)&(vis>0)).sum()/vis.sum()),3),flush=True)
    return P.astype(np.uint8),seen,vis,T,ref
LM=None
def lama(im,mask,maxs): # paint what was never visible, with the LaMa model
    global LM; import torch
    if LM is None: torch.set_num_threads(2); LM=torch.jit.load(os.environ.get('LAMA','lama.pt'),map_location='cpu').eval()
    ys,xs=np.where(mask>0); hh,ww=mask.shape; x0,x1=max(0,xs.min()-140),min(ww,xs.max()+140); y0,y1=max(0,ys.min()-140),min(hh,ys.max()+140); c=im[y0:y1,x0:x1]; k=mask[y0:y1,x0:x1]; s=min(1,maxs/max(c.shape[:2])); w,h=[max(8,int(round(v*s/8))*8) for v in (c.shape[1],c.shape[0])]
    a=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA); m=(cv2.resize(k,(w,h),interpolation=1)>.02).astype(np.uint8)
    with torch.no_grad(): o=LM(torch.from_numpy(a[...,::-1].copy()).permute(2,0,1)[None].float()/255,torch.from_numpy(m)[None,None].float())[0].permute(1,2,0).numpy()[...,::-1]*255
    o=cv2.resize(o,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC); f=cv2.GaussianBlur(cv2.dilate(k,np.ones((5,5))).astype(np.float32),(0,0),2)[...,None]; r=im.copy(); r[y0:y1,x0:x1]=np.clip(c*(1-f)+o*f,0,255).astype(np.uint8); return r
# extra places to paint new (left-over bits of the character), by shot, in plate pixels
XB={'j1':[(780,400,1010,625),(1110,800,1175,900)],'c':[(1125,205,1195,260)],'d1':[(900,1000,1100,960)],'a':[],'h':[(520,890,780,960),(560,520,900,700)],'f':[]}
XP={'b':[[(1150,540),(1290,560),(1420,630),(1580,740),(1720,1000),(1150,1000)]]}
def fill(k,P,seen,vis):
    v=vis>0; hole=((~seen)&v).astype(np.uint8)
    for x0,y0,x1,y1 in XB.get(k,[]): hole[y0:y1,x0:x1]=1
    for q in XP.get(k,[]): cv2.fillPoly(hole,[np.array(q,np.int32)],1)
    ys,xs=np.where(v); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; hole|=((P.max(2)<3)&v).astype(np.uint8); m=cv2.dilate(hole,el(61 if k in('b','j1') else (41 if k in('h','j2','f') else 21)))[y0:y1,x0:x1]; Q=P[y0:y1,x0:x1].copy()
    # coarse first for the big shapes, then again finer
    A=lama(Q,m,512); B=lama(Q,m,1000); core=cv2.distanceTransform(m,cv2.DIST_L2,5); w=np.clip((core-40)/60,0,1)[...,None]; P=P.copy(); P[y0:y1,x0:x1]=(B*(1-w)+A*w).astype(np.uint8); return P
if __name__=='__main__':
    os.makedirs('pl',exist_ok=True)
    for k in sys.argv[1].split(','): P,seen,vis,T,ref=build(k); cv2.imwrite(f'pl/{k}.png',fill(k,P,seen,vis)); json.dump({str(n):T[n].tolist() for n in T},open(f'pl/{k}.json','w'))
    print('Look at pl/<shot>.png. If the camera path is lost in a few frames (cc below .8), put a straight line between the good ones in pl/<shot>.json')
