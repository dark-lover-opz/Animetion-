# Pictures and tests for checking the work. Run inside the work folder; every picture is saved as check.jpg
#   check.py cuts original.mp4                      where every shot starts
#   check.py sheet OUT 1310,1600,1780               finished frames side by side
#   check.py pair OUT 1310,1600                     original beside the new frame
#   check.py zoom OUT 1318:900,300,1100,500 ...     the same small box, original beside new, large, with a measuring grid every 20 pixels
#   check.py flicker OUT 1287 1947                  spots that differ from the frame before and after, but not in the original
import cv2,numpy as np,sys
m,av=sys.argv[1],sys.argv[2:]; g=lambda n:cv2.imread(f'g/{n}.png'); o=lambda d,n:cv2.imread(f'{d}/{n}.jpg')
def text(x,s): cv2.putText(x,s,(6,22),0,.6,(0,0,0),3); cv2.putText(x,s,(6,22),0,.6,(255,255,255),1); return x
def save(t,cols):
    r=[]
    for i in range(0,len(t),cols): q=t[i:i+cols]; h=max(x.shape[0] for x in q); r.append(np.hstack([cv2.copyMakeBorder(x,0,h-x.shape[0],0,4,cv2.BORDER_CONSTANT) for x in q]))
    w=max(x.shape[1] for x in r); cv2.imwrite('check.jpg',np.vstack([cv2.copyMakeBorder(x,0,4,0,w-x.shape[1],cv2.BORDER_CONSTANT) for x in r]))
fit=lambda x,w:cv2.resize(x,(w,int(w*x.shape[0]/x.shape[1])),interpolation=3)
if m=='cuts':
    from shots import *; p=None; L=[0]; i=-1
    for i,f in enumerate(video(av[0])):
        s=cv2.resize(f[Y:Y+H,X:X+W],(96,46),interpolation=3).astype(np.int16)
        if p is not None and np.abs(s-p).mean()>26 and i-L[-1]>5: L.append(i)
        p=s
    print(i+1,'frames, shots start at',L)
if m=='sheet': save([text(fit(o(av[0],n),760),n) for n in av[1].split(',')],2)
if m=='pair': save([x for n in av[1].split(',') for x in(text(fit(g(n),760),n),text(fit(o(av[0],n),760),n+' new'))],2)
if m=='zoom':
    t=[]
    for q in av[1:]:
        n,b=q.split(':'); x0,y0,x1,y1=map(int,b.split(',')); s=520/(x1-x0)
        for f in(g(n),o(av[0],n)):
            x=cv2.resize(f[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=2)
            for v in range((x0+19)//20*20,x1,20): u=int((v-x0)*s); cv2.line(x,(u,0),(u,x.shape[0]),(120,170,120),1); cv2.putText(x,str(v),(u+1,9),0,.33,(255,255,255),1)
            for v in range((y0+19)//20*20,y1,20): u=int((v-y0)*s); cv2.line(x,(0,u),(x.shape[1],u),(120,170,120),1); cv2.putText(x,str(v),(1,u-1),0,.33,(255,255,255),1)
            t.append(x)
    save(t,4)
if m=='flicker':
    a,b=int(av[1]),int(av[2]); S=lambda f:cv2.resize(f,(760,367),interpolation=cv2.INTER_AREA).astype(np.int16); N={n:S(o(av[0],n)) for n in range(a,b+1)}; G={n:S(g(n)) for n in range(a,b+1)}; R=[]
    for n in range(a+1,b):
        d=lambda D:np.minimum(np.abs(D[n]-D[n-1]).max(2),np.abs(D[n]-D[n+1]).max(2)); v=d(N)-d(G); k=cv2.boxFilter((v>25).astype(np.float32),-1,(15,15),normalize=False); y,x=np.unravel_index(k.argmax(),k.shape); R.append((int(k.max()),n,int(x*2),int(y*2)))
    print('size, frame, x, y:',sorted(R,reverse=True)[:30])
