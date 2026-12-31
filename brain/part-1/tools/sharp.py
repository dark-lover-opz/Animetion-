# makes the drawings sharp for full HD (Real-ESRGAN anime video, small and quick)
import torch,torch.nn as nn,numpy as np,cv2,time,sys
torch.set_num_threads(2)
class Net(nn.Module):
    def __init__(s,nf=64,nc=16,up=4):
        super().__init__(); s.body=nn.ModuleList([nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]); [s.body.extend([nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]) for _ in range(nc)]; s.body.append(nn.Conv2d(nf,3*up*up,3,1,1)); s.up=nn.PixelShuffle(up); s.u=up
    def forward(s,x): 
        o=x
        for b in s.body: o=b(o)
        return s.up(o)+nn.functional.interpolate(x,scale_factor=s.u,mode='nearest')
N=None
def up4(f):
    global N
    if N is None: N=Net(); d=torch.load('/home/claude/p4/m/av3.pth',map_location='cpu',weights_only=True); N.load_state_dict(d.get('params',d)); N.eval(); N=N.to(memory_format=torch.channels_last)
    with torch.inference_mode(),torch.autocast('cpu',dtype=torch.bfloat16): x=torch.from_numpy(np.ascontiguousarray(f[...,::-1])).permute(2,0,1)[None].float()/255; y=N(x.contiguous(memory_format=torch.channels_last))[0].float().permute(1,2,0).numpy()
    return (y[...,::-1].clip(0,1)*255).astype(np.uint8)
if __name__=='__main__':
    f=cv2.imread('/home/claude/p3/bro/0593.jpg')[100:500,500:900]; t=time.time(); r=up4(f); print(time.time()-t); cv2.imwrite('/tmp/y.jpg',np.hstack([cv2.resize(f,(800,800),interpolation=cv2.INTER_CUBIC),cv2.resize(r,(800,800),interpolation=cv2.INTER_AREA)]),[1,93])
