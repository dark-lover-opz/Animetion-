# the brother's own drawings and places, put together into new shots
import numpy as np,cv2,math,sys,os,json,functools,subprocess
sys.path.insert(0,'/home/claude/p4'); from fx import *; import cutout as CO
W,H,FPS=1920,1080,30; HI=os.environ.get('HI','0')=='1'
two=lambda t,n=2: math.floor(t*FPS/n+1e-6)*n/FPS
os.makedirs('/home/claude/p4/hi',exist_ok=True); os.makedirs('/home/claude/p4/hc',exist_ok=True)
def sharp2(f):   # twice the size, sharp
    if not HI: return cv2.resize(f,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    import sharp; r=sharp.up4(f); return cv2.resize(r,(f.shape[1]*2,f.shape[0]*2),interpolation=cv2.INTER_AREA)
@functools.lru_cache(6)
def full(i):   # whole picture of the film, double size
    o=f'/home/claude/p4/hi/{i:04d}{"" if HI else "l"}.jpg'
    if not os.path.exists(o):
        q=f'/home/claude/p4/hi/{i:04d}.jpg'
        if os.path.exists(q): return cv2.imread(q)
        cv2.imwrite(o+'.tmp.jpg',sharp2(CO.fr(i)),[1,96]); os.replace(o+'.tmp.jpg',o)
    return cv2.imread(o)
PARS=json.load(open('/home/claude/p4/pars.json')) if os.path.exists('/home/claude/p4/pars.json') else {}
@functools.lru_cache(10)
def ch(i,key=''):   # cut-out character(s), double size, BGRA; key: a part (box) from pars.json
    o=f'/home/claude/p4/hc/{i:04d}{key}{"" if HI else "l"}.png'
    if not os.path.exists(o):
        f=CO.fr(i); p={}
        for k,v in PARS.items():
            a=k.split(':'); 
            if (a[1] if len(a)>1 else '')==key and int(a[0].split('-')[0])<=i<=int(a[0].split('-')[1]): p.update(v)
        M=None if key=='t' else CO.mask(i,f,**{k:(tuple(map(tuple,v)) if k=='drop' else v) for k,v in p.items() if k!='solid'}) if not p.get('solid') else solid(f,p.get('box'))
        if key=='t': M=(cv2.imread(f'/home/claude/p4/net/t{i}.png',0)>128).astype(np.uint8)
        c=CO.cut(i,M); g=sharp2(c[...,:3]) if not HI else crop_sharp(c); m=cv2.resize(M.astype(np.float32),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); m=cv2.GaussianBlur(m,(0,0),1.5); a=np.clip((m-.36)/.36,0,1); cv2.imwrite(o+'.tmp.png',np.dstack([g,(a*255).astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,2]); os.replace(o+'.tmp.png',o)
    return cv2.imread(o,-1)
def crop_sharp(c):
    ys,xs=np.nonzero(c[...,3]>0); o=cv2.resize(c[...,:3],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    if len(ys)==0: return o
    y0,y1,x0,x1=max(0,ys.min()-8),min(c.shape[0],ys.max()+9),max(0,xs.min()-8),min(c.shape[1],xs.max()+9); o[y0*2:y1*2,x0*2:x1*2]=sharp2(c[y0:y1,x0:x1,:3]); return o
def solid(f,box=None):   # close faces: one big blue shape; everything inside belongs to him
    l,a,b=CO.lab(f); m=((b<-7)&(a<16)&(l>5)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3))); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,CO.EL(11)); n,lb,st,_=cv2.connectedComponentsWithStats(m); k=1+int(np.argmax(st[1:,4])); m=(lb==k).astype(np.uint8); p=np.pad(m,1); h=p.copy(); ff=np.zeros((p.shape[0]+2,p.shape[1]+2),np.uint8); cv2.floodFill(h,ff,(0,0),1); m=(p|(h==0).astype(np.uint8))[1:-1,1:-1]; wh=((l>86)&(cv2.dilate(m,CO.EL(25))>0)&(a<9)).astype(np.uint8); m|=cv2.morphologyEx(wh,cv2.MORPH_OPEN,CO.EL(5)); m[(cv2.dilate(m,CO.EL(5))>0)&(l<24)]=1; return CO.fillholes(cv2.morphologyEx(m,cv2.MORPH_CLOSE,CO.EL(7)),4000)
# ---- places ----
PL='/home/claude/p2/art/raw/w_'
@functools.lru_cache(8)
def place(n,kind='red'):
    if kind=='red': a=cv2.imread(PL+n+'.png'); a=a if a is not None else cv2.imread(f'/home/claude/p2/art/bg/{n}_red.jpg')
    else: a=cv2.imread(f'/home/claude/p2/art/bg/{n}_{kind}.jpg')
    return a
