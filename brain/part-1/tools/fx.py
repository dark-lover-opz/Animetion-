# smoke, stones, hit stars, torn edges, ink frames: made like the brother's
import numpy as np,cv2,math,sys,skia
sys.path.insert(0,'/home/claude/p2')
from eng import P,path,curve,col,cl,lerp,sm,eo,ei,rng,h1,n1,xstar,bolt,glow,rays,embers,streaks,blades,burst,finish,BM,W,H,ring
hx=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
u=lambda v:v/np.linalg.norm(v)
class Flat:   # flat stage: places are screen points, y goes up
    k=1.
    def p(s,v): v=np.asarray(v,float); return np.array([v[0],-v[1],1.001])
FL=Flat()
def blob(L): 
    b=skia.OpBuilder()
    for x,y,r,sx,sy in L: p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-r*sx,y-r*sy,x+r*sx,y+r*sy)); b.add(p,skia.PathOp.kUnion_PathOp)
    return b.resolve() or skia.Path()
def dust(c,cam,pos,age,size=6.,seed=1,life=.75,d=(0,0,0),n=11,k='#fbe9ef',sh='#d9a3b6',ink='#2a1020',flat=.5,a=1.):
    """age 0..: a white cloud with an ink line; it grows, is eaten away from inside and flies off as thin crescents"""
    t=age/life
    if t<=0 or t>=1: return
    q=cam.p(np.array(pos,float)); 
    if q[2]<.5: return
    s=cam.k/q[2]*size; g=eo(min(1,t*1.15),3.2); r=np.random.default_rng(seed); A=[];B=[];dv=cam.p(np.array(pos,float)+np.array(d,float)*g)[:2]-q[:2]
    for i in range(n):
        an=math.pi*(i+.5)/n*1.0+ (r.random()-.5)*.35; m=.35+.75*r.random(); R=(.20+.24*r.random())*(1-.25*t); x=q[0]+math.cos(an)*s*m*(.35+.95*g)+dv[0]; y=q[1]-abs(math.sin(an))*s*m*flat*(.35+1.0*g)-R*s*.35+dv[1]; A.append((x,y,R*s*(.65+.5*g),1.15,.95)); e=sm(.18,.95,t); B.append((x+(q[0]+dv[0]-x)*.10-R*s*.30*math.cos(an+.6),y+R*s*.42,R*s*(1.42*e**.75)*(.65+.5*g),1.15,1.02))
    p=blob(A); 
    if t>.18: p=skia.Op(p,blob(B),skia.PathOp.kDifference_PathOp) or p
    lw=max(1.2,min(3.2,s*.02)); c.drawPath(p,P(k,a)); c.save(); c.clipPath(p,skia.ClipOp.kIntersect,True); c.translate(s*.07,s*.13); c.drawPath(blob(A),P(sh,.0)); c.restore(); c.save(); c.clipPath(p,skia.ClipOp.kIntersect,True); hh=blob([(x+R*.18,y+R*.42,R*.92,1.1,.8) for x,y,R,_,_ in A]); c.drawPath(hh,P(sh,.55*a)); c.restore(); c.drawPath(p,P(ink,a,w=lw))
def skid(c,cam,pos,age,dr,size=5,seed=3,n=4,**k):   # a row of small clouds behind a sliding foot
    for i in range(n): dust(c,cam,np.array(pos,float)+np.array(dr,float)*i*.9,age-i*.05,size*(1-.12*i),seed+i*7,**k)
def stones(c,cam,pos,age,n=14,v=34.,seed=5,size=1.1,dr=(0,0,0),cone=1.,g=62.,k=('#a77b90','#6e4258','#3f2033'),ink='#1c0a16',y0=0.):
    r=np.random.default_rng(seed); L=[]
    for i in range(n):
        a=r.random()*6.283; e=.35+1.1*r.random(); sp=v*(.35+.8*r.random()); V=np.array([math.cos(a)*math.cos(e)*cone,math.sin(e),math.sin(a)*math.cos(e)*cone])*sp+np.array(dr,float)*(.5+r.random()); p=np.array(pos,float)+V*age+np.array([0,-.5*g*age*age,0]); s=size*(.25+1.0*r.random()**2)
        if p[1]<y0-.5: continue
        q=cam.p(p); 
        if q[2]>.5: L.append((q[2],q,s*cam.k/q[2],i))
    for z,q,s,i in sorted(L,key=lambda x:-x[0]): stone(c,q[0],q[1],s,age*(300+200*h1(i,seed))*(1 if i%2 else -1),i+seed*31,k,ink)
