# New colours for the old drawings. Only the brightness of the old blue is read, so line, shadow and light stay exactly where they were drawn.
import cv2,numpy as np
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1); lut=lambda P:np.stack([np.interp(np.arange(256),[p[0] for p in P],[p[1][c] for p in P]) for c in range(3)],1).astype(np.float32)
GOLD={ # by shot: brightness of the blue -> gold
 'a':lut([(0,(8,4,6)),(24,(28,14,8)),(70,(136,82,14)),(92,(176,112,20)),(108,(202,138,30)),(130,(222,164,48)),(165,(244,200,92)),(200,(253,226,158)),(228,(255,242,208)),(255,(255,250,236))]),
 'e':lut([(0,(8,4,6)),(24,(28,14,8)),(80,(150,90,14)),(105,(190,126,26)),(128,(216,157,38)),(147,(233,182,54)),(165,(243,197,74)),(190,(252,220,140)),(222,(255,243,212)),(255,(255,251,240))]),
 'f':lut([(0,(8,4,6)),(24,(28,14,8)),(60,(140,80,12)),(85,(172,106,18)),(110,(202,137,28)),(130,(220,160,40)),(147,(233,180,54)),(165,(242,195,74)),(192,(250,218,140)),(222,(255,242,212)),(255,(255,251,240))])}
PURP=lut([(0,(6,3,14)),(14,(13,6,28)),(26,(27,13,56)),(38,(42,24,86)),(46,(52,30,106)),(56,(62,37,122)),(66,(72,46,136)),(80,(86,60,152)),(110,(116,94,190)),(150,(162,152,232)),(175,(186,180,246)),(200,(200,198,247)),(255,(238,238,255))])
CY=np.array([46,230,255],np.float32); PC=np.array([176,243,255],np.float32)
def gold(rgb,k,keep=None):
    r,g,b=[rgb[...,i] for i in range(3)]; Y=.299*r+.587*g+.114*b; L=GOLD['a' if k in('a','b') else ('f' if k=='f' else 'e')]; i=np.clip(Y,0,254.99); j=i.astype(int); t=(i-j)[...,None]; o=L[j]*(1-t)+L[j+1]*t
    if keep is not None: o=o*(1-keep[...,None])+rgb*keep[...,None]
    return o
def purple(rgb,keep=None):
    r,g,b=[rgb[...,i] for i in range(3)]; ex=np.clip(r-np.maximum(g+4,.36*b),0,255) # how much red light
    core=ss(70,150,ex)*ss(90,170,r); r2=np.minimum(r,np.maximum(g,.3*b)); Y=.299*r2+.587*g+.114*b
    i=np.clip(Y,0,254.99); j=i.astype(int); t=(i-j)[...,None]; o=PURP[j]*(1-t)+PURP[j+1]*t
    pale=ss(150,200,b)*ss(110,170,g); o=o*(1-pale[...,None])+np.stack([r2,g,b],-1)*pale[...,None]*1.0 # the light edge is already the right lilac
    glow=ss(6,120,ex)*(1-core); o=255-(255-o)*(255-(CY*(glow*.62)[...,None]))/255
    c=CY*(1-ss(60,150,g)[...,None])+PC*ss(60,150,g)[...,None]; br=ss(28,120,r)[...,None]; o=o*(1-core[...,None])+c*br*core[...,None]
    if keep is not None: o=o*(1-keep[...,None])+rgb*keep[...,None]
    return o
def lines(o,rgb,a): # soft cyan glow around the lines
    r,g,b=[rgb[...,i] for i in range(3)]; ex=np.clip(r-np.maximum(g+4,.36*b),0,255); hot=(ss(110,180,ex)*ss(130,200,r)*a)[...,None]*CY; gl=cv2.GaussianBlur(hot,(0,0),7)*.42+cv2.GaussianBlur(hot,(0,0),20)*.40; return 255-(255-o)*(255-np.clip(gl*a[...,None],0,255))/255