@functools.lru_cache(8)
def gnd(n,kind='red'): a=cv2.imread(f'/home/claude/p2/art/bg/{n}_gnd_{kind}.png',-1); return a
@functools.lru_cache(8)
def skyp(n,kind='red'): return cv2.imread(f'/home/claude/p2/art/bg/{n}_sky_{kind}.jpg')
def A3(s=1,x=0,y=0,r=0,ox=0,oy=0):   # picture point (ox,oy) lands on (x,y), scaled and turned
    c,q=math.cos(math.radians(r))*s,math.sin(math.radians(r))*s; return np.array([[c,-q,x-c*ox+q*oy],[q,c,y-q*ox-c*oy],[0,0,1.]])
def warp(a,M,border=cv2.BORDER_REFLECT_101):
    s=math.hypot(M[0,0],M[1,0])
    if s<.62: k=.5; a=half(a) if a.shape[0]>300 else a; k=.5 if a.shape[0]>150 else 1; M=M@np.diag([1/k,1/k,1])
    return cv2.warpAffine(a,M[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=border,borderValue=0)
_h={}
def half(a):
    k=(id(a),a.shape); 
    if k not in _h or _h[k][0] is not a: _h.clear() if len(_h)>12 else None; _h[k]=(a,cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return _h[k][1]
def put(im,c,M,a=1.,fn=None):   # cut-out on the picture
    p=c.astype(np.float32) if False else c; r=warp(np.dstack([cv2.multiply(p[...,:3],cv2.cvtColor(p[...,3],cv2.COLOR_GRAY2BGR),scale=1/255.),p[...,3]]),M,cv2.BORDER_CONSTANT); 
    if fn: r=fn(r)
    al=r[...,3:].astype(np.float32)/255*a; return im*(1-al)+r[...,:3].astype(np.float32)*a,r
TR=json.load(open('/home/claude/p4/track.json'))
def TT(i):
    for k,v in TR.items():
        a,b=map(int,k.split('-'))
        if a<=i<=b: return np.array(v[str(i)])
    return np.eye(3)
S0=1080/734; HF=np.diag([.5,.5,1.])   # drawings are stored in double size
def OR(ox=0,s=S0,oy=None): return np.array([[s,0,(W-1519*s)/2+ox],[0,s,(H-734*s) if oy is None else oy],[0,0,1.]])
def sk(im,fn): return over2(im,arr(fn))
def over2(b,a,k=1.): al=a[...,3:].astype(np.float32)/255*k; return b*(1-al)+a[...,2::-1].astype(np.float32)*k
def gl(im,x,y,r,k,a): return over2(im,arr(lambda c:glow(c,x,y,r,k,a)))
def fin(im,bloom=.28,vig=.6,fade=0.,flip=False):
    im=im.clip(0,255); 
    if flip: im=im[:,::-1]
    im=finish(np.dstack([im,np.zeros((H,W,1),np.float32)]).astype(np.uint8),bloom=bloom,vig=vig)[...,:3]; return im if fade<=0 else (im*(1-fade)).astype(np.uint8)
def cshadow(im,pts,a=.55):   # soft dark spots under the feet, like his
    m=np.zeros((H//4,W//4),np.float32)
    for x,y,rx,ry in pts: cv2.ellipse(m,(int(x/4),int(y/4)),(max(1,int(rx/4)),max(1,int(ry/4))),0,0,360,1.,-1)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),3.),(W,H))[...,None]*a; return im*(1-m)+np.array([26,10,22],np.float32)*m
def feet(r):   # where a cut-out stands: lowest points
    a=r[...,3]>128; ys,xs=np.nonzero(a); 
    if len(ys)==0: return None
    y=ys.max(); k=ys>y-(ys.max()-ys.min())*.10; return float(xs[k].min()),float(xs[k].max()),float(y)
@functools.lru_cache(40)
def noline(i,key=''):   # the friend before the dark power: the same drawing, only the red lines are not there yet
    c=ch(i,key).copy(); l,a,b=CO.lab(c[...,:3]); ins=c[...,3]>60; core=(((a>34)&(l>14)|(l>94))&ins).astype(np.uint8); core=cv2.morphologyEx(core,cv2.MORPH_OPEN,CO.EL(5)); n,lb,st,_=cv2.connectedComponentsWithStats(core)
    for k in range(1,n):
        if st[k,4]<150: core[lb==k]=0
    near=cv2.dilate(core,CO.EL(27))>0; m=(core>0)|(near&((l<34)&(b>-24)|(a>5)&(b>-14))); m=cv2.morphologyEx(cv2.dilate(m.astype(np.uint8),CO.EL(5)),cv2.MORPH_CLOSE,CO.EL(7))&ins; ok=(ins&(m==0)&~((l<18)&(b>-18))).astype(np.float32); f=c[...,:3].astype(np.float32); out=np.zeros_like(f); left=np.ones(l.shape,np.float32)
    for s in (5,12,30):
        d=cv2.GaussianBlur(ok,(0,0),s); g=cv2.GaussianBlur(f*ok[...,None],(0,0),s)/np.maximum(d,1e-4)[...,None]; w=np.clip(d/.18,0,1)*left; out+=g*w[...,None]; left-=w
    out+=g*left[...,None]; w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.3)[...,None]; c[...,:3]=(f*(1-w)+out*w).clip(0,255).astype(np.uint8); return c