def stone(c,x,y,s,ang,seed,k,ink,a=1.):
    n=6+seed%3; Q=[(math.cos(6.283*j/n)*s*(.75+.45*h1(j,seed)),math.sin(6.283*j/n)*s*(.7+.45*h1(j,seed,2))) for j in range(n)]; c.save(); c.translate(float(x),float(y)); c.rotate(ang); p=path(Q); c.drawPath(p,P(k[1],a)); m=(s*.12*(h1(seed)-.5),-s*.08); c.drawPath(path([Q[0],Q[1],Q[2],m]),P(k[0],a)); c.drawPath(path([Q[3%n],Q[4%n],m]),P(k[2],a)); 
    lw=max(1.1,min(3.4,s*.07)); c.drawPath(p,P(ink,a,w=lw)); c.drawPath(path([Q[2],m,Q[0]],False),P(ink,a*.8,w=lw*.6)); c.restore()
def star(c,x,y,r,seed,k='#ffffff',ink='#1a0a18',n=11,inner=.34,edge=None,a=1.):   # spiky hit light
    R=np.random.default_rng(seed); Q=[]; o=R.random()*6.28
    for i in range(n):
        t=o+6.283*i/n+(R.random()-.5)*.28; l=r*(.55+.75*R.random()**1.4); Q+=[(x+math.cos(t)*l,y+math.sin(t)*l),(x+math.cos(t+3.1416/n)*r*inner,y+math.sin(t+3.1416/n)*r*inner)]
    if edge: c.drawPath(path(Q),P(edge,a,w=max(4,r*.07)))
    c.drawPath(path(Q),P(k,a)); c.drawPath(path(Q),P(ink,a,w=max(1.5,r*.012)))
# ---------- torn edges in the direction of a movement ----------
_st={}
def strk(seed,n=4096):   # streak noise: thin and thick hairs
    if seed%16 not in _st:
        r=np.random.default_rng(seed%16+7); a=np.zeros(n,np.float32)
        for w,k in ((3,.5),(7,.8),(17,.75),(41,.5)): b=np.repeat(r.random(n//w+2),w)[:n].astype(np.float32); a+=k*b*(np.abs(((np.arange(n)%w)/w)*2-1)<.96)
        _st[seed%16]=a/a.max()
    return _st[seed%16]
def field(ang=None,ctr=None,w=W,h=H):   # direction of the strokes: straight or out of a centre. gives direction, coordinate across, coordinate along
    y,x=np.mgrid[0:h,0:w].astype(np.float32)
    if ctr is None: dx,dy=math.cos(ang),math.sin(ang); return np.full((h,w),dx,np.float32),np.full((h,w),dy,np.float32),(-x*dy+y*dx)+3000,x*dx+y*dy
    X,Y=x-ctr[0],y-ctr[1]; r=np.hypot(X,Y)+1e-3; return X/r,Y/r,(np.arctan2(Y,X)+math.pi)*620,r
def tear(a,F,amp,seed,both=.25,pw=1.6,wob=.0):   # pulls the edge of a picture out into hairs. a: h,w(,c)
    dx,dy,q,l=F; s=strk(seed)[(q).astype(int)%4096]; s2=strk(seed+5)[(q*1.7+l*.03*wob).astype(int)%4096]; m=(s**pw*amp-(s2**2)*amp*both).astype(np.float32); h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); return cv2.remap(a,x-dx*m,y-dy*m,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def smear(rgba,ang,amp,seed,ink=(12,5,30),rim=None):   # the character torn along his movement, with the ink line round the hairs
    F=field(ang); t=tear(rgba.astype(np.float32),F,amp,seed,.12,2.2); a=t[...,3]/255; e=np.clip(cv2.dilate(a,np.ones((3,3)))-cv2.erode(a,np.ones((3,3))),0,1)*(a>.02); t[...,:3]=t[...,:3]*(1-e[...,None]*.85)+np.array(ink)*(e*.85*np.maximum(a,.6))[...,None]; t[...,3]=np.maximum(t[...,3],e*200); return t
def lines2(c,ctr,seed,n=70,r0=300,r1=1500,k='#000000',w=2.2,len_=(80,420),hollow=.6):   # thin double speed lines like in his white frames
    r=np.random.default_rng(seed)
    for i in range(n):
        a=r.random()*6.283; d=r0+(r1-r0)*r.random()**.8; L=len_[0]+(len_[1]-len_[0])*r.random(); s=(3+11*r.random())*(d/900+.4); ca,sa=math.cos(a),math.sin(a); g=lambda q,o:(ctr[0]+ca*q-sa*o,ctr[1]+sa*q+ca*o)
        if r.random()<hollow: c.drawPath(path([g(d,0),g(d+L,-s),g(d+L*(.86+.2*r.random()),0),g(d+L,s)][:3],False),P(k,1,w=w)); c.drawPath(path([g(d+L*.1,2),g(d+L*1.05,s)],False),P(k,1,w=w))
        else: c.drawPath(path([g(d,0),g(d+L,-s*.5),g(d+L,s*.5)]),P(k))
def ink(mask,ctr=None,ang=None,seed=0,amp=90,inv=False,dry=.55,lines=60,r0=380,red=None,ca=5,detail=None,hair=.35,glowk=True,big=True):
    """a white or black fight frame. mask: 1 where the ink shape is. detail: lines to leave open inside (0..1)"""
    F=field(ang,ctr) if ctr is not None or ang is not None else field(0.); m=mask.astype(np.float32); t=np.maximum(tear(m,F,amp,seed,.35,1.8),tear(m,F,amp*.45,seed+3,.1,1.2)); t=(t>.5).astype(np.float32); D=cv2.distanceTransform((t>.5).astype(np.uint8),cv2.DIST_L2,3); s=strk(seed+9)[(F[2]*1.35).astype(int)%4096]; s3=cv2.GaussianBlur(strk(seed+4)[(F[3]*.045+strk(seed+6)[(F[2]*.5).astype(int)%4096]*60).astype(int)%4096],(0,0),2); scr=(s>1-dry*.42)&(D<20+230*s3*dry)&(s3>.42); t[scr]=0
    if detail is not None: dd=tear(detail.astype(np.float32),F,amp*.35,seed+2,.2,1.5); t[dd>.45]=0
    A=skia.Surface(W,H); c=A.getCanvas(); c.clear(skia.ColorWHITE); 
    if lines: lines2(c,ctr or (W/2,H/2),seed+1,lines,r0,1500)
    L=A.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType,alphaType=skia.AlphaType.kPremul_AlphaType)[...,0].astype(np.float32)/255; o=np.minimum(L,1-cv2.GaussianBlur(t,(0,0),.7)); 
    if inv: o=1-o
    g=cv2.GaussianBlur(o,(0,0),26); o3=np.stack([o,o,o],-1)
    if ca: o3[...,0]=np.roll(o,ca,1); o3[...,2]=np.roll(o,-ca,1)
    wh,bk=np.array([250,240,248],np.float32),np.array([6,2,8],np.float32); 
    if red is not None: bk=hx(red).astype(np.float32) if inv else bk; wh=wh if inv else hx(red).astype(np.float32)
    im=bk+(wh-bk)*o3; 
    if glowk: im=np.maximum(im,(wh*.30*g[...,None])) if inv else im
    return im.clip(0,255)
def arr(fn,w=W,h=H,clear=0):   # draws with skia, gives an array RGBA premultiplied
    s=skia.Surface(w,h); c=s.getCanvas(); c.clear(clear); fn(c); return s.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType,alphaType=skia.AlphaType.kPremul_AlphaType)
