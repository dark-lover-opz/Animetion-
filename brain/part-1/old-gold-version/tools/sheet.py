import cv2,numpy as np,sys
def sheet(files,out,w=480,cols=4,bgc=(150,190,200)):
    L=[]
    for f in files:
        q=cv2.imread(f,-1) if isinstance(f,str) else f; h=int(q.shape[0]*w/q.shape[1]); q=q.astype(np.float32)
        if q.shape[2]==4: a=q[...,3:]/255; q=q[...,:3]*a+np.array(bgc)*(1-a)
        q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8).copy()
        if isinstance(f,str): cv2.putText(q,f.split('/')[-1][:30],(6,18),0,.5,(0,0,255),1)
        L.append(q)
    rows=[]
    for i in range(0,len(L),cols):
        r=L[i:i+cols]; H=max(x.shape[0] for x in r); r=[cv2.copyMakeBorder(x,0,H-x.shape[0],0,4,cv2.BORDER_CONSTANT) for x in r]; r+=[np.zeros((H,w+4,3),np.uint8)]*(cols-len(r)); rows.append(np.hstack(r))
    cv2.imwrite(out,np.vstack(rows))
if __name__=='__main__': sheet(sys.argv[3:],sys.argv[1],int(sys.argv[2]))
