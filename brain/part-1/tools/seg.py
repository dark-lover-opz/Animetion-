import onnxruntime as ort,numpy as np,cv2,sys,time
so=ort.SessionOptions(); so.intra_op_num_threads=2
class Isnet:
    def __init__(s): s.s=ort.InferenceSession('/home/claude/p4/m/isnet.onnx',so,providers=['CPUExecutionProvider']); s.n=s.s.get_inputs()[0].name
    def __call__(s,f): h,w=f.shape[:2]; x=cv2.resize(f[...,::-1],(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32); x/=x.max(); x=(x-np.array([.485,.456,.406],np.float32)); y=s.s.run(None,{s.n:x.transpose(2,0,1)[None]})[0][0,0]; y=(y-y.min())/(y.max()-y.min()+1e-9); return cv2.resize(y,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
class Biref:
    def __init__(s): s.s=ort.InferenceSession('/home/claude/p4/m/biref.onnx',so,providers=['CPUExecutionProvider']); s.n=s.s.get_inputs()[0].name
    def __call__(s,f): h,w=f.shape[:2]; x=cv2.resize(f[...,::-1],(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/255; x=(x-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32); y=s.s.run(None,{s.n:x.transpose(2,0,1)[None]})[-1][0,0]; y=1/(1+np.exp(-y)); return cv2.resize(y,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
if __name__=='__main__':
    I=[int(v) for v in sys.argv[2:]]; R=[]; 
    for M in (Isnet,):
        m=M(); r=[]
        for i in I: f=cv2.imread(f'/home/claude/p3/bro/{i:04d}.jpg'); t=time.time(); a=m(f); dt=time.time()-t; o=(f*a[...,None]+np.array([60,200,60])*(1-a[...,None])).astype(np.uint8); r.append(cv2.resize(o,(480,232),interpolation=cv2.INTER_AREA))
        print(M.__name__,dt); R.append(r)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[0][i:i+4]) for i in range(0,len(I),4)]),[1,90])