def over(b,a,k=1.): al=a[...,3:].astype(np.float32)/255*k; return b*(1-al)+a[...,:3].astype(np.float32)*k
def add(b,g,rad=((3,.5),(12,.7),(40,.45)),k=1.):
    if g is None: return b
    q=cv2.resize(g[...,:3].astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_AREA); s=sum(cv2.GaussianBlur(q,(0,0),r/2)*w for r,w in rad); return 255-(255-b)*(1-np.clip(cv2.resize(s,(W,H))*k,0,255)/255)
def sharpzoom(im,ctr,z,k=6): return im
def radial(im,ctr,amt,n=9):   # picture pulled towards us
    o=np.zeros_like(im); [np.add(o,cv2.warpAffine(im,np.float32([[1+amt*i/n,0,-ctr[0]*amt*i/n],[0,1+amt*i/n,-ctr[1]*amt*i/n]]),(W,H),borderMode=cv2.BORDER_REPLICATE),o) for i in range(n)]; return o/n
def pull(im,dx,dy,n=9): o=np.zeros_like(im); [np.add(o,cv2.warpAffine(im,np.float32([[1,0,dx*(i/(n-1)-.5)],[0,1,dy*(i/(n-1)-.5)]]),(W,H),borderMode=cv2.BORDER_REFLECT),o) for i in range(n)]; return o/n
def white(c,a,k='#ffffff'):
    if a>0: c.drawRect(skia.Rect.MakeWH(W,H),P(k,min(1,a)))

def rbolt(c,a,b,R,w=10,jag=.16,br=3,depth=5): bolt(c,a,b,R,w,jag,k='#ff1f5c',core='#fff6fa',br=br,depth=depth)   # his lightning is white with a red edge