@functools.lru_cache(120)
def shape(i):   # the whole outline of the dark one while he walks (for the figure in the mist)
    f=CO.fr(i); l,a,b=CO.lab(f); H_,W_=l.shape; y,x=np.mgrid[0:H_,0:W_]; m=((((b<-17)&(a<16)&(l>6))|((l>66)&(b<-8)&(a<20))|((l>60)&(b<-3)&(a<34)&(y>470)&(np.abs(x-775)<130)))&(np.abs(x-775)<190)&(y>110)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,CO.EL(5)); wh=(l>93)&(np.abs(x-780)<110)&(y<340)&(y>120); cx=float(np.median(x[wh])) if wh.any() else 780.; cy=float(np.median(y[wh])) if wh.any() else 260.
    m[((x-cx)/60.)**2+((y-cy+8)/92.)**2<1]=1; c2=cv2.morphologyEx(m,cv2.MORPH_CLOSE,CO.EL(61)); c1=cv2.morphologyEx(m,cv2.MORPH_CLOSE,CO.EL(15)); c3=cv2.morphologyEx(m,cv2.MORPH_CLOSE,CO.EL(41)); m=np.where((y>cy+40)&(y<cy+235),c2,np.where(y>=cy+235,c3,c1)).astype(np.uint8); m=CO.fillholes(m,2500); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,CO.EL(17)); n,lb,st,_=cv2.connectedComponentsWithStats(m); return np.isin(lb,[k for k in range(1,n) if st[k,4]>.025*st[1:,4].max()]).astype(np.float32) if n>1 else m.astype(np.float32)
ENV=json.load(open('/home/claude/p2/vo/env.json'))
def talk(k,t):   # is the mouth open while this line is spoken
    e=ENV[k]; i=int(t*15); return bool(e[i]) if 0<=i<len(e) else False
def rd(name,dur,fn,only=None):
    N=round(dur*FPS)
    if only is not None: return [fn(min(N-1,round(t*FPS))/FPS,min(N-1,round(t*FPS))) for t in only]
    o=f'/home/claude/p4/out/{name}'; os.makedirs('/home/claude/p4/out',exist_ok=True); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',o+'.tmp.mp4'],stdin=subprocess.PIPE)
    for n in range(N): p.stdin.write(np.ascontiguousarray(fn(n/FPS,n)).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.replace(o+'.tmp.mp4',o+'.mp4')
def dawn(im,k=1.):   # his red place becomes the blue morning; blue skin, white, grey and ink stay as they are
    f=np.clip(im,0,255).astype(np.float32)/255; L=cv2.cvtColor(f,cv2.COLOR_BGR2LAB); l,a,b=L[...,0],L[...,1],L[...,2]; red=np.clip((a-3.5-np.maximum(0,-b-6)*1.2)/6,0,1); red=np.maximum(red,np.clip((a-1.8)/2.5,0,1)*np.clip((26-l)/10,0,1)*np.clip((b+3.)/2,0,1)); t=np.clip(l/100,0,1)
    P=np.array([[0,.05,.07,.16],[.15,.10,.17,.33],[.35,.22,.38,.66],[.55,.44,.60,.80],[.70,.70,.82,.86],[.85,.90,.94,.80],[1.,1.,.98,.90]]); q=t*1.10+.03; g=np.stack([np.interp(q,P[:,0],P[:,i]) for i in (3,2,1)],-1).astype(np.float32); m=(red*k)[...,None]; return (f*(1-m)+g*m)*255
def navy(c):   # the hand of his friend: the same drawing in the colours of the dark blue one
    l,a,b=CO.lab(c[...,:3]); K=np.array([[0,8,5,5],[22,22,8,5],[42,107,52,6],[62,131,70,12],[74,150,86,26],[86,250,204,190],[100,253,206,196]]); g=np.stack([np.interp(l,K[:,0],K[:,i]) for i in (1,2,3)],-1); return np.dstack([g,c[...,3]]).astype(np.uint8)
