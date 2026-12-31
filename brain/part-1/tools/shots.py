from base import *
sys.path.insert(0,'/home/claude/p2')
RED='#ff1f5c'
def F(i,ox=0,z=1.,cx=.5,cy=.5,r=0,flip=False,dy=0):   # one of his complete pictures, filling 16:9. z: closer, cx,cy: where to
    M=OR(ox); Q=A3(z,W*cx,H*cy+dy,r,W*cx,H*cy); im=warp(full(i),Q@M@HF).astype(np.float32); return im
def pick(L,k): return L[k%len(L)]
def hold(t,L,n=2): return L[min(len(L)-1,int(two(t,n)*FPS/n+1e-6))]
def seqf(t,K):   # [(time, picture)...]: his pictures between two marks, one after another
    return int(round(np.interp(t,[a for a,_ in K],[b for _,b in K])))
def bstar(c,x,y,r,n,a=1.,k=RED,long=1.7):   # small light in the sky: four white points with a red edge, as in his film
    j=lambda q:1+.12*(h1(q,n//2)-.5)*2; Q=[]
    for i,(dx,dy,l) in enumerate(((0,-1,1.),(1,0,long*.62),(0,1,1.),(-1,0,long*.62))):
        L=r*l*j(i); w=r*.10; nx,ny=-dy,dx; Q+=[(x+dx*w-nx*w,y+dy*w-ny*w),(x+dx*L,y+dy*L)]
        Q+=[(x+dx*w+nx*w,y+dy*w+ny*w)]
    p=path(Q); c.drawPath(p,P(k,.8*a,w=r*.22,blur=max(1,r*.12),mode=BM.kPlus)); c.drawPath(p,P(k,a,w=max(2,r*.07))); c.drawPath(p,P('#fffafd',a))
def beam(c,x0,y0,x1,y1,w0,w1,n,k='#f0144a'):   # his beam: white with ragged red edges
    R=rng(n//2,71); d=np.array([x1-x0,y1-y0],float); L=np.hypot(*d); d/=L; q=np.array([-d[1],d[0]]); A=[];B=[]
    for i in range(24): v=i/23; w=(w0+(w1-w0)*v)/2; m=np.array([x0,y0])+d*L*v; A.append(m+q*w*(1+.22*(R.random()-.5))); B.append(m-q*w*(1+.22*(R.random()-.5)))
    p=path([tuple(v) for v in A+B[::-1]]); c.drawPath(p,P(k,.7,w=max(w0,w1)*.5,blur=max(w0,w1)*.3,mode=BM.kPlus)); c.drawPath(p,P(k,1,w=max(w0,w1)*.22)); c.drawPath(p,P('#fffafd'))
def spark(c,t,seed,n=26,k=('#ff7a4a','#ffb27a','#ff3a5a'),a=.9): embers(c,t,n,seed,k=k,up=80,drift=60,size=(1.5,4.5),a=a)
def jit(t,L,s=0): return (sum(A*math.exp(-(t-a)*k)*n1((t-a)*24,s) for a,A,k in L if t>=a),sum(A*math.exp(-(t-a)*k)*n1((t-a)*24,s+7) for a,A,k in L if t>=a))
def move(im,dx,dy,z=1.0,r=0,cx=W/2,cy=H/2): return cv2.warpAffine(im.astype(np.float32),A3(z,cx+dx,cy+dy,r,cx,cy)[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
# ---------- close faces: his pictures, new lines ----------
def s13(t,n):   # he calls into the red world
    o=talk('g4',t-.8); d=pick([811,811,821,821],n//9) if o else pick([801,801,831,831],n//14); z=1.0+.055*t/3.2; return fin(sk(F(d,-20,z,.45,.5,dy=4*math.sin(t*2.1)),lambda c:spark(c,t,13)),fade=max(0,1-t/.35))
def s15(t,n):
    if t<.62: i=seqf(t,[(0,1403),(.62,1418)]); im=F(i,0,1.0)
    else: u_=(t-.62)/1.78; o=talk('d1',t-.6); d=(1445 if n//4%2 else 1459) if o else pick([1473,1466],n//8); im=F(d,0,1.0+.06*u_,.5,.42)
    return fin(sk(im,lambda c:spark(c,t,15)))
def s16(t,n):
    o=talk('g5',t-.45); d=pick([1586,1601],n//5) if o else pick([1616,1621],n//9); return fin(sk(F(d,0,1.0+.05*t/2.2,.5,.4),lambda c:spark(c,t,16)))
def s18(t,n):   # his real ink pictures, then the light covers the face
    if t<.20: return F([1648,1650,1652][min(2,n//2)],0).clip(0,255).astype(np.uint8)
    o=talk('d2b',t-.25); a=t-.2; i=1654+int(two(a)*30)%28; dx,dy=jit(a,[(0,16,4)],4); return fin(sk(move(F(i,0,1.03+.05*a),dx,dy),lambda c:spark(c,t,18,40)),bloom=.45)
def s20(t,n):
    o=talk('d3b',t-.3); p=talk('d3b',t-.3-1/15); d=1687 if (o and p) else 1691 if o or p else 1699; return fin(F(d,0,1.0+.05*t/2.),vig=.9)
def s22(t,n):   # he pushes the thought away with his arm: "I'm not going to fight you"
    if t<.74: i=seqf(t,[(0,1950),(.22,1957),(.40,1966),(.74,1976)]); return fin(sk(F(i,60,1.0+.02*t),lambda c:spark(c,t,22)))
    o=talk('g6',t-.55); d=pick([1995,2013],n//6) if o else pick([2004,2007],n//10); u_=(t-.74)/1.46; return fin(sk(F(d,40,1.0+.05*u_,.5,.45),lambda c:spark(c,t,221)))
def s23(t,n):
    i=seqf(t,[(0,1629),(.33,1635),(.45,1638),(.55,1640),(1.8,1647)]) ; o=talk('d4',t-.35)
    if t>.55: i=(1641 if o else 1643) if t<1.05 else (1645 if o else 1647)
    dx,dy=jit(t,[(.42,10,5)],3); return fin(sk(move(F(i,0,1.02+.05*t/1.8),dx,dy),lambda c:spark(c,t,23,36)))
def s24(t,n):   # his fist fills with red lightning
    i=seqf(t,[(0,2258),(.10,2262),(.16,2268),(.30,2276),(1.2,2303)]); return fin(F(i,0,1.0),bloom=.4) if not 2268<=i<=2277 else F(i,0).clip(0,255).astype(np.uint8)
def s29(t,n):   # the eye closes, and opens again with his power
    i=seqf(t,[(0,2108),(.35,2122),(.62,2135),(.75,2139),(.95,2147),(2.25,2168)]); return fin(F(i,0,1.0),bloom=.35)
def s30(t,n):
    i=seqf(t,[(0,2169),(.28,2176),(.55,2186),(1.5,2198)]); return fin(F(i,0),bloom=.35) if not 2177<=i<=2185 else F(i,0).clip(0,255).astype(np.uint8)
def s32(t,n):   # "I made you a promise!"
    i=seqf(t,[(0,2374),(.35,2388),(.75,2391),(1.15,2394),(1.5,2399)]); return fin(F(i,-40),bloom=.35)
def s28(t,n):   # the dark one comes: the kick through the air, then the fist into the camera
    i=seqf(t,[(0,866),(.40,879)]) if t<.42 else seqf(t,[(.42,543),(.75,551),(1.0,555),(1.5,562)]); im=F(i,(-60 if i<900 else 60)); return fin(sk(im,lambda c:spark(c,t,28,40)),bloom=.35)
if __name__=='__main__':
    import importlib; nm=sys.argv[1].split(','); o=[]
    for q in nm:
        a=q.split(':'); f=globals()[a[0]]
        for v in a[1].split('/'): t=float(v); n=round(t*30); im=cv2.resize(np.ascontiguousarray(f(n/30,n)),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{a[0]} {t:.2f}',(5,18),0,.5,(255,255,255),1); o.append(im)
    k=4; o+=[np.zeros_like(o[0])]*(-len(o)%k); cv2.imwrite('/tmp/x.jpg',np.vstack([np.hstack(o[i:i+k]) for i in range(0,len(o),k)]),[1,90])
